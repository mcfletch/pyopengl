"""The names VK_NV_raw_access_chains declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_RAW_ACCESS_CHAINS_EXTENSION_NAME as VK_NV_RAW_ACCESS_CHAINS_EXTENSION_NAME,
    VK_NV_RAW_ACCESS_CHAINS_SPEC_VERSION as VK_NV_RAW_ACCESS_CHAINS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAW_ACCESS_CHAINS_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAW_ACCESS_CHAINS_FEATURES_NV,
    VkPhysicalDeviceRawAccessChainsFeaturesNV as VkPhysicalDeviceRawAccessChainsFeaturesNV,
)

def vkInitRawAccessChainsNV(physicalDevice: int | None = None) -> bool: ...
