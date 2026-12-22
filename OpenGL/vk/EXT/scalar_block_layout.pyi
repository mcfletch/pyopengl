"""The names VK_EXT_scalar_block_layout declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_SCALAR_BLOCK_LAYOUT_EXTENSION_NAME as VK_EXT_SCALAR_BLOCK_LAYOUT_EXTENSION_NAME,
    VK_EXT_SCALAR_BLOCK_LAYOUT_SPEC_VERSION as VK_EXT_SCALAR_BLOCK_LAYOUT_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SCALAR_BLOCK_LAYOUT_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SCALAR_BLOCK_LAYOUT_FEATURES_EXT,
    VkPhysicalDeviceScalarBlockLayoutFeaturesEXT as VkPhysicalDeviceScalarBlockLayoutFeaturesEXT,
)

def vkInitScalarBlockLayoutEXT(physicalDevice: int | None = None) -> bool: ...
