"""The names VK_EXT_pipeline_properties declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_PIPELINE_PROPERTIES_EXTENSION_NAME as VK_EXT_PIPELINE_PROPERTIES_EXTENSION_NAME,
    VK_EXT_PIPELINE_PROPERTIES_SPEC_VERSION as VK_EXT_PIPELINE_PROPERTIES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PIPELINE_PROPERTIES_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PIPELINE_PROPERTIES_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PIPELINE_INFO_EXT as VK_STRUCTURE_TYPE_PIPELINE_INFO_EXT,
    VK_STRUCTURE_TYPE_PIPELINE_PROPERTIES_IDENTIFIER_EXT as VK_STRUCTURE_TYPE_PIPELINE_PROPERTIES_IDENTIFIER_EXT,
    VkPhysicalDevicePipelinePropertiesFeaturesEXT as VkPhysicalDevicePipelinePropertiesFeaturesEXT,
    VkPipelineInfoEXT as VkPipelineInfoEXT,
    VkPipelinePropertiesIdentifierEXT as VkPipelinePropertiesIdentifierEXT,
    vkGetPipelinePropertiesEXT as vkGetPipelinePropertiesEXT,
)

def vkInitPipelinePropertiesEXT(physicalDevice: int | None = None) -> bool: ...
