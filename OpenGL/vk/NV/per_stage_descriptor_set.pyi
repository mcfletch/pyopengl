"""The names VK_NV_per_stage_descriptor_set declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_DESCRIPTOR_SET_LAYOUT_CREATE_PER_STAGE_BIT_NV as VK_DESCRIPTOR_SET_LAYOUT_CREATE_PER_STAGE_BIT_NV,
    VK_NV_PER_STAGE_DESCRIPTOR_SET_EXTENSION_NAME as VK_NV_PER_STAGE_DESCRIPTOR_SET_EXTENSION_NAME,
    VK_NV_PER_STAGE_DESCRIPTOR_SET_SPEC_VERSION as VK_NV_PER_STAGE_DESCRIPTOR_SET_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PER_STAGE_DESCRIPTOR_SET_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PER_STAGE_DESCRIPTOR_SET_FEATURES_NV,
    VkPhysicalDevicePerStageDescriptorSetFeaturesNV as VkPhysicalDevicePerStageDescriptorSetFeaturesNV,
)

def vkInitPerStageDescriptorSetNV(physicalDevice: int | None = None) -> bool: ...
