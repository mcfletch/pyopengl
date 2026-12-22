"""The names VK_EXT_headless_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_HEADLESS_SURFACE_EXTENSION_NAME as VK_EXT_HEADLESS_SURFACE_EXTENSION_NAME,
    VK_EXT_HEADLESS_SURFACE_SPEC_VERSION as VK_EXT_HEADLESS_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_HEADLESS_SURFACE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_HEADLESS_SURFACE_CREATE_INFO_EXT,
    VkHeadlessSurfaceCreateFlagsEXT as VkHeadlessSurfaceCreateFlagsEXT,
    VkHeadlessSurfaceCreateInfoEXT as VkHeadlessSurfaceCreateInfoEXT,
    vkCreateHeadlessSurfaceEXT as vkCreateHeadlessSurfaceEXT,
)

def vkInitHeadlessSurfaceEXT(physicalDevice: int | None = None) -> bool: ...
