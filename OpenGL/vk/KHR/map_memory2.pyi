"""The names VK_KHR_map_memory2 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_MAP_MEMORY_2_EXTENSION_NAME as VK_KHR_MAP_MEMORY_2_EXTENSION_NAME,
    VK_KHR_MAP_MEMORY_2_SPEC_VERSION as VK_KHR_MAP_MEMORY_2_SPEC_VERSION,
    VK_STRUCTURE_TYPE_MEMORY_MAP_INFO_KHR as VK_STRUCTURE_TYPE_MEMORY_MAP_INFO_KHR,
    VK_STRUCTURE_TYPE_MEMORY_UNMAP_INFO_KHR as VK_STRUCTURE_TYPE_MEMORY_UNMAP_INFO_KHR,
    VkMemoryMapInfoKHR as VkMemoryMapInfoKHR,
    VkMemoryUnmapFlagBitsKHR as VkMemoryUnmapFlagBitsKHR,
    VkMemoryUnmapFlagsKHR as VkMemoryUnmapFlagsKHR,
    VkMemoryUnmapInfoKHR as VkMemoryUnmapInfoKHR,
    vkMapMemory2KHR as vkMapMemory2KHR,
    vkUnmapMemory2KHR as vkUnmapMemory2KHR,
)

def vkInitMapMemory2KHR(physicalDevice: int | None = None) -> bool: ...
