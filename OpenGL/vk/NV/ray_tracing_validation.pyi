"""The names VK_NV_ray_tracing_validation declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_RAY_TRACING_VALIDATION_EXTENSION_NAME as VK_NV_RAY_TRACING_VALIDATION_EXTENSION_NAME,
    VK_NV_RAY_TRACING_VALIDATION_SPEC_VERSION as VK_NV_RAY_TRACING_VALIDATION_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_TRACING_VALIDATION_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_TRACING_VALIDATION_FEATURES_NV,
    VkPhysicalDeviceRayTracingValidationFeaturesNV as VkPhysicalDeviceRayTracingValidationFeaturesNV,
)

def vkInitRayTracingValidationNV(physicalDevice: int | None = None) -> bool: ...
