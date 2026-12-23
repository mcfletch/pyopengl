"""The commands of Vulkan 1.0 recorded into a command buffer while it is filled."""

from __future__ import annotations

import array
import ctypes

import pytest
from vkdraw import INDICES, Scene, depth_stencil_image, framebuffer_for, single_attachment_render_pass
from vkharness import Api, Device, silent

#: The side of the square image the tests draw into and copy back, in pixels.
SIZE = 8

#: The colours the tests compare the readback against, four bytes each: the opaque white
#: flat.frag writes from the constants the tests push, and the colours the tests clear
#: an attachment or an image to.
WHITE = b'\xff\xff\xff\xff'
GREEN = b'\x00\xff\x00\xff'
RED = b'\xff\x00\x00\xff'
MAGENTA = b'\xff\x00\xff\xff'


def all_layers(device: Device, api: Api, command_buffer: int, image: int, old: int, new: int,
               aspect: int | None = None, layers: int = 1) -> None:
    """Move every array layer of ``image`` from layout ``old`` to ``new``."""
    api.vkCmdPipelineBarrier(
        command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
        0, 0, None, 0, None, 1, [api.VkImageMemoryBarrier(
            srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
            dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT,
            oldLayout=old, newLayout=new,
            srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
            image=image, subresourceRange=api.VkImageSubresourceRange(
                aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT if aspect is None else aspect,
                levelCount=1, layerCount=layers),
        )])


def two_layer_image(device: Device, api: Api, width: int, height: int) -> int:
    """A device-local image of two array layers, with no view made of it."""
    image = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
        extent=api.VkExtent3D(width, height, 1), mipLevels=1, arrayLayers=2,
        samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
        usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT,
    ))
    device.own(api.vkDestroyImage, image)
    memory = device.allocate(api.vkGetImageMemoryRequirements(device.handle, image),
                             api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
    api.vkBindImageMemory(device.handle, image, memory, 0)
    return image


class TestBeginQuery:
    def test_an_occlusion_query_counts_the_samples_a_draw_writes(self, device: Device, api: Api):
        """A query begun round a draw counts its samples; one begun round nothing counts none."""
        scene = Scene(device, api, SIZE)
        pool = device.own(api.vkDestroyQueryPool, api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_OCCLUSION, queryCount=2)))

        def begin_query_0(command_buffer):
            api.vkCmdResetQueryPool(command_buffer, pool, 0, 2)
            api.vkCmdBeginQuery(command_buffer, pool, 0, 0)

        def end_both_queries(command_buffer):
            api.vkCmdEndQuery(command_buffer, pool, 0)
            # The second query is begun and ended round no draws at all.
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
        assert 0 < len(scene.pixels(WHITE)) < SIZE * SIZE
        silent(device)


class TestBeginRenderPass:
    def test_a_render_pass_begun_to_load_keeps_what_the_attachment_holds(self, device: Device, api: Api):
        """Two submissions over one attachment: the clearing pass leaves its colour, and the
        loading pass draws nothing over it and leaves that colour in place."""
        scene = Scene(device, api, SIZE)
        clearing = single_attachment_render_pass(device, load_op=api.VK_ATTACHMENT_LOAD_OP_CLEAR)
        loading = single_attachment_render_pass(
            device, load_op=api.VK_ATTACHMENT_LOAD_OP_LOAD,
            initial=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)

        # Neither pass binds a pipeline: the first only clears, the second only loads.
        scene.record(clear=(0.0, 1.0, 0.0, 1.0), render_pass=clearing,
                     framebuffer=framebuffer_for(device, clearing, [scene.view], SIZE), bind=False)
        assert device.read(scene.memory, SIZE * SIZE * 4) == GREEN * SIZE ** 2
        # The second pass loads rather than clears: the colour of the first survives it.
        scene.record(clear=None, render_pass=loading,
                     framebuffer=framebuffer_for(device, loading, [scene.view], SIZE), bind=False)
        assert device.read(scene.memory, SIZE * SIZE * 4) == GREEN * SIZE ** 2
        silent(device)


class TestBindIndexBuffer:
    def test_the_bound_index_buffer_chooses_which_vertices_a_draw_uses(self, device: Device, api: Api):
        """One index buffer drawn from two offsets, and the same three indices read as
        VK_INDEX_TYPE_UINT16 from another buffer, each putting its own triangle on the framebuffer."""
        scene = Scene(device, api, SIZE)
        wide_buffer, _ = device.buffer(
            len(INDICES) * 4, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=INDICES)
        narrow = array.array('H', [0, 1, 2])
        narrow_buffer, _ = device.buffer(len(narrow) * 2, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=narrow)

        def draw(index_buffer, index_type, offset):
            def contents(command_buffer):
                api.vkCmdBindIndexBuffer(command_buffer, index_buffer, offset, index_type)
                api.vkCmdDrawIndexed(command_buffer, 3, 1, 0, 0, 0)

            scene.record(contents)
            return scene.pixels(WHITE)

        first = draw(wide_buffer, api.VK_INDEX_TYPE_UINT32, 0)
        second = draw(wide_buffer, api.VK_INDEX_TYPE_UINT32, 12)
        third = draw(narrow_buffer, api.VK_INDEX_TYPE_UINT16, 0)
        assert first and second
        assert first != second
        assert first == third
        # The two triangles are the two halves of the framebuffer, split along its diagonal.
        assert first | second == set(range(SIZE * SIZE))
        assert not first & second
        silent(device)


class TestBlitImage:
    def test_a_blit_down_takes_the_pixels_the_filter_chooses(self, device: Device, api: Api):
        """An 8x8 image of distinct pixels is blitted to 4x4 twice, once per filter:
        NEAREST keeps whole source pixels and LINEAR mixes them."""
        pattern = bytes([value for row in range(8) for column in range(8)
                         for value in (column * 16 + row, 255 - row * 16, row * 8, 255)])
        source, source_memory = device.buffer(8 * 8 * 4, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=pattern)
        src_image, _ = device.image(
            8, 8, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        nearest_image, _ = device.image(
            4, 4, api.VK_IMAGE_USAGE_TRANSFER_DST_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        linear_image, _ = device.image(
            4, 4, api.VK_IMAGE_USAGE_TRANSFER_DST_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        nearest_readback, nearest_memory = device.buffer(4 * 4 * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        linear_readback, linear_memory = device.buffer(4 * 4 * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            for image in (src_image, nearest_image, linear_image):
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdCopyBufferToImage(
                command_buffer, source, src_image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1,
                [api.VkBufferImageCopy(
                    imageSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                    imageExtent=api.VkExtent3D(8, 8, 1))])
            device.transition(command_buffer, src_image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            for image, filtering in [(nearest_image, api.VK_FILTER_NEAREST),
                                     (linear_image, api.VK_FILTER_LINEAR)]:
                api.vkCmdBlitImage(
                    command_buffer, src_image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                    image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [api.VkImageBlit(
                        srcSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                        srcOffsets=[api.VkOffset3D(0, 0, 0), api.VkOffset3D(8, 8, 1)],
                        dstSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                        dstOffsets=[api.VkOffset3D(0, 0, 0), api.VkOffset3D(4, 4, 1)],
                    )], filtering)
            for image, readback in [(nearest_image, nearest_readback), (linear_image, linear_readback)]:
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, 4, 4, readback)

        device.run(record)
        assert device.read(source_memory, 8 * 8 * 4) == pattern
        nearest = device.read(nearest_memory, 4 * 4 * 4)
        linear = device.read(linear_memory, 4 * 4 * 4)
        assert len(nearest) == len(linear) == 4 * 4 * 4
        # Every pixel NEAREST kept is one the source held; LINEAR mixed them into new ones.
        source_pixels = {pattern[i:i + 4] for i in range(0, len(pattern), 4)}
        assert {nearest[i:i + 4] for i in range(0, len(nearest), 4)} <= source_pixels
        assert {linear[i:i + 4] for i in range(0, len(linear), 4)} != source_pixels
        assert nearest != linear
        silent(device)


class TestClearAttachments:
    def test_clearing_an_attachment_clears_only_its_rect(self, device: Device, api: Api):
        """The attachment holds a pattern; a clear rect over its upper left quarter replaces
        those pixels and leaves the rest of the pattern in place."""
        quarter = SIZE // 2
        pattern = bytes([value for row in range(SIZE) for column in range(SIZE)
                         for value in (column * 16, row * 16, 128, 255)])
        source, source_memory = device.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=pattern)
        # The pass loads rather than clears, so that the pattern copied in below survives it.
        scene = Scene(device, api, SIZE,
                      usage=(api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT
                             | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT),
                      render_pass=single_attachment_render_pass(
                          device, load_op=api.VK_ATTACHMENT_LOAD_OP_LOAD,
                          initial=api.VK_IMAGE_LAYOUT_GENERAL, owned=False))

        def copy_the_pattern_in(command_buffer):
            all_layers(device, api, command_buffer, scene.image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                       api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdCopyBufferToImage(
                command_buffer, source, scene.image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1,
                [api.VkBufferImageCopy(
                    imageSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                    imageExtent=api.VkExtent3D(SIZE, SIZE, 1))])
            all_layers(device, api, command_buffer, scene.image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                       api.VK_IMAGE_LAYOUT_GENERAL)

        def clear_the_quarter(command_buffer):
            cleared = api.VkClearAttachment(
                aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, colorAttachment=0,
                clearValue=api.VkClearValue(color=api.VkClearColorValue(float32=(1.0, 0.0, 1.0, 1.0))),
            )
            rect = api.VkClearRect(
                rect=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(quarter, quarter)),
                baseArrayLayer=0, layerCount=1)
            api.vkCmdClearAttachments(command_buffer, 1, [cleared], 1, [rect])

        # The pass itself clears nothing: the clear comes from vkCmdClearAttachments inside it.
        scene.record(clear_the_quarter, before=copy_the_pattern_in, clear=None)
        pixels = device.read(scene.memory, SIZE * SIZE * 4)

        def pixel(row, column):
            return pixels[(row * SIZE + column) * 4:(row * SIZE + column) * 4 + 4]

        # The rect the clear named holds the clear colour, and the rest holds the pattern.
        assert {pixel(row, column) for row in range(quarter) for column in range(quarter)} == {MAGENTA}
        assert [pixel(row, column) for row in range(quarter) for column in range(quarter, SIZE)] == \
            [pattern[(row * SIZE + column) * 4:(row * SIZE + column) * 4 + 4]
             for row in range(quarter) for column in range(quarter, SIZE)]
        assert [pixel(row, column) for row in range(quarter, SIZE) for column in range(SIZE)] == \
            [pattern[(row * SIZE + column) * 4:(row * SIZE + column) * 4 + 4]
             for row in range(quarter, SIZE) for column in range(SIZE)]
        silent(device)


class TestClearColorImage:
    def test_clearing_an_image_leaves_what_the_ranges_name(self, device: Device, api: Api):
        """A two-layer image is cleared layer by layer: the first clear takes both layers,
        the second only the layer its range names."""
        size = 4
        layers_image = two_layer_image(device, api, size, size)
        readback, memory = device.buffer(size * size * 4 * 2, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            all_layers(device, api, command_buffer, layers_image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                       api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, layers=2)
            api.vkCmdClearColorImage(command_buffer, layers_image,
                                      api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                      api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)), 1,
                                      [api.VkImageSubresourceRange(
                                          aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                          levelCount=1, layerCount=2)])
            api.vkCmdClearColorImage(command_buffer, layers_image,
                                      api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                      api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                      [api.VkImageSubresourceRange(
                                          aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                          levelCount=1, baseArrayLayer=1, layerCount=1)])
            all_layers(device, api, command_buffer, layers_image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                       api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, layers=2)
            api.vkCmdCopyImageToBuffer(
                command_buffer, layers_image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, readback, 1,
                [api.VkBufferImageCopy(
                    imageSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=2),
                    imageExtent=api.VkExtent3D(size, size, 1))])

        device.run(record)
        assert device.read(memory, size * size * 4) == GREEN * size ** 2
        assert device.read(memory, size * size * 4, offset=size * size * 4) == RED * size ** 2
        silent(device)


class TestClearDepthStencilImage:
    def test_clearing_a_depth_stencil_image_writes_both_aspects(self, device: Device, api: Api):
        """A depth-stencil image is cleared to a depth and a stencil the clear names, and the
        bytes read back are the ones the clear wrote."""
        size = 4
        depth_format = api.VK_FORMAT_D32_SFLOAT_S8_UINT
        offered = api.vkGetPhysicalDeviceFormatProperties(device.physical, depth_format)
        if not offered.optimalTilingFeatures & api.VK_FORMAT_FEATURE_TRANSFER_SRC_BIT:
            pytest.skip('the device cannot transfer from %s' % depth_format)
        image, _ = depth_stencil_image(
            device, api, size, depth_format,
            api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT, view=False)
        depth_readback, depth_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        stencil_readback, stencil_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            all_layers(device, api, command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                       api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                       aspect=api.VK_IMAGE_ASPECT_DEPTH_BIT | api.VK_IMAGE_ASPECT_STENCIL_BIT)
            api.vkCmdClearDepthStencilImage(
                command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                api.VkClearDepthStencilValue(depth=0.5, stencil=0xA5), 1,
                [api.VkImageSubresourceRange(
                    aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT | api.VK_IMAGE_ASPECT_STENCIL_BIT,
                    levelCount=1, layerCount=1)])
            all_layers(device, api, command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                       api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                       aspect=api.VK_IMAGE_ASPECT_DEPTH_BIT | api.VK_IMAGE_ASPECT_STENCIL_BIT)
            for aspect, destination in [(api.VK_IMAGE_ASPECT_DEPTH_BIT, depth_readback),
                                       (api.VK_IMAGE_ASPECT_STENCIL_BIT, stencil_readback)]:
                api.vkCmdCopyImageToBuffer(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, destination, 1,
                    [api.VkBufferImageCopy(
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=aspect, layerCount=1),
                        imageExtent=api.VkExtent3D(size, size, 1))])

        device.run(record)
        depths = array.array('f', device.read(depth_memory, size * size * 4))
        assert len(depths) == size * size
        assert all(value == pytest.approx(0.5) for value in depths)
        # The stencil aspect copies as one byte per texel.
        assert set(device.read(stencil_memory, size * size)) == {0xA5}
        silent(device)


class TestCopyBufferToImage:
    def test_a_buffer_copied_into_an_image_lands_where_the_regions_say(self, device: Device, api: Api):
        """Two regions copy two halves of one buffer into two halves of one image, and the
        image reads back each half from the place its region named."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        first = bytes([0x11] * (size * size * 4 // 2))
        second = bytes([0x22] * (size * size * 4 // 2))
        source, source_memory = device.buffer(len(first) + len(second),
                                             api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=first + second)

        def record(command_buffer):
            all_layers(device, api, command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                       api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdCopyBufferToImage(
                command_buffer, source, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 2, [
                    api.VkBufferImageCopy(
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                        imageOffset=api.VkOffset3D(0, 0, 0), imageExtent=api.VkExtent3D(size, 4, 1)),
                    api.VkBufferImageCopy(
                        bufferOffset=len(first),
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                        imageOffset=api.VkOffset3D(0, 4, 0), imageExtent=api.VkExtent3D(size, 4, 1)),
                ])
            all_layers(device, api, command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                       api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        pixels = device.read(memory, size * size * 4)
        assert pixels[:size * 4 * 4] == first
        assert pixels[size * 4 * 4:] == second
        silent(device)


class TestCopyImage:
    def test_an_image_copied_to_another_image_keeps_its_pixels(self, device: Device, api: Api):
        """A copy region moves a rectangle of one image into another at the offset the region
        names, and leaves the pixels outside it alone."""
        size = 8
        #: The side of the rectangle the copy region moves, half the image on each side.
        quarter = size // 2
        source_image, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        destination_image, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        source_readback, _ = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        destination_readback, destination_memory = device.buffer(
            size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pattern = bytes([value for row in range(size) for column in range(size)
                         for value in (column * 16, row * 16, 0x80, 0xFF)])
        source, source_memory = device.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                                              data=pattern)

        def record(command_buffer):
            for image in (source_image, destination_image):
                all_layers(device, api, command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                           api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdCopyBufferToImage(
                command_buffer, source, source_image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1,
                [api.VkBufferImageCopy(
                    imageSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                    imageExtent=api.VkExtent3D(size, size, 1))])
            # The destination starts as the complement of the pattern, so that what the copy
            # wrote is the pattern and what it did not is still the complement.
            api.vkCmdClearColorImage(command_buffer, destination_image,
                                      api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                      api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                      [api.VkImageSubresourceRange(
                                          aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                          levelCount=1, layerCount=1)])
            all_layers(device, api, command_buffer, source_image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                       api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            api.vkCmdCopyImage(
                command_buffer, source_image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                destination_image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1,
                [api.VkImageCopy(
                    srcSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                    srcOffset=api.VkOffset3D(0, 0, 0),
                    dstSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                    dstOffset=api.VkOffset3D(quarter, quarter, 0),
                    extent=api.VkExtent3D(quarter, quarter, 1))])
            # The source is already in TRANSFER_SRC_OPTIMAL; the destination is not.
            all_layers(device, api, command_buffer, destination_image,
                       api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                       api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, source_image, size, size, source_readback)
            device.copy_to_buffer(command_buffer, destination_image, size, size, destination_readback)

        device.run(record)
        copied = device.read(source_memory, size * size * 4)
        assert copied == pattern
        destination = device.read(destination_memory, size * size * 4)

        def pixel(pixels, row, column):
            return pixels[(row * size + column) * 4:(row * size + column) * 4 + 4]

        # The copy took the source's top left quarter to the destination's bottom right one.
        assert [pixel(destination, row, column) for row in range(quarter, size) for column in range(quarter, size)] == \
            [pixel(copied, row - quarter, column - quarter)
             for row in range(quarter, size) for column in range(quarter, size)]
        # What the copy did not reach still holds the colour the clear wrote.
        untouched = [pixel(destination, row, column)
                     for row in range(size) for column in range(size)
                     if row < quarter or column < quarter]
        assert set(untouched) == {RED}
        silent(device)
