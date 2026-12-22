"""The names VK_NV_external_memory_win32 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_EXTERNAL_MEMORY_WIN32_EXTENSION_NAME as VK_NV_EXTERNAL_MEMORY_WIN32_EXTENSION_NAME,
    VK_NV_EXTERNAL_MEMORY_WIN32_SPEC_VERSION as VK_NV_EXTERNAL_MEMORY_WIN32_SPEC_VERSION,
    VK_STRUCTURE_TYPE_EXPORT_MEMORY_WIN32_HANDLE_INFO_NV as VK_STRUCTURE_TYPE_EXPORT_MEMORY_WIN32_HANDLE_INFO_NV,
    VK_STRUCTURE_TYPE_IMPORT_MEMORY_WIN32_HANDLE_INFO_NV as VK_STRUCTURE_TYPE_IMPORT_MEMORY_WIN32_HANDLE_INFO_NV,
    VkExportMemoryWin32HandleInfoNV as VkExportMemoryWin32HandleInfoNV,
    VkImportMemoryWin32HandleInfoNV as VkImportMemoryWin32HandleInfoNV,
    vkGetMemoryWin32HandleNV as vkGetMemoryWin32HandleNV,
)

def vkInitExternalMemoryWin32NV(physicalDevice: int | None = None) -> bool: ...
