"""The names VK_NV_shader_image_footprint declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_SHADER_IMAGE_FOOTPRINT_EXTENSION_NAME as VK_NV_SHADER_IMAGE_FOOTPRINT_EXTENSION_NAME,
    VK_NV_SHADER_IMAGE_FOOTPRINT_SPEC_VERSION as VK_NV_SHADER_IMAGE_FOOTPRINT_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_IMAGE_FOOTPRINT_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_IMAGE_FOOTPRINT_FEATURES_NV,
    VkPhysicalDeviceShaderImageFootprintFeaturesNV as VkPhysicalDeviceShaderImageFootprintFeaturesNV,
)

def vkInitShaderImageFootprintNV(physicalDevice: int | None = None) -> bool: ...
