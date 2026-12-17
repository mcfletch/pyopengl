"""The extension commands of VK_KHR_timeline_semaphore and VK_KHR_copy_commands2."""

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


@pytest.fixture
def timeline(api):
    """A device with the timeline semaphore extension and feature enabled."""
    made = Device(api, extensions=('VK_KHR_timeline_semaphore',),
                  vulkan12={'timelineSemaphore': True})
    yield made
    made.close()


@pytest.fixture
def copy2(api):
    """A device with the copy-commands2 extension enabled."""
    made = Device(api, extensions=('VK_KHR_copy_commands2',))
    yield made
    made.close()


class TestWaitSemaphoresKHR:
    def test_a_wait_returns_when_every_listed_semaphore_reaches_its_value(self, timeline, api):
        """A host wait of zero nanoseconds times out while any listed semaphore is short
        of its value, succeeds once all are there, does not consume the signal, and with
        the ANY flag needs only one of them."""
        first = api.vkCreateSemaphore(timeline.handle, api.VkSemaphoreCreateInfo(
            pNext=api.VkSemaphoreTypeCreateInfo(
                semaphoreType=api.VK_SEMAPHORE_TYPE_TIMELINE, initialValue=0)))
        second = api.vkCreateSemaphore(timeline.handle, api.VkSemaphoreCreateInfo(
            pNext=api.VkSemaphoreTypeCreateInfo(
                semaphoreType=api.VK_SEMAPHORE_TYPE_TIMELINE, initialValue=0)))
        try:
            wait = api.VkSemaphoreWaitInfo(
                semaphoreCount=2, pSemaphores=[first, second], pValues=[1, 5])
            assert api.vkWaitSemaphoresKHR(timeline.handle, wait, 0) == api.VK_TIMEOUT
            assert api.vkSignalSemaphore(timeline.handle, api.VkSemaphoreSignalInfo(
                semaphore=first, value=1)) == api.VK_SUCCESS
            # The second semaphore is still short of its value.
            assert api.vkWaitSemaphoresKHR(timeline.handle, wait, 0) == api.VK_TIMEOUT
            assert api.vkSignalSemaphore(timeline.handle, api.VkSemaphoreSignalInfo(
                semaphore=second, value=5)) == api.VK_SUCCESS
            assert api.vkWaitSemaphoresKHR(timeline.handle, wait, 10 ** 9) == api.VK_SUCCESS
            # A wait does not consume the signal: the counters keep their values.
            assert api.vkGetSemaphoreCounterValue(timeline.handle, first) == 1
            assert api.vkGetSemaphoreCounterValue(timeline.handle, second) == 5
            # With the ANY flag, one semaphore reaching its value is enough.
            either = api.VkSemaphoreWaitInfo(
                semaphoreCount=2, pSemaphores=[first, second], pValues=[99, 5],
                flags=api.VK_SEMAPHORE_WAIT_ANY_BIT)
            assert api.vkWaitSemaphoresKHR(timeline.handle, either, 0) == api.VK_SUCCESS
        finally:
            api.vkDestroySemaphore(timeline.handle, first)
            api.vkDestroySemaphore(timeline.handle, second)
        assert not timeline.messages, 'the validation layer reported:\n%s' % '\n'.join(timeline.messages)

class TestCmdCopyBuffer2KHR:
    def test_each_region_copies_its_own_bytes_between_the_offsets_it_names(self, copy2, api):
        """Two regions of one command: the first moves bytes 16..48 of the source to the
        start of the destination, the second moves bytes 48..64 to the end. The bytes no
        region names stay as the host left them."""
        source_data = bytes(bytearray(range(64)))
        source, _ = copy2.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=source_data)
        destination, memory = copy2.buffer(
            64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(64))

        def record(command_buffer):
            api.vkCmdCopyBuffer2KHR(command_buffer, api.VkCopyBufferInfo2(
                srcBuffer=source, dstBuffer=destination, regionCount=2, pRegions=[
                    api.VkBufferCopy2(srcOffset=16, dstOffset=0, size=32),
                    api.VkBufferCopy2(srcOffset=48, dstOffset=48, size=16),
                ]))

        copy2.run(record)
        copied = copy2.read(memory, 64)
        assert copied[:32] == source_data[16:48]
        assert copied[48:64] == source_data[48:64]
        assert copied[32:48] == bytes(16)
        assert not copy2.messages, 'the validation layer reported:\n%s' % '\n'.join(copy2.messages)


class TestCmdCopyBufferToImage2KHR:
    def test_the_region_lands_at_the_image_offset_and_the_buffer_offset_skips_what_it_names(
            self, copy2, api):
        """An image cleared opaque red takes a 4x4 block of bytes from the middle of a buffer,
        placed at image offset (2, 2); every other pixel of the image still reads red."""
        size = 8
        side = 4
        pattern = bytes(bytearray(range(side * side * 4)))
        source_data = pattern + bytes(bytearray(reversed(range(len(pattern)))))
        source, _ = copy2.buffer(len(source_data), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                                 data=source_data)
        image, _ = copy2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = copy2.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            copy2.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                     [api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                                                levelCount=1, layerCount=1)])
            api.vkCmdCopyBufferToImage2KHR(command_buffer, api.VkCopyBufferToImageInfo2(
                srcBuffer=source, dstImage=image,
                dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, regionCount=1, pRegions=[
                    api.VkBufferImageCopy2(
                        bufferOffset=len(pattern),
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        imageOffset=api.VkOffset3D(2, 2, 0),
                        imageExtent=api.VkExtent3D(side, side, 1),
                    )]))
            copy2.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            copy2.copy_to_buffer(command_buffer, image, size, size, readback)

        copy2.run(record)
        pixels = copy2.read(memory, size * size * 4)
        red = b'\xff\x00\x00\xff'
        copied = {index for index in range(size * size)
                  if pixels[index * 4:index * 4 + 4] != red}
        # The block covers rows 2 to 5 and columns 2 to 5 of the image, and holds the bytes
        # of the second copy of the pattern in the buffer.
        assert copied == {row * size + column for row in range(2, 6) for column in range(2, 6)}
        for row in range(size):
            for column in range(size):
                index = row * size + column
                if 2 <= row < 6 and 2 <= column < 6:
                    expected = source_data[len(pattern) + ((row - 2) * side + (column - 2)) * 4:][:4]
                    assert pixels[index * 4:index * 4 + 4] == expected
        assert not copy2.messages, 'the validation layer reported:\n%s' % '\n'.join(copy2.messages)


class TestCmdCopyImage2KHR:
    def test_two_regions_move_their_own_pixels_to_their_own_offsets(self, copy2, api):
        """A source image cleared green and a destination cleared red; one command copies the
        top-left 4x4 of the source to the bottom-right 4x4 of the destination, and the
        bottom-right 4x4 to the top-left. Every pixel that no region names still reads red."""
        size = 8
        side = 4
        green = b'\x00\xff\x00\xff'
        source, _ = copy2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        destination, memory = copy2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, read_memory = copy2.buffer(
            size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            copy2.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_UNDEFINED,
                             api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)), 1,
                                     [api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                                                levelCount=1, layerCount=1)])
            copy2.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                             api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            copy2.transition(command_buffer, destination, api.VK_IMAGE_LAYOUT_UNDEFINED,
                             api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, destination,
                                     api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                     [api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                                                levelCount=1, layerCount=1)])
            api.vkCmdCopyImage2KHR(command_buffer, api.VkCopyImageInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstImage=destination, dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                regionCount=2, pRegions=[
                    api.VkImageCopy2(
                        srcSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        srcOffset=api.VkOffset3D(0, 0, 0),
                        dstSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        dstOffset=api.VkOffset3D(4, 4, 0),
                        extent=api.VkExtent3D(side, side, 1),
                    ),
                    api.VkImageCopy2(
                        srcSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        srcOffset=api.VkOffset3D(4, 4, 0),
                        dstSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        dstOffset=api.VkOffset3D(0, 0, 0),
                        extent=api.VkExtent3D(side, side, 1),
                    ),
                ]))
            copy2.transition(command_buffer, destination, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                             api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            copy2.copy_to_buffer(command_buffer, destination, size, size, readback)

        copy2.run(record)
        pixels = copy2.read(read_memory, size * size * 4)
        green_pixels = {index for index in range(size * size)
                        if pixels[index * 4:index * 4 + 4] == green}
        # The first region fills the bottom-right 4x4, the second the top-left; the band
        # between them was never written and still reads red.
        assert green_pixels == {row * size + column for row in range(size)
                                for column in range(size)
                                if (row < side and column < side)
                                or (row >= size - side and column >= size - side)}
        assert not copy2.messages, 'the validation layer reported:\n%s' % '\n'.join(copy2.messages)


class TestCmdCopyImageToBuffer2KHR:
    def test_each_region_moves_its_pixels_to_the_buffer_offset_it_names(self, copy2, api):
        """An image cleared green gives two 2x2 regions to a 64-byte buffer: the first lands at
        offset 32, the second at offset 0. The bytes no region names stay zero."""
        size = 8
        green = b'\x00\xff\x00\xff'
        source, _ = copy2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        destination, memory = copy2.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(64))

        def record(command_buffer):
            copy2.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_UNDEFINED,
                             api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)), 1,
                                     [api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                                                levelCount=1, layerCount=1)])
            copy2.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                             api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            api.vkCmdCopyImageToBuffer2KHR(command_buffer, api.VkCopyImageToBufferInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstBuffer=destination, regionCount=2, pRegions=[
                    api.VkBufferImageCopy2(
                        bufferOffset=32,
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        imageOffset=api.VkOffset3D(0, 0, 0),
                        imageExtent=api.VkExtent3D(2, 2, 1),
                    ),
                    api.VkBufferImageCopy2(
                        bufferOffset=0,
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        imageOffset=api.VkOffset3D(6, 6, 0),
                        imageExtent=api.VkExtent3D(2, 2, 1),
                    ),
                ]))

        copy2.run(record)
        copied = copy2.read(memory, 64)
        assert copied[0:16] == green * 4
        assert copied[32:48] == green * 4
        assert copied[16:32] == bytes(16)
        assert copied[48:64] == bytes(16)
        assert not copy2.messages, 'the validation layer reported:\n%s' % '\n'.join(copy2.messages)


def blit_supported(device, api):
    """Whether this device can blit the format the harness images use."""
    properties = api.vkGetPhysicalDeviceFormatProperties(
        device.physical, api.VK_FORMAT_R8G8B8A8_UNORM)
    return (properties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_BLIT_SRC_BIT
            and properties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_BLIT_DST_BIT)


class TestCmdBlitImage2KHR:
    def test_the_filter_field_decides_whether_the_regions_between_the_offsets_are_resampled(
            self, copy2, api):
        """A checkerboard source is blitted twice into images cleared red: once with
        VK_FILTER_NEAREST, which duplicates whole texels, and once with VK_FILTER_LINEAR,
        which blends them. The nearest blit writes only the two source colours; the linear
        one also writes a grey that neither source colour is."""
        if not blit_supported(copy2, api):
            pytest.skip('the format does not support blitting')
        size = 8
        black = b'\x00\x00\x00\xff'
        white = b'\xff\xff\xff\xff'
        red = b'\xff\x00\x00\xff'
        source, _ = copy2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        nearest, nearest_memory = copy2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        linear, linear_memory = copy2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        nearest_readback, read_memory = copy2.buffer(
            size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        linear_readback, linear_read_memory = copy2.buffer(
            size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        checker = b''.join(
            black if (row + column) % 2 == 0 else white
            for row in range(size) for column in range(size))
        pattern, _ = copy2.buffer(len(checker), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=checker)

        def record(command_buffer):
            copy2.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_UNDEFINED,
                             api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdCopyBufferToImage2KHR(command_buffer, api.VkCopyBufferToImageInfo2(
                srcBuffer=pattern, dstImage=source,
                dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, regionCount=1, pRegions=[
                    api.VkBufferImageCopy2(
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        imageExtent=api.VkExtent3D(size, size, 1),
                    )]))
            copy2.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                             api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            for image in (nearest, linear):
                copy2.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                 api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdClearColorImage(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                         api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                         [api.VkImageSubresourceRange(
                                             aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                             levelCount=1, layerCount=1)])

            def regions(src_lo, src_hi, dst_lo, dst_hi):
                return api.VkImageBlit2(
                    srcSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                        layerCount=1),
                    srcOffsets=[api.VkOffset3D(src_lo, src_lo, 0), api.VkOffset3D(src_hi, src_hi, 1)],
                    dstSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                        layerCount=1),
                    dstOffsets=[api.VkOffset3D(dst_lo, dst_lo, 0), api.VkOffset3D(dst_hi, dst_hi, 1)],
                )

            api.vkCmdBlitImage2KHR(command_buffer, api.VkBlitImageInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstImage=nearest, dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                regionCount=1, filter=api.VK_FILTER_NEAREST, pRegions=[regions(0, 3, 2, 6)]))
            api.vkCmdBlitImage2KHR(command_buffer, api.VkBlitImageInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstImage=linear, dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                regionCount=1, filter=api.VK_FILTER_LINEAR, pRegions=[regions(0, 3, 0, 4)]))
            for image, readback in [(nearest, nearest_readback), (linear, linear_readback)]:
                copy2.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                 api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                copy2.copy_to_buffer(command_buffer, image, size, size, readback)

        copy2.run(record)
        nearest_pixels = copy2.read(read_memory, size * size * 4)
        linear_pixels = copy2.read(linear_read_memory, size * size * 4)

        def block(pixels, lo, hi):
            return {pixels[(row * size + column) * 4:(row * size + column) * 4 + 4]
                    for row in range(lo, hi) for column in range(lo, hi)}

        # The nearest blit put a 4x4 block of the checkerboard at offset (2, 2); every pixel
        # of that block is one of the two source colours, and the rest of the image is red.
        assert block(nearest_pixels, 2, 6) == {black, white}
        assert {nearest_pixels[i * 4:i * 4 + 4] for i in range(size * size)
                if not (2 <= i // size < 6 and 2 <= i % size < 6)} == {red}
        # The linear blit scaled the same 3x3 region to 4x4: its inner pixels are blends of
        # neighbouring texels, so they hold a grey that neither source colour is.
        inner = {linear_pixels[(row * size + column) * 4:(row * size + column) * 4 + 4]
                 for row in range(1, 3) for column in range(1, 3)}
        assert inner - {black, white}
        assert not copy2.messages, 'the validation layer reported:\n%s' % '\n'.join(copy2.messages)
