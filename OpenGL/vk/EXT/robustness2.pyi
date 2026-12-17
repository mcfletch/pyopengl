"""The names VK_EXT_robustness2 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_ROBUSTNESS_2_EXTENSION_NAME as VK_EXT_ROBUSTNESS_2_EXTENSION_NAME,
    VK_EXT_ROBUSTNESS_2_SPEC_VERSION as VK_EXT_ROBUSTNESS_2_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ROBUSTNESS_2_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ROBUSTNESS_2_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ROBUSTNESS_2_PROPERTIES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ROBUSTNESS_2_PROPERTIES_EXT,
    VkPhysicalDeviceRobustness2FeaturesEXT as VkPhysicalDeviceRobustness2FeaturesEXT,
    VkPhysicalDeviceRobustness2PropertiesEXT as VkPhysicalDeviceRobustness2PropertiesEXT,
)

def vkInitRobustness2EXT(physicalDevice: int | None = None) -> bool: ...
