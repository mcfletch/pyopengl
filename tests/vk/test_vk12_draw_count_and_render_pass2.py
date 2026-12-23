"""The recording and pool commands of Vulkan 1.1 and 1.2, read back from what they draw.

Each test records the command into a command buffer, submits it, and reads the
effect out of an image or a buffer, so a struct PyOpenGL filled with the wrong
fields fails on a value rather than on a handle.
"""

from __future__ import annotations

import array
import struct

import pytest
from vkdraw import Scene, TRIANGLE_VERTICES, colour_pixels, draw_triangle, drawn_pixels
from vkharness import Api, Device, silent

#: The bytes of one VkCmdDrawIndirect or VkDrawIndexedIndirectCount command, and so the
#: stride the draw-indirect-count tests pad their command lists to.
COMMAND_STRIDE = 24

#: Where the draw-indirect-count tests keep the count in their count buffer: eight bytes
#: into it, so that a count read from the start of the buffer is not the one given.
COUNT_OFFSET = 4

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


def padded(stride, *commands):
    """The indirect commands ``commands``, each of them padded out to ``stride`` bytes."""
    return b''.join(command + b'\0' * (stride - len(command)) for command in commands)


def indirect_count_scene(device: Device, api: Api, size, corners, indirect_data, offset, indexed=False):
    """The ``draw(count, max_draw_count)`` that runs that many indirect commands against a
    ``size`` square image of the triangles ``corners`` describes, and gives the positions
    they painted.

    The draw command reads its command list at ``offset`` into an indirect buffer holding
    ``indirect_data``, and the count from ``COUNT_OFFSET`` of a count buffer of its own;
    ``indexed`` draws through an index buffer of ``range(len(corners))`` rather than from
    the vertices.
    """
    scene = Scene(device, api, size, corners,
                  indices=array.array('I', range(len(corners))) if indexed else None)
    indirect, _ = device.buffer(len(indirect_data), api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
                                data=indirect_data)
    count_buffer, count_memory = device.buffer(8, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT)
    draw_count = api.vkCmdDrawIndexedIndirectCount if indexed else api.vkCmdDrawIndirectCount

    def draw(count, max_draw_count):
        device.write(count_memory, struct.pack('<I', count), offset=COUNT_OFFSET)

        def contents(command_buffer):
            if indexed:
                api.vkCmdBindIndexBuffer(command_buffer, scene.index_buffer, 0, api.VK_INDEX_TYPE_UINT32)
            draw_count(command_buffer, indirect, offset, count_buffer, COUNT_OFFSET, max_draw_count,
                       COMMAND_STRIDE)

        scene.record(contents=contents)
        return drawn_pixels(device, scene.memory, size)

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
        # Eight bytes of not-a-command come first, so that the count at COUNT_OFFSET is not
        # the first word of the command list.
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
        scene = Scene(device, api, size, corners=TRIANGLE_VERTICES)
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
                renderPass=scene.render_pass, framebuffer=scene.framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=1,
                pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                    float32=(0.0, 0.0, 0.0, 0.0)))],
            ), api.VK_SUBPASS_CONTENTS_INLINE)
            draw_triangle(api, command_buffer, scene.pipeline, scene.layout, scene.vertices,
                          (1.0, 1.0, 1.0, 1.0))
            api.vkCmdEndRenderPass(command_buffer)
            device.transition(
                command_buffer, scene.image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, scene.image, size, size, scene.readback)
            api.vkEndCommandBuffer(command_buffer)
            fence = api.vkCreateFence(device.handle, api.VkFenceCreateInfo())
            try:
                assert api.vkQueueSubmit(device.queue, 1, [api.VkSubmitInfo(
                    pCommandBuffers=[command_buffer])], fence) == api.VK_SUCCESS
                assert api.vkWaitForFences(device.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
            finally:
                api.vkDestroyFence(device.handle, fence)
                api.vkFreeCommandBuffers(device.handle, pool, 1, [command_buffer])
            return drawn_pixels(device, scene.memory, size)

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
        scene = Scene(device, api, size, corners=TRIANGLE_VERTICES)
        other = Scene(device, api, size, corners=TRIANGLE_VERTICES)
        # A clear value that no fragment shader writes, so that what is cleared is recognisable.
        clear = api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0)))
        begin_info = api.VkRenderPassBeginInfo(
            renderPass=scene.render_pass,
            renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
            clearValueCount=1, pClearValues=[clear])

        def draw(scene, begin, end):
            def record(command_buffer):
                begin(command_buffer)
                draw_triangle(api, command_buffer, scene.pipeline, scene.layout, scene.vertices,
                              (1.0, 1.0, 1.0, 1.0))
                end(command_buffer)
                device.transition(
                    command_buffer, scene.image, api.VK_IMAGE_LAYOUT_GENERAL,
                    api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, scene.image, size, size, scene.readback)

            device.run(record)
            return drawn_pixels(device, scene.memory, size)

        def begin_1(command_buffer):
            begin_info.framebuffer = scene.framebuffer
            api.vkCmdBeginRenderPass(command_buffer, begin_info, api.VK_SUBPASS_CONTENTS_INLINE)

        def begin_2(command_buffer):
            begin_info.renderPass = other.render_pass
            begin_info.framebuffer = other.framebuffer
            api.vkCmdBeginRenderPass2(command_buffer, begin_info, api.VkSubpassBeginInfo(
                contents=api.VK_SUBPASS_CONTENTS_INLINE))

        one = draw(scene, begin_1, lambda command_buffer: api.vkCmdEndRenderPass(command_buffer))
        two = draw(other, begin_2, lambda command_buffer: api.vkCmdEndRenderPass2(
            command_buffer, api.VkSubpassEndInfo()))
        # Both passes stored the same triangle, and nowhere else.
        assert one
        assert one == two
        # Everything the triangle did not cover holds the clear value, in both framebuffers.
        for drawn, memory in ((one, scene.memory), (two, other.memory)):
            assert drawn < set(range(size * size))
            cleared = colour_pixels(device, memory, size, b'\x00\x00\x00\xff')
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
        scene = Scene(device, api, size, corners=TRIANGLE_VERTICES)
        other = Scene(device, api, size, corners=TRIANGLE_VERTICES)
        render_pass = scene.render_pass
        [secondary] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_SECONDARY, commandBufferCount=1))
        api.vkBeginCommandBuffer(secondary, api.VkCommandBufferBeginInfo(
            flags=api.VK_COMMAND_BUFFER_USAGE_RENDER_PASS_CONTINUE_BIT,
            pInheritanceInfo=api.VkCommandBufferInheritanceInfo(
                renderPass=render_pass, subpass=0, framebuffer=scene.framebuffer)))
        draw_triangle(api, secondary, scene.pipeline, scene.layout, scene.vertices, (1.0, 1.0, 1.0, 1.0))
        api.vkEndCommandBuffer(secondary)
        clear = api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0)))

        def record(command_buffer):
            # The first pass is filled by the secondary command buffer.
            api.vkCmdBeginRenderPass2(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=scene.framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=1, pClearValues=[clear],
            ), api.VkSubpassBeginInfo(contents=api.VK_SUBPASS_CONTENTS_SECONDARY_COMMAND_BUFFERS))
            api.vkCmdExecuteCommands(command_buffer, 1, [secondary])
            api.vkCmdEndRenderPass2(command_buffer, api.VkSubpassEndInfo())
            # The second pass is filled inline, over a different framebuffer, and proves that
            # vkCmdEndRenderPass2 really ended the first one.
            api.vkCmdBeginRenderPass2(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=other.render_pass, framebuffer=other.framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=1, pClearValues=[clear],
            ), api.VkSubpassBeginInfo(contents=api.VK_SUBPASS_CONTENTS_INLINE))
            draw_triangle(api, command_buffer, other.pipeline, other.layout, other.vertices,
                          (1.0, 1.0, 1.0, 1.0))
            api.vkCmdEndRenderPass2(command_buffer, api.VkSubpassEndInfo())
            device.transition(
                command_buffer, scene.image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, scene.image, size, size, scene.readback)
            device.transition(
                command_buffer, other.image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, other.image, size, size, other.readback)

        device.run(record)
        drawn = drawn_pixels(device, scene.memory, size)
        other_drawn = drawn_pixels(device, other.memory, size)
        assert drawn and other_drawn
        assert drawn == other_drawn
        assert drawn < set(range(size * size))
        silent(device)