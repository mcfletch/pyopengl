"""The names VK_NV_win32_keyed_mutex declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_WIN32_KEYED_MUTEX_EXTENSION_NAME as VK_NV_WIN32_KEYED_MUTEX_EXTENSION_NAME,
    VK_NV_WIN32_KEYED_MUTEX_SPEC_VERSION as VK_NV_WIN32_KEYED_MUTEX_SPEC_VERSION,
    VK_STRUCTURE_TYPE_WIN32_KEYED_MUTEX_ACQUIRE_RELEASE_INFO_NV as VK_STRUCTURE_TYPE_WIN32_KEYED_MUTEX_ACQUIRE_RELEASE_INFO_NV,
    VkWin32KeyedMutexAcquireReleaseInfoNV as VkWin32KeyedMutexAcquireReleaseInfoNV,
)

def vkInitWin32KeyedMutexNV(physicalDevice: int | None = None) -> bool: ...
