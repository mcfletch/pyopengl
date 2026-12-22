"""The names VK_EXT_metal_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_METAL_SURFACE_EXTENSION_NAME as VK_EXT_METAL_SURFACE_EXTENSION_NAME,
    VK_EXT_METAL_SURFACE_SPEC_VERSION as VK_EXT_METAL_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_METAL_SURFACE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_METAL_SURFACE_CREATE_INFO_EXT,
    VkMetalSurfaceCreateFlagsEXT as VkMetalSurfaceCreateFlagsEXT,
    VkMetalSurfaceCreateInfoEXT as VkMetalSurfaceCreateInfoEXT,
    vkCreateMetalSurfaceEXT as vkCreateMetalSurfaceEXT,
)

def vkInitMetalSurfaceEXT(physicalDevice: int | None = None) -> bool: ...
