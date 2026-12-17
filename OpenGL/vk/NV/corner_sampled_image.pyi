"""The names VK_NV_corner_sampled_image declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_IMAGE_CREATE_CORNER_SAMPLED_BIT_NV as VK_IMAGE_CREATE_CORNER_SAMPLED_BIT_NV,
    VK_NV_CORNER_SAMPLED_IMAGE_EXTENSION_NAME as VK_NV_CORNER_SAMPLED_IMAGE_EXTENSION_NAME,
    VK_NV_CORNER_SAMPLED_IMAGE_SPEC_VERSION as VK_NV_CORNER_SAMPLED_IMAGE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_CORNER_SAMPLED_IMAGE_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_CORNER_SAMPLED_IMAGE_FEATURES_NV,
    VkPhysicalDeviceCornerSampledImageFeaturesNV as VkPhysicalDeviceCornerSampledImageFeaturesNV,
)

def vkInitCornerSampledImageNV(physicalDevice: int | None = None) -> bool: ...
