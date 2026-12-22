"""The names VK_KHR_win32_keyed_mutex declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_WIN32_KEYED_MUTEX_EXTENSION_NAME as VK_KHR_WIN32_KEYED_MUTEX_EXTENSION_NAME,
    VK_KHR_WIN32_KEYED_MUTEX_SPEC_VERSION as VK_KHR_WIN32_KEYED_MUTEX_SPEC_VERSION,
    VK_STRUCTURE_TYPE_WIN32_KEYED_MUTEX_ACQUIRE_RELEASE_INFO_KHR as VK_STRUCTURE_TYPE_WIN32_KEYED_MUTEX_ACQUIRE_RELEASE_INFO_KHR,
    VkWin32KeyedMutexAcquireReleaseInfoKHR as VkWin32KeyedMutexAcquireReleaseInfoKHR,
)

def vkInitWin32KeyedMutexKHR(physicalDevice: int | None = None) -> bool: ...
