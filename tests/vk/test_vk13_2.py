"""The Vulkan 1.3 commands of the transfer, dependency and dynamic-state family."""

import array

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


class TestCmdCopyImageToBuffer2:
    def test_each_region_moves_its_pixels_to_the_buffer_offset_it_names(self, device, api):
        """An image cleared green gives two 2x2 regions to a 64-byte buffer: the first lands at
        offset 32, the second at offset 0. The bytes no region names stay zero."""
        size = 8
        green = b'\x00\xff\x00\xff'
        source, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        destination, memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(64))
        def record(command_buffer):
            device.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)), 1,
                                     [api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                                                levelCount=1, layerCount=1)])
            device.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            api.vkCmdCopyImageToBuffer2(command_buffer, api.VkCopyImageToBufferInfo2(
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

        device.run(record)
        copied = device.read(memory, 64)
        assert copied[0:16] == green * 4
        assert copied[32:48] == green * 4
        assert copied[16:32] == bytes(16)
        assert copied[48:64] == bytes(16)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdPipelineBarrier2:
    def test_the_dependency_info_barriers_move_the_layout_and_order_the_copy(self, device, api):
        """One VkDependencyInfo carries a global barrier, a buffer barrier and an image barrier.
        The image barrier takes the image from UNDEFINED to TRANSFER_DST so that a clear lands in
        it, and a second one takes it to TRANSFER_SRC so that the copy out reads the clear colour
        and not undefined memory."""
        size = 8
        green = b'\x00\xff\x00\xff'
        source, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT,
                                         data=bytes(size * size * 4))
        range_ = api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                             levelCount=1, layerCount=1)

        def image_barrier(old, new):
            return api.VkImageMemoryBarrier2(
                srcStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT,
                oldLayout=old, newLayout=new,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                image=source, subresourceRange=range_,
            )

        def record(command_buffer):
            api.vkCmdPipelineBarrier2(command_buffer, api.VkDependencyInfo(
                dependencyFlags=api.VK_DEPENDENCY_BY_REGION_BIT, memoryBarrierCount=1,
                pMemoryBarriers=[api.VkMemoryBarrier2(
                    srcStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                    srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                    dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                    dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT)],
                bufferMemoryBarrierCount=1, pBufferMemoryBarriers=[api.VkBufferMemoryBarrier2(
                    srcStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                    srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                    dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                    dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
                    srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                    dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                    buffer=readback, offset=0, size=api.VK_WHOLE_SIZE)],
                imageMemoryBarrierCount=1, pImageMemoryBarriers=[image_barrier(
                    api.VK_IMAGE_LAYOUT_UNDEFINED, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)],
            ))
            api.vkCmdClearColorImage(command_buffer, source,
                                     api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)), 1, [range_])
            api.vkCmdPipelineBarrier2(command_buffer, api.VkDependencyInfo(
                imageMemoryBarrierCount=1, pImageMemoryBarriers=[image_barrier(
                    api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                    api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)],
            ))
            api.vkCmdCopyImageToBuffer2(command_buffer, api.VkCopyImageToBufferInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstBuffer=readback, regionCount=1, pRegions=[api.VkBufferImageCopy2(
                    imageSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                        layerCount=1),
                    imageExtent=api.VkExtent3D(size, size, 1))]))

        device.run(record)
        assert device.read(memory, size * size * 4) == green * (size * size)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdResetEvent2:
    def test_the_command_resets_only_the_event_it_is_given(self, device, api):
        """Two events the host has set; one command buffer resets the first with a stage mask of
        VK_PIPELINE_STAGE_ALL_COMMANDS_BIT. After the submission the first reads VK_EVENT_RESET and
        the second still reads VK_EVENT_SET, so both the event and the mask reached the driver."""
        first = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
        second = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
        try:
            api.vkSetEvent(device.handle, first)
            api.vkSetEvent(device.handle, second)
            assert api.vkGetEventStatus(device.handle, first) == api.VK_EVENT_SET
            assert api.vkGetEventStatus(device.handle, second) == api.VK_EVENT_SET
            device.run(lambda command_buffer: api.vkCmdResetEvent2(
                command_buffer, first, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT))
            assert api.vkGetEventStatus(device.handle, first) == api.VK_EVENT_RESET
            assert api.vkGetEventStatus(device.handle, second) == api.VK_EVENT_SET
        finally:
            api.vkDestroyEvent(device.handle, first)
            api.vkDestroyEvent(device.handle, second)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdResolveImage2:
    def test_the_region_lands_at_the_destination_offset_it_names(self, device, api):
        """An MSAA image cleared white resolves 4x4 of its pixels into the bottom-right quadrant
        of an image pre-cleared red: the quadrant reads white and the other three quarters still
        read red, so the destination offset and the extent both reached the driver."""
        size = 8
        quadrant = size // 2
        white = b'\xff\xff\xff\xff'
        red = b'\xff\x00\x00\xff'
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
        range_ = api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                             levelCount=1, layerCount=1)
        layers = api.VkImageSubresourceLayers(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                              mipLevel=0, baseArrayLayer=0, layerCount=1)
        def record(command_buffer):
            device.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(1.0, 1.0, 1.0, 1.0)), 1, [range_])
            device.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1, [range_])
            api.vkCmdResolveImage2(command_buffer, api.VkResolveImageInfo2(
                srcImage=msaa, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstImage=resolved, dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                regionCount=1, pRegions=[api.VkImageResolve2(
                    srcSubresource=layers, srcOffset=api.VkOffset3D(0, 0, 0),
                    dstSubresource=layers, dstOffset=api.VkOffset3D(quadrant, quadrant, 0),
                    extent=api.VkExtent3D(quadrant, quadrant, 1))]))
            device.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, resolved, size, size, readback)

        device.run(record)
        pixels = device.read(memory, size * size * 4)
        white_pixels = {index for index in range(size * size)
                        if pixels[index * 4:index * 4 + 4] == white}
        red_pixels = {index for index in range(size * size)
                      if pixels[index * 4:index * 4 + 4] == red}
        assert white_pixels | red_pixels == set(range(size * size))
        assert white_pixels == {row * size + column for row in range(size) for column in range(size)
                                if row >= quadrant and column >= quadrant}
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
