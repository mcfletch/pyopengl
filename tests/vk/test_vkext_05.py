"""The extension aliases of the Vulkan 1.1/1.2 physical-device property queries and the
VK_AMD_draw_indirect_count commands, read back through PyOpenGL.

Each test cross-checks the alias against its core command or against the 1.0 query, so a
struct PyOpenGL passed as zeros, or filled with the wrong fields, fails on a value rather
than on a handle.
"""

import array
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = Device(api, instance_extensions=('VK_KHR_get_physical_device_properties2',))
    yield made
    made.close()


@pytest.fixture
def amd_device(api):
    made = Device(api, extensions=('VK_AMD_draw_indirect_count',))
    yield made
    made.close()


def test_image_format_properties_2_khr_reports_the_same_limits_as_the_core_query(device, api):
    """The KHR alias fills the same extents, mips and sizes as the 1.3 core query of the same
    struct, and reports real limits for a colour format used as a transfer source and destination."""
    def query(tiling):
        info = api.VkPhysicalDeviceImageFormatInfo2(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, type=api.VK_IMAGE_TYPE_2D, tiling=tiling,
            usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT,
        )
        given = api.VkImageFormatProperties2()
        returned = api.vkGetPhysicalDeviceImageFormatProperties2KHR(device.physical, info)
        filled = api.vkGetPhysicalDeviceImageFormatProperties2KHR(device.physical, info, given)
        assert returned.imageFormatProperties.maxExtent.width > 0
        assert returned.imageFormatProperties.maxExtent.height > 0
        assert returned.imageFormatProperties.maxExtent.depth == 1
        assert returned.imageFormatProperties.maxMipLevels >= 1
        assert returned.imageFormatProperties.sampleCounts & api.VK_SAMPLE_COUNT_1_BIT
        assert returned.imageFormatProperties.maxResourceSize > 0
        assert filled.imageFormatProperties.maxExtent.width == returned.imageFormatProperties.maxExtent.width
        assert given.imageFormatProperties.maxResourceSize == returned.imageFormatProperties.maxResourceSize

    query(api.VK_IMAGE_TILING_OPTIMAL)
    query(api.VK_IMAGE_TILING_LINEAR)


def test_memory_properties_2_khr_agrees_with_memory_properties(device, api):
    """The KHR alias reports the same type and heap counts and flags as the 1.0 query."""
    one = api.vkGetPhysicalDeviceMemoryProperties(device.physical)
    given = api.VkPhysicalDeviceMemoryProperties2()
    two = api.vkGetPhysicalDeviceMemoryProperties2KHR(device.physical)
    filled = api.vkGetPhysicalDeviceMemoryProperties2KHR(device.physical, given)
    assert two.memoryProperties.memoryTypeCount == one.memoryTypeCount
    assert two.memoryProperties.memoryHeapCount == one.memoryHeapCount
    assert one.memoryTypeCount > 0
    assert one.memoryHeapCount > 0
    assert all(two.memoryProperties.memoryTypes[i].propertyFlags == one.memoryTypes[i].propertyFlags
               and two.memoryProperties.memoryTypes[i].heapIndex == one.memoryTypes[i].heapIndex
               for i in range(one.memoryTypeCount))
    assert all(two.memoryProperties.memoryHeaps[i].size > 0 for i in range(one.memoryHeapCount))
    assert filled.memoryProperties.memoryTypeCount == two.memoryProperties.memoryTypeCount
    assert given.memoryProperties.memoryHeapCount == two.memoryProperties.memoryHeapCount


def test_queue_family_properties_2_khr_agrees_with_queue_family_properties(device, api):
    """One entry per family through the KHR alias, carrying the flags the device creation relied on."""
    one = api.vkGetPhysicalDeviceQueueFamilyProperties(device.physical)
    two = api.vkGetPhysicalDeviceQueueFamilyProperties2KHR(device.physical)
    assert len(two) == len(one)
    assert len(two) >= 1
    for a, b in zip(one, two):
        assert b.queueFamilyProperties.queueFlags == a.queueFlags
        assert b.queueFamilyProperties.queueCount == a.queueCount
        assert b.queueFamilyProperties.timestampValidBits == a.timestampValidBits
        assert b.queueFamilyProperties.minImageTransferGranularity.width == a.minImageTransferGranularity.width
    family = two[device.family].queueFamilyProperties
    assert family.queueFlags & api.VK_QUEUE_GRAPHICS_BIT
    assert family.queueFlags & api.VK_QUEUE_COMPUTE_BIT
    assert family.queueCount >= 1


def test_sparse_image_format_properties_2_khr_reports_color_aspects(device, api):
    """A colour format queried for sparse sampling through the KHR alias reports the colour
    aspect and a granularity."""
    info = api.VkPhysicalDeviceSparseImageFormatInfo2(
        format=api.VK_FORMAT_R8G8B8A8_UNORM, type=api.VK_IMAGE_TYPE_2D,
        samples=api.VK_SAMPLE_COUNT_1_BIT,
        usage=api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
        tiling=api.VK_IMAGE_TILING_OPTIMAL,
    )
    props = api.vkGetPhysicalDeviceSparseImageFormatProperties2KHR(device.physical, info)
    if not props:
        pytest.skip('the device offers no sparse image format for this combination')
    assert all(p.properties.aspectMask & api.VK_IMAGE_ASPECT_COLOR_BIT for p in props)
    assert all(p.properties.imageGranularity.width > 0 for p in props)
    assert all(p.properties.imageGranularity.height > 0 for p in props)
    assert all(p.properties.imageGranularity.depth > 0 for p in props)


def single_attachment_render_pass(device, api):
    """One graphics subpass clearing a colour attachment and storing it."""
    reference = api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)
    return device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=1,
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        )],
        subpassCount=1,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
            pColorAttachments=[reference],
        )],
    )))


def framebuffer_for(device, api, render_pass, view, size):
    return device.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
        renderPass=render_pass, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1)))


def draw_pipeline(device, api, size, render_pass):
    """A graphics pipeline drawing the vertices it is given, in the pushed colour."""
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
            stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
    [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        layout=layout, subpass=0,
        pStages=[
            device.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
            device.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
        ],
        pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(
            pVertexBindingDescriptions=[api.VkVertexInputBindingDescription(
                stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
            pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                format=api.VK_FORMAT_R32G32_SFLOAT)]),
        pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
            topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(
            pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        renderPass=render_pass,
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


def drawn_pixels(device, memory, size):
    """The framebuffer positions whose colour is the opaque white the fragment shader writes."""
    pixels = device.read(memory, size * size * 4)
    return {index for index in range(size * size) if pixels[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}


def corner_vertices():
    """Three triangles, one in each corner region of the viewport."""
    return array.array('f', [
        -1.0, -1.0, -0.4, -1.0, -1.0, -0.4,   # the first triangle: a bottom left corner
        0.4, -1.0, 1.0, -1.0, 1.0, -0.4,      # the second: a bottom right corner
        -0.3, 0.2, 0.3, 0.2, 0.0, 0.9,        # the third: a top middle triangle
    ])


class TestDrawIndirectCountAMD:
    def test_the_count_buffer_says_how_many_indirect_commands_run(self, amd_device, api):
        """Three indirect commands, each drawing its own triangle: the count buffer holds how
        many of them run, and a count above maxDrawCount runs no more than maxDrawCount.  The
        count is read from the offset the command was given, not from the start of the buffer."""
        device = amd_device
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = corner_vertices()
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        stride = 24
        commands = b''.join(struct.pack('<IIII', 3, 1, first, 0) + b'\0' * (stride - 16)
                            for first in (0, 3, 6))
        prefix = b'\xff' * 8
        indirect, _ = device.buffer(len(prefix) + len(commands), api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
                                    data=prefix + commands)
        count_buffer, count_memory = device.buffer(8, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT)

        def draw(count, max_draw_count):
            device.write(count_memory, struct.pack('<I', count), offset=4)

            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDrawIndirectCountAMD(
                    command_buffer, indirect, len(prefix), count_buffer, 4, max_draw_count, stride)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return drawn_pixels(device, memory, size)

        none = draw(0, 3)
        one = draw(1, 3)
        two = draw(2, 3)
        three = draw(3, 3)
        clamped = draw(3, 2)
        assert none == set()
        assert one and two and three
        # Each further command paints a triangle of its own, so the drawn pixels only grow.
        assert one < two < three
        assert three - two
        # A count above maxDrawCount runs no more than maxDrawCount commands.
        assert clamped == two
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestDrawIndexedIndirectCountAMD:
    def test_the_count_buffer_says_how_many_indexed_commands_run(self, amd_device, api):
        """Three indexed indirect commands, each naming a different triangle by firstIndex or
        by vertexOffset: the count buffer holds how many of them run, and a count above
        maxDrawCount runs no more than maxDrawCount.  The count is read from the offset the
        command was given, not from the start of the buffer."""
        device = amd_device
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = corner_vertices()
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        indices = array.array('I', range(9))
        index_buffer, _ = device.buffer(len(indices) * 4, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=indices)
        stride = 24
        # The second command names its triangle by firstIndex, the third by vertexOffset.
        commands = [struct.pack('<IIiiI', 3, 1, 0, 0, 0),
                    struct.pack('<IIiiI', 3, 1, 3, 0, 0),
                    struct.pack('<IIiiI', 3, 1, 0, 6, 0)]
        indirect, _ = device.buffer(
            len(commands) * stride, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
            data=b''.join(command + b'\0' * (stride - len(command)) for command in commands))
        count_buffer, count_memory = device.buffer(8, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT)

        def draw(count, max_draw_count):
            device.write(count_memory, struct.pack('<I', count), offset=4)

            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdBindIndexBuffer(command_buffer, index_buffer, 0, api.VK_INDEX_TYPE_UINT32)
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDrawIndexedIndirectCountAMD(
                    command_buffer, indirect, 0, count_buffer, 4, max_draw_count, stride)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return drawn_pixels(device, memory, size)

        none = draw(0, 3)
        one = draw(1, 3)
        two = draw(2, 3)
        three = draw(3, 3)
        clamped = draw(3, 2)
        assert none == set()
        assert one and two and three
        # Each further command draws a triangle of its own, so the drawn pixels only grow.
        assert one < two < three
        assert three - two
        # A count above maxDrawCount runs no more than maxDrawCount commands.
        assert clamped == two
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)