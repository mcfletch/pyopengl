"""The names VK_KHR_robustness2 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_ROBUSTNESS_2_EXTENSION_NAME as VK_KHR_ROBUSTNESS_2_EXTENSION_NAME,
    VK_KHR_ROBUSTNESS_2_SPEC_VERSION as VK_KHR_ROBUSTNESS_2_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ROBUSTNESS_2_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ROBUSTNESS_2_FEATURES_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ROBUSTNESS_2_PROPERTIES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ROBUSTNESS_2_PROPERTIES_KHR,
    VkPhysicalDeviceRobustness2FeaturesKHR as VkPhysicalDeviceRobustness2FeaturesKHR,
    VkPhysicalDeviceRobustness2PropertiesKHR as VkPhysicalDeviceRobustness2PropertiesKHR,
)

def vkInitRobustness2KHR(physicalDevice: int | None = None) -> bool: ...
