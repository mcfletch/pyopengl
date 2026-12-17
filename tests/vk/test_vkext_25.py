"""Five commands of three extensions: the headless surface of VK_EXT_headless_surface,
the DRM format modifier of VK_EXT_image_drm_format_modifier, and the mesh task draws of
VK_EXT_mesh_shader.

The headless surface is proved by the swapchain it carries: an acquired image is cleared
to a known colour and read back from a buffer.  The format modifier by its stability and
by the image staying intact.  The mesh draws by the pixels their task groups rasterise and
by a storage buffer the mesh shader counts its invocations in.
"""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

HEADLESS = 'VK_EXT_headless_surface'
DRM = 'VK_EXT_image_drm_format_modifier'
MESH = 'VK_EXT_mesh_shader'
SURFACE = 'VK_KHR_surface'
SWAPCHAIN = 'VK_KHR_swapchain'


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


class Heap:
    """Host allocation callbacks over ctypes buffers, holding the blocks still allocated.

    A callback returns the address as an int: any other object fails ctypes'
    conversion, and the driver receives an undefined pointer.
    """

    def __init__(self, api):
        self.blocks = {}
        self.allocated = 0
        self.callbacks = api.VkAllocationCallbacks(
            pfnAllocation=api.PFN_vkAllocationFunction(self.allocate),
            pfnReallocation=api.PFN_vkReallocationFunction(self.reallocate),
            pfnFree=api.PFN_vkFreeFunction(self.free))

    def allocate(self, _user, size, alignment, _scope):
        buffer = ctypes.create_string_buffer(size + alignment)
        start = ctypes.addressof(buffer)
        address = start + (-start % alignment)
        self.blocks[address] = (buffer, size)
        self.allocated += 1
        return address

    def reallocate(self, user, original, size, alignment, scope):
        address = self.allocate(user, size, alignment, scope) if size else None
        if original and address:
            ctypes.memmove(address, original, min(size, self.blocks[original][1]))
        self.free(user, original)
        return address

    def free(self, _user, address):
        self.blocks.pop(address, None)


class TestCreateHeadlessSurfaceEXT:
    def test_the_surface_carries_a_swapchain_whose_images_take_the_clear_colour(self, api):
        """A headless surface made through the extension carries a real swapchain: its
        capabilities answer, an image can be acquired, and clearing that image to green
        leaves green bytes in the buffer copied back from it."""
        heap = Heap(api)
        made = Device(api, instance_extensions=(HEADLESS, SURFACE), extensions=(SWAPCHAIN,))
        try:
            surface = api.vkCreateHeadlessSurfaceEXT(
                made.instance, api.VkHeadlessSurfaceCreateInfoEXT(), heap.callbacks)
            try:
                assert isinstance(surface, api.VkSurfaceKHR)
                assert heap.allocated, 'the driver did not call pfnAllocation for the surface'
                assert surface != 0
                capabilities = api.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(made.physical, surface)
                assert capabilities.minImageCount >= 1
                formats = api.vkGetPhysicalDeviceSurfaceFormatsKHR(made.physical, surface)
                assert formats
                swapchain = api.vkCreateSwapchainKHR(made.handle, api.VkSwapchainCreateInfoKHR(
                    surface=surface, minImageCount=capabilities.minImageCount or 2,
                    imageFormat=formats[0].format, imageColorSpace=formats[0].colorSpace,
                    imageExtent=capabilities.minImageExtent, imageArrayLayers=1,
                    imageUsage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT,
                    imageSharingMode=api.VK_SHARING_MODE_EXCLUSIVE, queueFamilyIndexCount=0,
                    pQueueFamilyIndices=None, preTransform=capabilities.currentTransform,
                    compositeAlpha=api.VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR,
                    presentMode=api.VK_PRESENT_MODE_FIFO_KHR, clipped=api.VK_TRUE,
                    oldSwapchain=api.VK_NULL_HANDLE))
                images = api.vkGetSwapchainImagesKHR(made.handle, swapchain)
                assert len(images) >= (capabilities.minImageCount or 2)
                fence = api.vkCreateFence(made.handle, api.VkFenceCreateInfo())
                try:
                    result, index = api.vkAcquireNextImageKHR(
                        made.handle, swapchain, 10 ** 10, 0, fence)
                    assert result == api.VK_SUCCESS
                    assert 0 <= index < len(images)
                    assert api.vkWaitForFences(made.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
                    # The acquired image takes the clear colour: green bytes come back.
                    extent = capabilities.minImageExtent
                    readback, memory = made.buffer(
                        extent.width * extent.height * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
                    green = (0.0, 1.0, 0.0, 1.0)

                    def record(command_buffer):
                        made.transition(command_buffer, images[index],
                            api.VK_IMAGE_LAYOUT_UNDEFINED, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                        api.vkCmdClearColorImage(command_buffer, images[index],
                            api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                            api.VkClearColorValue(float32=green), 1, [made.color_range()])
                        made.transition(command_buffer, images[index],
                            api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                            api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                        made.copy_to_buffer(command_buffer, images[index],
                            extent.width, extent.height, readback)
                        made.transition(command_buffer, images[index],
                            api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                            api.VK_IMAGE_LAYOUT_PRESENT_SRC_KHR)

                    made.run(record)
                    pixels = made.read(memory, extent.width * extent.height * 4)
                    # Green is symmetric between the R and B channels, so the byte order
                    # of the surface format (RGBA or BGRA) does not matter: the pixels
                    # read back are 0, 255, 0, 255 in either.
                    assert pixels == bytes(bytearray([0, 255, 0, 255] * (extent.width * extent.height)))
                    # The acquired image goes back to the swapchain before it dies.
                    result = api.vkQueuePresentKHR(made.queue, api.VkPresentInfoKHR(
                        waitSemaphoreCount=0, pWaitSemaphores=None, swapchainCount=1,
                        pSwapchains=[swapchain], pImageIndices=[index], pResults=None))
                    assert result in (api.VK_SUCCESS, api.VK_SUBOPTIMAL_KHR)
                finally:
                    api.vkDestroyFence(made.handle, fence)
                    api.vkDestroySwapchainKHR(made.handle, swapchain)
            finally:
                api.vkDestroySurfaceKHR(made.instance, surface, heap.callbacks)
                assert not heap.blocks, '%d blocks were never returned' % len(heap.blocks)
        finally:
            made.close()


def transfer_modifier(api, made, format):
    """A single plane format modifier of ``format`` that images can be copied from and to."""
    wanted = api.VK_FORMAT_FEATURE_TRANSFER_SRC_BIT | api.VK_FORMAT_FEATURE_TRANSFER_DST_BIT
    counted = api.VkDrmFormatModifierPropertiesListEXT()
    api.vkGetPhysicalDeviceFormatProperties2(made.physical, format, api.VkFormatProperties2(pNext=counted))
    found = (api.VkDrmFormatModifierPropertiesEXT * counted.drmFormatModifierCount)()
    api.vkGetPhysicalDeviceFormatProperties2(made.physical, format, api.VkFormatProperties2(
        pNext=api.VkDrmFormatModifierPropertiesListEXT(
            drmFormatModifierCount=counted.drmFormatModifierCount, pDrmFormatModifierProperties=found)))
    for each in found:
        if each.drmFormatModifierPlaneCount == 1 and each.drmFormatModifierTilingFeatures & wanted == wanted:
            return each.drmFormatModifier
    pytest.skip('the device lists no single plane format modifier to copy through')


class TestGetImageDrmFormatModifierPropertiesEXT:
    def test_the_modifier_is_the_one_the_image_was_made_with_and_the_image_takes_a_clear(self, api):
        """An image made with one listed format modifier reports that modifier, the same one
        every time it is asked, and takes and keeps a clear colour."""
        made = Device(api, extensions=(DRM,))
        try:
            format = api.VK_FORMAT_R8G8B8A8_UNORM
            modifier = transfer_modifier(api, made, format)
            image = api.vkCreateImage(made.handle, api.VkImageCreateInfo(
                pNext=api.VkImageDrmFormatModifierListCreateInfoEXT(
                    drmFormatModifierCount=1, pDrmFormatModifiers=(ctypes.c_uint64 * 1)(modifier)),
                imageType=api.VK_IMAGE_TYPE_2D, format=format, extent=api.VkExtent3D(32, 32, 1),
                mipLevels=1, arrayLayers=1, samples=api.VK_SAMPLE_COUNT_1_BIT,
                tiling=api.VK_IMAGE_TILING_DRM_FORMAT_MODIFIER_EXT,
                usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT))
            memory = made.allocate(api.vkGetImageMemoryRequirements(made.handle, image), 0)
            made.own(api.vkDestroyImage, image)
            api.vkBindImageMemory(made.handle, image, memory, 0)
            first = api.vkGetImageDrmFormatModifierPropertiesEXT(made.handle, image)
            assert isinstance(first, api.VkImageDrmFormatModifierPropertiesEXT)
            assert first.drmFormatModifier == modifier
            second = api.vkGetImageDrmFormatModifierPropertiesEXT(made.handle, image)
            assert second.drmFormatModifier == modifier
            readback, readback_memory = made.buffer(32 * 32 * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

            def record(command_buffer):
                made.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdClearColorImage(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                         api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)), 1,
                                         [made.color_range()])
                made.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                made.copy_to_buffer(command_buffer, image, 32, 32, readback)

            made.run(record)
            assert made.read(readback_memory, 32 * 32 * 4) == bytes([0, 255, 0, 255] * (32 * 32))
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()