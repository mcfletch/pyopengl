"""The names VK_EXT_directfb_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_DIRECTFB_SURFACE_EXTENSION_NAME as VK_EXT_DIRECTFB_SURFACE_EXTENSION_NAME,
    VK_EXT_DIRECTFB_SURFACE_SPEC_VERSION as VK_EXT_DIRECTFB_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_DIRECTFB_SURFACE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_DIRECTFB_SURFACE_CREATE_INFO_EXT,
    VkDirectFBSurfaceCreateFlagsEXT as VkDirectFBSurfaceCreateFlagsEXT,
    VkDirectFBSurfaceCreateInfoEXT as VkDirectFBSurfaceCreateInfoEXT,
    vkCreateDirectFBSurfaceEXT as vkCreateDirectFBSurfaceEXT,
    vkGetPhysicalDeviceDirectFBPresentationSupportEXT as vkGetPhysicalDeviceDirectFBPresentationSupportEXT,
)

def vkInitDirectfbSurfaceEXT(physicalDevice: int | None = None) -> bool: ...
