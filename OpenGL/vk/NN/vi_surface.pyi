"""The names VK_NN_vi_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NN_VI_SURFACE_EXTENSION_NAME as VK_NN_VI_SURFACE_EXTENSION_NAME,
    VK_NN_VI_SURFACE_SPEC_VERSION as VK_NN_VI_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_VI_SURFACE_CREATE_INFO_NN as VK_STRUCTURE_TYPE_VI_SURFACE_CREATE_INFO_NN,
    VkViSurfaceCreateFlagsNN as VkViSurfaceCreateFlagsNN,
    VkViSurfaceCreateInfoNN as VkViSurfaceCreateInfoNN,
    vkCreateViSurfaceNN as vkCreateViSurfaceNN,
)

def vkInitViSurfaceNN(physicalDevice: int | None = None) -> bool: ...
