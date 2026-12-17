"""The names VK_NV_ycbcr_image_mipmaps declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_YCBCR_IMAGE_MIPMAPS_EXTENSION_NAME as VK_NV_YCBCR_IMAGE_MIPMAPS_EXTENSION_NAME,
    VK_NV_YCBCR_IMAGE_MIPMAPS_SPEC_VERSION as VK_NV_YCBCR_IMAGE_MIPMAPS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_YCBCR_IMAGE_MIPMAPS_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_YCBCR_IMAGE_MIPMAPS_FEATURES_NV,
    VK_STRUCTURE_TYPE_YCBCR_IMAGE_MIPMAPS_IMAGE_FORMAT_PROPERTIES_NV as VK_STRUCTURE_TYPE_YCBCR_IMAGE_MIPMAPS_IMAGE_FORMAT_PROPERTIES_NV,
    VkPhysicalDeviceYcbcrImageMipmapsFeaturesNV as VkPhysicalDeviceYcbcrImageMipmapsFeaturesNV,
    VkYcbcrImageMipmapsImageFormatPropertiesNV as VkYcbcrImageMipmapsImageFormatPropertiesNV,
)

def vkInitYcbcrImageMipmapsNV(physicalDevice: int | None = None) -> bool: ...
