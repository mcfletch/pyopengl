"""The names VK_QNX_screen_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_QNX_SCREEN_SURFACE_EXTENSION_NAME as VK_QNX_SCREEN_SURFACE_EXTENSION_NAME,
    VK_QNX_SCREEN_SURFACE_SPEC_VERSION as VK_QNX_SCREEN_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_SCREEN_SURFACE_CREATE_INFO_QNX as VK_STRUCTURE_TYPE_SCREEN_SURFACE_CREATE_INFO_QNX,
    VkScreenSurfaceCreateFlagsQNX as VkScreenSurfaceCreateFlagsQNX,
    VkScreenSurfaceCreateInfoQNX as VkScreenSurfaceCreateInfoQNX,
    vkCreateScreenSurfaceQNX as vkCreateScreenSurfaceQNX,
    vkGetPhysicalDeviceScreenPresentationSupportQNX as vkGetPhysicalDeviceScreenPresentationSupportQNX,
)

def vkInitScreenSurfaceQNX(physicalDevice: int | None = None) -> bool: ...
