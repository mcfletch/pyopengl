"""The names VK_EXT_multi_draw declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_MULTI_DRAW_EXTENSION_NAME as VK_EXT_MULTI_DRAW_EXTENSION_NAME,
    VK_EXT_MULTI_DRAW_SPEC_VERSION as VK_EXT_MULTI_DRAW_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MULTI_DRAW_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MULTI_DRAW_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MULTI_DRAW_PROPERTIES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MULTI_DRAW_PROPERTIES_EXT,
    VkMultiDrawIndexedInfoEXT as VkMultiDrawIndexedInfoEXT,
    VkMultiDrawInfoEXT as VkMultiDrawInfoEXT,
    VkPhysicalDeviceMultiDrawFeaturesEXT as VkPhysicalDeviceMultiDrawFeaturesEXT,
    VkPhysicalDeviceMultiDrawPropertiesEXT as VkPhysicalDeviceMultiDrawPropertiesEXT,
    vkCmdDrawMultiEXT as vkCmdDrawMultiEXT,
    vkCmdDrawMultiIndexedEXT as vkCmdDrawMultiIndexedEXT,
)

def vkInitMultiDrawEXT(physicalDevice: int | None = None) -> bool: ...
