"""The names VK_KHR_external_semaphore declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_EXTERNAL_SEMAPHORE_EXTENSION_NAME as VK_KHR_EXTERNAL_SEMAPHORE_EXTENSION_NAME,
    VK_KHR_EXTERNAL_SEMAPHORE_SPEC_VERSION as VK_KHR_EXTERNAL_SEMAPHORE_SPEC_VERSION,
    VK_SEMAPHORE_IMPORT_TEMPORARY_BIT as VK_SEMAPHORE_IMPORT_TEMPORARY_BIT,
    VK_SEMAPHORE_IMPORT_TEMPORARY_BIT_KHR as VK_SEMAPHORE_IMPORT_TEMPORARY_BIT_KHR,
    VK_STRUCTURE_TYPE_EXPORT_SEMAPHORE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_EXPORT_SEMAPHORE_CREATE_INFO_KHR,
    VkExportSemaphoreCreateInfoKHR as VkExportSemaphoreCreateInfoKHR,
    VkSemaphoreImportFlagBitsKHR as VkSemaphoreImportFlagBitsKHR,
    VkSemaphoreImportFlagsKHR as VkSemaphoreImportFlagsKHR,
)

def vkInitExternalSemaphoreKHR(physicalDevice: int | None = None) -> bool: ...
