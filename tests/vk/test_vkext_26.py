"""The commands of VK_EXT_multi_draw, VK_EXT_pageable_device_local_memory and
VK_EXT_sample_locations: multi draws, a memory priority and sample locations."""

import array
import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def multi_draw(api):
    # VK_EXT_multi_draw needs the multiDraw feature of its extension struct.
    made = Device(api, extensions=('VK_EXT_multi_draw',),
                  features=api.VkPhysicalDeviceMultiDrawFeaturesEXT(multiDraw=1))
    yield made
    made.close()


@pytest.fixture
def pageable(api):
    # VK_EXT_pageable_device_local_memory requires VK_EXT_memory_priority.
    made = Device(api, extensions=('VK_EXT_pageable_device_local_memory', 'VK_EXT_memory_priority'))
    yield made
    made.close()


@pytest.fixture
def sample_locations(api):
    made = Device(api, extensions=('VK_EXT_sample_locations',))
    yield made
    made.close()


def single_attachment_render_pass(device, api, size, samples=None):
    """A render pass of one colour attachment of ``size`` pixels."""
    reference = api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)
    return api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=1,
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM,
            samples=samples or api.VK_SAMPLE_COUNT_1_BIT,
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
    ))


def flat_pipeline(device, api, size, render_pass, samples=None, multisample_chain=None, dynamic=()):
    """A graphics pipeline drawing a triangle whose positions come from binding 0, with the
    ``dynamic`` states left to the command buffer and ``multisample_chain`` after its
    multisample state."""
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
                binding=0, stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
            pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                binding=0, location=0, format=api.VK_FORMAT_R32G32_SFLOAT, offset=0)]),
        pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
            topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            pNext=multisample_chain, rasterizationSamples=samples or api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(
            pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(pDynamicStates=list(dynamic)) if dynamic else None,
        renderPass=render_pass,
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


def framebuffer_for(device, api, render_pass, view, size):
    return api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
        renderPass=render_pass, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1))


def multisample_image(device, api, size, samples, usage):
    """An image of ``samples`` samples per pixel and a view of it."""
    handle = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
        extent=api.VkExtent3D(size, size, 1), mipLevels=1, arrayLayers=1,
        samples=samples, tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage,
    ))
    device.own(api.vkDestroyImage, handle)
    api.vkBindImageMemory(device.handle, handle, device.allocate(
        api.vkGetImageMemoryRequirements(device.handle, handle),
        api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT), 0)
    view = device.own(api.vkDestroyImageView, api.vkCreateImageView(device.handle,
        api.VkImageViewCreateInfo(
            image=handle, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            subresourceRange=device.color_range())))
    return handle, view


class TestCmdDrawMultiEXT:
    def test_each_info_names_its_own_vertices(self, multi_draw, api):
        """One call of two draws: the first info names vertices 0..2 (the lower-left half
        of the framebuffer) and the second names vertices 3..5 (the upper-right half).
        Had the command ignored drawCount or the firstVertex of an info, a half of the
        framebuffer would still read the clear colour."""
        size = 8
        image, view = multi_draw.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = multi_draw.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(multi_draw, api, size)
        pipeline, layout = flat_pipeline(multi_draw, api, size, render_pass)
        framebuffer = framebuffer_for(multi_draw, api, render_pass, view, size)
        lower_left = [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0]
        upper_right = [1.0, 1.0, -1.0, 1.0, 1.0, -1.0]
        corners = array.array('f', lower_left + upper_right)
        vertices, _ = multi_draw.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT,
                                        data=corners)
        try:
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
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                    0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                infos = (api.VkMultiDrawInfoEXT * 2)(
                    api.VkMultiDrawInfoEXT(firstVertex=0, vertexCount=3),
                    api.VkMultiDrawInfoEXT(firstVertex=3, vertexCount=3))
                api.vkCmdDrawMultiEXT(command_buffer, 2, infos, 1, 0, ctypes.sizeof(api.VkMultiDrawInfoEXT))
                api.vkCmdEndRenderPass(command_buffer)
                multi_draw.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                      api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                multi_draw.copy_to_buffer(command_buffer, image, size, size, readback)

            multi_draw.run(record)
            pixels = multi_draw.read(memory, size * size * 4)
            drawn = {index for index in range(size * size)
                     if pixels[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}
            # The two triangles wind the same way and share their diagonal, so together they
            # cover every pixel once; only the two draws the infos name were made.
            assert drawn == set(range(size * size))
        finally:
            api.vkDestroyFramebuffer(multi_draw.handle, framebuffer)
            api.vkDestroyRenderPass(multi_draw.handle, render_pass)
        assert not multi_draw.messages, 'the validation layer reported:\n%s' % '\n'.join(multi_draw.messages)


class TestCmdDrawMultiIndexedEXT:
    def test_the_vertex_offset_of_each_info_maps_the_indices_to_vertices(self, multi_draw, api):
        """One call of two draws over one index buffer of [0, 1, 2, 0, 1, 2]: the first
        info reads indices 0..2 with no offset (the lower-left half of the framebuffer)
        and the second reads indices 3..5 with an offset of 3, so its indices 0, 1, 2
        name vertices 3, 4, 5 (the upper-right half). Had the command ignored the
        vertexOffset, the upper-right half would still read the clear colour."""
        size = 8
        image, view = multi_draw.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = multi_draw.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(multi_draw, api, size)
        pipeline, layout = flat_pipeline(multi_draw, api, size, render_pass)
        framebuffer = framebuffer_for(multi_draw, api, render_pass, view, size)
        lower_left = [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0]
        upper_right = [1.0, 1.0, -1.0, 1.0, 1.0, -1.0]
        corners = array.array('f', lower_left + upper_right)
        vertices, _ = multi_draw.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT,
                                        data=corners)
        indices = array.array('I', [0, 1, 2, 0, 1, 2])
        index_buffer, _ = multi_draw.buffer(len(indices) * 4, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT,
                                            data=indices)
        try:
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
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                    0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDrawMultiIndexedEXT(command_buffer, 2, [
                    api.VkMultiDrawIndexedInfoEXT(firstIndex=0, indexCount=3, vertexOffset=0),
                    api.VkMultiDrawIndexedInfoEXT(firstIndex=3, indexCount=3, vertexOffset=3),
                ], 1, 0, ctypes.sizeof(api.VkMultiDrawIndexedInfoEXT), None)
                api.vkCmdEndRenderPass(command_buffer)
                multi_draw.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                      api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                multi_draw.copy_to_buffer(command_buffer, image, size, size, readback)

            multi_draw.run(record)
            pixels = multi_draw.read(memory, size * size * 4)
            drawn = {index for index in range(size * size)
                     if pixels[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}
            assert drawn == set(range(size * size))
        finally:
            api.vkDestroyFramebuffer(multi_draw.handle, framebuffer)
            api.vkDestroyRenderPass(multi_draw.handle, render_pass)
        assert not multi_draw.messages, 'the validation layer reported:\n%s' % '\n'.join(multi_draw.messages)


class TestSetDeviceMemoryPriorityEXT:
    def test_setting_a_priority_leaves_the_memory_readable(self, pageable, api):
        """Two device memories, one set to the highest priority and one to the lowest,
        and back; the bytes written before the calls still read back after them, and
        the validation layer says nothing about the handles or the priority values."""
        patterns = [bytes(bytearray(range(64))), bytes(bytearray(range(63, -1, -1)))]
        memories = []
        for pattern in patterns:
            _, memory = pageable.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=pattern)
            memories.append(memory)
        api.vkSetDeviceMemoryPriorityEXT(pageable.handle, memories[0], 1.0)
        api.vkSetDeviceMemoryPriorityEXT(pageable.handle, memories[1], 0.0)
        api.vkSetDeviceMemoryPriorityEXT(pageable.handle, memories[0], 0.5)
        for memory, pattern in zip(memories, patterns):
            assert pageable.read(memory, 64) == pattern
        assert not pageable.messages, 'the validation layer reported:\n%s' % '\n'.join(pageable.messages)


class TestCmdSetSampleLocationsEXT:
    def test_the_sample_locations_decide_which_pixels_are_covered(self, sample_locations, api):
        """A 4x multisampled framebuffer with every sample of every pixel moved to the
        pixel centre: coverage becomes all-or-nothing per pixel, so the resolved image
        holds exactly the pixels whose centre lies inside the triangle and nothing else.
        Had the command been ignored or mis-passed, the default sample positions would
        have left partial coverage along the hypotenuse."""
        size = 8
        samples = api.VK_SAMPLE_COUNT_4_BIT
        msaa, view = multisample_image(sample_locations, api, size, samples,
                                        api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
                                        | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        resolved, _ = sample_locations.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = sample_locations.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(sample_locations, api, size, samples)
        # Samples at the pixel centre in every cell of the grid the device reports for 4 samples.
        grid = api.vkGetPhysicalDeviceMultisamplePropertiesEXT(
            sample_locations.physical, samples).maxSampleLocationGridSize
        count = 4 * grid.width * grid.height
        locations = api.VkSampleLocationsInfoEXT(
            sampleLocationsPerPixel=samples, sampleLocationGridSize=grid,
            sampleLocationsCount=count, pSampleLocations=[api.VkSampleLocationEXT(x=0.5, y=0.5)] * count)
        pipeline, layout = flat_pipeline(
            sample_locations, api, size, render_pass, samples,
            multisample_chain=api.VkPipelineSampleLocationsStateCreateInfoEXT(
                sampleLocationsEnable=api.VK_TRUE, sampleLocationsInfo=locations),
            dynamic=[api.VK_DYNAMIC_STATE_SAMPLE_LOCATIONS_EXT])
        framebuffer = framebuffer_for(sample_locations, api, render_pass, view, size)
        # A triangle with its right angle at the top-left corner of the framebuffer, whose
        # hypotenuse is the line x + y = -0.55 in normalised device coordinates: no pixel
        # centre lies on it, since the centres' coordinates sum to multiples of a quarter.
        corner = array.array('f', [-1.0, -1.0, 0.45, -1.0, -1.0, 0.45])
        vertices, _ = sample_locations.buffer(len(corner) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT,
                                              data=corner)
        try:
            def centre(index):
                # The normalised device coordinate of the centre of the pixel at ``index``;
                # rows run downwards in the image and in y alike.
                return (2 * index + 1) / size - 1

            expected = {row * size + column for row in range(size) for column in range(size)
                        if centre(column) + centre(row) < -0.55}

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
                api.vkCmdSetSampleLocationsEXT(command_buffer, locations)
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                    0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                sample_locations.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_GENERAL,
                                            api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                sample_locations.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                            api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdResolveImage(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                                       resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [
                                           api.VkImageResolve(
                                               srcSubresource=api.VkImageSubresourceLayers(
                                                   aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                                               srcOffset=api.VkOffset3D(0, 0, 0),
                                               dstSubresource=api.VkImageSubresourceLayers(
                                                   aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                                               dstOffset=api.VkOffset3D(0, 0, 0),
                                               extent=api.VkExtent3D(size, size, 1))])
                sample_locations.transition(command_buffer, resolved,
                                            api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                            api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                sample_locations.copy_to_buffer(command_buffer, resolved, size, size, readback)

            sample_locations.run(record)
            pixels = sample_locations.read(memory, size * size * 4)
            drawn = {index for index in range(size * size)
                     if pixels[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}
            cleared = {index for index in range(size * size)
                       if pixels[index * 4:index * 4 + 4] == b'\x00\x00\x00\x00'}
            # Every sample of a pixel sits at its centre, so a pixel is white exactly
            # when its centre is inside the triangle, and transparent otherwise.
            assert drawn == expected
            assert cleared == set(range(size * size)) - expected
        finally:
            api.vkDestroyFramebuffer(sample_locations.handle, framebuffer)
            api.vkDestroyRenderPass(sample_locations.handle, render_pass)
        assert not sample_locations.messages, 'the validation layer reported:\n%s' % '\n'.join(sample_locations.messages)


class TestGetPhysicalDeviceMultisamplePropertiesEXT:
    def test_the_reported_grid_holds_the_sample_count_it_is_asked_for(self, sample_locations, api):
        """The properties of 4 samples name a grid large enough for 4 samples, and the
        properties of 1 sample a grid of at least one; a command that returned the wrong
        thing, or nothing, would leave the grid empty."""
        for samples, count in [(api.VK_SAMPLE_COUNT_1_BIT, 1), (api.VK_SAMPLE_COUNT_4_BIT, 4)]:
            properties = api.vkGetPhysicalDeviceMultisamplePropertiesEXT(
                sample_locations.physical, samples)
            grid = properties.maxSampleLocationGridSize
            assert grid.width >= 1 and grid.height >= 1
            assert grid.width * grid.height >= count
        assert not sample_locations.messages, 'the validation layer reported:\n%s' % '\n'.join(sample_locations.messages)