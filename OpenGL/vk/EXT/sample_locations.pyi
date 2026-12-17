"""The names VK_EXT_sample_locations declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_DYNAMIC_STATE_SAMPLE_LOCATIONS_EXT as VK_DYNAMIC_STATE_SAMPLE_LOCATIONS_EXT,
    VK_EXT_SAMPLE_LOCATIONS_EXTENSION_NAME as VK_EXT_SAMPLE_LOCATIONS_EXTENSION_NAME,
    VK_EXT_SAMPLE_LOCATIONS_SPEC_VERSION as VK_EXT_SAMPLE_LOCATIONS_SPEC_VERSION,
    VK_IMAGE_CREATE_SAMPLE_LOCATIONS_COMPATIBLE_DEPTH_BIT_EXT as VK_IMAGE_CREATE_SAMPLE_LOCATIONS_COMPATIBLE_DEPTH_BIT_EXT,
    VK_STRUCTURE_TYPE_MULTISAMPLE_PROPERTIES_EXT as VK_STRUCTURE_TYPE_MULTISAMPLE_PROPERTIES_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SAMPLE_LOCATIONS_PROPERTIES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SAMPLE_LOCATIONS_PROPERTIES_EXT,
    VK_STRUCTURE_TYPE_PIPELINE_SAMPLE_LOCATIONS_STATE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_PIPELINE_SAMPLE_LOCATIONS_STATE_CREATE_INFO_EXT,
    VK_STRUCTURE_TYPE_RENDER_PASS_SAMPLE_LOCATIONS_BEGIN_INFO_EXT as VK_STRUCTURE_TYPE_RENDER_PASS_SAMPLE_LOCATIONS_BEGIN_INFO_EXT,
    VK_STRUCTURE_TYPE_SAMPLE_LOCATIONS_INFO_EXT as VK_STRUCTURE_TYPE_SAMPLE_LOCATIONS_INFO_EXT,
    VkAttachmentSampleLocationsEXT as VkAttachmentSampleLocationsEXT,
    VkMultisamplePropertiesEXT as VkMultisamplePropertiesEXT,
    VkPhysicalDeviceSampleLocationsPropertiesEXT as VkPhysicalDeviceSampleLocationsPropertiesEXT,
    VkPipelineSampleLocationsStateCreateInfoEXT as VkPipelineSampleLocationsStateCreateInfoEXT,
    VkRenderPassSampleLocationsBeginInfoEXT as VkRenderPassSampleLocationsBeginInfoEXT,
    VkSampleLocationEXT as VkSampleLocationEXT,
    VkSampleLocationsInfoEXT as VkSampleLocationsInfoEXT,
    VkSubpassSampleLocationsEXT as VkSubpassSampleLocationsEXT,
    vkCmdSetSampleLocationsEXT as vkCmdSetSampleLocationsEXT,
    vkGetPhysicalDeviceMultisamplePropertiesEXT as vkGetPhysicalDeviceMultisamplePropertiesEXT,
)

def vkInitSampleLocationsEXT(physicalDevice: int | None = None) -> bool: ...
