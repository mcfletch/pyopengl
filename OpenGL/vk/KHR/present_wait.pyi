"""The names VK_KHR_present_wait declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_PRESENT_WAIT_EXTENSION_NAME as VK_KHR_PRESENT_WAIT_EXTENSION_NAME,
    VK_KHR_PRESENT_WAIT_SPEC_VERSION as VK_KHR_PRESENT_WAIT_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_WAIT_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_WAIT_FEATURES_KHR,
    VkPhysicalDevicePresentWaitFeaturesKHR as VkPhysicalDevicePresentWaitFeaturesKHR,
    vkWaitForPresentKHR as vkWaitForPresentKHR,
)

def vkInitPresentWaitKHR(physicalDevice: int | None = None) -> bool: ...
