"""The names VK_EXT_texel_buffer_alignment declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_TEXEL_BUFFER_ALIGNMENT_EXTENSION_NAME as VK_EXT_TEXEL_BUFFER_ALIGNMENT_EXTENSION_NAME,
    VK_EXT_TEXEL_BUFFER_ALIGNMENT_SPEC_VERSION as VK_EXT_TEXEL_BUFFER_ALIGNMENT_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TEXEL_BUFFER_ALIGNMENT_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TEXEL_BUFFER_ALIGNMENT_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TEXEL_BUFFER_ALIGNMENT_PROPERTIES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TEXEL_BUFFER_ALIGNMENT_PROPERTIES_EXT,
    VkPhysicalDeviceTexelBufferAlignmentFeaturesEXT as VkPhysicalDeviceTexelBufferAlignmentFeaturesEXT,
    VkPhysicalDeviceTexelBufferAlignmentPropertiesEXT as VkPhysicalDeviceTexelBufferAlignmentPropertiesEXT,
)

def vkInitTexelBufferAlignmentEXT(physicalDevice: int | None = None) -> bool: ...
