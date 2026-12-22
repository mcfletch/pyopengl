"""The names VK_KHR_shader_constant_data declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_SHADER_CONSTANT_DATA_EXTENSION_NAME as VK_KHR_SHADER_CONSTANT_DATA_EXTENSION_NAME,
    VK_KHR_SHADER_CONSTANT_DATA_SPEC_VERSION as VK_KHR_SHADER_CONSTANT_DATA_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CONSTANT_DATA_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CONSTANT_DATA_FEATURES_KHR,
    VkPhysicalDeviceShaderConstantDataFeaturesKHR as VkPhysicalDeviceShaderConstantDataFeaturesKHR,
)

def vkInitShaderConstantDataKHR(physicalDevice: int | None = None) -> bool: ...
