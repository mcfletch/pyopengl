"""The names VK_NV_present_metering declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_PRESENT_METERING_EXTENSION_NAME as VK_NV_PRESENT_METERING_EXTENSION_NAME,
    VK_NV_PRESENT_METERING_SPEC_VERSION as VK_NV_PRESENT_METERING_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_METERING_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_METERING_FEATURES_NV,
    VK_STRUCTURE_TYPE_SET_PRESENT_CONFIG_NV as VK_STRUCTURE_TYPE_SET_PRESENT_CONFIG_NV,
    VkPhysicalDevicePresentMeteringFeaturesNV as VkPhysicalDevicePresentMeteringFeaturesNV,
    VkSetPresentConfigNV as VkSetPresentConfigNV,
)

def vkInitPresentMeteringNV(physicalDevice: int | None = None) -> bool: ...
