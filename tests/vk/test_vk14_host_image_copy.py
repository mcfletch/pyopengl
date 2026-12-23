"""The Vulkan 1.4 copies between host memory and images, and the subresource layout queries."""

from __future__ import annotations

import ctypes

import pytest
from vkharness import Api, Device, feature_device, silent

#: The side of every image this file copies, in pixels.
SIZE = 16

#: The bytes of one RGBA8 image of ``SIZE`` square pixels.
PIXELS = SIZE * SIZE * 4


@pytest.fixture
def device(api: Api):
    """A Vulkan 1.4 device."""
    made = Device(api, version=api.VK_API_VERSION_1_4)
    yield made
    made.close()


@pytest.fixture
def host_device(api: Api):
    """A Vulkan 1.4 device with the hostImageCopy feature."""
    made = feature_device(api, hostImageCopy=True)
    yield made
    made.close()


def pattern() -> bytes:
    """The bytes every copy in this file moves: at index ``i`` the value ``i * 7 % 251``."""
    return bytes(bytearray((index * 7) % 251 for index in range(PIXELS)))


def host_image(device: Device, api: Api) -> int:
    """A 16 x 16 RGBA image in the general layout, which the host and the queue can both copy."""
    usage = (api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
             | api.VK_IMAGE_USAGE_HOST_TRANSFER_BIT)
    try:
        api.vkGetPhysicalDeviceImageFormatProperties(
            device.physical, api.VK_FORMAT_R8G8B8A8_UNORM, api.VK_IMAGE_TYPE_2D,
            api.VK_IMAGE_TILING_OPTIMAL, usage, 0)
    except api.VkError:
        pytest.skip('the device cannot copy to and from RGBA8 images from the host')
    image, _ = device.image(SIZE, SIZE, usage)
    api.vkTransitionImageLayout(device.handle, 1, [api.VkHostImageLayoutTransitionInfo(
        image=image, oldLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, newLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        subresourceRange=device.color_range())])
    return image


def layers(api: Api):
    """The subresource of the whole colour aspect of a 2D image: mip level 0, layer 0."""
    return api.VkImageSubresourceLayers(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1)


def host_write(device: Device, api: Api, image, data) -> None:
    """The host copies ``data`` into the whole of ``image``."""
    block = ctypes.create_string_buffer(data, len(data))
    api.vkCopyMemoryToImage(device.handle, api.VkCopyMemoryToImageInfo(
        dstImage=image, dstImageLayout=api.VK_IMAGE_LAYOUT_GENERAL, regionCount=1, pRegions=[
            api.VkMemoryToImageCopy(pHostPointer=ctypes.addressof(block), imageSubresource=layers(api),
                                    imageExtent=api.VkExtent3D(SIZE, SIZE, 1))]))


def host_read(device: Device, api: Api, image) -> bytes:
    """The host copies the whole of ``image`` out into memory of its own."""
    block = ctypes.create_string_buffer(PIXELS)
    api.vkCopyImageToMemory(device.handle, api.VkCopyImageToMemoryInfo(
        srcImage=image, srcImageLayout=api.VK_IMAGE_LAYOUT_GENERAL, regionCount=1, pRegions=[
            api.VkImageToMemoryCopy(pHostPointer=ctypes.addressof(block), imageSubresource=layers(api),
                                    imageExtent=api.VkExtent3D(SIZE, SIZE, 1))]))
    return block.raw


def queue_read(device: Device, api: Api, image) -> bytes:
    """The pixels of a general-layout ``image``, copied out by the queue."""
    buffer, memory = device.buffer(PIXELS, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

    def record(command_buffer):
        device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                          api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
        device.copy_to_buffer(command_buffer, image, SIZE, SIZE, buffer)

    device.run(record)
    return device.read(memory, PIXELS)


class TestCopyMemoryToImage:
    def test_the_queue_reads_the_pixels_the_host_wrote(self, host_device: Device, api: Api):
        """The host copies a pattern into an image, and a copy by the queue out of that
        image returns the same bytes."""
        image = host_image(host_device, api)
        host_write(host_device, api, image, pattern())
        assert queue_read(host_device, api, image) == pattern()
        silent(host_device)


class TestCopyImageToMemory:
    def test_the_host_reads_the_pixels_the_queue_wrote(self, host_device: Device, api: Api):
        """An image the queue filled from a buffer is copied by the host into memory of the
        caller's, and the bytes match."""
        image = host_image(host_device, api)
        source, _ = host_device.buffer(PIXELS, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=pattern())

        def record(command_buffer):
            api.vkCmdCopyBufferToImage(command_buffer, source, image, api.VK_IMAGE_LAYOUT_GENERAL, 1, [
                api.VkBufferImageCopy(imageSubresource=layers(api), imageExtent=api.VkExtent3D(SIZE, SIZE, 1))])

        host_device.run(record)
        assert host_read(host_device, api, image) == pattern()
        silent(host_device)


class TestCopyImageToImage:
    def test_the_pixels_arrive_in_the_other_image(self, host_device: Device, api: Api):
        """A pattern written to one image is copied by the host to a second image, which the
        host then reads back."""
        first = host_image(host_device, api)
        second = host_image(host_device, api)
        host_write(host_device, api, first, pattern())
        api.vkCopyImageToImage(host_device.handle, api.VkCopyImageToImageInfo(
            srcImage=first, srcImageLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            dstImage=second, dstImageLayout=api.VK_IMAGE_LAYOUT_GENERAL, regionCount=1, pRegions=[
                api.VkImageCopy2(srcSubresource=layers(api), dstSubresource=layers(api),
                                 extent=api.VkExtent3D(SIZE, SIZE, 1))]))
        assert host_read(host_device, api, second) == pattern()
        silent(host_device)


def linear_image_info(api: Api):
    """A 16 x 16 RGBA image create info in the linear tiling."""
    return api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
        extent=api.VkExtent3D(SIZE, SIZE, 1), mipLevels=1, arrayLayers=1,
        samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_LINEAR,
        usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)


def subresource(api: Api):
    """The subresource of the colour aspect of a 2D image at mip level 0, layer 0."""
    return api.VkImageSubresource(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, arrayLayer=0)


def numbers(layout):
    """The size and pitch fields of a subresource layout, as one tuple."""
    return (layout.offset, layout.size, layout.rowPitch, layout.arrayPitch, layout.depthPitch)


class TestImageSubresourceLayout2:
    def test_the_layout_is_the_one_the_first_command_answers(self, device: Device, api: Api):
        """For a linear image the layout from vkGetImageSubresourceLayout2 equals the layout from
        vkGetImageSubresourceLayout, and a caller's own structure is the one returned."""
        image = api.vkCreateImage(device.handle, linear_image_info(api))
        device.own(api.vkDestroyImage, image)
        plain = api.vkGetImageSubresourceLayout(device.handle, image, subresource(api))
        assert plain.rowPitch >= SIZE * 4
        second = api.vkGetImageSubresourceLayout2(
            device.handle, image, api.VkImageSubresource2(imageSubresource=subresource(api)))
        assert numbers(second.subresourceLayout) == numbers(plain)
        into = api.VkSubresourceLayout2()
        assert api.vkGetImageSubresourceLayout2(
            device.handle, image, api.VkImageSubresource2(imageSubresource=subresource(api)), into) is into
        assert numbers(into.subresourceLayout) == numbers(plain)
        silent(device)


class TestDeviceImageSubresourceLayout:
    def test_the_layout_matches_the_image_made_from_the_same_create_info(self, device: Device, api: Api):
        """vkGetDeviceImageSubresourceLayout answers before any image exists, and its answer
        equals the layout of an image made from the same create info."""
        info = linear_image_info(api)
        image = api.vkCreateImage(device.handle, info)
        device.own(api.vkDestroyImage, image)
        actual = api.vkGetImageSubresourceLayout(device.handle, image, subresource(api))
        asked = api.vkGetDeviceImageSubresourceLayout(device.handle, api.VkDeviceImageSubresourceInfo(
            pCreateInfo=info, pSubresource=api.VkImageSubresource2(imageSubresource=subresource(api))))
        assert isinstance(asked, api.VkSubresourceLayout2)
        assert numbers(asked.subresourceLayout) == numbers(actual)
        silent(device)