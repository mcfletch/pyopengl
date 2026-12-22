"""The names VK_EXT_color_write_enable declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_DYNAMIC_STATE_COLOR_WRITE_ENABLE_EXT as VK_DYNAMIC_STATE_COLOR_WRITE_ENABLE_EXT,
    VK_EXT_COLOR_WRITE_ENABLE_EXTENSION_NAME as VK_EXT_COLOR_WRITE_ENABLE_EXTENSION_NAME,
    VK_EXT_COLOR_WRITE_ENABLE_SPEC_VERSION as VK_EXT_COLOR_WRITE_ENABLE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COLOR_WRITE_ENABLE_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COLOR_WRITE_ENABLE_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PIPELINE_COLOR_WRITE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_PIPELINE_COLOR_WRITE_CREATE_INFO_EXT,
    VkPhysicalDeviceColorWriteEnableFeaturesEXT as VkPhysicalDeviceColorWriteEnableFeaturesEXT,
    VkPipelineColorWriteCreateInfoEXT as VkPipelineColorWriteCreateInfoEXT,
    vkCmdSetColorWriteEnableEXT as vkCmdSetColorWriteEnableEXT,
)

def vkInitColorWriteEnableEXT(physicalDevice: int | None = None) -> bool: ...
