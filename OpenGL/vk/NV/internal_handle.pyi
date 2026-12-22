"""The names VK_NV_internal_handle declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_INTERNAL_HANDLE_EXTENSION_NAME as VK_NV_INTERNAL_HANDLE_EXTENSION_NAME,
    VK_NV_INTERNAL_HANDLE_SPEC_VERSION as VK_NV_INTERNAL_HANDLE_SPEC_VERSION,
    vkGetCommandBufferInternalHandleNV as vkGetCommandBufferInternalHandleNV,
    vkGetDeviceInternalHandleNV as vkGetDeviceInternalHandleNV,
    vkGetPhysicalDeviceInternalHandleNV as vkGetPhysicalDeviceInternalHandleNV,
    vkGetQueueInternalHandleNV as vkGetQueueInternalHandleNV,
)

def vkInitInternalHandleNV(physicalDevice: int | None = None) -> bool: ...
