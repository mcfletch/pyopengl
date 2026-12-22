"""The names VK_KHR_bind_memory2 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_IMAGE_CREATE_ALIAS_BIT_KHR as VK_IMAGE_CREATE_ALIAS_BIT_KHR,
    VK_KHR_BIND_MEMORY_2_EXTENSION_NAME as VK_KHR_BIND_MEMORY_2_EXTENSION_NAME,
    VK_KHR_BIND_MEMORY_2_SPEC_VERSION as VK_KHR_BIND_MEMORY_2_SPEC_VERSION,
    VK_STRUCTURE_TYPE_BIND_BUFFER_MEMORY_INFO_KHR as VK_STRUCTURE_TYPE_BIND_BUFFER_MEMORY_INFO_KHR,
    VK_STRUCTURE_TYPE_BIND_IMAGE_MEMORY_INFO_KHR as VK_STRUCTURE_TYPE_BIND_IMAGE_MEMORY_INFO_KHR,
    VkBindBufferMemoryInfoKHR as VkBindBufferMemoryInfoKHR,
    VkBindImageMemoryInfoKHR as VkBindImageMemoryInfoKHR,
    vkBindBufferMemory2KHR as vkBindBufferMemory2KHR,
    vkBindImageMemory2KHR as vkBindImageMemory2KHR,
)

def vkInitBindMemory2KHR(physicalDevice: int | None = None) -> bool: ...
