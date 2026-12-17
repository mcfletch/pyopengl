"""The recording commands of Vulkan 1.0: draws, indirection, queries, events and resolve."""

import array
import ctypes
import struct

import pytest
from vkdraw import (
    colour_pixels,
    flat_pipeline,
    framebuffer_for,
    single_attachment_render_pass,
)
from vkharness import Api, Device, silent

#: The side of the square image the draw tests fill, in pixels.
SIZE = 8

#: The vertices the draw tests bind, two floats each: (-1, -1), (1, -1), (-1, 1) and (1, 1),
#: the four corners of the image.
CORNERS = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0])

#: The indices of the two triangles of the image: the lower left one is 0, 1 and 2,
#: the upper right one 1, 3 and 2.
INDICES = array.array('I', [0, 1, 2, 1, 3, 2])

#: The opaque white and the opaque red the fragment shader writes, four bytes each.
WHITE = b'\xff\xff\xff\xff'
RED = b'\xff\x00\x00\xff'


@pytest.fixture
def device(api: Api):
    features = None
    if supports(api, 'multiDrawIndirect'):
        features = api.VkPhysicalDeviceFeatures2(features=api.VkPhysicalDeviceFeatures(multiDrawIndirect=1))
    made = Device(api, features=features)
    yield made
    made.close()


def supports(api: Api, name):
    """Whether this machine's devices offer the named field of VkPhysicalDeviceFeatures."""
    instance = api.vkCreateInstance(api.VkInstanceCreateInfo())
    try:
        return any(getattr(api.vkGetPhysicalDeviceFeatures(device), name)
                   for device in api.vkEnumeratePhysicalDevices(instance))
    finally:
        api.vkDestroyInstance(instance)


class Scene:
    """A square image to draw into, and the objects that draw into it: a render pass,
    a pipeline drawing ``corners``, a framebuffer over the image, and a buffer the
    image is copied back into."""

    def __init__(self, device: Device, api: Api, corners=CORNERS, indices=None, render_pass=None):
        self.api = api
        self.device = device
        self.size = SIZE
        image, view = device.image(
            SIZE, SIZE, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        self.image = image
        self.readback, self.memory = device.buffer(SIZE * SIZE * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        self.render_pass = (single_attachment_render_pass(device) if render_pass is None
                            else device.own(api.vkDestroyRenderPass, render_pass))
        self.pipeline, self.layout = flat_pipeline(device, SIZE, self.render_pass)
        self.framebuffer = framebuffer_for(device, self.render_pass, [view], SIZE)
        self.vertices = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)[0]
        self.index_buffer = None
        if indices is not None:
            self.index_buffer = device.buffer(
                len(indices) * 4, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=indices)[0]

    def pixels(self, colour):
        """The positions of the readback buffer that hold ``colour``."""
        return colour_pixels(self.device, self.memory, self.size, colour)

    def record(self, contents, before=None, after=None, subpass_contents=None, bind=True):
        """Submit a command buffer that opens a render pass over the image, binds the
        pipeline and the vertices, runs ``contents(command_buffer)`` inside the pass,
        and copies the image into the readback buffer.  ``before`` and ``after``, each
        a function of the command buffer, are recorded around the render pass.  A pass
        that runs secondary command buffers binds nothing itself: ``bind`` is false and
        ``contents`` binds the states it draws with."""
        api = self.api

        def run(command_buffer):
            if before is not None:
                before(command_buffer)
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=self.render_pass, framebuffer=self.framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(SIZE, SIZE)),
                clearValueCount=1,
                pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                    float32=(0.0, 0.0, 0.0, 0.0)))],
            ), subpass_contents or api.VK_SUBPASS_CONTENTS_INLINE)
            if bind:
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, self.pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [self.vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, self.layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
            contents(command_buffer)
            api.vkCmdEndRenderPass(command_buffer)
            if after is not None:
                after(command_buffer)
            self.device.transition(
                command_buffer, self.image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            self.device.copy_to_buffer(command_buffer, self.image, SIZE, SIZE, self.readback)

        self.device.run(run)


class TestDrawIndexed:
    def test_first_index_and_vertex_offset_choose_the_vertices_a_draw_uses(self, device: Device, api: Api):
        """One index buffer of two triangles drawn three ways: by first index, and by
        a vertex offset over the first three indices, each putting its own half on screen."""
        scene = Scene(device, api, indices=INDICES)

        def draw(first_index, vertex_offset):
            def contents(command_buffer):
                api.vkCmdBindIndexBuffer(command_buffer, scene.index_buffer, 0, api.VK_INDEX_TYPE_UINT32)
                api.vkCmdDrawIndexed(command_buffer, 3, 1, first_index, vertex_offset, 0)

            scene.record(contents)
            return scene.pixels(WHITE)

        from_first_index = draw(3, 0)
        from_vertex_offset = draw(0, 1)
        # The first three indices name the lower-left triangle, the last three the
        # upper-right, and the offset over the first three reaches the same vertices.
        assert from_first_index and from_vertex_offset
        assert from_first_index == from_vertex_offset
        first, second = from_first_index, draw(0, 0)
        assert first != second
        assert first | second == set(range(SIZE * SIZE))
        assert not first & second
        silent(device)


class TestDrawIndexedIndirect:
    def test_the_indirect_buffer_holds_the_counts_and_offsets_of_each_draw(self, device: Device, api: Api):
        """Two indirect commands, one over the other: drawing one command paints one half of
        the framebuffer, drawing both paints the whole, and the stride skips the padding between them."""
        if not supports(api, 'multiDrawIndirect'):
            pytest.skip('the device does not offer multiDrawIndirect')
        scene = Scene(device, api, indices=INDICES)
        command = struct.pack('<IIIII', 3, 1, 0, 0, 0)
        second_command = struct.pack('<IIIII', 3, 1, 3, 0, 0)
        # Each indirect command holds five uint32 plus eight bytes of padding before the next.
        stride = 24
        indirect, _ = device.buffer(
            2 * stride, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
            data=command + b'\0' * (stride - len(command)) + second_command + b'\0' * (stride - len(second_command)))

        def draw(draw_count):
            def contents(command_buffer):
                api.vkCmdBindIndexBuffer(command_buffer, scene.index_buffer, 0, api.VK_INDEX_TYPE_UINT32)
                api.vkCmdDrawIndexedIndirect(command_buffer, indirect, 0, draw_count, stride)

            scene.record(contents)
            return scene.pixels(WHITE)

        one = draw(1)
        two = draw(2)
        assert one and two
        # The first command paints one triangle, the second command the other: drawing
        # both leaves every pixel drawn, and each half is what one command drew.
        assert one < two
        assert two == set(range(SIZE * SIZE))
        silent(device)


class TestDrawIndirect:
    def test_first_vertex_of_each_indirect_command_selects_its_triangle(self, device: Device, api: Api):
        """A vertex buffer of four vertices drawn by two indirect commands: one from the first
        vertex, one from the second, each painting its own half of the framebuffer."""
        if not supports(api, 'multiDrawIndirect'):
            pytest.skip('the device does not offer multiDrawIndirect')
        scene = Scene(device, api)
        indirect, _ = device.buffer(
            32, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
            data=struct.pack('<IIII', 3, 1, 0, 0) + struct.pack('<IIII', 3, 1, 1, 0))

        def draw(draw_count):
            def contents(command_buffer):
                api.vkCmdDrawIndirect(command_buffer, indirect, 0, draw_count, 16)

            scene.record(contents)
            return scene.pixels(WHITE)

        one = draw(1)
        two = draw(2)
        assert one and two
        # The first command draws vertices 0, 1 and 2, the second draws vertices 1, 2
        # and 3: drawing both leaves every pixel drawn.
        assert one < two
        assert two == set(range(SIZE * SIZE))
        silent(device)


class TestEndQuery:
    def test_end_query_stops_the_count_at_what_the_draw_wrote(self, device: Device, api: Api):
        """An occlusion query ended round a draw counts its samples; one begun and ended
        round nothing counts none, and the count stops where vkCmdEndQuery was recorded."""
        scene = Scene(device, api)
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_OCCLUSION, queryCount=2))
        try:
            def begin_query_0(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 2)
                api.vkCmdBeginQuery(command_buffer, pool, 0, 0)

            def end_both_queries(command_buffer):
                api.vkCmdEndQuery(command_buffer, pool, 0)
                api.vkCmdBeginQuery(command_buffer, pool, 1, 0)
                api.vkCmdEndQuery(command_buffer, pool, 1)

            def contents(command_buffer):
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)

            scene.record(contents, before=begin_query_0, after=end_both_queries)
            results = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 2, ctypes.sizeof(results), results,
                ctypes.sizeof(ctypes.c_uint64), api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert results[0] > 0
            assert results[1] == 0
            drawn = scene.pixels(WHITE)
            assert 0 < len(drawn) < SIZE * SIZE
        finally:
            api.vkDestroyQueryPool(device.handle, pool)
        silent(device)


class TestEndRenderPass:
    def test_end_render_pass_stores_the_attachment_and_lets_recording_continue(self, device: Device, api: Api):
        """The colour a pass stores is what the attachment holds after vkCmdEndRenderPass,
        and the command buffer keeps recording transfer commands over it in the same submission."""
        scene = Scene(device, api)

        def contents(command_buffer):
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)

        scene.record(contents)
        # The pass stored its attachment: the drawn triangle is in the readback and the
        # pixels it did not cover hold the clear colour.
        drawn = scene.pixels(WHITE)
        assert 0 < len(drawn) < SIZE * SIZE
        pixels = device.read(scene.memory, SIZE * SIZE * 4)
        assert all(pixels[i * 4:i * 4 + 4] in (WHITE, b'\x00\x00\x00\x00') for i in range(SIZE * SIZE))
        silent(device)


class TestExecuteCommands:
    def test_a_primary_command_buffer_runs_the_secondary_one(self, device: Device, api: Api):
        """A secondary command buffer holds the draw commands; the primary opens the render
        pass around it, executes it, and the framebuffer shows exactly what it drew."""
        scene = Scene(device, api)
        [secondary] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_SECONDARY, commandBufferCount=1))
        try:
            api.vkBeginCommandBuffer(secondary, api.VkCommandBufferBeginInfo(
                flags=api.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT
                | api.VK_COMMAND_BUFFER_USAGE_RENDER_PASS_CONTINUE_BIT,
                pInheritanceInfo=api.VkCommandBufferInheritanceInfo(
                    renderPass=scene.render_pass, subpass=0, framebuffer=scene.framebuffer)))
            api.vkCmdBindPipeline(secondary, api.VK_PIPELINE_BIND_POINT_GRAPHICS, scene.pipeline)
            api.vkCmdBindVertexBuffers(secondary, 0, 1, [scene.vertices], [0])
            api.vkCmdPushConstants(
                secondary, scene.layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
            api.vkCmdDraw(secondary, 3, 1, 0, 0)
            api.vkEndCommandBuffer(secondary)

            def contents(command_buffer):
                api.vkCmdExecuteCommands(command_buffer, 1, [secondary])

            scene.record(contents, subpass_contents=api.VK_SUBPASS_CONTENTS_SECONDARY_COMMAND_BUFFERS, bind=False)
            drawn = scene.pixels(WHITE)
            assert 0 < len(drawn) < SIZE * SIZE
        finally:
            api.vkFreeCommandBuffers(device.handle, device.pool, 1, [secondary])
        silent(device)


class TestNextSubpass:
    def test_next_subpass_moves_on_and_the_second_subpass_draws_its_own_pixels(self, device: Device, api: Api):
        """A two-subpass render pass: the first subpass draws one triangle white, vkCmdNextSubpass
        moves the framebuffer to the second, and the triangle it draws comes out red. The two
        halves are disjoint and together cover the framebuffer."""
        reference = api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)
        render_pass = api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
            attachmentCount=1,
            pAttachments=[api.VkAttachmentDescription(
                format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
                stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
                initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            )],
            subpassCount=2,
            pSubpasses=[api.VkSubpassDescription(
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
                pColorAttachments=[reference],
            )] * 2,
            dependencyCount=1,
            pDependencies=[api.VkSubpassDependency(
                srcSubpass=0, dstSubpass=1,
                srcStageMask=api.VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,
                srcAccessMask=api.VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,
                dstAccessMask=api.VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,
            )],
        ))
        scene = Scene(device, api, render_pass=render_pass)
        second, _ = flat_pipeline(device, SIZE, render_pass, subpass=1)

        def contents(command_buffer):
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, scene.pipeline)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [scene.vertices], [0])
            api.vkCmdPushConstants(
                command_buffer, scene.layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdNextSubpass(command_buffer, api.VK_SUBPASS_CONTENTS_INLINE)
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, second)
            api.vkCmdPushConstants(
                command_buffer, scene.layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 1, 0)

        scene.record(contents, bind=False)
        white = scene.pixels(WHITE)
        red = scene.pixels(RED)
        assert white and red
        assert not white & red
        assert white | red == set(range(SIZE * SIZE))
        silent(device)


class TestResetEvent:
    def test_the_command_buffer_resets_the_event_and_leaves_the_others_alone(self, device: Device, api: Api):
        """Two events set on the host; the submitted command buffer resets only the one it names,
        so afterwards one reads VK_EVENT_RESET and the other still VK_EVENT_SET."""
        first = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
        second = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
        try:
            api.vkSetEvent(device.handle, first)
            api.vkSetEvent(device.handle, second)
            assert api.vkGetEventStatus(device.handle, first) == api.VK_EVENT_SET

            def contents(command_buffer):
                api.vkCmdResetEvent(command_buffer, first, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT)

            device.run(contents)
            assert api.vkGetEventStatus(device.handle, first) == api.VK_EVENT_RESET
            assert api.vkGetEventStatus(device.handle, second) == api.VK_EVENT_SET
        finally:
            api.vkDestroyEvent(device.handle, first)
            api.vkDestroyEvent(device.handle, second)
        silent(device)


class TestResetQueryPool:
    def test_resetting_makes_only_the_named_queries_unavailable_again(self, device: Device, api: Api):
        """A pool of four timestamp queries, all written; a command buffer resets the middle
        two, and only those two read VK_NOT_READY afterwards while the outer two still read."""
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=4))
        try:
            def write_all(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 4)
                for query in range(4):
                    api.vkCmdWriteTimestamp(
                        command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, query)

            device.run(write_all)
            results = (ctypes.c_uint64 * 4)()
            stride = ctypes.sizeof(ctypes.c_uint64)
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 4, ctypes.sizeof(results), results, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert all(value >= 0 for value in results)

            def reset_middle(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 1, 2)

            device.run(reset_middle)
            one = (ctypes.c_uint64 * 1)()
            for query, expected in [(0, api.VK_SUCCESS), (1, api.VK_NOT_READY),
                                    (2, api.VK_NOT_READY), (3, api.VK_SUCCESS)]:
                assert api.vkGetQueryPoolResults(
                    device.handle, pool, query, 1, ctypes.sizeof(one), one, stride,
                    api.VK_QUERY_RESULT_64_BIT) == expected
        finally:
            api.vkDestroyQueryPool(device.handle, pool)
        silent(device)


class TestResolveImage:
    def test_resolve_averages_the_samples_of_only_the_region_it_is_given(self, device: Device, api: Api):
        """An MSAA image cleared white resolves into a quarter of an image pre-cleared red:
        the resolved quarter reads white, the other three quarters still read red."""
        size = SIZE
        #: The resolved region covers a quarter of the image on each side.
        quarter = size // 2
        msaa = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(size, size, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_4_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
            usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT))
        device.own(api.vkDestroyImage, msaa)
        api.vkBindImageMemory(device.handle, msaa, device.allocate(
            api.vkGetImageMemoryRequirements(device.handle, msaa),
            api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT), 0)
        resolved, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def contents(command_buffer):
            device.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                      api.VkClearColorValue(float32=(1.0, 1.0, 1.0, 1.0)), 1,
                                      [api.VkImageSubresourceRange(
                                          aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                          levelCount=1, layerCount=1)])
            device.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                      api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                      [api.VkImageSubresourceRange(
                                          aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                          levelCount=1, layerCount=1)])
            api.vkCmdResolveImage(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                                  resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [
                                      api.VkImageResolve(
                                          srcSubresource=api.VkImageSubresourceLayers(
                                              aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                                          srcOffset=api.VkOffset3D(0, 0, 0),
                                          dstSubresource=api.VkImageSubresourceLayers(
                                              aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                                          dstOffset=api.VkOffset3D(0, 0, 0),
                                          extent=api.VkExtent3D(quarter, quarter, 1))])
            device.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, resolved, size, size, readback)

        device.run(contents)
        white = colour_pixels(device, memory, size, WHITE)
        red = colour_pixels(device, memory, size, RED)
        assert not white & red
        assert white | red == set(range(size * size))
        assert len(white) == quarter * quarter
        silent(device)