"""The names VK_NV_compute_shader_derivatives declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_COMPUTE_SHADER_DERIVATIVES_EXTENSION_NAME as VK_NV_COMPUTE_SHADER_DERIVATIVES_EXTENSION_NAME,
    VK_NV_COMPUTE_SHADER_DERIVATIVES_SPEC_VERSION as VK_NV_COMPUTE_SHADER_DERIVATIVES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COMPUTE_SHADER_DERIVATIVES_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COMPUTE_SHADER_DERIVATIVES_FEATURES_NV,
    VkPhysicalDeviceComputeShaderDerivativesFeaturesNV as VkPhysicalDeviceComputeShaderDerivativesFeaturesNV,
)

def vkInitComputeShaderDerivativesNV(physicalDevice: int | None = None) -> bool: ...
