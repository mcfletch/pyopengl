"""Surface and presentation commands on a headless surface: vkDestroySurfaceKHR,
vkGetPhysicalDeviceSurfaceCapabilitiesKHR, vkWaitForPresentKHR and vkWaitForPresent2KHR."""

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

HEADLESS = 'VK_EXT_headless_surface'
SURFACE = 'VK_KHR_surface'
SWAPCHAIN = 'VK_KHR_swapchain'
TIMEOUT = 10 ** 10


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def silent(made, unknown=()):
    """Assert the validation layer said nothing, except what ``unknown`` names: a layer older than an
    extension reports its structures and flags as unknown, and checks the rest."""
    messages = [text for text in made.messages if not any(known in text for known in unknown)]
    assert not messages, 'the validation layer reported:\n%s' % '\n'.join(messages)
    made.messages.clear()


def swapchain_on(api, made, surface, flags=0):
    """A swapchain of ``surface`` at its smallest extent, and the capabilities it was made from."""
    capabilities = api.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(made.physical, surface)
    formats = api.vkGetPhysicalDeviceSurfaceFormatsKHR(made.physical, surface)
    swapchain = api.vkCreateSwapchainKHR(made.handle, api.VkSwapchainCreateInfoKHR(
        flags=flags, surface=surface, minImageCount=capabilities.minImageCount or 2,
        imageFormat=formats[0].format, imageColorSpace=formats[0].colorSpace,
        imageExtent=capabilities.minImageExtent, imageArrayLayers=1,
        imageUsage=api.VK_IMAGE_USAGE_TRANSFER_DST_BIT, imageSharingMode=api.VK_SHARING_MODE_EXCLUSIVE,
        preTransform=capabilities.currentTransform, compositeAlpha=api.VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR,
        presentMode=api.VK_PRESENT_MODE_FIFO_KHR, clipped=api.VK_TRUE))
    return swapchain, capabilities


def present_once(api, made, swapchain, chained):
    """Acquire an image of ``swapchain``, put it in the present layout and present it with the
    structure ``chained`` after the present info."""
    images = api.vkGetSwapchainImagesKHR(made.handle, swapchain)
    fence = api.vkCreateFence(made.handle, api.VkFenceCreateInfo())
    try:
        result, index = api.vkAcquireNextImageKHR(made.handle, swapchain, TIMEOUT, 0, fence)
        assert result == api.VK_SUCCESS
        assert api.vkWaitForFences(made.handle, 1, [fence], True, TIMEOUT) == api.VK_SUCCESS
        image = images[index]
        made.run(lambda command_buffer: made.transition(
            command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED, api.VK_IMAGE_LAYOUT_PRESENT_SRC_KHR))
        result = api.vkQueuePresentKHR(made.queue, api.VkPresentInfoKHR(
            pNext=chained, swapchainCount=1, pSwapchains=[swapchain], pImageIndices=[index]))
        assert result in (api.VK_SUCCESS, api.VK_SUBOPTIMAL_KHR)
    finally:
        api.vkDestroyFence(made.handle, fence)


class TestSurfaceKHR:
    def test_a_surface_answers_its_capabilities_and_is_destroyed_without_callbacks(self, api):
        """vkGetPhysicalDeviceSurfaceCapabilitiesKHR describes a headless surface: at least one
        image, extents that order, the colour attachment usage the swapchain needs.
        vkDestroySurfaceKHR with no allocation callbacks destroys it."""
        made = Device(api, instance_extensions=(HEADLESS, SURFACE), extensions=(SWAPCHAIN,))
        try:
            surface = api.vkCreateHeadlessSurfaceEXT(made.instance, api.VkHeadlessSurfaceCreateInfoEXT())
            try:
                capabilities = api.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(made.physical, surface)
                assert capabilities.minImageCount >= 1
                assert capabilities.maxImageCount == 0 or capabilities.maxImageCount >= capabilities.minImageCount
                assert capabilities.minImageExtent.width <= capabilities.maxImageExtent.width
                assert capabilities.minImageExtent.height <= capabilities.maxImageExtent.height
                assert capabilities.maxImageArrayLayers >= 1
                assert capabilities.supportedUsageFlags & api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
            finally:
                api.vkDestroySurfaceKHR(made.instance, surface)
            silent(made)
        finally:
            made.close()


class TestWaitForPresentKHR:
    def test_a_present_with_an_id_is_accepted_and_the_wait_command_resolves(self, api):
        """A present chained with VkPresentIdKHR names its id on a swapchain of a device with
        present wait enabled, and vkWaitForPresentKHR resolves on that device.  The wait is not
        called: the Mesa headless swapchain, the only one this suite can make, has no wait, and
        the call jumps through a null pointer in the loader's dispatch of both the radeon
        and llvmpipe drivers, with or without the validation layer, and from plain ctypes."""
        made = Device(
            api, instance_extensions=(HEADLESS, SURFACE),
            extensions=(SWAPCHAIN, 'VK_KHR_present_id', 'VK_KHR_present_wait'),
            features=api.VkPhysicalDevicePresentIdFeaturesKHR(
                presentId=True, pNext=api.VkPhysicalDevicePresentWaitFeaturesKHR(presentWait=True)))
        try:
            surface = api.vkCreateHeadlessSurfaceEXT(made.instance, api.VkHeadlessSurfaceCreateInfoEXT())
            try:
                swapchain, _ = swapchain_on(api, made, surface)
                try:
                    present_once(
                        api, made, swapchain, api.VkPresentIdKHR(swapchainCount=1, pPresentIds=[7]))
                    assert api.vkWaitForPresentKHR.available(made.handle)
                    silent(made)
                finally:
                    api.vkDeviceWaitIdle(made.handle)
                    api.vkDestroySwapchainKHR(made.handle, swapchain)
            finally:
                api.vkDestroySurfaceKHR(made.instance, surface)
        finally:
            made.close()


class TestWaitForPresent2KHR:
    def test_a_present_with_an_id_is_accepted_and_the_wait_command_resolves(self, api):
        """A swapchain made for present wait 2 takes the ids of VkPresentId2KHR, and
        vkWaitForPresent2KHR resolves on its device.  The wait is not called, for the reason
        given for vkWaitForPresentKHR."""
        made = Device(
            api, instance_extensions=(HEADLESS, SURFACE, 'VK_KHR_get_surface_capabilities2'),
            extensions=(SWAPCHAIN, 'VK_KHR_present_id2', 'VK_KHR_present_wait2'),
            features=api.VkPhysicalDevicePresentId2FeaturesKHR(
                presentId2=True, pNext=api.VkPhysicalDevicePresentWait2FeaturesKHR(presentWait2=True)))
        try:
            surface = api.vkCreateHeadlessSurfaceEXT(made.instance, api.VkHeadlessSurfaceCreateInfoEXT())
            try:
                swapchain, _ = swapchain_on(
                    api, made, surface, flags=api.VK_SWAPCHAIN_CREATE_PRESENT_ID_2_BIT_KHR
                    | api.VK_SWAPCHAIN_CREATE_PRESENT_WAIT_2_BIT_KHR)
                try:
                    present_once(
                        api, made, swapchain, api.VkPresentId2KHR(swapchainCount=1, pPresentIds=[9]))
                    assert api.vkWaitForPresent2KHR.available(made.handle)
                    silent(made, ('unknown VkStructureType', 'flag bits that are not recognized'))
                finally:
                    api.vkDeviceWaitIdle(made.handle)
                    api.vkDestroySwapchainKHR(made.handle, swapchain)
            finally:
                api.vkDestroySurfaceKHR(made.instance, surface)
        finally:
            made.close()
