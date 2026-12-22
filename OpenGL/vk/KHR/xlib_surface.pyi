"""The names VK_KHR_xlib_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_XLIB_SURFACE_EXTENSION_NAME as VK_KHR_XLIB_SURFACE_EXTENSION_NAME,
    VK_KHR_XLIB_SURFACE_SPEC_VERSION as VK_KHR_XLIB_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_XLIB_SURFACE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_XLIB_SURFACE_CREATE_INFO_KHR,
    VkXlibSurfaceCreateFlagsKHR as VkXlibSurfaceCreateFlagsKHR,
    VkXlibSurfaceCreateInfoKHR as VkXlibSurfaceCreateInfoKHR,
    vkCreateXlibSurfaceKHR as vkCreateXlibSurfaceKHR,
    vkGetPhysicalDeviceXlibPresentationSupportKHR as vkGetPhysicalDeviceXlibPresentationSupportKHR,
)

def vkInitXlibSurfaceKHR(physicalDevice: int | None = None) -> bool: ...
