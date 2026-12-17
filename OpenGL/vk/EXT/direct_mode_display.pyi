"""The names VK_EXT_direct_mode_display declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_DIRECT_MODE_DISPLAY_EXTENSION_NAME as VK_EXT_DIRECT_MODE_DISPLAY_EXTENSION_NAME,
    VK_EXT_DIRECT_MODE_DISPLAY_SPEC_VERSION as VK_EXT_DIRECT_MODE_DISPLAY_SPEC_VERSION,
    vkReleaseDisplayEXT as vkReleaseDisplayEXT,
)

def vkInitDirectModeDisplayEXT(physicalDevice: int | None = None) -> bool: ...
