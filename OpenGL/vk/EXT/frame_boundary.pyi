"""The names VK_EXT_frame_boundary declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_FRAME_BOUNDARY_EXTENSION_NAME as VK_EXT_FRAME_BOUNDARY_EXTENSION_NAME,
    VK_EXT_FRAME_BOUNDARY_SPEC_VERSION as VK_EXT_FRAME_BOUNDARY_SPEC_VERSION,
    VK_FRAME_BOUNDARY_FRAME_END_BIT_EXT as VK_FRAME_BOUNDARY_FRAME_END_BIT_EXT,
    VK_STRUCTURE_TYPE_FRAME_BOUNDARY_EXT as VK_STRUCTURE_TYPE_FRAME_BOUNDARY_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FRAME_BOUNDARY_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FRAME_BOUNDARY_FEATURES_EXT,
    VkFrameBoundaryEXT as VkFrameBoundaryEXT,
    VkFrameBoundaryFlagBitsEXT as VkFrameBoundaryFlagBitsEXT,
    VkFrameBoundaryFlagsEXT as VkFrameBoundaryFlagsEXT,
    VkPhysicalDeviceFrameBoundaryFeaturesEXT as VkPhysicalDeviceFrameBoundaryFeaturesEXT,
)

def vkInitFrameBoundaryEXT(physicalDevice: int | None = None) -> bool: ...
