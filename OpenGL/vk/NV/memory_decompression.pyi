"""The names VK_NV_memory_decompression declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_MEMORY_DECOMPRESSION_METHOD_GDEFLATE_1_0_BIT_EXT as VK_MEMORY_DECOMPRESSION_METHOD_GDEFLATE_1_0_BIT_EXT,
    VK_MEMORY_DECOMPRESSION_METHOD_GDEFLATE_1_0_BIT_NV as VK_MEMORY_DECOMPRESSION_METHOD_GDEFLATE_1_0_BIT_NV,
    VK_NV_MEMORY_DECOMPRESSION_EXTENSION_NAME as VK_NV_MEMORY_DECOMPRESSION_EXTENSION_NAME,
    VK_NV_MEMORY_DECOMPRESSION_SPEC_VERSION as VK_NV_MEMORY_DECOMPRESSION_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_DECOMPRESSION_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_DECOMPRESSION_FEATURES_NV,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_DECOMPRESSION_PROPERTIES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_DECOMPRESSION_PROPERTIES_NV,
    VkDecompressMemoryRegionNV as VkDecompressMemoryRegionNV,
    VkMemoryDecompressionMethodFlagBitsNV as VkMemoryDecompressionMethodFlagBitsNV,
    VkMemoryDecompressionMethodFlagsNV as VkMemoryDecompressionMethodFlagsNV,
    VkPhysicalDeviceMemoryDecompressionFeaturesNV as VkPhysicalDeviceMemoryDecompressionFeaturesNV,
    VkPhysicalDeviceMemoryDecompressionPropertiesNV as VkPhysicalDeviceMemoryDecompressionPropertiesNV,
    vkCmdDecompressMemoryIndirectCountNV as vkCmdDecompressMemoryIndirectCountNV,
    vkCmdDecompressMemoryNV as vkCmdDecompressMemoryNV,
)

def vkInitMemoryDecompressionNV(physicalDevice: int | None = None) -> bool: ...
