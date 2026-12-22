"""The names VK_NV_push_constant_bank declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_PUSH_CONSTANT_BANK_EXTENSION_NAME as VK_NV_PUSH_CONSTANT_BANK_EXTENSION_NAME,
    VK_NV_PUSH_CONSTANT_BANK_SPEC_VERSION as VK_NV_PUSH_CONSTANT_BANK_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PUSH_CONSTANT_BANK_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PUSH_CONSTANT_BANK_FEATURES_NV,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PUSH_CONSTANT_BANK_PROPERTIES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PUSH_CONSTANT_BANK_PROPERTIES_NV,
    VK_STRUCTURE_TYPE_PUSH_CONSTANT_BANK_INFO_NV as VK_STRUCTURE_TYPE_PUSH_CONSTANT_BANK_INFO_NV,
    VkPhysicalDevicePushConstantBankFeaturesNV as VkPhysicalDevicePushConstantBankFeaturesNV,
    VkPhysicalDevicePushConstantBankPropertiesNV as VkPhysicalDevicePushConstantBankPropertiesNV,
    VkPushConstantBankInfoNV as VkPushConstantBankInfoNV,
)

def vkInitPushConstantBankNV(physicalDevice: int | None = None) -> bool: ...
