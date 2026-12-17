"""The names VK_KHR_compute_shader_derivatives declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_COMPUTE_SHADER_DERIVATIVES_EXTENSION_NAME as VK_KHR_COMPUTE_SHADER_DERIVATIVES_EXTENSION_NAME,
    VK_KHR_COMPUTE_SHADER_DERIVATIVES_SPEC_VERSION as VK_KHR_COMPUTE_SHADER_DERIVATIVES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COMPUTE_SHADER_DERIVATIVES_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COMPUTE_SHADER_DERIVATIVES_FEATURES_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COMPUTE_SHADER_DERIVATIVES_PROPERTIES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COMPUTE_SHADER_DERIVATIVES_PROPERTIES_KHR,
    VkPhysicalDeviceComputeShaderDerivativesFeaturesKHR as VkPhysicalDeviceComputeShaderDerivativesFeaturesKHR,
    VkPhysicalDeviceComputeShaderDerivativesPropertiesKHR as VkPhysicalDeviceComputeShaderDerivativesPropertiesKHR,
)

def vkInitComputeShaderDerivativesKHR(physicalDevice: int | None = None) -> bool: ...
