"""The names VK_EXT_depth_clamp_zero_one declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_DEPTH_CLAMP_ZERO_ONE_EXTENSION_NAME as VK_EXT_DEPTH_CLAMP_ZERO_ONE_EXTENSION_NAME,
    VK_EXT_DEPTH_CLAMP_ZERO_ONE_SPEC_VERSION as VK_EXT_DEPTH_CLAMP_ZERO_ONE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DEPTH_CLAMP_ZERO_ONE_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DEPTH_CLAMP_ZERO_ONE_FEATURES_EXT,
    VkPhysicalDeviceDepthClampZeroOneFeaturesEXT as VkPhysicalDeviceDepthClampZeroOneFeaturesEXT,
)

def vkInitDepthClampZeroOneEXT(physicalDevice: int | None = None) -> bool: ...
