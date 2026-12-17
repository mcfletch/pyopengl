"""The names VK_AMD_display_native_hdr declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_AMD_DISPLAY_NATIVE_HDR_EXTENSION_NAME as VK_AMD_DISPLAY_NATIVE_HDR_EXTENSION_NAME,
    VK_AMD_DISPLAY_NATIVE_HDR_SPEC_VERSION as VK_AMD_DISPLAY_NATIVE_HDR_SPEC_VERSION,
    VK_COLOR_SPACE_DISPLAY_NATIVE_AMD as VK_COLOR_SPACE_DISPLAY_NATIVE_AMD,
    VK_STRUCTURE_TYPE_DISPLAY_NATIVE_HDR_SURFACE_CAPABILITIES_AMD as VK_STRUCTURE_TYPE_DISPLAY_NATIVE_HDR_SURFACE_CAPABILITIES_AMD,
    VK_STRUCTURE_TYPE_SWAPCHAIN_DISPLAY_NATIVE_HDR_CREATE_INFO_AMD as VK_STRUCTURE_TYPE_SWAPCHAIN_DISPLAY_NATIVE_HDR_CREATE_INFO_AMD,
    VkDisplayNativeHdrSurfaceCapabilitiesAMD as VkDisplayNativeHdrSurfaceCapabilitiesAMD,
    VkSwapchainDisplayNativeHdrCreateInfoAMD as VkSwapchainDisplayNativeHdrCreateInfoAMD,
    vkSetLocalDimmingAMD as vkSetLocalDimmingAMD,
)

def vkInitDisplayNativeHdrAMD(physicalDevice: int | None = None) -> bool: ...
