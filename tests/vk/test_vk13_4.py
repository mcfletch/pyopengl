"""The commands Vulkan 1.3 added to set state inside a command buffer, read back from what they do."""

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
            pColorAttachments=[api.VkAttachmentReference(
                attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)],
        )],
    )))


def pipeline_layout(device, api):
    """A layout with one 16 byte push constant range for the fragment stage."""
    return device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[
            api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))


def drawn_pipeline(device, api, size, pass_, layout, dynamic=(), cull=None, front=None, topology=None):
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
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
            lineWidth=1.0, polygonMode=api.VK_POLYGON_MODE_FILL,
            cullMode=api.VK_CULL_MODE_NONE if cull is None else cull,
            frontFace=api.VK_FRONT_FACE_COUNTER_CLOCKWISE if front is None else front),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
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


def read_colour(device, memory, size):
    """The pixels of the read back attachment that hold the colour the fragment shader writes."""
    drawn = b'\xff\x00\x00\xff'
    data = device.read(memory, size * size * 4)
    return [index for index in range(size * size)
            if bytes(data[index * 4:index * 4 + 4]) == drawn]


class TestCmdSetEvent2:
    def test_the_command_sets_the_event_and_the_barriers_it_names(self, device, api):
        """The event reads reset before the command buffer runs and set after it, and reset again
        after a second command buffer resets it. The dependency info holds a barrier on the buffer
        the draw is copied to."""
        size = 16
        event = device.own(api.vkDestroyEvent, api.vkCreateEvent(device.handle, api.VkEventCreateInfo()))
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api)
        layout = pipeline_layout(device, api)
        drawn = drawn_pipeline(device, api, size, pass_, layout)
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(device.handle,
            api.VkFramebufferCreateInfo(renderPass=pass_, attachmentCount=1, pAttachments=[view],
                                         width=size, height=size, layers=1)))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))
        dependency = api.VkDependencyInfo(
            bufferMemoryBarrierCount=1,
            pBufferMemoryBarriers=[api.VkBufferMemoryBarrier2(
                srcStageMask=api.VK_PIPELINE_STAGE_TRANSFER_BIT,
                srcAccessMask=api.VK_ACCESS_TRANSFER_WRITE_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                buffer=readback, offset=0, size=api.VK_WHOLE_SIZE)],
        )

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
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRenderPass(command_buffer)
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)
            api.vkCmdSetEvent2(command_buffer, event, dependency)

        assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_RESET
        device.run(record)
        assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_SET
        drawn_pixels = read_colour(device, memory, size)
        assert len(drawn_pixels) == size * (size - 1) // 2
        assert all((index // size) + (index % size) < size for index in drawn_pixels)

        def reset(command_buffer):
            api.vkCmdResetEvent2(command_buffer, event, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT)

        device.run(reset)
        assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_RESET
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetFrontFace:
    def test_the_front_face_chooses_which_winding_is_front(self, device, api):
        """The pipeline culls the back facing primitives, so the example triangle survives only
        when the winding the command names makes it front facing."""
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(device, api)
        layout = pipeline_layout(device, api)
        drawn = drawn_pipeline(device, api, size, pass_, layout,
                               dynamic=[api.VK_DYNAMIC_STATE_FRONT_FACE],
                               cull=api.VK_CULL_MODE_BACK_BIT)
        vertices = triangle(device, api)
        framebuffer = device.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(device.handle,
            api.VkFramebufferCreateInfo(renderPass=pass_, attachmentCount=1, pAttachments=[view],
                                         width=size, height=size, layers=1)))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def covered(front_face):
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
                api.vkCmdSetFrontFace(command_buffer, front_face)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                    api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return read_colour(device, memory, size)

        # The example triangle is back facing when the counter clockwise winding is the front one:
        # culling the back removes all of it, and the clockwise winding keeps it.
        assert covered(api.VK_FRONT_FACE_COUNTER_CLOCKWISE) == []
        clockwise = covered(api.VK_FRONT_FACE_CLOCKWISE)
        assert len(clockwise) == size * (size - 1) // 2
        assert all((index // size) + (index % size) < size for index in clockwise)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


def quad_drawn(device, api, size, dynamic, topology, vertices, record_draw):
    """Draw ``vertices`` through a pipeline of ``topology`` with ``dynamic`` state.

    Returns a function which records ``record_draw(command_buffer, *arguments)``
    in a render pass and returns the indices of the pixels it coloured.
    """
    image, view = device.image(
        size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
    readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
    pass_ = render_pass(device, api)
    layout = pipeline_layout(device, api)
    drawn = drawn_pipeline(device, api, size, pass_, layout, dynamic=dynamic, topology=topology)
    corners = array.array('f', vertices)
    buffer, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
    framebuffer = device.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(
        device.handle, api.VkFramebufferCreateInfo(
            renderPass=pass_, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1)))
    area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

    def covered(*arguments):
        def record(command_buffer):
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                pClearValues=[api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0)))],
            ), api.VK_SUBPASS_CONTENTS_INLINE)
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [buffer], [0])
            api.vkCmdPushConstants(
                command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
            record_draw(command_buffer, *arguments)
            api.vkCmdEndRenderPass(command_buffer)
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        return read_colour(device, memory, size)

    return covered


#: The corners of the viewport, in the order a triangle strip fills it.
CORNERS = [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0]


class TestCmdSetPrimitiveTopology:
    def test_the_topology_decides_how_many_triangles_four_vertices_make(self, device, api):
        """Four corners drawn as a list make one triangle and drop the fourth vertex; drawn as a
        strip they make two, which fill the attachment."""
        size = 8

        def draw(command_buffer, topology):
            api.vkCmdSetPrimitiveTopology(command_buffer, topology)
            api.vkCmdDraw(command_buffer, 4, 1, 0, 0)

        covered = quad_drawn(device, api, size, [api.VK_DYNAMIC_STATE_PRIMITIVE_TOPOLOGY],
                             api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST, CORNERS, draw)
        assert len(covered(api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST)) == size * (size - 1) // 2
        assert covered(api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_STRIP) == list(range(size * size))
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetPrimitiveRestartEnable:
    def test_the_enable_ends_the_strip_at_the_restart_index(self, device, api):
        """A strip indexed 0, 1, 2, 0xFFFF, 3. With restart enabled 0xFFFF ends the strip after
        one triangle; with it disabled 0xFFFF is the vertex of that number, here the fourth
        corner, and the strip fills the attachment."""
        size = 8
        vertices = array.array('f', bytes(0x10000 * 8))
        vertices[:6] = array.array('f', CORNERS[:6])
        vertices[6:8] = vertices[-2:] = array.array('f', CORNERS[6:])
        indices = array.array('H', [0, 1, 2, 0xFFFF, 3])
        index_buffer, _ = device.buffer(len(indices) * 2, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=indices)

        def draw(command_buffer, enable):
            api.vkCmdSetPrimitiveRestartEnable(command_buffer, enable)
            api.vkCmdBindIndexBuffer(command_buffer, index_buffer, 0, api.VK_INDEX_TYPE_UINT16)
            api.vkCmdDrawIndexed(command_buffer, len(indices), 1, 0, 0, 0)

        covered = quad_drawn(device, api, size, [api.VK_DYNAMIC_STATE_PRIMITIVE_RESTART_ENABLE],
                             api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_STRIP, vertices, draw)
        assert len(covered(api.VK_TRUE)) == size * (size - 1) // 2
        assert covered(api.VK_FALSE) == list(range(size * size))
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetRasterizerDiscardEnable:
    def test_the_enable_stops_the_primitives_before_rasterisation(self, device, api):
        """The same strip colours nothing with the enable set and the whole attachment without."""
        size = 8

        def draw(command_buffer, discard):
            api.vkCmdSetRasterizerDiscardEnable(command_buffer, discard)
            api.vkCmdDraw(command_buffer, 4, 1, 0, 0)

        covered = quad_drawn(device, api, size, [api.VK_DYNAMIC_STATE_RASTERIZER_DISCARD_ENABLE],
                             api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_STRIP, CORNERS, draw)
        assert covered(api.VK_TRUE) == []
        assert covered(api.VK_FALSE) == list(range(size * size))
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
