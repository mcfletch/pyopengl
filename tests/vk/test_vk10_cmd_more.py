"""The state-setting commands of Vulkan 1.0, read back from what they draw."""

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
def device(api):
    made = Device(api, features=offered(api, 'depthBounds', 'wideLines'))
    yield made
    made.close()


def offered(api, *names):
    """The 1.0 features named, as far as the devices here offer them."""
    instance = api.vkCreateInstance(api.VkInstanceCreateInfo())
    try:
        physical = api.vkEnumeratePhysicalDevices(instance)[0]  # the device Device() takes
        wanted = api.VkPhysicalDeviceFeatures(**{name: True for name in names})
        return api.VkPhysicalDeviceFeatures2(features=api.vkGetPhysicalDeviceFeatures(physical, wanted))
    finally:
        api.vkDestroyInstance(instance)


def render_pass(device, api, color=None, depth_stencil=None):
    """One graphics subpass over the given attachment descriptions."""
    descriptions = []
    if color is not None:
        descriptions.append(color)
    if depth_stencil is not None:
        descriptions.append(depth_stencil)
    colors = [api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)] \
        if color is not None else []
    made = device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=len(descriptions),
        pAttachments=descriptions,
        subpassCount=1,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
            colorAttachmentCount=len(colors),
            pColorAttachments=colors,
            pDepthStencilAttachment=api.VkAttachmentReference(
                attachment=len(colors), layout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL
            ) if depth_stencil is not None else None,
        )],
    )))
    return made


def color_attachment(api, load=None):
    return api.VkAttachmentDescription(
        format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
        loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR if load is None else load,
        storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
        stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
        stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
        initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
    )


def depth_stencil_attachment(api, format=None, final=None):
    return api.VkAttachmentDescription(
        format=api.VK_FORMAT_D32_SFLOAT_S8_UINT if format is None else format,
        samples=api.VK_SAMPLE_COUNT_1_BIT,
        loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
        stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR,
        stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_STORE,
        initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
        finalLayout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL if final is None else final,
    )


def pipeline(device, api, size, pass_, layout, dynamic=(), blend=None, depth_stencil=None,
             topology=None, depth_bias=False):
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
                topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST if topology is None else topology),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(lineWidth=1.0, depthBiasEnable=depth_bias),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pDepthStencilState=depth_stencil,
        pColorBlendState=blend,
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(pDynamicStates=list(dynamic)) if dynamic else None,
        renderPass=pass_,
    )])
    return device.own(api.vkDestroyPipeline, made)


def pipeline_layout(device, api, stages=None, size=16):
    """A layout with one push constant range for the given stages."""
    return device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT if stages is None else stages, size=size)]
            if size else None)))


def triangle(device, api):
    """The vertices covering the lower left half of a viewport."""
    corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
    return device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)[0]


def read_pixels(device, memory, size):
    return [device.read(memory, size * size * 4)[i:i + 4] for i in range(0, size * size * 4, 4)]


def color_write(api, mask=0xF):
    """A colour blend state that writes every channel and blends nothing."""
    return api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
        api.VkPipelineColorBlendAttachmentState(colorWriteMask=mask)])


def depth_stencil_image(device, api, size, format=None, usage=None, aspect=None):
    """A device-local depth image and a view of its aspects."""
    format = format or api.VK_FORMAT_D32_SFLOAT_S8_UINT
    usage = api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT if usage is None else usage
    aspect = api.VK_IMAGE_ASPECT_DEPTH_BIT | api.VK_IMAGE_ASPECT_STENCIL_BIT if aspect is None else aspect
    image = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=format, extent=api.VkExtent3D(size, size, 1),
        mipLevels=1, arrayLayers=1, samples=api.VK_SAMPLE_COUNT_1_BIT,
        tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage))
    memory = device.allocate(api.vkGetImageMemoryRequirements(device.handle, image),
                             api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
    device.own(api.vkDestroyImage, image)
    api.vkBindImageMemory(device.handle, image, memory, 0)
    view = device.own(api.vkDestroyImageView, api.vkCreateImageView(device.handle, api.VkImageViewCreateInfo(
        image=image, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=format,
        subresourceRange=api.VkImageSubresourceRange(
            aspectMask=aspect, levelCount=1, layerCount=1))))
    return image, view


class TestBlendConstants:
    def test_the_blend_constants_reach_the_blender(self, device, api):
        """src * blendConstants, with the four floats given in order."""
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=color_attachment(api))
        layout = pipeline_layout(device, api)
        blending = api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
            api.VkPipelineColorBlendAttachmentState(
                blendEnable=1, srcColorBlendFactor=api.VK_BLEND_FACTOR_CONSTANT_COLOR,
                dstColorBlendFactor=api.VK_BLEND_FACTOR_ZERO,
                colorBlendOp=api.VK_BLEND_OP_ADD,
                srcAlphaBlendFactor=api.VK_BLEND_FACTOR_ONE,
                dstAlphaBlendFactor=api.VK_BLEND_FACTOR_ZERO,
                alphaBlendOp=api.VK_BLEND_OP_ADD, colorWriteMask=0xF)])
        drawn = pipeline(device, api, size, pass_, layout,
                         dynamic=[api.VK_DYNAMIC_STATE_BLEND_CONSTANTS], blend=blending)
        vertices = triangle(device, api)

        def record(command_buffer):
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=pass_, framebuffer=framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=1,
                pClearValues=[api.VkClearValue(color=api.VkClearColorValue(float32=(1.0, 1.0, 1.0, 1.0)))],
            ), api.VK_SUBPASS_CONTENTS_INLINE)
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(
                command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
            api.vkCmdSetBlendConstants(command_buffer, (0.25, 0.5, 0.75, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRenderPass(command_buffer)
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=pass_, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1))
        device.own(api.vkDestroyFramebuffer, framebuffer)
        device.run(record)
        # src (1, 1, 1, 1) times the constants, over the cleared (1, 1, 1, 1).
        expected = bytes(round(c * 255) for c in (0.25, 0.5, 0.75, 1.0))
        covered = read_pixels(device, memory, size)
        assert set(covered) == {expected, b'\xff\xff\xff\xff'}


class TestDepthBias:
    def test_the_depth_bias_moves_the_depth_a_fragment_writes(self, device, api):
        """The constant bias, in depth buffer units, moves the depth written, and clamps to the range."""
        size = 16
        image, view = depth_stencil_image(
            device, api, size, api.VK_FORMAT_D16_UNORM,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
            api.VK_IMAGE_ASPECT_DEPTH_BIT)
        readback, memory = device.buffer(size * size * 2, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, depth_stencil=depth_stencil_attachment(
            api, api.VK_FORMAT_D16_UNORM, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL))
        depth_state = api.VkPipelineDepthStencilStateCreateInfo(
            depthTestEnable=1, depthWriteEnable=1, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
            front=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP),
            back=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP))
        layout = pipeline_layout(device, api)
        drawn = pipeline(device, api, size, pass_, layout,
                         dynamic=[api.VK_DYNAMIC_STATE_DEPTH_BIAS], depth_stencil=depth_state,
                         depth_bias=True)
        vertices = triangle(device, api)
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=pass_, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1))
        device.own(api.vkDestroyFramebuffer, framebuffer)
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def written(constant):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(
                        depthStencil=api.VkClearDepthStencilValue(depth=0.5, stencil=0))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetDepthBias(command_buffer, constant, 0.0, 0.0)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                api.vkCmdCopyImageToBuffer(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                                           readback, 1, [api.VkBufferImageCopy(
                                               imageSubresource=api.VkImageSubresourceLayers(
                                                   aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT, layerCount=1),
                                               imageExtent=api.VkExtent3D(size, size, 1))])

            device.run(record)
            return array.array('H', device.read(memory, size * size * 2))

        # The triangle lies at depth 0 and the clear leaves 0.5 around it. A bias
        # unit of a 16-bit depth buffer is about 1/65536.
        half = {32767, 32768}
        for constant, expected in ((0.0, 0), (1.0e6, 65535), (-1.0e6, 0)):
            values = set(written(constant))
            assert expected in values and values - {expected} <= half, (constant, values)
        [quarter] = set(written(16384.0)) - half
        assert 8000 < quarter < 33000


class TestDepthBounds:
    def test_the_depth_bounds_discard_where_the_attachment_lies_outside_them(self, api):
        """Depth bounds compare the depth already in the attachment: 0.5 here, from the clear."""
        require_device()
        instance = api.vkCreateInstance(api.VkInstanceCreateInfo())
        try:
            offered = [api.vkGetPhysicalDeviceFeatures(each).depthBounds
                       for each in api.vkEnumeratePhysicalDevices(instance)]
        finally:
            api.vkDestroyInstance(instance)
        if not offered[0]:
            pytest.skip('the first device has no depthBounds feature')
        device = Device(api, features=api.VkPhysicalDeviceFeatures2(
            features=api.VkPhysicalDeviceFeatures(depthBounds=1)))
        try:
            self.bounds(device, api)
        finally:
            device.close()

    def bounds(self, device, api):
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        _, depth = depth_stencil_image(
            device, api, size, api.VK_FORMAT_D32_SFLOAT, api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT,
            api.VK_IMAGE_ASPECT_DEPTH_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=color_attachment(api),
                            depth_stencil=depth_stencil_attachment(api, api.VK_FORMAT_D32_SFLOAT))
        layout = pipeline_layout(device, api)
        depth_state = api.VkPipelineDepthStencilStateCreateInfo(
            depthTestEnable=0, depthWriteEnable=0, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
            depthBoundsTestEnable=1,
            front=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP),
            back=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP))
        drawn = pipeline(device, api, size, pass_, layout, dynamic=[api.VK_DYNAMIC_STATE_DEPTH_BOUNDS],
                         depth_stencil=depth_state, blend=color_write(api))
        vertices = triangle(device, api)
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=pass_, attachmentCount=2, pAttachments=[view, depth], width=size, height=size, layers=1))
        device.own(api.vkDestroyFramebuffer, framebuffer)
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def covered(minimum, maximum):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=2,
                    pClearValues=[
                        api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0))),
                        api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0.5, stencil=0)),
                    ]), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetDepthBounds(command_buffer, minimum, maximum)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return read_pixels(device, memory, size)

        drawn_colour = b'\xff\x00\x00\xff'
        cleared_colour = b'\x00\x00\x00\x00'
        assert set(covered(0.0, 1.0)) == {drawn_colour, cleared_colour}
        assert set(covered(0.0, 0.25)) == {cleared_colour}
        assert set(covered(0.75, 1.0)) == {cleared_colour}


class TestSetEvent:
    def test_the_device_signals_the_events_it_names(self, device, api):
        """Two events recorded in one command buffer are signalled once the queue finishes."""
        events = [api.vkCreateEvent(device.handle, api.VkEventCreateInfo()) for _ in range(2)]
        try:
            assert [api.vkGetEventStatus(device.handle, event) for event in events] == [api.VK_EVENT_RESET] * 2

            def record(command_buffer):
                api.vkCmdSetEvent(command_buffer, events[0], api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT)
                api.vkCmdSetEvent(command_buffer, events[1], api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT)

            device.run(record)
            assert [api.vkGetEventStatus(device.handle, event) for event in events] == [api.VK_EVENT_SET] * 2
            for event in events:
                api.vkResetEvent(device.handle, event)
            assert [api.vkGetEventStatus(device.handle, event) for event in events] == [api.VK_EVENT_RESET] * 2
            device.run(record)
            assert [api.vkGetEventStatus(device.handle, event) for event in events] == [api.VK_EVENT_SET] * 2
        finally:
            for event in events:
                api.vkDestroyEvent(device.handle, event)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestSetLineWidth:
    def test_the_line_width_widens_the_line_that_is_rasterised(self, device, api):
        """The same two vertices cover more pixels the wider the line is drawn."""
        size = 16
        maximum = device.properties.limits.lineWidthRange[1]
        if maximum < 4.0:
            pytest.skip('the device draws lines no wider than %s' % maximum)
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=color_attachment(api))
        layout = pipeline_layout(device, api)
        drawn = pipeline(device, api, size, pass_, layout, dynamic=[api.VK_DYNAMIC_STATE_LINE_WIDTH],
                         blend=color_write(api), topology=api.VK_PRIMITIVE_TOPOLOGY_LINE_LIST)
        corners = array.array('f', [-1.0, 0.0, 1.0, 0.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def covered(width):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetLineWidth(command_buffer, width)
                api.vkCmdDraw(command_buffer, 2, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return read_pixels(device, memory, size)

        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=pass_, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1))
        device.own(api.vkDestroyFramebuffer, framebuffer)
        drawn_colour = b'\xff\x00\x00\xff'
        thin = covered(1.0).count(drawn_colour)
        wide = covered(min(8.0, maximum)).count(drawn_colour)
        assert thin == size
        assert wide == 8 * size


def copy_aspect(command_buffer, image, aspect, size, buffer, api):
    """One layer of ``image``'s ``aspect`` into ``buffer``."""
    api.vkCmdCopyImageToBuffer(
        command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, buffer, 1,
        [api.VkBufferImageCopy(
            imageSubresource=api.VkImageSubresourceLayers(aspectMask=aspect, layerCount=1),
            imageExtent=api.VkExtent3D(size, size, 1))])


class TestStencilWriteMask:
    def test_the_write_mask_chooses_which_stencil_bits_a_fragment_writes(self, device, api):
        """The mask names the bits taken from the reference; the others keep what they held."""
        size = 16
        image, view = depth_stencil_image(
            device, api, size, api.VK_FORMAT_S8_UINT,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
            api.VK_IMAGE_ASPECT_STENCIL_BIT)
        readback, memory = device.buffer(size * size, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, depth_stencil=depth_stencil_attachment(
            api, api.VK_FORMAT_S8_UINT, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL))
        layout = pipeline_layout(device, api)
        stencil_state = api.VkPipelineDepthStencilStateCreateInfo(
            depthTestEnable=0, depthWriteEnable=0, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
            stencilTestEnable=1,
            front=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_REPLACE, depthFailOp=api.VK_STENCIL_OP_KEEP),
            back=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_REPLACE, depthFailOp=api.VK_STENCIL_OP_KEEP))
        drawn = pipeline(device, api, size, pass_, layout,
                         dynamic=[api.VK_DYNAMIC_STATE_STENCIL_WRITE_MASK, api.VK_DYNAMIC_STATE_STENCIL_REFERENCE],
                         depth_stencil=stencil_state)
        vertices = triangle(device, api)
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=pass_, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1))
        device.own(api.vkDestroyFramebuffer, framebuffer)
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def written(write_mask, reference):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0, stencil=0))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetStencilWriteMask(command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK, write_mask)
                api.vkCmdSetStencilReference(command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK, reference)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                copy_aspect(command_buffer, image, api.VK_IMAGE_ASPECT_STENCIL_BIT, size, readback, api)

            device.run(record)
            return device.read(memory, size * size)

        cleared = {0}
        assert set(written(0x0F, 0xFF)) == cleared | {0x0F}
        assert set(written(0xF0, 0xFF)) == cleared | {0xF0}
        assert set(written(0xFF, 0x3C)) == cleared | {0x3C}


class TestStencilReference:
    def test_the_reference_is_what_the_stencil_test_compares_against(self, device, api):
        """A fragment survives an EQUAL test against a stencil holding its reference, and dies outside it."""
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        _, stencil = depth_stencil_image(
            device, api, size, api.VK_FORMAT_S8_UINT,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT, api.VK_IMAGE_ASPECT_STENCIL_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=color_attachment(api),
                            depth_stencil=depth_stencil_attachment(api, api.VK_FORMAT_S8_UINT))
        layout = pipeline_layout(device, api)
        stencil_state = api.VkPipelineDepthStencilStateCreateInfo(
            depthTestEnable=0, depthWriteEnable=0, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
            stencilTestEnable=1,
            front=api.VkStencilOpState(
                compareMask=0xFF, failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_EQUAL,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP),
            back=api.VkStencilOpState(
                compareMask=0xFF, failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_EQUAL,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP))
        drawn = pipeline(device, api, size, pass_, layout,
                         dynamic=[api.VK_DYNAMIC_STATE_STENCIL_REFERENCE], depth_stencil=stencil_state,
                         blend=color_write(api))
        vertices = triangle(device, api)
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=pass_, attachmentCount=2, pAttachments=[view, stencil], width=size, height=size, layers=1))
        device.own(api.vkDestroyFramebuffer, framebuffer)
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def covered(reference):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=2,
                    pClearValues=[
                        api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0))),
                        api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0, stencil=0)),
                    ]), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdSetStencilReference(command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK, reference)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return read_pixels(device, memory, size)

        drawn_colour = b'\xff\x00\x00\xff'
        cleared_colour = b'\x00\x00\x00\x00'
        assert set(covered(0x00)) == {drawn_colour, cleared_colour}
        assert set(covered(0xFF)) == {cleared_colour}
