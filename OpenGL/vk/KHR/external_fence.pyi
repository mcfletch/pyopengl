"""The names VK_KHR_external_fence declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_FENCE_IMPORT_TEMPORARY_BIT as VK_FENCE_IMPORT_TEMPORARY_BIT,
    VK_FENCE_IMPORT_TEMPORARY_BIT_KHR as VK_FENCE_IMPORT_TEMPORARY_BIT_KHR,
    VK_KHR_EXTERNAL_FENCE_EXTENSION_NAME as VK_KHR_EXTERNAL_FENCE_EXTENSION_NAME,
    VK_KHR_EXTERNAL_FENCE_SPEC_VERSION as VK_KHR_EXTERNAL_FENCE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_EXPORT_FENCE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_EXPORT_FENCE_CREATE_INFO_KHR,
    VkExportFenceCreateInfoKHR as VkExportFenceCreateInfoKHR,
    VkFenceImportFlagBitsKHR as VkFenceImportFlagBitsKHR,
    VkFenceImportFlagsKHR as VkFenceImportFlagsKHR,
)

def vkInitExternalFenceKHR(physicalDevice: int | None = None) -> bool: ...
