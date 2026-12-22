"""The names VK_EXT_host_query_reset declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_HOST_QUERY_RESET_EXTENSION_NAME as VK_EXT_HOST_QUERY_RESET_EXTENSION_NAME,
    VK_EXT_HOST_QUERY_RESET_SPEC_VERSION as VK_EXT_HOST_QUERY_RESET_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_HOST_QUERY_RESET_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_HOST_QUERY_RESET_FEATURES_EXT,
    VkPhysicalDeviceHostQueryResetFeaturesEXT as VkPhysicalDeviceHostQueryResetFeaturesEXT,
    vkResetQueryPoolEXT as vkResetQueryPoolEXT,
)

def vkInitHostQueryResetEXT(physicalDevice: int | None = None) -> bool: ...
