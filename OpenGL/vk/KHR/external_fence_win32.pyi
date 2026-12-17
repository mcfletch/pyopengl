"""The names VK_KHR_external_fence_win32 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_EXTERNAL_FENCE_WIN32_EXTENSION_NAME as VK_KHR_EXTERNAL_FENCE_WIN32_EXTENSION_NAME,
    VK_KHR_EXTERNAL_FENCE_WIN32_SPEC_VERSION as VK_KHR_EXTERNAL_FENCE_WIN32_SPEC_VERSION,
    VK_STRUCTURE_TYPE_EXPORT_FENCE_WIN32_HANDLE_INFO_KHR as VK_STRUCTURE_TYPE_EXPORT_FENCE_WIN32_HANDLE_INFO_KHR,
    VK_STRUCTURE_TYPE_FENCE_GET_WIN32_HANDLE_INFO_KHR as VK_STRUCTURE_TYPE_FENCE_GET_WIN32_HANDLE_INFO_KHR,
    VK_STRUCTURE_TYPE_IMPORT_FENCE_WIN32_HANDLE_INFO_KHR as VK_STRUCTURE_TYPE_IMPORT_FENCE_WIN32_HANDLE_INFO_KHR,
    VkExportFenceWin32HandleInfoKHR as VkExportFenceWin32HandleInfoKHR,
    VkFenceGetWin32HandleInfoKHR as VkFenceGetWin32HandleInfoKHR,
    VkImportFenceWin32HandleInfoKHR as VkImportFenceWin32HandleInfoKHR,
    vkGetFenceWin32HandleKHR as vkGetFenceWin32HandleKHR,
    vkImportFenceWin32HandleKHR as vkImportFenceWin32HandleKHR,
)

def vkInitExternalFenceWin32KHR(physicalDevice: int | None = None) -> bool: ...
