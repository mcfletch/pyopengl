"""The names VK_KHR_present_id declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_PRESENT_ID_EXTENSION_NAME as VK_KHR_PRESENT_ID_EXTENSION_NAME,
    VK_KHR_PRESENT_ID_SPEC_VERSION as VK_KHR_PRESENT_ID_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_ID_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_ID_FEATURES_KHR,
    VK_STRUCTURE_TYPE_PRESENT_ID_KHR as VK_STRUCTURE_TYPE_PRESENT_ID_KHR,
    VkPhysicalDevicePresentIdFeaturesKHR as VkPhysicalDevicePresentIdFeaturesKHR,
    VkPresentIdKHR as VkPresentIdKHR,
)

def vkInitPresentIdKHR(physicalDevice: int | None = None) -> bool: ...
