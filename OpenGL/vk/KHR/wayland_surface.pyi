"""The names VK_KHR_wayland_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_WAYLAND_SURFACE_EXTENSION_NAME as VK_KHR_WAYLAND_SURFACE_EXTENSION_NAME,
    VK_KHR_WAYLAND_SURFACE_SPEC_VERSION as VK_KHR_WAYLAND_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_WAYLAND_SURFACE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_WAYLAND_SURFACE_CREATE_INFO_KHR,
    VkWaylandSurfaceCreateFlagsKHR as VkWaylandSurfaceCreateFlagsKHR,
    VkWaylandSurfaceCreateInfoKHR as VkWaylandSurfaceCreateInfoKHR,
    vkCreateWaylandSurfaceKHR as vkCreateWaylandSurfaceKHR,
    vkGetPhysicalDeviceWaylandPresentationSupportKHR as vkGetPhysicalDeviceWaylandPresentationSupportKHR,
)

def vkInitWaylandSurfaceKHR(physicalDevice: int | None = None) -> bool: ...
