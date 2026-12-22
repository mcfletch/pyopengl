"""The names VK_EXT_shader_atomic_float declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_SHADER_ATOMIC_FLOAT_EXTENSION_NAME as VK_EXT_SHADER_ATOMIC_FLOAT_EXTENSION_NAME,
    VK_EXT_SHADER_ATOMIC_FLOAT_SPEC_VERSION as VK_EXT_SHADER_ATOMIC_FLOAT_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_ATOMIC_FLOAT_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_ATOMIC_FLOAT_FEATURES_EXT,
    VkPhysicalDeviceShaderAtomicFloatFeaturesEXT as VkPhysicalDeviceShaderAtomicFloatFeaturesEXT,
)

def vkInitShaderAtomicFloatEXT(physicalDevice: int | None = None) -> bool: ...
