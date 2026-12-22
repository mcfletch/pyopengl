"""The names VK_KHR_win32_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_WIN32_SURFACE_EXTENSION_NAME as VK_KHR_WIN32_SURFACE_EXTENSION_NAME,
    VK_KHR_WIN32_SURFACE_SPEC_VERSION as VK_KHR_WIN32_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_WIN32_SURFACE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_WIN32_SURFACE_CREATE_INFO_KHR,
    VkWin32SurfaceCreateFlagsKHR as VkWin32SurfaceCreateFlagsKHR,
    VkWin32SurfaceCreateInfoKHR as VkWin32SurfaceCreateInfoKHR,
    vkCreateWin32SurfaceKHR as vkCreateWin32SurfaceKHR,
    vkGetPhysicalDeviceWin32PresentationSupportKHR as vkGetPhysicalDeviceWin32PresentationSupportKHR,
)

def vkInitWin32SurfaceKHR(physicalDevice: int | None = None) -> bool: ...
