"""The names VK_EXT_acquire_drm_display declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_ACQUIRE_DRM_DISPLAY_EXTENSION_NAME as VK_EXT_ACQUIRE_DRM_DISPLAY_EXTENSION_NAME,
    VK_EXT_ACQUIRE_DRM_DISPLAY_SPEC_VERSION as VK_EXT_ACQUIRE_DRM_DISPLAY_SPEC_VERSION,
    vkAcquireDrmDisplayEXT as vkAcquireDrmDisplayEXT,
    vkGetDrmDisplayEXT as vkGetDrmDisplayEXT,
)

def vkInitAcquireDrmDisplayEXT(physicalDevice: int | None = None) -> bool: ...
