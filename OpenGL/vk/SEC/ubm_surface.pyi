"""The names VK_SEC_ubm_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_SEC_UBM_SURFACE_EXTENSION_NAME as VK_SEC_UBM_SURFACE_EXTENSION_NAME,
    VK_SEC_UBM_SURFACE_SPEC_VERSION as VK_SEC_UBM_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_UBM_SURFACE_CREATE_INFO_SEC as VK_STRUCTURE_TYPE_UBM_SURFACE_CREATE_INFO_SEC,
    VkUbmSurfaceCreateFlagsSEC as VkUbmSurfaceCreateFlagsSEC,
    VkUbmSurfaceCreateInfoSEC as VkUbmSurfaceCreateInfoSEC,
    vkCreateUbmSurfaceSEC as vkCreateUbmSurfaceSEC,
    vkGetPhysicalDeviceUbmPresentationSupportSEC as vkGetPhysicalDeviceUbmPresentationSupportSEC,
)

def vkInitUbmSurfaceSEC(physicalDevice: int | None = None) -> bool: ...
