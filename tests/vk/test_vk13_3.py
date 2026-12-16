"""The dynamic state commands Vulkan 1.3 added, read back from what they draw."""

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


def render_pass(device, api, color=False, depth=None):
    """One graphics subpass over a colour attachment and, if asked, a depth attachment."""
    descriptions = []
    if color:
        descriptions.append(api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        ))
    if depth is not None:
        descriptions.append(api.VkAttachmentDescription(
            format=depth, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
            finalLayout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL,
        ))
    colors = [api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)] if color else []
    return device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=len(descriptions),
        pAttachments=descriptions,
        subpassCount=1,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
            colorAttachmentCount=len(colors),
            pColorAttachments=colors,
            pDepthStencilAttachment=api.VkAttachmentReference(
                attachment=len(colors), layout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL,
            ) if depth is not None else None,
        )],
    )))


def pipeline_layout(device, api):
    """A layout with one 16 byte push constant range for the fragment stage."""
    return device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[
            api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))


def drawn_pipeline(device, api, size, pass_, layout, dynamic=(), depth_stencil=None, depth_range=(0.0, 1.0),
                   depth_bias=False):
    """A graphics pipeline drawing the vertices it is given, over one attachment."""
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
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(
                0.0, 0.0, size, size, depth_range[0], depth_range[1])],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
            lineWidth=1.0, polygonMode=api.VK_POLYGON_MODE_FILL, depthBiasEnable=depth_bias,
            frontFace=api.VK_FRONT_FACE_COUNTER_CLOCKWISE),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pDepthStencilState=depth_stencil,
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
            api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(pDynamicStates=list(dynamic)) if dynamic else None,
        renderPass=pass_,
    )])
    return device.own(api.vkDestroyPipeline, made)


def triangle(device, api):
    """The vertices covering the lower left half of a viewport."""
    corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
    return device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)[0]


def read_pixels(device, memory, size):
    return [device.read(memory, size * size * 4)[i:i + 4] for i in range(0, size * size * 4, 4)]


def read_depths(device, memory, size):
    return array.array('f', device.read(memory, size * size * 4))


def depth_image(device, api, size, format, usage=None):
    """A device-local depth image and a view of its depth aspect."""
    usage = api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT if usage is None else usage
    image = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=format, extent=api.VkExtent3D(size, size, 1),
        mipLevels=1, arrayLayers=1, samples=api.VK_SAMPLE_COUNT_1_BIT,
        tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage))
    device.own(api.vkDestroyImage, image)
    memory = device.allocate(api.vkGetImageMemoryRequirements(device.handle, image),
                             api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
    api.vkBindImageMemory(device.handle, image, memory, 0)
    view = device.own(api.vkDestroyImageView, api.vkCreateImageView(device.handle, api.VkImageViewCreateInfo(
        image=image, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=format,
        subresourceRange=api.VkImageSubresourceRange(
            aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT, levelCount=1, layerCount=1))))
    return image, view


def copy_depth(device, command_buffer, image, size, buffer, api):
    """The depth aspect of ``image`` into ``buffer``."""
    api.vkCmdPipelineBarrier(
        command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
        0, 0, None, 0, None, 1, [api.VkImageMemoryBarrier(
            srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT, dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
            oldLayout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL,
            newLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
            srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
            image=image, subresourceRange=api.VkImageSubresourceRange(
                aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT, levelCount=1, layerCount=1))])
    api.vkCmdCopyImageToBuffer(
        command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, buffer, 1,
        [api.VkBufferImageCopy(
            imageSubresource=api.VkImageSubresourceLayers(
                aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT, layerCount=1),
            imageExtent=api.VkExtent3D(size, size, 1))])


def framebuffer_for(device, api, pass_, views, size):
    return api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
        renderPass=pass_, attachmentCount=len(views), pAttachments=views,
        width=size, height=size, layers=1))


class TestCmdSetCullMode:
    def test_the_cull_mode_removes_the_facing_it_names(self, device, api):
        """The example triangle is drawn once with each cull mode: culling removes every fragment
        of one facing and none of the other, and culling nothing keeps it."""
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=True)
        layout = pipeline_layout(device, api)
        drawn = drawn_pipeline(device, api, size, pass_, layout, dynamic=[api.VK_DYNAMIC_STATE_CULL_MODE])
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer, framebuffer_for(device, api, pass_, [view], size))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))
        drawn_colour = b'\xff\x00\x00\xff'

        def covered(cull_mode):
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
                api.vkCmdSetCullMode(command_buffer, cull_mode)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return [index for index in range(size * size)
                    if read_pixels(device, memory, size)[index] == drawn_colour]

        front = covered(api.VK_CULL_MODE_FRONT_BIT)
        back = covered(api.VK_CULL_MODE_BACK_BIT)
        none = covered(api.VK_CULL_MODE_NONE)
        # The triangle is back-facing: culling the back removes all of it, culling the front and
        # culling nothing keep the size * (size - 1) // 2 pixels strictly inside it.
        assert back == []
        assert front == none
        assert len(front) == size * (size - 1) // 2
        assert all((index // size) + (index % size) < size for index in front)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


def depth_state(api, test=1, write=1, compare=None):
    """A depth stencil state that tests and writes depth, and tests no stencil."""
    compare = api.VK_COMPARE_OP_ALWAYS if compare is None else compare
    ops = api.VkStencilOpState(
        failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
        passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP)
    return api.VkPipelineDepthStencilStateCreateInfo(
        depthTestEnable=test, depthWriteEnable=write, depthCompareOp=compare, stencilTestEnable=0,
        front=ops, back=ops)


class TestCmdSetDepthBiasEnable:
    def test_the_enable_lets_the_constant_bias_move_the_depth(self, device, api):
        """The constant bias is added to the fragment's depth only where the enable is set: with
        it clear the covered texels hold the fragment's depth of 0, and with it set they hold the
        bias, a quarter of the range in a 16 bit attachment."""
        size = 16
        # In a D16_UNORM attachment the constant factor is in units of one 65536th of the range.
        constant = 16384.0
        image, view = depth_image(
            device, api, size, api.VK_FORMAT_D16_UNORM,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 2, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, depth=api.VK_FORMAT_D16_UNORM)
        layout = pipeline_layout(device, api)
        drawn = drawn_pipeline(device, api, size, pass_, layout,
                               dynamic=[api.VK_DYNAMIC_STATE_DEPTH_BIAS_ENABLE, api.VK_DYNAMIC_STATE_DEPTH_BIAS],
                               depth_stencil=depth_state(api), depth_bias=True)
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer, framebuffer_for(device, api, pass_, [view], size))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def written(enable):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(
                        depth=0.5, stencil=0))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetDepthBiasEnable(command_buffer, enable)
                api.vkCmdSetDepthBias(command_buffer, constant, 0.0, 0.0)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                copy_depth(device, command_buffer, image, size, readback, api)

            device.run(record)
            return set(array.array('H', device.read(memory, size * size * 2)))

        cleared = 32768  # 0.5, to the nearest step of the format
        assert min(written(0)) == 0
        assert max(written(0)) in (cleared - 1, cleared)
        biased = written(1)
        assert min(biased) != 0
        assert abs(min(biased) - 16384) <= 1
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetDepthBoundsTestEnable:
    def test_the_enable_turns_the_depth_bounds_test_on_and_off(self, api):
        """The test discards a fragment where the depth already in the attachment lies outside the
        bounds, and only where the enable is set. The attachment is cleared to 0.5."""
        require_device()
        instance = api.vkCreateInstance(api.VkInstanceCreateInfo())
        try:
            offered = [api.vkGetPhysicalDeviceFeatures(each).depthBounds
                       for each in api.vkEnumeratePhysicalDevices(instance)]
        finally:
            api.vkDestroyInstance(instance)
        if not any(offered):
            pytest.skip('no device offers the depthBounds feature')
        device = Device(api, features=api.VkPhysicalDeviceFeatures2(
            features=api.VkPhysicalDeviceFeatures(depthBounds=1)))
        try:
            size = 16
            image, view = device.image(
                size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
            _, depth = depth_image(device, api, size, api.VK_FORMAT_D32_SFLOAT)
            readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
            pass_ = render_pass(device, api, color=True, depth=api.VK_FORMAT_D32_SFLOAT)
            layout = pipeline_layout(device, api)
            state = api.VkPipelineDepthStencilStateCreateInfo(
                depthTestEnable=0, depthWriteEnable=0, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
                depthBoundsTestEnable=1, stencilTestEnable=0,
                front=api.VkStencilOpState(
                    failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                    passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP),
                back=api.VkStencilOpState(
                    failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                    passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP))
            drawn = drawn_pipeline(device, api, size, pass_, layout, dynamic=[
                api.VK_DYNAMIC_STATE_DEPTH_BOUNDS_TEST_ENABLE, api.VK_DYNAMIC_STATE_DEPTH_BOUNDS],
                depth_stencil=state)
            vertices = triangle(device, api)
            framebuffer = device.own(api.vkDestroyFramebuffer,
                                     framebuffer_for(device, api, pass_, [view, depth], size))
            area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))
            drawn_colour = b'\xff\x00\x00\xff'

            def covered(enable, minimum, maximum):
                def record(command_buffer):
                    api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                        renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=2,
                        pClearValues=[
                            api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0))),
                            api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0.5, stencil=0)),
                        ],
                    ), api.VK_SUBPASS_CONTENTS_INLINE)
                    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                    api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                    api.vkCmdPushConstants(
                        command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                        struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                    api.vkCmdSetDepthBoundsTestEnable(command_buffer, enable)
                    api.vkCmdSetDepthBounds(command_buffer, minimum, maximum)
                    api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                    api.vkCmdEndRenderPass(command_buffer)
                    device.transition(
                        command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                        api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                    device.copy_to_buffer(command_buffer, image, size, size, readback)

                device.run(record)
                return [index for index in range(size * size)
                        if read_pixels(device, memory, size)[index] == drawn_colour]

            every = covered(1, 0.0, 1.0)
            assert every, 'no fragment survived the widest bounds'
            assert covered(1, 0.75, 1.0) == []
            assert covered(0, 0.75, 1.0) == every
            assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
        finally:
            device.close()


class TestCmdSetDepthCompareOp:
    def test_the_compare_op_chooses_which_fragments_pass_the_depth_test(self, device, api):
        """The attachment is cleared to 0.5 and every fragment lies at depth 0: LESS,
        LESS_OR_EQUAL and ALWAYS write them, and the other ops leave the clear."""
        size = 16
        image, view = depth_image(
            device, api, size, api.VK_FORMAT_D32_SFLOAT,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, depth=api.VK_FORMAT_D32_SFLOAT)
        layout = pipeline_layout(device, api)
        state = depth_state(api)
        drawn = drawn_pipeline(device, api, size, pass_, layout,
                               dynamic=[api.VK_DYNAMIC_STATE_DEPTH_COMPARE_OP], depth_stencil=state)
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer, framebuffer_for(device, api, pass_, [view], size))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def written(compare):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(
                        depth=0.5, stencil=0))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetDepthCompareOp(command_buffer, compare)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                copy_depth(device, command_buffer, image, size, readback, api)

            device.run(record)
            return read_depths(device, memory, size)

        def written_by(compare):
            """How many pixels hold the fragments' own depth rather than the clear."""
            values = written(compare)
            assert len(set(values)) <= 2
            return sum(value == 0.0 for value in values), set(values)

        # The fragments lie at 0 and the attachment is cleared to 0.5.
        passed = [written_by(compare)[0] for compare in
                  (api.VK_COMPARE_OP_LESS, api.VK_COMPARE_OP_LESS_OR_EQUAL, api.VK_COMPARE_OP_ALWAYS)]
        assert passed[0] == passed[1] == passed[2]
        assert passed[0] > 0
        for compare in (api.VK_COMPARE_OP_GREATER, api.VK_COMPARE_OP_GREATER_OR_EQUAL,
                        api.VK_COMPARE_OP_EQUAL, api.VK_COMPARE_OP_NEVER):
            assert written_by(compare) == (0, {0.5})
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetDepthTestEnable:
    def test_the_enable_lets_the_depth_test_discard_the_fragments_it_fails(self, device, api):
        """The depth attachment is cleared to 0.5 and every fragment lies at 0. With the test
        enabled, the fragments an op fails are discarded and write no colour; with the test disabled
        every fragment of the triangle writes its colour, whatever the op would have compared."""
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        _, depth = depth_image(device, api, size, api.VK_FORMAT_D32_SFLOAT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=True, depth=api.VK_FORMAT_D32_SFLOAT)
        layout = pipeline_layout(device, api)
        drawn = drawn_pipeline(device, api, size, pass_, layout,
                               dynamic=[api.VK_DYNAMIC_STATE_DEPTH_TEST_ENABLE,
                                        api.VK_DYNAMIC_STATE_DEPTH_COMPARE_OP],
                               depth_stencil=depth_state(api))
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer,
                                 framebuffer_for(device, api, pass_, [view, depth], size))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))
        drawn_colour = b'\xff\x00\x00\xff'

        def coloured(test, compare):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=2,
                    pClearValues=[
                        api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0))),
                        api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0.5, stencil=0)),
                    ],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetDepthTestEnable(command_buffer, test)
                api.vkCmdSetDepthCompareOp(command_buffer, compare)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                    api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return read_pixels(device, memory, size).count(drawn_colour)

        # 0 is less than the 0.5 the attachment holds, so LESS admits the fragments and the others do not.
        admitted = coloured(1, api.VK_COMPARE_OP_LESS)
        assert admitted > 0
        assert coloured(1, api.VK_COMPARE_OP_ALWAYS) == admitted
        for compare in (api.VK_COMPARE_OP_GREATER, api.VK_COMPARE_OP_GREATER_OR_EQUAL,
                        api.VK_COMPARE_OP_EQUAL, api.VK_COMPARE_OP_NEVER):
            assert coloured(1, compare) == 0
        # With the test disabled no fragment is discarded, whatever the op compares.
        assert coloured(0, api.VK_COMPARE_OP_NEVER) == admitted
        assert coloured(0, api.VK_COMPARE_OP_GREATER) == admitted
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetDepthWriteEnable:
    def test_the_enable_lets_the_fragments_write_their_depth(self, device, api):
        """The attachment is cleared to 1.0 and the depth test always passes: with the write
        enable clear the attachment keeps 1.0, and with it set the covered texels hold 0."""
        size = 16
        image, view = depth_image(
            device, api, size, api.VK_FORMAT_D32_SFLOAT,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, depth=api.VK_FORMAT_D32_SFLOAT)
        layout = pipeline_layout(device, api)
        drawn = drawn_pipeline(device, api, size, pass_, layout,
                               dynamic=[api.VK_DYNAMIC_STATE_DEPTH_WRITE_ENABLE],
                               depth_stencil=depth_state(api, write=0))
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer, framebuffer_for(device, api, pass_, [view], size))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def depths(write):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(
                        depth=1.0, stencil=0))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetDepthWriteEnable(command_buffer, write)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                copy_depth(device, command_buffer, image, size, readback, api)

            device.run(record)
            return read_depths(device, memory, size)

        # The depth test is enabled and always passes, so only the write enable moves the attachment.
        assert set(depths(0)) == {1.0}
        assert set(depths(1)) == {0.0, 1.0}
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
