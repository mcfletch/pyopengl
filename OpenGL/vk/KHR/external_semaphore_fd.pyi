"""The names VK_KHR_external_semaphore_fd declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_EXTERNAL_SEMAPHORE_FD_EXTENSION_NAME as VK_KHR_EXTERNAL_SEMAPHORE_FD_EXTENSION_NAME,
    VK_KHR_EXTERNAL_SEMAPHORE_FD_SPEC_VERSION as VK_KHR_EXTERNAL_SEMAPHORE_FD_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IMPORT_SEMAPHORE_FD_INFO_KHR as VK_STRUCTURE_TYPE_IMPORT_SEMAPHORE_FD_INFO_KHR,
    VK_STRUCTURE_TYPE_SEMAPHORE_GET_FD_INFO_KHR as VK_STRUCTURE_TYPE_SEMAPHORE_GET_FD_INFO_KHR,
    VkImportSemaphoreFdInfoKHR as VkImportSemaphoreFdInfoKHR,
    VkSemaphoreGetFdInfoKHR as VkSemaphoreGetFdInfoKHR,
    vkGetSemaphoreFdKHR as vkGetSemaphoreFdKHR,
    vkImportSemaphoreFdKHR as vkImportSemaphoreFdKHR,
)

def vkInitExternalSemaphoreFdKHR(physicalDevice: int | None = None) -> bool: ...
