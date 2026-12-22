"""The names VK_EXT_legacy_vertex_attributes declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_LEGACY_VERTEX_ATTRIBUTES_EXTENSION_NAME as VK_EXT_LEGACY_VERTEX_ATTRIBUTES_EXTENSION_NAME,
    VK_EXT_LEGACY_VERTEX_ATTRIBUTES_SPEC_VERSION as VK_EXT_LEGACY_VERTEX_ATTRIBUTES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_LEGACY_VERTEX_ATTRIBUTES_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_LEGACY_VERTEX_ATTRIBUTES_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_LEGACY_VERTEX_ATTRIBUTES_PROPERTIES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_LEGACY_VERTEX_ATTRIBUTES_PROPERTIES_EXT,
    VkPhysicalDeviceLegacyVertexAttributesFeaturesEXT as VkPhysicalDeviceLegacyVertexAttributesFeaturesEXT,
    VkPhysicalDeviceLegacyVertexAttributesPropertiesEXT as VkPhysicalDeviceLegacyVertexAttributesPropertiesEXT,
)

def vkInitLegacyVertexAttributesEXT(physicalDevice: int | None = None) -> bool: ...
