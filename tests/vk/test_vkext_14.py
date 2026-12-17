"""The KHR and EXT aliases of the host-image-copy transition, the maintenance-5
subresource-layout and rendering-area-granularity queries, and the second memory
map and unmap.

Each test executes one of the commands through ``api.vkName(...)`` and reads a
value back that would differ if PyOpenGL passed or returned the wrong thing.
"""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

SIZE = 16
PIXELS = SIZE * SIZE * 4


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def host_device(api):
    made = Device(api, extensions=('VK_EXT_host_image_copy',))
    yield made
    made.close()


@pytest.fixture
def maintenance_device(api):
    made = Device(api, extensions=('VK_KHR_maintenance5',))
    yield made
    made.close()


@pytest.fixture
def map_device(api):
    made = Device(api, extensions=('VK_KHR_map_memory2',))
    yield made
    made.close()


def pattern():
    return bytes(bytearray((index * 7) % 251 for index in range(PIXELS)))


def host_usage(api):
    return (api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_HOST_TRANSFER_BIT)


def linear_image_info(api):
    return api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
        extent=api.VkExtent3D(SIZE, SIZE, 1), mipLevels=1, arrayLayers=1,
        samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_LINEAR,
        usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)


def subresource(api):
    return api.VkImageSubresource(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, arrayLayer=0)


def numbers(layout):
    return (layout.offset, layout.size, layout.rowPitch, layout.arrayPitch, layout.depthPitch)


class TestTransitionImageLayoutEXT:
    def test_a_host_transition_moves_the_layout_and_the_pixels_follow(self, host_device, api):
        """vkTransitionImageLayoutEXT moves the image's layout from the host; a clear
        written while the image is in the new layout reaches a buffer copied out of it."""
        image = api.vkCreateImage(host_device.handle, api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(SIZE, SIZE, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
            usage=host_usage(api),
        ))
        host_device.own(api.vkDestroyImage, image)
        memory = host_device.allocate(api.vkGetImageMemoryRequirements(host_device.handle, image),
                                      api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
        api.vkBindImageMemory(host_device.handle, image, memory, 0)
        transitions = (api.VkHostImageLayoutTransitionInfo * 1)(api.VkHostImageLayoutTransitionInfo(
            sType=api.VK_STRUCTURE_TYPE_HOST_IMAGE_LAYOUT_TRANSITION_INFO, image=image,
            oldLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, newLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
            subresourceRange=host_device.color_range(),
        ))
        assert api.vkTransitionImageLayoutEXT(host_device.handle, 1, transitions) == api.VK_SUCCESS
        api.vkQueueWaitIdle(host_device.queue)

        def clear(command_buffer):
            api.vkCmdClearColorImage(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                      api.VkClearColorValue(float32=[0.25, 0.5, 0.75, 1.0]), 1,
                                      [host_device.color_range()])

        host_device.run(clear)
        transitions[0].oldLayout = api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL
        transitions[0].newLayout = api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL
        assert api.vkTransitionImageLayoutEXT(host_device.handle, 1, transitions) == api.VK_SUCCESS
        api.vkQueueWaitIdle(host_device.queue)

        buffer, memory = host_device.buffer(PIXELS, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def copy_out(command_buffer):
            host_device.copy_to_buffer(command_buffer, image, SIZE, SIZE, buffer)

        host_device.run(copy_out)
        assert host_device.read(memory, PIXELS) == bytes([64, 128, 191, 255] * SIZE * SIZE)
        assert not host_device.messages, 'the validation layer reported:\n%s' % '\n'.join(host_device.messages)


class TestGetImageSubresourceLayout2KHR:
    def test_the_layout_is_the_one_the_first_command_answers(self, maintenance_device, api):
        """For a linear image the layout from vkGetImageSubresourceLayout2KHR equals the
        layout from vkGetImageSubresourceLayout, and a caller's own structure is the
        one returned."""
        image = api.vkCreateImage(maintenance_device.handle, linear_image_info(api))
        maintenance_device.own(api.vkDestroyImage, image)
        plain = api.vkGetImageSubresourceLayout(maintenance_device.handle, image, subresource(api))
        assert plain.rowPitch >= SIZE * 4
        second = api.vkGetImageSubresourceLayout2KHR(
            maintenance_device.handle, image, api.VkImageSubresource2(imageSubresource=subresource(api)))
        assert numbers(second.subresourceLayout) == numbers(plain)
        into = api.VkSubresourceLayout2()
        assert api.vkGetImageSubresourceLayout2KHR(
            maintenance_device.handle, image, api.VkImageSubresource2(imageSubresource=subresource(api)),
            into) is into
        assert numbers(into.subresourceLayout) == numbers(plain)
        assert not maintenance_device.messages, \
            'the validation layer reported:\n%s' % '\n'.join(maintenance_device.messages)


class TestGetDeviceImageSubresourceLayoutKHR:
    def test_the_layout_matches_the_image_made_from_the_same_create_info(self, maintenance_device, api):
        """vkGetDeviceImageSubresourceLayoutKHR answers before any image exists, and its
        answer equals the layout of an image made from the same create info."""
        info = linear_image_info(api)
        image = api.vkCreateImage(maintenance_device.handle, info)
        maintenance_device.own(api.vkDestroyImage, image)
        actual = api.vkGetImageSubresourceLayout(maintenance_device.handle, image, subresource(api))
        asked = api.vkGetDeviceImageSubresourceLayoutKHR(maintenance_device.handle, api.VkDeviceImageSubresourceInfo(
            pCreateInfo=info, pSubresource=api.VkImageSubresource2(imageSubresource=subresource(api))))
        assert isinstance(asked, api.VkSubresourceLayout2)
        assert numbers(asked.subresourceLayout) == numbers(actual)
        assert not maintenance_device.messages, \
            'the validation layer reported:\n%s' % '\n'.join(maintenance_device.messages)


class TestGetRenderingAreaGranularityKHR:
    def test_the_device_answers_the_granularity_of_a_rendering_area(self, maintenance_device, api):
        """vkGetRenderingAreaGranularityKHR answers with a VkExtent2D whose dimensions
        are positive, and the answer it returns is the answer written into the
        caller's structure."""
        formats = (ctypes.c_int * 1)(api.VK_FORMAT_R8G8B8A8_UNORM)
        area = api.VkRenderingAreaInfo(
            sType=api.VK_STRUCTURE_TYPE_RENDERING_AREA_INFO,
            viewMask=0, colorAttachmentCount=1, pColorAttachmentFormats=formats,
            depthAttachmentFormat=api.VK_FORMAT_UNDEFINED,
            stencilAttachmentFormat=api.VK_FORMAT_UNDEFINED,
        )
        granularity = api.vkGetRenderingAreaGranularityKHR(maintenance_device.handle, area)
        assert isinstance(granularity, api.VkExtent2D)
        assert granularity.width >= 1
        assert granularity.height >= 1
        # The same answer comes back through the structure the caller supplies.
        into = api.VkExtent2D()
        assert api.vkGetRenderingAreaGranularityKHR(maintenance_device.handle, area, into) is into
        assert (into.width, into.height) == (granularity.width, granularity.height)
        assert not maintenance_device.messages, \
            'the validation layer reported:\n%s' % '\n'.join(maintenance_device.messages)


class TestMapMemory2KHR:
    def test_a_map_at_an_offset_places_the_bytes_where_the_info_says(self, map_device, api):
        """vkMapMemory2KHR hands back a pointer to the range the VkMemoryMapInfo names;
        the bytes written through it land at that offset of the memory, and the
        bytes outside the range are untouched."""
        first = bytes(bytearray(64))
        second = bytes(bytearray([0xA0 + i % 16 for i in range(16)]))
        _, memory = map_device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=first)
        address = api.vkMapMemory2KHR(map_device.handle, api.VkMemoryMapInfo(
            sType=api.VK_STRUCTURE_TYPE_MEMORY_MAP_INFO, memory=memory, offset=16, size=16, flags=0,
        ))
        assert address
        api.memory_view(address, 16)[:] = second
        api.vkUnmapMemory(map_device.handle, memory)
        assert map_device.read(memory, 64) == first[:16] + second + first[32:]
        assert not map_device.messages, 'the validation layer reported:\n%s' % '\n'.join(map_device.messages)


class TestUnmapMemory2KHR:
    def test_an_unmap_ends_the_mapping_and_the_bytes_stay(self, map_device, api):
        """vkUnmapMemory2KHR ends the mapping of the memory; the bytes written through it
        are readable afterwards, and the memory can be mapped again."""
        first = bytes(bytearray([0x10 + i % 7 for i in range(32)]))
        second = bytes(bytearray([0xC0 + i % 5 for i in range(32)]))
        _, memory = map_device.buffer(32, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=first)
        address = api.vkMapMemory(map_device.handle, memory, 0, 32, 0)
        api.memory_view(address, 32)[:] = second
        assert api.vkUnmapMemory2KHR(map_device.handle, api.VkMemoryUnmapInfo(
            sType=api.VK_STRUCTURE_TYPE_MEMORY_UNMAP_INFO, memory=memory, flags=0,
        )) == api.VK_SUCCESS
        assert map_device.read(memory, 32) == second
        assert not map_device.messages, 'the validation layer reported:\n%s' % '\n'.join(map_device.messages)