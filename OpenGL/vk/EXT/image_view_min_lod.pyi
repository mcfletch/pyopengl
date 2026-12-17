"""The names VK_EXT_image_view_min_lod declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_IMAGE_VIEW_MIN_LOD_EXTENSION_NAME as VK_EXT_IMAGE_VIEW_MIN_LOD_EXTENSION_NAME,
    VK_EXT_IMAGE_VIEW_MIN_LOD_SPEC_VERSION as VK_EXT_IMAGE_VIEW_MIN_LOD_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IMAGE_VIEW_MIN_LOD_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_IMAGE_VIEW_MIN_LOD_CREATE_INFO_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_IMAGE_VIEW_MIN_LOD_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_IMAGE_VIEW_MIN_LOD_FEATURES_EXT,
    VkImageViewMinLodCreateInfoEXT as VkImageViewMinLodCreateInfoEXT,
    VkPhysicalDeviceImageViewMinLodFeaturesEXT as VkPhysicalDeviceImageViewMinLodFeaturesEXT,
)

def vkInitImageViewMinLodEXT(physicalDevice: int | None = None) -> bool: ...
