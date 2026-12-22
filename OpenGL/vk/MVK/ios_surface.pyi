"""The names VK_MVK_ios_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_MVK_IOS_SURFACE_EXTENSION_NAME as VK_MVK_IOS_SURFACE_EXTENSION_NAME,
    VK_MVK_IOS_SURFACE_SPEC_VERSION as VK_MVK_IOS_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IOS_SURFACE_CREATE_INFO_MVK as VK_STRUCTURE_TYPE_IOS_SURFACE_CREATE_INFO_MVK,
    VkIOSSurfaceCreateFlagsMVK as VkIOSSurfaceCreateFlagsMVK,
    VkIOSSurfaceCreateInfoMVK as VkIOSSurfaceCreateInfoMVK,
    vkCreateIOSSurfaceMVK as vkCreateIOSSurfaceMVK,
)

def vkInitIosSurfaceMVK(physicalDevice: int | None = None) -> bool: ...
