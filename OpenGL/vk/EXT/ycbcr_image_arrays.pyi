"""The names VK_EXT_ycbcr_image_arrays declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_YCBCR_IMAGE_ARRAYS_EXTENSION_NAME as VK_EXT_YCBCR_IMAGE_ARRAYS_EXTENSION_NAME,
    VK_EXT_YCBCR_IMAGE_ARRAYS_SPEC_VERSION as VK_EXT_YCBCR_IMAGE_ARRAYS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_YCBCR_IMAGE_ARRAYS_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_YCBCR_IMAGE_ARRAYS_FEATURES_EXT,
    VkPhysicalDeviceYcbcrImageArraysFeaturesEXT as VkPhysicalDeviceYcbcrImageArraysFeaturesEXT,
)

def vkInitYcbcrImageArraysEXT(physicalDevice: int | None = None) -> bool: ...
