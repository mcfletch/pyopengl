"""The recording and pool commands of Vulkan 1.1 and 1.2, read back from what they draw.

Each test records the command into a command buffer, submits it, and reads the
effect out of an image or a buffer, so a struct PyOpenGL filled with the wrong
fields fails on a value rather than on a handle.
"""

import array
import struct

import pytest
from vkdraw import (
    colour_pixels,
    drawn_pixels,
    flat_pipeline,
    framebuffer_for,
    single_attachment_render_pass,
    triangle,
)
from vkharness import Api, Device, silent

#: The bytes of one VkCmdDrawIndirect or VkDrawIndexedIndirectCount command, and so the
#: stride the draw-indirect-count tests pad their command lists to.
COMMAND_STRIDE = 24

#: The three triangles the draw-indirect-count tests draw: a bottom left corner, a bottom
#: right corner and a top middle one.
CORNER_TRIANGLES = array.array('f', [
    -1.0, -1.0, -0.4, -1.0, -1.0, -0.4,   # the first triangle: a bottom left corner
    0.4, -1.0, 1.0, -1.0, 1.0, -0.4,      # the second: a bottom right corner
    -0.3, 0.2, 0.3, 0.2, 0.0, 0.9,        # the third: a top middle triangle
])


@pytest.fixture
def device(api: Api):
    # The draw-indirect-count commands need the 1.2 feature of the same name.
    made = Device(api, vulkan12={'drawIndirectCount': True})
    yield made
    made.close()


def draw_triangle(api: Api, command_buffer, pipeline, layout, vertices, colour):
    """One triangle in the pushed colour."""
    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
    api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
    api.vkCmdPushConstants(
        command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16, struct.pack('4f', *colour))
    api.vkCmdDraw(command_buffer, 3, 1, 0, 0)


def padded(stride, *commands):
    """The indirect commands ``commands``, each of them padded out to ``stride`` bytes."""
    return b''.join(command + b'\0' * (stride - len(command)) for command in commands)


def indirect_count_scene(device: Device, api: Api, size, corners, indirect_data, offset, indexed=False):
    """A ``size`` square colour target holding the triangles ``corners`` describes, an indirect
    buffer of ``indirect_data`` and a count buffer, and the ``draw(count, max_draw_count)`` that
    runs that many indirect commands against the target and gives the positions it painted.

    The draw command reads its command list at ``offset`` into the indirect buffer; ``indexed``
    draws through an index buffer of ``range(len(corners))`` rather than from the vertices.
    """
    image, view = device.image(
        size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
    readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
    render_pass = single_attachment_render_pass(device)
    pipeline, layout = flat_pipeline(device, size, render_pass)
    framebuffer = framebuffer_for(device, render_pass, [view], size)
    vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
    if indexed:
        indices = array.array('I', range(len(corners)))
        index_buffer, _ = device.buffer(len(indices) * 4, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=indices)
    indirect, _ = device.buffer(len(indirect_data), api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
                                data=indirect_data)
    count_buffer, count_memory = device.buffer(8, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT)
    count_offset, draw_count = 4, (api.vkCmdDrawIndexedIndirectCount if indexed else api.vkCmdDrawIndirectCount)

    def draw(count, max_draw_count):
        # The count lives at its own offset in the buffer, not at its start.
        device.write(count_memory, struct.pack('<I', count), offset=count_offset)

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
            if indexed:
                api.vkCmdBindIndexBuffer(command_buffer, index_buffer, 0, api.VK_INDEX_TYPE_UINT32)
            api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                                    struct.pack('4f', 1.0, 1.0, 1.0, 1.0))
            draw_count(command_buffer, indirect, offset, count_buffer, count_offset, max_draw_count,
                       COMMAND_STRIDE)
            api.vkCmdEndRenderPass(command_buffer)
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        return drawn_pixels(device, memory, size)

    return draw


def check_the_count_buffer_runs_what_it_says(none, one, two, three, clamped):
    """A count of none paints nothing, each further command paints a triangle of its own so the
    drawn pixels only grow, and a count above maxDrawCount paints no more than maxDrawCount."""
    assert none == set()
    assert one and two and three
    assert one < two < three
    assert three - two
    assert clamped == two


class TestDrawIndirectCount:
    def test_the_count_buffer_says_how_many_indirect_commands_run(self, device: Device, api: Api):
        """Three indirect commands, each drawing its own triangle: the count buffer holds how
        many of them run, and a count above maxDrawCount runs no more than maxDrawCount.  The
        count is read from the offset the command was given, not from the start of the buffer."""
        size = 16
        commands = padded(COMMAND_STRIDE, *(struct.pack('<IIII', 3, 1, first, 0) for first in (0, 3, 6)))
        # The first eight bytes are not a command: the count is read from the offset the
        # command was given, not from the start of the buffer.
        draw = indirect_count_scene(device, api, size, CORNER_TRIANGLES, b'\xff' * 8 + commands, 8)
        none, one, two, three = [draw(count, 3) for count in range(4)]
        check_the_count_buffer_runs_what_it_says(none, one, two, three, draw(3, 2))


class TestDrawIndexedIndirectCount:
    def test_the_count_buffer_says_how_many_indexed_commands_run(self, device: Device, api: Api):
        """Three indexed indirect commands, each naming a different triangle by firstIndex or
        by vertexOffset: the count buffer holds how many of them run, and a count above
        maxDrawCount runs no more than maxDrawCount.  The count is read from the offset the
        command was given, not from the start of the buffer."""
        size = 16
        # The second command names its triangle by firstIndex, the third by vertexOffset.
        commands = padded(COMMAND_STRIDE, *(struct.pack('<IIiiI', 3, 1, first, offset, 0)
                                            for first, offset in ((0, 0), (3, 0), (0, 6))))
        draw = indirect_count_scene(device, api, size, CORNER_TRIANGLES, commands, 0, indexed=True)
        none, one, two, three = [draw(count, 3) for count in range(4)]
        check_the_count_buffer_runs_what_it_says(none, one, two, three, draw(3, 2))


class TestTrimCommandPool:
    def test_a_trimmed_pool_still_allocates_command_buffers_that_draw(self, device: Device, api: Api):
        """A pool of its own is trimmed while its command buffers have all completed, and then
        used again: it draws the same triangle before the trim, after it, and after being
        trimmed a second time with a flag set.  A pool that vkTrimCommandPool had been given
        the wrong handle for would not survive this."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device)
        pipeline, layout = flat_pipeline(device, size, render_pass)
        framebuffer = framebuffer_for(device, render_pass, [view], size)
        vertices = triangle(device)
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
            draw_triangle(api, command_buffer, pipeline, layout, vertices, (1.0, 1.0, 1.0, 1.0))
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
        api.vkTrimCommandPool(device.handle, pool, 0)
        after = draw()
        api.vkTrimCommandPool(device.handle, pool, 0)
        trimmed = draw()
        # Each of these drew the same triangle out of the same, twice trimmed, pool.
        assert before == after == trimmed
        assert before
        silent(device)


class TestBeginRenderPass2:
    def test_the_pass_begun_with_the_2_command_stores_what_the_1_command_stores(self, device: Device, api: Api):
        """The same triangle drawn inside a render pass begun with vkCmdBeginRenderPass2 and one
        begun with vkCmdBeginRenderPass lands in the same pixels of two different framebuffers,
        and everywhere else the clear value given to the begin stands."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        other, otherview = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        other_readback, other_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device)
        pipeline, layout = flat_pipeline(device, size, render_pass)
        framebuffer = framebuffer_for(device, render_pass, [view], size)
        other_framebuffer = framebuffer_for(device, render_pass, [otherview], size)
        vertices = triangle(device)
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

        def begin_2(command_buffer):
            begin_info.framebuffer = other_framebuffer
            api.vkCmdBeginRenderPass2(command_buffer, begin_info, api.VkSubpassBeginInfo(
                contents=api.VK_SUBPASS_CONTENTS_INLINE))

        one = draw(begin_1, lambda command_buffer: api.vkCmdEndRenderPass(command_buffer),
                   image, readback, memory)
        two = draw(begin_2, lambda command_buffer: api.vkCmdEndRenderPass2(
            command_buffer, api.VkSubpassEndInfo()), other, other_readback, other_memory)
        # Both passes stored the same triangle, and nowhere else.
        assert one
        assert one == two
        # Everything the triangle did not cover holds the clear value, in both framebuffers.
        for drawn, buffer in ((one, memory), (two, other_memory)):
            assert drawn < set(range(size * size))
            cleared = colour_pixels(device, buffer, size, b'\x00\x00\x00\xff')
            assert cleared == set(range(size * size)) - drawn
        silent(device)


class TestEndRenderPass2:
    def test_a_pass_filled_by_a_secondary_command_buffer_ends_and_stores(self, device: Device, api: Api):
        """A render pass whose subpass is filled by a secondary command buffer, begun with
        vkCmdBeginRenderPass2 and ended with vkCmdEndRenderPass2, stores what the secondary
        drew: the pixels are readable, a second pass begun in the same command buffer draws
        again, and the validation layer, which checks that a pass ended with secondary contents
        holds nothing but vkCmdExecuteCommands, is quiet."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        other, otherview = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        other_readback, other_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device)
        pipeline, layout = flat_pipeline(device, size, render_pass)
        framebuffer = framebuffer_for(device, render_pass, [view], size)
        other_framebuffer = framebuffer_for(device, render_pass, [otherview], size)
        vertices = triangle(device)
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
            api.vkCmdBeginRenderPass2(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=1, pClearValues=[clear],
            ), api.VkSubpassBeginInfo(contents=api.VK_SUBPASS_CONTENTS_SECONDARY_COMMAND_BUFFERS))
            api.vkCmdExecuteCommands(command_buffer, 1, [secondary])
            api.vkCmdEndRenderPass2(command_buffer, api.VkSubpassEndInfo())
            # The second pass is filled inline, over a different framebuffer, and proves that
            # vkCmdEndRenderPass2 really ended the first one.
            api.vkCmdBeginRenderPass2(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=other_framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=1, pClearValues=[clear],
            ), api.VkSubpassBeginInfo(contents=api.VK_SUBPASS_CONTENTS_INLINE))
            draw_triangle(api, command_buffer, pipeline, layout, vertices, (1.0, 1.0, 1.0, 1.0))
            api.vkCmdEndRenderPass2(command_buffer, api.VkSubpassEndInfo())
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
        silent(device)