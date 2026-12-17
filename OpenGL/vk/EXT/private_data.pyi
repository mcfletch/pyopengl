"""The names VK_EXT_private_data declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_PRIVATE_DATA_EXTENSION_NAME as VK_EXT_PRIVATE_DATA_EXTENSION_NAME,
    VK_EXT_PRIVATE_DATA_SPEC_VERSION as VK_EXT_PRIVATE_DATA_SPEC_VERSION,
    VK_OBJECT_TYPE_PRIVATE_DATA_SLOT_EXT as VK_OBJECT_TYPE_PRIVATE_DATA_SLOT_EXT,
    VK_STRUCTURE_TYPE_DEVICE_PRIVATE_DATA_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_DEVICE_PRIVATE_DATA_CREATE_INFO_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRIVATE_DATA_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRIVATE_DATA_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PRIVATE_DATA_SLOT_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_PRIVATE_DATA_SLOT_CREATE_INFO_EXT,
    VkDevicePrivateDataCreateInfoEXT as VkDevicePrivateDataCreateInfoEXT,
    VkPhysicalDevicePrivateDataFeaturesEXT as VkPhysicalDevicePrivateDataFeaturesEXT,
    VkPrivateDataSlotCreateFlagBitsEXT as VkPrivateDataSlotCreateFlagBitsEXT,
    VkPrivateDataSlotCreateFlagsEXT as VkPrivateDataSlotCreateFlagsEXT,
    VkPrivateDataSlotCreateInfoEXT as VkPrivateDataSlotCreateInfoEXT,
    VkPrivateDataSlotEXT as VkPrivateDataSlotEXT,
    vkCreatePrivateDataSlotEXT as vkCreatePrivateDataSlotEXT,
    vkDestroyPrivateDataSlotEXT as vkDestroyPrivateDataSlotEXT,
    vkGetPrivateDataEXT as vkGetPrivateDataEXT,
    vkSetPrivateDataEXT as vkSetPrivateDataEXT,
)

def vkInitPrivateDataEXT(physicalDevice: int | None = None) -> bool: ...
