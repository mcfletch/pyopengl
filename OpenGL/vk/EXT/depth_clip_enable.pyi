"""The names VK_EXT_depth_clip_enable declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_DEPTH_CLIP_ENABLE_EXTENSION_NAME as VK_EXT_DEPTH_CLIP_ENABLE_EXTENSION_NAME,
    VK_EXT_DEPTH_CLIP_ENABLE_SPEC_VERSION as VK_EXT_DEPTH_CLIP_ENABLE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DEPTH_CLIP_ENABLE_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_DEPTH_CLIP_ENABLE_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_DEPTH_CLIP_STATE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_PIPELINE_RASTERIZATION_DEPTH_CLIP_STATE_CREATE_INFO_EXT,
    VkPhysicalDeviceDepthClipEnableFeaturesEXT as VkPhysicalDeviceDepthClipEnableFeaturesEXT,
    VkPipelineRasterizationDepthClipStateCreateFlagsEXT as VkPipelineRasterizationDepthClipStateCreateFlagsEXT,
    VkPipelineRasterizationDepthClipStateCreateInfoEXT as VkPipelineRasterizationDepthClipStateCreateInfoEXT,
)

def vkInitDepthClipEnableEXT(physicalDevice: int | None = None) -> bool: ...
