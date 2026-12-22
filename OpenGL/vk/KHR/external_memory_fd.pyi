"""The names VK_KHR_external_memory_fd declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_EXTERNAL_MEMORY_FD_EXTENSION_NAME as VK_KHR_EXTERNAL_MEMORY_FD_EXTENSION_NAME,
    VK_KHR_EXTERNAL_MEMORY_FD_SPEC_VERSION as VK_KHR_EXTERNAL_MEMORY_FD_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IMPORT_MEMORY_FD_INFO_KHR as VK_STRUCTURE_TYPE_IMPORT_MEMORY_FD_INFO_KHR,
    VK_STRUCTURE_TYPE_MEMORY_FD_PROPERTIES_KHR as VK_STRUCTURE_TYPE_MEMORY_FD_PROPERTIES_KHR,
    VK_STRUCTURE_TYPE_MEMORY_GET_FD_INFO_KHR as VK_STRUCTURE_TYPE_MEMORY_GET_FD_INFO_KHR,
    VkImportMemoryFdInfoKHR as VkImportMemoryFdInfoKHR,
    VkMemoryFdPropertiesKHR as VkMemoryFdPropertiesKHR,
    VkMemoryGetFdInfoKHR as VkMemoryGetFdInfoKHR,
    vkGetMemoryFdKHR as vkGetMemoryFdKHR,
    vkGetMemoryFdPropertiesKHR as vkGetMemoryFdPropertiesKHR,
)

def vkInitExternalMemoryFdKHR(physicalDevice: int | None = None) -> bool: ...
