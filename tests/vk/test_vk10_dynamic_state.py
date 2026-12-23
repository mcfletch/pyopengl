"""The state-setting commands of Vulkan 1.0, read back from what they draw."""

from __future__ import annotations

import array
import struct

import pytest
from vkdraw import depth_stencil_image, framebuffer_for, pipeline_layout, triangle
from vkharness import Api, Device, require_device, silent

#: The side of the square attachment the tests draw into, in pixels.
SIZE = 16

#: The opaque red flat.frag writes from the constants (1, 0, 0, 1) and the transparent
#: black a colour attachment is cleared to, four bytes each.
RED = b'\xff\x00\x00\xff'
BLACK = b'\x00\x00\x00\x00'


@pytest.fixture
def device(api: Api):
    made = Device(api, features=offered(api, 'depthBounds', 'wideLines'))
    yield made
    made.close()


def offered(api: Api, *names):
    """The 1.0 features named, as far as the devices here offer them."""
    instance = api.vkCreateInstance(api.VkInstanceCreateInfo())
    try:
        physical = api.vkEnumeratePhysicalDevices(instance)[0]  # the device Device() takes
        wanted = api.VkPhysicalDeviceFeatures(**{name: True for name in names})
        return api.VkPhysicalDeviceFeatures2(features=api.vkGetPhysicalDeviceFeatures(physical, wanted))
    finally:
        api.vkDestroyInstance(instance)


def render_pass(device: Device, api: Api, color=None, depth_stencil=None):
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


def color_attachment(api: Api, load=None):
    """An R8G8B8A8 colour attachment description that loads with ``load`` and stores."""
    return api.VkAttachmentDescription(
        format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
        loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR if load is None else load,
        storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
        stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
        stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
        initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
    )


def depth_stencil_attachment(api: Api, format=None, final=None):
    """A depth-stencil attachment description that clears and stores both aspects, over
    ``format`` and ending in the layout ``final``."""
    return api.VkAttachmentDescription(
        format=api.VK_FORMAT_D32_SFLOAT_S8_UINT if format is None else format,
        samples=api.VK_SAMPLE_COUNT_1_BIT,
        loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
        stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR,
        stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_STORE,
        initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
        finalLayout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL if final is None else final,
    )


def pipeline(device: Device, api: Api, size, pass_, layout, dynamic=(), blend=None, depth_stencil=None,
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


def read_pixels(device: Device, memory, size):
    """The ``size`` square pixels of ``memory``, four bytes each, in the order they lie."""
    return [device.read(memory, size * size * 4)[i:i + 4] for i in range(0, size * size * 4, 4)]


def color_write(api: Api, mask=0xF):
    """A colour blend state that writes every channel and blends nothing."""
    return api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
        api.VkPipelineColorBlendAttachmentState(colorWriteMask=mask)])


def copy_aspect(command_buffer, image, aspect, size, buffer, api: Api):
    """One layer of ``image``'s ``aspect`` into ``buffer``."""
    api.vkCmdCopyImageToBuffer(
        command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, buffer, 1,
        [api.VkBufferImageCopy(
            imageSubresource=api.VkImageSubresourceLayers(aspectMask=aspect, layerCount=1),
            imageExtent=api.VkExtent3D(size, size, 1))])


def color_readback(device: Device, image, size, buffer):
    """A callback that moves ``image`` to the transfer source layout and copies it to ``buffer``."""
    api = device.api

    def readback(command_buffer):
        device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                          api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
        device.copy_to_buffer(command_buffer, image, size, size, buffer)

    return readback


def draw(device: Device, pass_, framebuffer, layout, pipeline, vertices, size,
         clears=(), constants=(1.0, 0.0, 0.0, 1.0), state=None, draws=3, readback=None):
    """Record and run one submission over ``pass_``: the render pass clears with ``clears``,
    the fragment shader is given ``constants``, ``state(command_buffer)`` sets the dynamic
    state before ``draws`` draws of ``vertices``, and ``readback(command_buffer)`` copies out
    what was drawn."""
    api = device.api
    area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

    def record(command_buffer):
        api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
            renderPass=pass_, framebuffer=framebuffer, renderArea=area,
            clearValueCount=len(clears), pClearValues=list(clears) if clears else None,
        ), api.VK_SUBPASS_CONTENTS_INLINE)
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
        api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
        api.vkCmdPushConstants(
            command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
            struct.pack('ffff', *constants))
        if state is not None:
            state(command_buffer)
        api.vkCmdDraw(command_buffer, draws, 1, 0, 0)
        api.vkCmdEndRenderPass(command_buffer)
        if readback is not None:
            readback(command_buffer)

    device.run(record)


class TestBlendConstants:
    def test_the_blend_constants_reach_the_blender(self, device: Device, api: Api):
        """src * blendConstants, with the four floats given in order."""
        image, view = device.image(
            SIZE, SIZE, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(SIZE * SIZE * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=color_attachment(api))
        layout = pipeline_layout(device)
        blending = api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
            api.VkPipelineColorBlendAttachmentState(
                blendEnable=1, srcColorBlendFactor=api.VK_BLEND_FACTOR_CONSTANT_COLOR,
                dstColorBlendFactor=api.VK_BLEND_FACTOR_ZERO,
                colorBlendOp=api.VK_BLEND_OP_ADD,
                srcAlphaBlendFactor=api.VK_BLEND_FACTOR_ONE,
                dstAlphaBlendFactor=api.VK_BLEND_FACTOR_ZERO,
                alphaBlendOp=api.VK_BLEND_OP_ADD, colorWriteMask=0xF)])
        drawn = pipeline(device, api, SIZE, pass_, layout,
                         dynamic=[api.VK_DYNAMIC_STATE_BLEND_CONSTANTS], blend=blending)
        vertices = triangle(device)
        framebuffer = framebuffer_for(device, pass_, [view], SIZE)
        draw(device, pass_, framebuffer, layout, drawn, vertices, SIZE,
             clears=[api.VkClearValue(color=api.VkClearColorValue(float32=(1.0, 1.0, 1.0, 1.0)))],
             constants=(1.0, 1.0, 1.0, 1.0),
             state=lambda command_buffer: api.vkCmdSetBlendConstants(command_buffer, (0.25, 0.5, 0.75, 1.0)),
             readback=color_readback(device, image, SIZE, readback))
        # src (1, 1, 1, 1) times the constants, over the cleared (1, 1, 1, 1).
        # 0.5 lies halfway between two 8-bit values, and a driver writes either.
        covered = set(read_pixels(device, memory, SIZE)) - {b'\xff\xff\xff\xff'}
        assert len(covered) == 1 and covered <= {bytes([64, green, 191, 255]) for green in (127, 128)}, covered


class TestDepthBias:
    def test_the_depth_bias_moves_the_depth_a_fragment_writes(self, device: Device, api: Api):
        """The constant bias, in depth buffer units, moves the depth written, and clamps to the range."""
        image, view = depth_stencil_image(
            device, api, SIZE, api.VK_FORMAT_D16_UNORM,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
            api.VK_IMAGE_ASPECT_DEPTH_BIT)
        readback, memory = device.buffer(SIZE * SIZE * 2, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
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
        layout = pipeline_layout(device)
        drawn = pipeline(device, api, SIZE, pass_, layout,
                         dynamic=[api.VK_DYNAMIC_STATE_DEPTH_BIAS], depth_stencil=depth_state,
                         depth_bias=True)
        vertices = triangle(device)
        framebuffer = framebuffer_for(device, pass_, [view], SIZE)
        clears = [api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0.5, stencil=0))]

        def copy_depth(command_buffer):
            copy_aspect(command_buffer, image, api.VK_IMAGE_ASPECT_DEPTH_BIT, SIZE, readback, api)

        def written(constant):
            draw(device, pass_, framebuffer, layout, drawn, vertices, SIZE,
                 clears=clears,
                 state=lambda command_buffer: api.vkCmdSetDepthBias(command_buffer, constant, 0.0, 0.0),
                 readback=copy_depth)
            return set(array.array('H', device.read(memory, SIZE * SIZE * 2)))

        # The triangle lies at depth 0 and the clear leaves 0.5 around it. A bias
        # unit of a 16-bit depth buffer is between 1 and 2 in 65536ths of the range.
        half = {32767, 32768}
        for constant, expected in ((0.0, 0), (1.0e6, 65535), (-1.0e6, 0)):
            values = written(constant)
            assert expected in values and values - {expected} <= half, (constant, values)
        [biased] = written(8192.0) - half
        assert 8191 <= biased <= 16385


class TestDepthBounds:
    def test_the_depth_bounds_discard_where_the_attachment_lies_outside_them(self, api: Api):
        """Depth bounds compare the depth already in the attachment: 0.5 here, from the clear."""
        require_device()
        features = offered(api, 'depthBounds')
        if not features.features.depthBounds:
            pytest.skip('the first device has no depthBounds feature')
        made = Device(api, features=features)
        try:
            self.bounds(made, api)
        finally:
            made.close()

    def bounds(self, device: Device, api: Api):
        image, view = device.image(
            SIZE, SIZE, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        _, depth = depth_stencil_image(
            device, api, SIZE, api.VK_FORMAT_D32_SFLOAT, api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT,
            api.VK_IMAGE_ASPECT_DEPTH_BIT)
        readback, memory = device.buffer(SIZE * SIZE * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=color_attachment(api),
                            depth_stencil=depth_stencil_attachment(api, api.VK_FORMAT_D32_SFLOAT))
        layout = pipeline_layout(device)
        depth_state = api.VkPipelineDepthStencilStateCreateInfo(
            depthTestEnable=0, depthWriteEnable=0, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
            depthBoundsTestEnable=1,
            front=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP),
            back=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP))
        drawn = pipeline(device, api, SIZE, pass_, layout, dynamic=[api.VK_DYNAMIC_STATE_DEPTH_BOUNDS],
                         depth_stencil=depth_state, blend=color_write(api))
        vertices = triangle(device)
        framebuffer = framebuffer_for(device, pass_, [view, depth], SIZE)
        clears = [api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0))),
                  api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0.5, stencil=0))]

        def covered(minimum, maximum):
            draw(device, pass_, framebuffer, layout, drawn, vertices, SIZE,
                 clears=clears,
                 state=lambda command_buffer: api.vkCmdSetDepthBounds(command_buffer, minimum, maximum),
                 readback=color_readback(device, image, SIZE, readback))
            return read_pixels(device, memory, SIZE)

        assert set(covered(0.0, 1.0)) == {RED, BLACK}
        assert set(covered(0.0, 0.25)) == {BLACK}
        assert set(covered(0.75, 1.0)) == {BLACK}


class TestSetEvent:
    def test_the_device_signals_the_events_it_names(self, device: Device, api: Api):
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
        silent(device)


class TestSetLineWidth:
    def test_the_line_width_widens_the_line_that_is_rasterised(self, device: Device, api: Api):
        """The same two vertices cover more pixels the wider the line is drawn."""
        maximum = device.properties.limits.lineWidthRange[1]
        if maximum < 4.0:
            pytest.skip('the device draws lines no wider than %s' % maximum)
        image, view = device.image(
            SIZE, SIZE, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(SIZE * SIZE * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=color_attachment(api))
        layout = pipeline_layout(device)
        drawn = pipeline(device, api, SIZE, pass_, layout, dynamic=[api.VK_DYNAMIC_STATE_LINE_WIDTH],
                         blend=color_write(api), topology=api.VK_PRIMITIVE_TOPOLOGY_LINE_LIST)
        corners = array.array('f', [-1.0, 0.0, 1.0, 0.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        framebuffer = framebuffer_for(device, pass_, [view], SIZE)
        clears = [api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0)))]

        def covered(width):
            draw(device, pass_, framebuffer, layout, drawn, vertices, SIZE,
                 clears=clears, draws=2,
                 state=lambda command_buffer: api.vkCmdSetLineWidth(command_buffer, width),
                 readback=color_readback(device, image, SIZE, readback))
            return read_pixels(device, memory, SIZE)

        thin = covered(1.0).count(RED)
        wide = covered(min(8.0, maximum)).count(RED)
        assert thin == SIZE
        assert wide == 8 * SIZE


class TestStencilWriteMask:
    def test_the_write_mask_chooses_which_stencil_bits_a_fragment_writes(self, device: Device, api: Api):
        """The mask names the bits taken from the reference; the others keep what they held."""
        image, view = depth_stencil_image(
            device, api, SIZE, api.VK_FORMAT_S8_UINT,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
            api.VK_IMAGE_ASPECT_STENCIL_BIT)
        readback, memory = device.buffer(SIZE * SIZE, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, depth_stencil=depth_stencil_attachment(
            api, api.VK_FORMAT_S8_UINT, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL))
        layout = pipeline_layout(device)
        stencil_state = api.VkPipelineDepthStencilStateCreateInfo(
            depthTestEnable=0, depthWriteEnable=0, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
            stencilTestEnable=1,
            front=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_REPLACE, depthFailOp=api.VK_STENCIL_OP_KEEP),
            back=api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_REPLACE, depthFailOp=api.VK_STENCIL_OP_KEEP))
        drawn = pipeline(device, api, SIZE, pass_, layout,
                         dynamic=[api.VK_DYNAMIC_STATE_STENCIL_WRITE_MASK, api.VK_DYNAMIC_STATE_STENCIL_REFERENCE],
                         depth_stencil=stencil_state)
        vertices = triangle(device)
        framebuffer = framebuffer_for(device, pass_, [view], SIZE)
        clears = [api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0, stencil=0))]

        def written(write_mask, reference):
            def state(command_buffer):
                api.vkCmdSetStencilWriteMask(command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK, write_mask)
                api.vkCmdSetStencilReference(command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK, reference)

            draw(device, pass_, framebuffer, layout, drawn, vertices, SIZE,
                 clears=clears, state=state,
                 readback=lambda command_buffer: copy_aspect(
                     command_buffer, image, api.VK_IMAGE_ASPECT_STENCIL_BIT, SIZE, readback, api))
            return device.read(memory, SIZE * SIZE)

        cleared = {0}
        assert set(written(0x0F, 0xFF)) == cleared | {0x0F}
        assert set(written(0xF0, 0xFF)) == cleared | {0xF0}
        assert set(written(0xFF, 0x3C)) == cleared | {0x3C}


class TestStencilReference:
    def test_the_reference_is_what_the_stencil_test_compares_against(self, device: Device, api: Api):
        """A fragment survives an EQUAL test against a stencil holding its reference, and dies outside it."""
        image, view = device.image(
            SIZE, SIZE, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        _, stencil = depth_stencil_image(
            device, api, SIZE, api.VK_FORMAT_S8_UINT,
            api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT, api.VK_IMAGE_ASPECT_STENCIL_BIT)
        readback, memory = device.buffer(SIZE * SIZE * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api, color=color_attachment(api),
                            depth_stencil=depth_stencil_attachment(api, api.VK_FORMAT_S8_UINT))
        layout = pipeline_layout(device)
        stencil_state = api.VkPipelineDepthStencilStateCreateInfo(
            depthTestEnable=0, depthWriteEnable=0, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
            stencilTestEnable=1,
            front=api.VkStencilOpState(
                compareMask=0xFF, failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_EQUAL,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP),
            back=api.VkStencilOpState(
                compareMask=0xFF, failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_EQUAL,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP))
        drawn = pipeline(device, api, SIZE, pass_, layout,
                         dynamic=[api.VK_DYNAMIC_STATE_STENCIL_REFERENCE], depth_stencil=stencil_state,
                         blend=color_write(api))
        vertices = triangle(device)
        framebuffer = framebuffer_for(device, pass_, [view, stencil], SIZE)
        clears = [api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0))),
                  api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(depth=0, stencil=0))]

        def covered(reference):
            draw(device, pass_, framebuffer, layout, drawn, vertices, SIZE,
                 clears=clears,
                 state=lambda command_buffer: api.vkCmdSetStencilReference(
                     command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK, reference),
                 readback=color_readback(device, image, SIZE, readback))
            return read_pixels(device, memory, SIZE)

        assert set(covered(0x00)) == {RED, BLACK}
        assert set(covered(0xFF)) == {BLACK}