"""The commands that set viewport, scissor, stencil and event waiting state inside a command
buffer, each read back from what the draw left behind."""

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
    made = Device(api)
    yield made
    made.close()


def render_pass(device, api):
    """One graphics subpass over a colour attachment, cleared and left in the general layout."""
    return device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        )],
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
            colorAttachmentCount=1,
            pColorAttachments=[api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)],
        )],
    )))


def pipeline_layout(device, api):
    """A layout with one 16 byte push constant range for the fragment stage."""
    return device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[
            api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))


def drawn_pipeline(device, api, size, pass_, layout, dynamic=(), blend=True, depth_stencil=None):
    """A graphics pipeline drawing the vertices it is given, with the listed dynamic state."""
    # A viewport or scissor count that is dynamic state is zero in the pipeline.
    if api.VK_DYNAMIC_STATE_VIEWPORT_WITH_COUNT in dynamic:
        viewport_state = api.VkPipelineViewportStateCreateInfo()
    else:
        viewport_state = api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))])
    [made] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        layout=layout,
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
        pViewportState=viewport_state,
        pDepthStencilState=depth_stencil,
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
            lineWidth=1.0, cullMode=api.VK_CULL_MODE_NONE),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
            api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]) if blend else None,
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(pDynamicStates=list(dynamic)) if dynamic else None,
        renderPass=pass_,
    )])
    return device.own(api.vkDestroyPipeline, made)


def triangle(device, api):
    """The vertices covering the lower left half of a viewport."""
    corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
    return device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)[0]


def drawn_indices(device, memory, size):
    """The indices of the pixels that hold the colour the fragment shader writes."""
    data = device.read(memory, size * size * 4)
    return [index for index in range(size * size)
            if bytes(data[index * 4:index * 4 + 4]) == b'\xff\x00\x00\xff']


class TestCmdSetScissorWithCount:
    def test_the_scissor_keeps_the_draw_inside_the_rect_it_names(self, device, api):
        """The triangle covers the upper left half of the attachment. Two runs, each with one
        scissor rect, keep only the pixels inside that rect's quarter."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api)
        layout = pipeline_layout(device, api)
        drawn = drawn_pipeline(device, api, size, pass_, layout,
                               dynamic=[api.VK_DYNAMIC_STATE_VIEWPORT_WITH_COUNT,
                                        api.VK_DYNAMIC_STATE_SCISSOR_WITH_COUNT])
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(device.handle,
            api.VkFramebufferCreateInfo(renderPass=pass_, attachmentCount=1, pAttachments=[view],
                                         width=size, height=size, layers=1)))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))
        viewport = api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)

        def covered(scissor):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetViewportWithCount(command_buffer, 1, [viewport])
                api.vkCmdSetScissorWithCount(command_buffer, 1, [scissor])
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                    api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return drawn_indices(device, memory, size)

        top_left = covered(api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(4, 4)))
        top_right = covered(api.VkRect2D(offset=api.VkOffset2D(4, 0), extent=api.VkExtent2D(4, 4)))
        assert top_left == [row * size + column for row in range(4) for column in range(4)]
        assert top_right and all(index // size < 4 and index % size >= 4 for index in top_right)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetViewportWithCount:
    def test_the_viewport_maps_the_clip_coordinates_into_the_rect_it_names(self, device, api):
        """With the whole framebuffer as the viewport the triangle fills its lower left half;
        with the bottom right quarter as the viewport it fills only that quarter."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api)
        layout = pipeline_layout(device, api)
        drawn = drawn_pipeline(device, api, size, pass_, layout,
                               dynamic=[api.VK_DYNAMIC_STATE_VIEWPORT_WITH_COUNT,
                                        api.VK_DYNAMIC_STATE_SCISSOR_WITH_COUNT])
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(device.handle,
            api.VkFramebufferCreateInfo(renderPass=pass_, attachmentCount=1, pAttachments=[view],
                                         width=size, height=size, layers=1)))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))
        full = api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)
        quarter = api.VkViewport(4.0, 4.0, 4.0, 4.0, 0.0, 1.0)
        scissor = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def covered(viewport):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetViewportWithCount(command_buffer, 1, [viewport])
                api.vkCmdSetScissorWithCount(command_buffer, 1, [scissor])
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                    api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return drawn_indices(device, memory, size)

        whole = covered(full)
        narrowed = covered(quarter)
        # The whole-viewport draw reaches the upper left of the attachment, the quarter-viewport
        # draw only the bottom right quarter of it, and the two draws hold different pixel counts.
        assert any(index // size < 4 or index % size < 4 for index in whole)
        assert all(index // size >= 4 and index % size >= 4 for index in narrowed)
        assert len(whole) > len(narrowed) > 0
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


def depth_stencil_render_pass(device, api, format):
    """One graphics subpass over a depth-stencil attachment, cleared and stored."""
    return device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        pAttachments=[api.VkAttachmentDescription(
            format=format, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
            finalLayout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL,
        )],
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
            pDepthStencilAttachment=api.VkAttachmentReference(
                attachment=0, layout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL),
        )],
    )))


def depth_stencil_image(device, api, size, format):
    """A device-local depth-stencil image and a view of both its aspects."""
    image = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=format, extent=api.VkExtent3D(size, size, 1),
        mipLevels=1, arrayLayers=1, samples=api.VK_SAMPLE_COUNT_1_BIT,
        tiling=api.VK_IMAGE_TILING_OPTIMAL,
        usage=api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT))
    device.own(api.vkDestroyImage, image)
    memory = device.allocate(api.vkGetImageMemoryRequirements(device.handle, image),
                             api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
    api.vkBindImageMemory(device.handle, image, memory, 0)
    view = device.own(api.vkDestroyImageView, api.vkCreateImageView(device.handle, api.VkImageViewCreateInfo(
        image=image, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=format,
        subresourceRange=api.VkImageSubresourceRange(
            aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT | api.VK_IMAGE_ASPECT_STENCIL_BIT,
            levelCount=1, layerCount=1))))
    return image, view


def stencil_setup(device, api, size, format):
    """The render pass, pipeline, framebuffer and vertices a stencil run draws over."""
    pass_ = depth_stencil_render_pass(device, api, format)
    layout = pipeline_layout(device, api)
    faces = api.VkStencilOpState(compareMask=0xFF, writeMask=0xFF, reference=0)
    drawn = drawn_pipeline(device, api, size, pass_, layout,
                           dynamic=[api.VK_DYNAMIC_STATE_STENCIL_TEST_ENABLE,
                                    api.VK_DYNAMIC_STATE_STENCIL_OP], blend=False,
                           depth_stencil=api.VkPipelineDepthStencilStateCreateInfo(front=faces, back=faces))
    image, view = depth_stencil_image(device, api, size, format)
    framebuffer = device.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(device.handle,
        api.VkFramebufferCreateInfo(renderPass=pass_, attachmentCount=1, pAttachments=[view],
                                     width=size, height=size, layers=1)))
    return pass_, layout, drawn, framebuffer, image, triangle(device, api)


def stencil_bytes(device, api, size, image, pass_, layout, framebuffer, drawn, vertices,
                  enable, fail_op, pass_op, compare_op):
    """One draw with the stencil state the arguments name; the stencil aspect read back."""
    readback, memory = device.buffer(size * size, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

    def record(command_buffer):
        api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
            renderPass=pass_, framebuffer=framebuffer,
            renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
            clearValueCount=1,
            pClearValues=[api.VkClearValue(
                depthStencil=api.VkClearDepthStencilValue(depth=0.0, stencil=0xAA))],
        ), api.VK_SUBPASS_CONTENTS_INLINE)
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
        api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
        api.vkCmdPushConstants(
            command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16, bytes(16))
        api.vkCmdSetStencilTestEnable(command_buffer, enable)
        api.vkCmdSetStencilOp(command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK,
                               fail_op, pass_op, api.VK_STENCIL_OP_KEEP, compare_op)
        api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
        api.vkCmdEndRenderPass(command_buffer)
        api.vkCmdPipelineBarrier(
            command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
            api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, 0, 0, None, 0, None, 1,
            [api.VkImageMemoryBarrier(
                srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT,
                oldLayout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL,
                newLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                image=image, subresourceRange=api.VkImageSubresourceRange(
                    aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT | api.VK_IMAGE_ASPECT_STENCIL_BIT,
                    levelCount=1, layerCount=1))])
        api.vkCmdCopyImageToBuffer(
            command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, readback, 1,
            [api.VkBufferImageCopy(
                imageSubresource=api.VkImageSubresourceLayers(
                    aspectMask=api.VK_IMAGE_ASPECT_STENCIL_BIT, layerCount=1),
                imageExtent=api.VkExtent3D(size, size, 1))])

    device.run(record)
    return set(device.read(memory, size * size))


class TestCmdSetStencilOp:
    def test_the_compare_op_routes_the_draw_to_the_op_that_writes(self, device, api):
        """The stencil test compares the attachment's own value, cleared to 0xAA: with the
        compare op NEVER every fragment fails the test and the fail op writes, with the
        compare op ALWAYS every fragment passes it and the pass op writes."""
        size = 8
        format = api.VK_FORMAT_D32_SFLOAT_S8_UINT
        offered = api.vkGetPhysicalDeviceFormatProperties(device.physical, format)
        if not offered.optimalTilingFeatures & api.VK_FORMAT_FEATURE_TRANSFER_SRC_BIT:
            pytest.skip('the device cannot transfer from the depth stencil format')
        pass_, layout, drawn, framebuffer, image, vertices = stencil_setup(device, api, size, format)
        failed = stencil_bytes(device, api, size, image, pass_, layout, framebuffer, drawn, vertices,
                               api.VK_TRUE, api.VK_STENCIL_OP_INCREMENT_AND_CLAMP,
                               api.VK_STENCIL_OP_KEEP, api.VK_COMPARE_OP_NEVER)
        passed = stencil_bytes(device, api, size, image, pass_, layout, framebuffer, drawn, vertices,
                               api.VK_TRUE, api.VK_STENCIL_OP_KEEP,
                               api.VK_STENCIL_OP_INVERT, api.VK_COMPARE_OP_ALWAYS)
        # The failed test wrote the fail op over the cleared 0xAA, the passed test the pass op.
        assert failed == {0xAA, 0xAB}
        assert passed == {0xAA, 0x55}
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetStencilTestEnable:
    def test_the_enable_lets_the_fail_op_write_only_when_the_test_is_on(self, device, api):
        """With the test enabled and the compare op NEVER every fragment fails it and the fail
        op increments the covered texels; with the test disabled nothing is written and the
        attachment keeps the clear value everywhere."""
        size = 8
        format = api.VK_FORMAT_D32_SFLOAT_S8_UINT
        offered = api.vkGetPhysicalDeviceFormatProperties(device.physical, format)
        if not offered.optimalTilingFeatures & api.VK_FORMAT_FEATURE_TRANSFER_SRC_BIT:
            pytest.skip('the device cannot transfer from the depth stencil format')
        pass_, layout, drawn, framebuffer, image, vertices = stencil_setup(device, api, size, format)
        enabled = stencil_bytes(device, api, size, image, pass_, layout, framebuffer, drawn, vertices,
                                api.VK_TRUE, api.VK_STENCIL_OP_INCREMENT_AND_CLAMP,
                                api.VK_STENCIL_OP_KEEP, api.VK_COMPARE_OP_NEVER)
        disabled = stencil_bytes(device, api, size, image, pass_, layout, framebuffer, drawn, vertices,
                                 api.VK_FALSE, api.VK_STENCIL_OP_INCREMENT_AND_CLAMP,
                                 api.VK_STENCIL_OP_KEEP, api.VK_COMPARE_OP_NEVER)
        assert enabled == {0xAA, 0xAB}
        assert disabled == {0xAA}
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdWaitEvents2:
    def test_the_command_waits_over_the_events_and_the_barriers_it_names(self, device, api):
        """Two events the host has set: the command buffer waits on both over one dependency
        info naming a buffer and an image barrier, then copies the buffer the host wrote, and
        the copy holds it byte for byte while the events stay set."""
        size = 8
        pattern = bytes(range(64)) * 4
        events = [device.own(api.vkDestroyEvent, api.vkCreateEvent(device.handle, api.VkEventCreateInfo()))
                  for _ in range(2)]
        for event in events:
            api.vkSetEvent(device.handle, event)
        buffer, memory = device.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=pattern)
        readback, read_memory = device.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        image, _ = device.image(size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        # The host sets the events, so the barriers of the wait name the host stage as their source.
        dependency = api.VkDependencyInfo(
            bufferMemoryBarrierCount=1,
            pBufferMemoryBarriers=[api.VkBufferMemoryBarrier2(
                srcStageMask=api.VK_PIPELINE_STAGE_HOST_BIT,
                srcAccessMask=api.VK_ACCESS_HOST_WRITE_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                buffer=buffer, offset=0, size=api.VK_WHOLE_SIZE)],
            imageMemoryBarrierCount=1,
            pImageMemoryBarriers=[api.VkImageMemoryBarrier2(
                srcStageMask=api.VK_PIPELINE_STAGE_HOST_BIT,
                srcAccessMask=api.VK_ACCESS_HOST_WRITE_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
                oldLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
                newLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                image=image,
                subresourceRange=api.VkImageSubresourceRange(
                    aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, levelCount=1, layerCount=1))],
        )

        def record(command_buffer):
            api.vkCmdWaitEvents2(command_buffer, 2, events, [dependency, dependency])
            api.vkCmdCopyBuffer(command_buffer, buffer, readback, 1, [api.VkBufferCopy(
                srcOffset=0, dstOffset=0, size=len(pattern))])

        device.run(record)
        assert device.read(read_memory, len(pattern)) == pattern
        assert all(api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_SET for event in events)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)