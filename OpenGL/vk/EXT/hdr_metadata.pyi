"""The names VK_EXT_hdr_metadata declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_HDR_METADATA_EXTENSION_NAME as VK_EXT_HDR_METADATA_EXTENSION_NAME,
    VK_EXT_HDR_METADATA_SPEC_VERSION as VK_EXT_HDR_METADATA_SPEC_VERSION,
    VK_STRUCTURE_TYPE_HDR_METADATA_EXT as VK_STRUCTURE_TYPE_HDR_METADATA_EXT,
    VkHdrMetadataEXT as VkHdrMetadataEXT,
    VkXYColorEXT as VkXYColorEXT,
    vkSetHdrMetadataEXT as vkSetHdrMetadataEXT,
)

def vkInitHdrMetadataEXT(physicalDevice: int | None = None) -> bool: ...
