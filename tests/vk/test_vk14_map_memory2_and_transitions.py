"""The commands Vulkan 1.4 adds beside the command buffer: the rendering-area
granularity, the second memory map and unmap, and the image layout transition
issued from the host.

Each test executes one of the commands through ``api.vkName(...)`` and reads a
value back that would differ if PyOpenGL passed or returned the wrong thing.
"""

from __future__ import annotations

import ctypes

import pytest
from vkharness import Api, Device, feature_device, silent

#: The side of the image the host transition test moves, in pixels.
SIZE = 16

#: The bytes of one RGBA8 image of ``SIZE`` square pixels.
PIXELS = SIZE * SIZE * 4

#: The colour the host transition test clears the image to, one pixel of it per texel.


@pytest.fixture
def device(api: Api):
    """A Vulkan 1.4 device."""
    made = Device(api, version=api.VK_API_VERSION_1_4)
    yield made
    made.close()


@pytest.fixture
def host_device(api: Api):
    """A Vulkan 1.4 device with the hostImageCopy feature, which vkTransitionImageLayout
    needs for an image the host moves between layouts."""
    made = feature_device(api, hostImageCopy=True)
    yield made
    made.close()


class TestGetRenderingAreaGranularity:
    def test_the_device_answers_the_granularity_of_a_rendering_area(self, device: Device, api: Api):
        """vkGetRenderingAreaGranularity answers with a VkExtent2D whose dimensions are
        positive, and the answer it returns is the answer written into the caller's
        structure."""
        formats = (ctypes.c_int * 1)(api.VK_FORMAT_R8G8B8A8_UNORM)
        area = api.VkRenderingAreaInfo(
            sType=api.VK_STRUCTURE_TYPE_RENDERING_AREA_INFO,
            viewMask=0, colorAttachmentCount=1, pColorAttachmentFormats=formats,
            depthAttachmentFormat=api.VK_FORMAT_UNDEFINED,
            stencilAttachmentFormat=api.VK_FORMAT_UNDEFINED,
        )
        granularity = api.vkGetRenderingAreaGranularity(device.handle, area)
        assert isinstance(granularity, api.VkExtent2D)
        assert granularity.width >= 1
        assert granularity.height >= 1
        # The same answer comes back through the structure the caller supplies.
        into = api.VkExtent2D()
        assert api.vkGetRenderingAreaGranularity(device.handle, area, into) is into
        assert (into.width, into.height) == (granularity.width, granularity.height)
        silent(device)


class TestTransitionImageLayout:
    def test_a_host_transition_moves_the_layout_and_the_pixels_follow(self, host_device: Device, api: Api):
        """vkTransitionImageLayout moves the image's layout from the host; a clear written
        while the image is in the new layout reaches a buffer copied out of it."""
        image, _ = host_device.image(SIZE, SIZE, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT
                                     | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
                                     | api.VK_IMAGE_USAGE_HOST_TRANSFER_BIT)
        transitions = (api.VkHostImageLayoutTransitionInfo * 1)(api.VkHostImageLayoutTransitionInfo(
            sType=api.VK_STRUCTURE_TYPE_HOST_IMAGE_LAYOUT_TRANSITION_INFO, image=image,
            oldLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, newLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
            subresourceRange=host_device.color_range(),
        ))
        assert api.vkTransitionImageLayout(host_device.handle, 1, transitions) == api.VK_SUCCESS
        api.vkQueueWaitIdle(host_device.queue)

        def clear(command_buffer):
            api.vkCmdClearColorImage(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=[0.25, 0.5, 0.75, 1.0]), 1,
                                     [host_device.color_range()])

        host_device.run(clear)
        transitions[0].oldLayout = api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL
        transitions[0].newLayout = api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL
        assert api.vkTransitionImageLayout(host_device.handle, 1, transitions) == api.VK_SUCCESS
        api.vkQueueWaitIdle(host_device.queue)

        buffer, memory = host_device.buffer(PIXELS, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def copy_out(command_buffer):
            host_device.copy_to_buffer(command_buffer, image, SIZE, SIZE, buffer)

        host_device.run(copy_out)
        # 0.5 lies halfway between two 8-bit values, and a driver writes either.
        assert host_device.read(memory, PIXELS) in [
            bytes([64, green, 191, 255] * SIZE * SIZE) for green in (127, 128)]
        silent(host_device)


class TestUnmapMemory2:
    def test_an_unmap_ends_the_mapping_and_the_bytes_stay(self, device: Device, api: Api):
        """vkUnmapMemory2 ends the mapping of the memory; the bytes written through it
        are readable afterwards, and the memory can be mapped again."""
        first = bytes(bytearray([0x10 + i % 7 for i in range(32)]))
        second = bytes(bytearray([0xC0 + i % 5 for i in range(32)]))
        _, memory = device.buffer(32, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=first)
        address = api.vkMapMemory(device.handle, memory, 0, 32, 0)
        api.memory_view(address, 32)[:] = second
        assert api.vkUnmapMemory2(device.handle, api.VkMemoryUnmapInfo(
            sType=api.VK_STRUCTURE_TYPE_MEMORY_UNMAP_INFO, memory=memory, flags=0,
        )) == api.VK_SUCCESS
        assert device.read(memory, 32) == second
        silent(device)


class TestMapMemory2:
    def test_a_map_at_an_offset_places_the_bytes_where_the_info_says(self, device: Device, api: Api):
        """vkMapMemory2 hands back a pointer to the range the VkMemoryMapInfo names;
        the bytes written through it land at that offset of the memory, and the
        bytes outside the range are untouched."""
        first = bytes(bytearray(64))
        second = bytes(bytearray([0xA0 + i % 16 for i in range(16)]))
        _, memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=first)
        address = api.vkMapMemory2(device.handle, api.VkMemoryMapInfo(
            sType=api.VK_STRUCTURE_TYPE_MEMORY_MAP_INFO, memory=memory, offset=16, size=16, flags=0,
        ))
        assert address
        api.memory_view(address, 16)[:] = second
        api.vkUnmapMemory(device.handle, memory)
        assert device.read(memory, 64) == first[:16] + second + first[32:]
        silent(device)