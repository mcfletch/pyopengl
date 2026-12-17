"""The names VK_EXT_acquire_xlib_display declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_ACQUIRE_XLIB_DISPLAY_EXTENSION_NAME as VK_EXT_ACQUIRE_XLIB_DISPLAY_EXTENSION_NAME,
    VK_EXT_ACQUIRE_XLIB_DISPLAY_SPEC_VERSION as VK_EXT_ACQUIRE_XLIB_DISPLAY_SPEC_VERSION,
    vkAcquireXlibDisplayEXT as vkAcquireXlibDisplayEXT,
    vkGetRandROutputDisplayEXT as vkGetRandROutputDisplayEXT,
)

def vkInitAcquireXlibDisplayEXT(physicalDevice: int | None = None) -> bool: ...
