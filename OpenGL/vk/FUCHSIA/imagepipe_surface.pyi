"""The names VK_FUCHSIA_imagepipe_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_FUCHSIA_IMAGEPIPE_SURFACE_EXTENSION_NAME as VK_FUCHSIA_IMAGEPIPE_SURFACE_EXTENSION_NAME,
    VK_FUCHSIA_IMAGEPIPE_SURFACE_SPEC_VERSION as VK_FUCHSIA_IMAGEPIPE_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IMAGEPIPE_SURFACE_CREATE_INFO_FUCHSIA as VK_STRUCTURE_TYPE_IMAGEPIPE_SURFACE_CREATE_INFO_FUCHSIA,
    VkImagePipeSurfaceCreateFlagsFUCHSIA as VkImagePipeSurfaceCreateFlagsFUCHSIA,
    VkImagePipeSurfaceCreateInfoFUCHSIA as VkImagePipeSurfaceCreateInfoFUCHSIA,
    vkCreateImagePipeSurfaceFUCHSIA as vkCreateImagePipeSurfaceFUCHSIA,
)

def vkInitImagepipeSurfaceFUCHSIA(physicalDevice: int | None = None) -> bool: ...
