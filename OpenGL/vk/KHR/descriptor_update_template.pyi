"""The names VK_KHR_descriptor_update_template declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_DEBUG_REPORT_OBJECT_TYPE_DESCRIPTOR_UPDATE_TEMPLATE_KHR_EXT as VK_DEBUG_REPORT_OBJECT_TYPE_DESCRIPTOR_UPDATE_TEMPLATE_KHR_EXT,
    VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET as VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET,
    VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET_KHR as VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET_KHR,
    VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_PUSH_DESCRIPTORS_KHR as VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_PUSH_DESCRIPTORS_KHR,
    VK_KHR_DESCRIPTOR_UPDATE_TEMPLATE_EXTENSION_NAME as VK_KHR_DESCRIPTOR_UPDATE_TEMPLATE_EXTENSION_NAME,
    VK_KHR_DESCRIPTOR_UPDATE_TEMPLATE_SPEC_VERSION as VK_KHR_DESCRIPTOR_UPDATE_TEMPLATE_SPEC_VERSION,
    VK_OBJECT_TYPE_DESCRIPTOR_UPDATE_TEMPLATE_KHR as VK_OBJECT_TYPE_DESCRIPTOR_UPDATE_TEMPLATE_KHR,
    VK_STRUCTURE_TYPE_DESCRIPTOR_UPDATE_TEMPLATE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_DESCRIPTOR_UPDATE_TEMPLATE_CREATE_INFO_KHR,
    VkDescriptorUpdateTemplateCreateFlagsKHR as VkDescriptorUpdateTemplateCreateFlagsKHR,
    VkDescriptorUpdateTemplateCreateInfoKHR as VkDescriptorUpdateTemplateCreateInfoKHR,
    VkDescriptorUpdateTemplateEntryKHR as VkDescriptorUpdateTemplateEntryKHR,
    VkDescriptorUpdateTemplateKHR as VkDescriptorUpdateTemplateKHR,
    VkDescriptorUpdateTemplateTypeKHR as VkDescriptorUpdateTemplateTypeKHR,
    vkCmdPushDescriptorSetWithTemplateKHR as vkCmdPushDescriptorSetWithTemplateKHR,
    vkCreateDescriptorUpdateTemplateKHR as vkCreateDescriptorUpdateTemplateKHR,
    vkDestroyDescriptorUpdateTemplateKHR as vkDestroyDescriptorUpdateTemplateKHR,
    vkUpdateDescriptorSetWithTemplateKHR as vkUpdateDescriptorSetWithTemplateKHR,
)

def vkInitDescriptorUpdateTemplateKHR(physicalDevice: int | None = None) -> bool: ...
