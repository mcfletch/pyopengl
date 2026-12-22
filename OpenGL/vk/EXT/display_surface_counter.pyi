"""The names VK_EXT_display_surface_counter declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_DISPLAY_SURFACE_COUNTER_EXTENSION_NAME as VK_EXT_DISPLAY_SURFACE_COUNTER_EXTENSION_NAME,
    VK_EXT_DISPLAY_SURFACE_COUNTER_SPEC_VERSION as VK_EXT_DISPLAY_SURFACE_COUNTER_SPEC_VERSION,
    VK_STRUCTURE_TYPE_SURFACE_CAPABILITIES2_EXT as VK_STRUCTURE_TYPE_SURFACE_CAPABILITIES2_EXT,
    VK_STRUCTURE_TYPE_SURFACE_CAPABILITIES_2_EXT as VK_STRUCTURE_TYPE_SURFACE_CAPABILITIES_2_EXT,
    VK_SURFACE_COUNTER_VBLANK_BIT_EXT as VK_SURFACE_COUNTER_VBLANK_BIT_EXT,
    VK_SURFACE_COUNTER_VBLANK_EXT as VK_SURFACE_COUNTER_VBLANK_EXT,
    VkSurfaceCapabilities2EXT as VkSurfaceCapabilities2EXT,
    VkSurfaceCounterFlagBitsEXT as VkSurfaceCounterFlagBitsEXT,
    VkSurfaceCounterFlagsEXT as VkSurfaceCounterFlagsEXT,
    vkGetPhysicalDeviceSurfaceCapabilities2EXT as vkGetPhysicalDeviceSurfaceCapabilities2EXT,
)

def vkInitDisplaySurfaceCounterEXT(physicalDevice: int | None = None) -> bool: ...
