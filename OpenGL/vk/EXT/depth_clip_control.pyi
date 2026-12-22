"""The names VK_EXT_depth_clip_control declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_DEPTH_CLIP_CONTROL_EXTENSION_NAME as VK_EXT_DEPTH_CLIP_CONTROL_EXTENSION_NAME,
    VK_EXT_DEPTH_CLIP_CONTROL_SPEC_VERSION as VK_EXT_DEPTH_CLIP_CONTROL_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DEPTH_CLIP_CONTROL_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DEPTH_CLIP_CONTROL_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_DEPTH_CLIP_CONTROL_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_DEPTH_CLIP_CONTROL_CREATE_INFO_EXT,
    VkPhysicalDeviceDepthClipControlFeaturesEXT as VkPhysicalDeviceDepthClipControlFeaturesEXT,
    VkPipelineViewportDepthClipControlCreateInfoEXT as VkPipelineViewportDepthClipControlCreateInfoEXT,
)

def vkInitDepthClipControlEXT(physicalDevice: int | None = None) -> bool: ...
