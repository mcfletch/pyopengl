"""The names VK_KHR_xcb_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_XCB_SURFACE_EXTENSION_NAME as VK_KHR_XCB_SURFACE_EXTENSION_NAME,
    VK_KHR_XCB_SURFACE_SPEC_VERSION as VK_KHR_XCB_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_XCB_SURFACE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_XCB_SURFACE_CREATE_INFO_KHR,
    VkXcbSurfaceCreateFlagsKHR as VkXcbSurfaceCreateFlagsKHR,
    VkXcbSurfaceCreateInfoKHR as VkXcbSurfaceCreateInfoKHR,
    vkCreateXcbSurfaceKHR as vkCreateXcbSurfaceKHR,
    vkGetPhysicalDeviceXcbPresentationSupportKHR as vkGetPhysicalDeviceXcbPresentationSupportKHR,
)

def vkInitXcbSurfaceKHR(physicalDevice: int | None = None) -> bool: ...
