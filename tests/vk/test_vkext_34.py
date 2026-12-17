"""VK_KHR_fragment_shading_rate and VK_KHR_get_surface_capabilities2: the shading rates a device
offers and a draw made at one of them, and the surface queries that take a surface info structure."""

import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

SIZE = 8
FORMAT = 'VK_FORMAT_R32G32_UINT'


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def silent(made):
    assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)


def rate_device(api):
    """A device with the pipeline shading rate feature, a skip where none has it."""
    try:
        return Device(api, extensions=('VK_KHR_fragment_shading_rate',),
                      features=api.VkPhysicalDeviceFragmentShadingRateFeaturesKHR(pipelineFragmentShadingRate=True))
    except api.VkErrorFeatureNotPresent:
        pytest.skip('no device offers the pipeline fragment shading rate')


def rate_pipeline(made, api):
    """A pipeline of ``rate.vert`` and ``rate.frag`` that draws one triangle over a SIZE square
    image of two unsigned words per pixel, with the shading rate dynamic."""
    layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        made.handle, api.VkPipelineLayoutCreateInfo()))
    [pipeline] = api.vkCreateGraphicsPipelines(made.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        pNext=api.VkPipelineRenderingCreateInfo(pColorAttachmentFormats=[getattr(api, FORMAT)]), layout=layout,
        pStages=[made.stage('rate.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
                 made.stage('rate.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT)],
        pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(),
        pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
            topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, SIZE, SIZE, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(SIZE, SIZE))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
            cullMode=api.VK_CULL_MODE_NONE, lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
            api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(
            pDynamicStates=[api.VK_DYNAMIC_STATE_FRAGMENT_SHADING_RATE_KHR]),
    )])
    made.own(api.vkDestroyPipeline, pipeline)
    return pipeline


def shaded_positions(made, api, pipeline, size):
    """The (column, row) words the shader wrote to each pixel of an image drawn with the
    fragment shading rate ``size``, a VkExtent2D, as a list of rows."""
    image, view = made.image(
        SIZE, SIZE, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
        format=getattr(api, FORMAT))
    readback, memory = made.buffer(SIZE * SIZE * 8, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

    def record(command_buffer):
        made.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED, api.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL)
        api.vkCmdBeginRendering(command_buffer, api.VkRenderingInfo(
            renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(SIZE, SIZE)), layerCount=1,
            pColorAttachments=[api.VkRenderingAttachmentInfo(
                imageView=view, imageLayout=api.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                clearValue=api.VkClearValue(color=api.VkClearColorValue(uint32=(99, 99, 99, 99))))]))
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
        api.vkCmdSetFragmentShadingRateKHR(command_buffer, size, [
            api.VK_FRAGMENT_SHADING_RATE_COMBINER_OP_KEEP_KHR, api.VK_FRAGMENT_SHADING_RATE_COMBINER_OP_KEEP_KHR])
        api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
        api.vkCmdEndRendering(command_buffer)
        made.transition(
            command_buffer, image, api.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
        made.copy_to_buffer(command_buffer, image, SIZE, SIZE, readback)

    made.run(record)
    words = struct.unpack('<%dI' % (SIZE * SIZE * 2), made.read(memory, SIZE * SIZE * 8))
    return [[(words[2 * (row * SIZE + column)], words[2 * (row * SIZE + column) + 1]) for column in range(SIZE)]
            for row in range(SIZE)]


class TestGetPhysicalDeviceFragmentShadingRatesKHR:
    def test_the_rates_are_listed_largest_first_and_include_one_by_one(self, api):
        """The list of shading rates of a device that offers the extension holds the 1x1 rate, as
        a size and the sample counts it applies to, and the same list twice."""
        made = rate_device(api)
        try:
            rates = api.vkGetPhysicalDeviceFragmentShadingRatesKHR(made.physical)
            assert rates
            sizes = [(rate.fragmentSize.width, rate.fragmentSize.height) for rate in rates]
            assert (1, 1) in sizes
            assert all(rate.sampleCounts for rate in rates)
            assert sizes == sorted(sizes, reverse=True)
            again = api.vkGetPhysicalDeviceFragmentShadingRatesKHR(made.physical)
            assert [(rate.fragmentSize.width, rate.fragmentSize.height) for rate in again] == sizes
            silent(made)
        finally:
            made.close()


class TestCmdSetFragmentShadingRateKHR:
    def test_a_coarse_rate_shares_one_shader_result_between_the_pixels_of_a_block(self, api):
        """A draw at the 1x1 rate shades every pixel on its own, so every pixel holds its own
        column and row; a draw at the 2x2 rate (on a device that offers it) holds one result
        in each 2x2 block of pixels."""
        made = rate_device(api)
        try:
            rates = api.vkGetPhysicalDeviceFragmentShadingRatesKHR(made.physical)
            pipeline = rate_pipeline(made, api)
            fine = shaded_positions(made, api, pipeline, api.VkExtent2D(1, 1))
            assert fine == [[(column, row) for column in range(SIZE)] for row in range(SIZE)]
            if not any((rate.fragmentSize.width, rate.fragmentSize.height) == (2, 2) for rate in rates):
                pytest.skip('the device has no 2x2 shading rate')
            coarse = shaded_positions(made, api, pipeline, api.VkExtent2D(2, 2))
            assert coarse != fine
            for row in range(SIZE):
                for column in range(SIZE):
                    assert coarse[row][column] == coarse[row & ~1][column & ~1]
            silent(made)
        finally:
            made.close()


class TestSurfaceInfo2KHR:
    def test_the_surface_info_forms_answer_what_the_plain_queries_answer(self, api):
        """vkGetPhysicalDeviceSurfaceCapabilities2KHR and vkGetPhysicalDeviceSurfaceFormats2KHR,
        given the surface in a VkPhysicalDeviceSurfaceInfo2KHR, answer the capabilities and the
        formats of the plain queries for a headless surface."""
        made = Device(api, instance_extensions=('VK_EXT_headless_surface', 'VK_KHR_surface',
                                                'VK_KHR_get_surface_capabilities2',
                                                'VK_KHR_get_physical_device_properties2'))
        try:
            surface = api.vkCreateHeadlessSurfaceEXT(made.instance, api.VkHeadlessSurfaceCreateInfoEXT())
            try:
                info = api.VkPhysicalDeviceSurfaceInfo2KHR(surface=surface)
                plain = api.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(made.physical, surface)
                capabilities = api.vkGetPhysicalDeviceSurfaceCapabilities2KHR(made.physical, info)
                assert isinstance(capabilities, api.VkSurfaceCapabilities2KHR)
                assert capabilities.surfaceCapabilities.minImageCount == plain.minImageCount
                assert capabilities.surfaceCapabilities.maxImageCount == plain.maxImageCount
                assert capabilities.surfaceCapabilities.supportedUsageFlags == plain.supportedUsageFlags
                formats = api.vkGetPhysicalDeviceSurfaceFormats2KHR(made.physical, info)
                plain_formats = api.vkGetPhysicalDeviceSurfaceFormatsKHR(made.physical, surface)
                assert [(each.surfaceFormat.format, each.surfaceFormat.colorSpace) for each in formats] == [
                    (each.format, each.colorSpace) for each in plain_formats]
                assert formats
            finally:
                api.vkDestroySurfaceKHR(made.instance, surface)
            silent(made)
        finally:
            made.close()
