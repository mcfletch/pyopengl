"""The names VK_EXT_astc_decode_mode declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_ASTC_DECODE_MODE_EXTENSION_NAME as VK_EXT_ASTC_DECODE_MODE_EXTENSION_NAME,
    VK_EXT_ASTC_DECODE_MODE_SPEC_VERSION as VK_EXT_ASTC_DECODE_MODE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IMAGE_VIEW_ASTC_DECODE_MODE_EXT as VK_STRUCTURE_TYPE_IMAGE_VIEW_ASTC_DECODE_MODE_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ASTC_DECODE_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ASTC_DECODE_FEATURES_EXT,
    VkImageViewASTCDecodeModeEXT as VkImageViewASTCDecodeModeEXT,
    VkPhysicalDeviceASTCDecodeFeaturesEXT as VkPhysicalDeviceASTCDecodeFeaturesEXT,
)

def vkInitAstcDecodeModeEXT(physicalDevice: int | None = None) -> bool: ...
