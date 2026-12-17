"""The names VK_NV_scissor_exclusive declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_DYNAMIC_STATE_EXCLUSIVE_SCISSOR_ENABLE_NV as VK_DYNAMIC_STATE_EXCLUSIVE_SCISSOR_ENABLE_NV,
    VK_DYNAMIC_STATE_EXCLUSIVE_SCISSOR_NV as VK_DYNAMIC_STATE_EXCLUSIVE_SCISSOR_NV,
    VK_NV_SCISSOR_EXCLUSIVE_EXTENSION_NAME as VK_NV_SCISSOR_EXCLUSIVE_EXTENSION_NAME,
    VK_NV_SCISSOR_EXCLUSIVE_SPEC_VERSION as VK_NV_SCISSOR_EXCLUSIVE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_EXCLUSIVE_SCISSOR_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_EXCLUSIVE_SCISSOR_FEATURES_NV,
    VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_EXCLUSIVE_SCISSOR_STATE_CREATE_INFO_NV as VK_STRUCTURE_TYPE_PIPELINE_VIEWPORT_EXCLUSIVE_SCISSOR_STATE_CREATE_INFO_NV,
    VkPhysicalDeviceExclusiveScissorFeaturesNV as VkPhysicalDeviceExclusiveScissorFeaturesNV,
    VkPipelineViewportExclusiveScissorStateCreateInfoNV as VkPipelineViewportExclusiveScissorStateCreateInfoNV,
    vkCmdSetExclusiveScissorEnableNV as vkCmdSetExclusiveScissorEnableNV,
    vkCmdSetExclusiveScissorNV as vkCmdSetExclusiveScissorNV,
)

def vkInitScissorExclusiveNV(physicalDevice: int | None = None) -> bool: ...
