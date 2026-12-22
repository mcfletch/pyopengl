"""The names VK_MVK_macos_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_MVK_MACOS_SURFACE_EXTENSION_NAME as VK_MVK_MACOS_SURFACE_EXTENSION_NAME,
    VK_MVK_MACOS_SURFACE_SPEC_VERSION as VK_MVK_MACOS_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_MACOS_SURFACE_CREATE_INFO_MVK as VK_STRUCTURE_TYPE_MACOS_SURFACE_CREATE_INFO_MVK,
    VkMacOSSurfaceCreateFlagsMVK as VkMacOSSurfaceCreateFlagsMVK,
    VkMacOSSurfaceCreateInfoMVK as VkMacOSSurfaceCreateInfoMVK,
    vkCreateMacOSSurfaceMVK as vkCreateMacOSSurfaceMVK,
)

def vkInitMacosSurfaceMVK(physicalDevice: int | None = None) -> bool: ...
