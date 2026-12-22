"""The names VK_KHR_display_swapchain declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_ERROR_INCOMPATIBLE_DISPLAY_KHR as VK_ERROR_INCOMPATIBLE_DISPLAY_KHR,
    VK_KHR_DISPLAY_SWAPCHAIN_EXTENSION_NAME as VK_KHR_DISPLAY_SWAPCHAIN_EXTENSION_NAME,
    VK_KHR_DISPLAY_SWAPCHAIN_SPEC_VERSION as VK_KHR_DISPLAY_SWAPCHAIN_SPEC_VERSION,
    VK_STRUCTURE_TYPE_DISPLAY_PRESENT_INFO_KHR as VK_STRUCTURE_TYPE_DISPLAY_PRESENT_INFO_KHR,
    VkDisplayPresentInfoKHR as VkDisplayPresentInfoKHR,
    vkCreateSharedSwapchainsKHR as vkCreateSharedSwapchainsKHR,
)

def vkInitDisplaySwapchainKHR(physicalDevice: int | None = None) -> bool: ...
