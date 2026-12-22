"""The names VK_NV_clip_space_w_scaling declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_DYNAMIC_STATE_VIEWPORT_W_SCALING_NV as VK_DYNAMIC_STATE_VIEWPORT_W_SCALING_NV,
    VK_NV_CLIP_SPACE_W_SCALING_EXTENSION_NAME as VK_NV_CLIP_SPACE_W_SCALING_EXTENSION_NAME,
    VK_NV_CLIP_SPACE_W_SCALING_SPEC_VERSION as VK_NV_CLIP_SPACE_W_SCALING_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_W_SCALING_STATE_CREATE_INFO_NV as VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_W_SCALING_STATE_CREATE_INFO_NV,
    VkPipelineViewportWScalingStateCreateInfoNV as VkPipelineViewportWScalingStateCreateInfoNV,
    VkViewportWScalingNV as VkViewportWScalingNV,
    vkCmdSetViewportWScalingNV as vkCmdSetViewportWScalingNV,
)

def vkInitClipSpaceWScalingNV(physicalDevice: int | None = None) -> bool: ...
