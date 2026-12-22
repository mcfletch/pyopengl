"""The names VK_EXT_primitive_restart_index declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_PRIMITIVE_RESTART_INDEX_EXTENSION_NAME as VK_EXT_PRIMITIVE_RESTART_INDEX_EXTENSION_NAME,
    VK_EXT_PRIMITIVE_RESTART_INDEX_SPEC_VERSION as VK_EXT_PRIMITIVE_RESTART_INDEX_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRIMITIVE_RESTART_INDEX_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRIMITIVE_RESTART_INDEX_FEATURES_EXT,
    VkPhysicalDevicePrimitiveRestartIndexFeaturesEXT as VkPhysicalDevicePrimitiveRestartIndexFeaturesEXT,
    vkCmdSetPrimitiveRestartIndexEXT as vkCmdSetPrimitiveRestartIndexEXT,
)

def vkInitPrimitiveRestartIndexEXT(physicalDevice: int | None = None) -> bool: ...
