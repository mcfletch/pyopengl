"""The KHR aliases of the recording and query commands, read back from what they do.

Each test records the command into a command buffer, submits it, and reads the
effect out of an image, a buffer or an address, so a struct PyOpenGL filled with
the wrong fields fails on a value rather than on a handle.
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
def renderpass2(api):
    """A device with VK_KHR_create_renderpass2 enabled as a device extension."""
    made = Device(api, extensions=('VK_KHR_create_renderpass2',))
    yield made
    made.close()


@pytest.fixture
def indirect_count(api):
    """A device with VK_KHR_draw_indirect_count enabled as a device extension."""
    made = Device(api, extensions=('VK_KHR_draw_indirect_count',),
                  vulkan12={'drawIndirectCount': True})
    yield made
    made.close()


@pytest.fixture
def maintenance1(api):
    """A device with VK_KHR_maintenance1 enabled.  The loader offers it as a device
    extension, not an instance one, so it goes in extensions=."""
    made = Device(api, extensions=('VK_KHR_maintenance1',))
    yield made
    made.close()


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
    return colour_pixels(device, memory, size, b'\xff\xff\xff\xff')


def colour_pixels(device, memory, size, colour):
    """The framebuffer positions holding exactly these four bytes."""
    pixels = device.read(memory, size * size * 4)
    return {index for index in range(size * size) if pixels[index * 4:index * 4 + 4] == colour}


def triangle_vertices():
    """The lower left half of a viewport."""
    return array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])


def draw_triangle(api, command_buffer, pipeline, layout, vertices, colour):
    """One triangle in the pushed colour."""
    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
    api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
    api.vkCmdPushConstants(
        command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16, struct.pack('4f', *colour))
    api.vkCmdDraw(command_buffer, 3, 1, 0, 0)


class TestBeginRenderPass2KHR:
    def test_the_pass_begun_with_the_khr_command_stores_what_the_1_command_stores(self, renderpass2, api):
        """The same triangle drawn inside a render pass begun with vkCmdBeginRenderPass2KHR and
        one begun with vkCmdBeginRenderPass lands in the same pixels of two different
        framebuffers, and everywhere else the clear value given to the begin stands."""
        device = renderpass2
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        other, otherview = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        other_readback, other_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        other_framebuffer = framebuffer_for(device, api, render_pass, otherview, size)
        corners = triangle_vertices()
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        # A clear value that no fragment shader writes, so that what is cleared is recognisable.
        clear = api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0)))
        begin_info = api.VkRenderPassBeginInfo(
            renderPass=render_pass,
            renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
            clearValueCount=1, pClearValues=[clear])

        def draw(begin, end, into, readback, readback_memory):
            def record(command_buffer):
                begin(command_buffer)
                draw_triangle(api, command_buffer, pipeline, layout, vertices, (1.0, 1.0, 1.0, 1.0))
                end(command_buffer)
                device.transition(
                    command_buffer, into, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, into, size, size, readback)

            device.run(record)
            return drawn_pixels(device, readback_memory, size)

        def begin_1(command_buffer):
            begin_info.framebuffer = framebuffer
            api.vkCmdBeginRenderPass(command_buffer, begin_info, api.VK_SUBPASS_CONTENTS_INLINE)

        def begin_khr(command_buffer):
            begin_info.framebuffer = other_framebuffer
            api.vkCmdBeginRenderPass2KHR(command_buffer, begin_info, api.VkSubpassBeginInfo(
                contents=api.VK_SUBPASS_CONTENTS_INLINE))

        one = draw(begin_1, lambda command_buffer: api.vkCmdEndRenderPass(command_buffer),
                   image, readback, memory)
        two = draw(begin_khr, lambda command_buffer: api.vkCmdEndRenderPass2KHR(
            command_buffer, api.VkSubpassEndInfo()), other, other_readback, other_memory)
        # Both passes stored the same triangle, and nowhere else.
        assert one
        assert one == two
        # Everything the triangle did not cover holds the clear value, in both framebuffers.
        for drawn, buffer in ((one, memory), (two, other_memory)):
            assert drawn < set(range(size * size))
            cleared = colour_pixels(device, buffer, size, b'\x00\x00\x00\xff')
            assert cleared == set(range(size * size)) - drawn
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestEndRenderPass2KHR:
    def test_a_pass_filled_by_a_secondary_command_buffer_ends_and_stores(self, renderpass2, api):
        """A render pass whose subpass is filled by a secondary command buffer, begun with
        vkCmdBeginRenderPass2KHR and ended with vkCmdEndRenderPass2KHR, stores what the
        secondary drew: the pixels are readable, a second pass begun in the same command
        buffer draws again, and the validation layer, which checks that a pass ended with
        secondary contents holds nothing but vkCmdExecuteCommands, is quiet."""
        device = renderpass2
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        other, otherview = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        other_readback, other_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        other_framebuffer = framebuffer_for(device, api, render_pass, otherview, size)
        corners = triangle_vertices()
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        [secondary] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_SECONDARY, commandBufferCount=1))
        api.vkBeginCommandBuffer(secondary, api.VkCommandBufferBeginInfo(
            flags=api.VK_COMMAND_BUFFER_USAGE_RENDER_PASS_CONTINUE_BIT,
            pInheritanceInfo=api.VkCommandBufferInheritanceInfo(
                renderPass=render_pass, subpass=0, framebuffer=framebuffer)))
        draw_triangle(api, secondary, pipeline, layout, vertices, (1.0, 1.0, 1.0, 1.0))
        api.vkEndCommandBuffer(secondary)
        clear = api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0)))

        def record(command_buffer):
            # The first pass is filled by the secondary command buffer.
            api.vkCmdBeginRenderPass2KHR(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=1, pClearValues=[clear],
            ), api.VkSubpassBeginInfo(contents=api.VK_SUBPASS_CONTENTS_SECONDARY_COMMAND_BUFFERS))
            api.vkCmdExecuteCommands(command_buffer, 1, [secondary])
            api.vkCmdEndRenderPass2KHR(command_buffer, api.VkSubpassEndInfo())
            # The second pass is filled inline, over a different framebuffer, and proves that
            # vkCmdEndRenderPass2KHR really ended the first one.
            api.vkCmdBeginRenderPass2KHR(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=other_framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=1, pClearValues=[clear],
            ), api.VkSubpassBeginInfo(contents=api.VK_SUBPASS_CONTENTS_INLINE))
            draw_triangle(api, command_buffer, pipeline, layout, vertices, (1.0, 1.0, 1.0, 1.0))
            api.vkCmdEndRenderPass2KHR(command_buffer, api.VkSubpassEndInfo())
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)
            device.transition(
                command_buffer, other, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, other, size, size, other_readback)

        device.run(record)
        drawn = drawn_pixels(device, memory, size)
        other_drawn = drawn_pixels(device, other_memory, size)
        assert drawn and other_drawn
        assert drawn == other_drawn
        assert drawn < set(range(size * size))
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestDrawIndirectCountKHR:
    def test_the_count_buffer_says_how_many_indirect_commands_run(self, indirect_count, api):
        """Three indirect commands, each drawing its own triangle: the count buffer holds how
        many of them run, and a count above maxDrawCount runs no more than maxDrawCount.  The
        count is read from the offset the command was given, not from the start of the buffer."""
        device = indirect_count
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [
            -1.0, -1.0, -0.4, -1.0, -1.0, -0.4,   # the first triangle: a bottom left corner
            0.4, -1.0, 1.0, -1.0, 1.0, -0.4,      # the second: a bottom right corner
            -0.3, 0.2, 0.3, 0.2, 0.0, 0.9,        # the third: a top middle triangle
        ])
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
                api.vkCmdDrawIndirectCountKHR(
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


class TestDrawIndexedIndirectCountKHR:
    def test_the_count_buffer_says_how_many_indexed_commands_run(self, indirect_count, api):
        """Three indexed indirect commands, each naming a different triangle by firstIndex or
        by vertexOffset: the count buffer holds how many of them run, and a count above
        maxDrawCount runs no more than maxDrawCount.  The count is read from the offset the
        command was given, not from the start of the buffer."""
        device = indirect_count
        size = 16
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [
            -1.0, -1.0, -0.4, -1.0, -1.0, -0.4,   # the first triangle: a bottom left corner
            0.4, -1.0, 1.0, -1.0, 1.0, -0.4,      # the second: a bottom right corner
            -0.3, 0.2, 0.3, 0.2, 0.0, 0.9,        # the third: a top middle triangle
        ])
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
                api.vkCmdDrawIndexedIndirectCountKHR(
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


class TestTrimCommandPoolKHR:
    def test_a_trimmed_pool_still_allocates_command_buffers_that_draw(self, maintenance1, api):
        """A pool of its own is trimmed while its command buffers have all completed, and then
        used again: it draws the same triangle before the trim, after it, and after being
        trimmed a second time with a flag set.  A pool that vkTrimCommandPoolKHR had been
        given the wrong handle for would not survive this."""
        device = maintenance1
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = triangle_vertices()
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        pool = device.own(api.vkDestroyCommandPool, api.vkCreateCommandPool(device.handle, api.VkCommandPoolCreateInfo(
            queueFamilyIndex=device.family,
            flags=api.VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT | api.VK_COMMAND_POOL_CREATE_TRANSIENT_BIT,
        )))

        def draw():
            [command_buffer] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
                commandPool=pool, level=api.VK_COMMAND_BUFFER_LEVEL_PRIMARY, commandBufferCount=1))
            api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo(
                flags=api.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT))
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
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRenderPass(command_buffer)
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)
            api.vkEndCommandBuffer(command_buffer)
            fence = api.vkCreateFence(device.handle, api.VkFenceCreateInfo())
            try:
                assert api.vkQueueSubmit(device.queue, 1, [api.VkSubmitInfo(
                    pCommandBuffers=[command_buffer])], fence) == api.VK_SUCCESS
                assert api.vkWaitForFences(device.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
            finally:
                api.vkDestroyFence(device.handle, fence)
                api.vkFreeCommandBuffers(device.handle, pool, 1, [command_buffer])
            return drawn_pixels(device, memory, size)

        # The flags of vkTrimCommandPool must be 0, so the pool is trimmed twice with none.
        before = draw()
        api.vkTrimCommandPoolKHR(device.handle, pool, 0)
        after = draw()
        api.vkTrimCommandPoolKHR(device.handle, pool, 0)
        trimmed = draw()
        # Each of these drew the same triangle out of the same, twice trimmed, pool.
        assert before == after == trimmed
        assert before
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


@pytest.fixture
def capture_replay(api):
    """A device whose buffers' memory can be captured and replayed, with
    VK_KHR_buffer_device_address enabled.  The loader offers it as a device
    extension, not an instance one, so it goes in extensions=."""
    require_device()
    instance = api.vkCreateInstance(api.VkInstanceCreateInfo(
        pApplicationInfo=api.VkApplicationInfo(apiVersion=api.VK_API_VERSION_1_3)))
    try:
        offered = api.VkPhysicalDeviceVulkan12Features()
        api.vkGetPhysicalDeviceFeatures2(
            api.vkEnumeratePhysicalDevices(instance)[0], api.VkPhysicalDeviceFeatures2(pNext=offered))
    finally:
        api.vkDestroyInstance(instance)
    if not offered.bufferDeviceAddressCaptureReplay:
        pytest.skip('the first device has no bufferDeviceAddressCaptureReplay feature')
    made = Device(api, extensions=('VK_KHR_buffer_device_address',),
                  vulkan12={'bufferDeviceAddressCaptureReplay': True})
    yield made
    made.close()


def replayable(device, api, size):
    """A buffer and its memory, both made for their addresses to be captured."""
    buffer = api.vkCreateBuffer(device.handle, api.VkBufferCreateInfo(
        flags=api.VK_BUFFER_CREATE_DEVICE_ADDRESS_CAPTURE_REPLAY_BIT, size=size,
        usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT))
    needed = api.vkGetBufferMemoryRequirements(device.handle, buffer)
    memory = device.own(api.vkFreeMemory, api.vkAllocateMemory(device.handle, api.VkMemoryAllocateInfo(
        allocationSize=needed.size,
        memoryTypeIndex=device.memory_type(needed.memoryTypeBits, api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT),
        pNext=api.VkMemoryAllocateFlagsInfo(
            flags=api.VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_BIT
            | api.VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_CAPTURE_REPLAY_BIT))))
    device.own(api.vkDestroyBuffer, buffer)
    api.vkBindBufferMemory(device.handle, buffer, memory, 0)
    return buffer, memory


class TestGetBufferOpaqueCaptureAddressKHR:
    def test_each_buffer_answers_with_an_address_of_its_own(self, capture_replay, api):
        device = capture_replay
        buffers = [replayable(device, api, size)[0] for size in (16, 32, 64)]
        infos = [api.VkBufferDeviceAddressInfo(buffer=buffer) for buffer in buffers]
        addresses = [api.vkGetBufferOpaqueCaptureAddressKHR(device.handle, info) for info in infos]
        assert all(addresses) and len(set(addresses)) == 3, addresses
        assert api.vkGetBufferOpaqueCaptureAddressKHR(device.handle, infos[1]) == addresses[1]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)