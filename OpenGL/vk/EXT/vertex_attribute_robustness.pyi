"""The names VK_EXT_vertex_attribute_robustness declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_VERTEX_ATTRIBUTE_ROBUSTNESS_EXTENSION_NAME as VK_EXT_VERTEX_ATTRIBUTE_ROBUSTNESS_EXTENSION_NAME,
    VK_EXT_VERTEX_ATTRIBUTE_ROBUSTNESS_SPEC_VERSION as VK_EXT_VERTEX_ATTRIBUTE_ROBUSTNESS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VERTEX_ATTRIBUTE_ROBUSTNESS_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VERTEX_ATTRIBUTE_ROBUSTNESS_FEATURES_EXT,
    VkPhysicalDeviceVertexAttributeRobustnessFeaturesEXT as VkPhysicalDeviceVertexAttributeRobustnessFeaturesEXT,
)

def vkInitVertexAttributeRobustnessEXT(physicalDevice: int | None = None) -> bool: ...
