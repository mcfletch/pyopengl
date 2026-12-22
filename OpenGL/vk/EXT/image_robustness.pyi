"""The names VK_EXT_image_robustness declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_IMAGE_ROBUSTNESS_EXTENSION_NAME as VK_EXT_IMAGE_ROBUSTNESS_EXTENSION_NAME,
    VK_EXT_IMAGE_ROBUSTNESS_SPEC_VERSION as VK_EXT_IMAGE_ROBUSTNESS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_IMAGE_ROBUSTNESS_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_IMAGE_ROBUSTNESS_FEATURES_EXT,
    VkPhysicalDeviceImageRobustnessFeaturesEXT as VkPhysicalDeviceImageRobustnessFeaturesEXT,
)

def vkInitImageRobustnessEXT(physicalDevice: int | None = None) -> bool: ...
