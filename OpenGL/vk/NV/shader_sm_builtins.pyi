"""The names VK_NV_shader_sm_builtins declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_SHADER_SM_BUILTINS_EXTENSION_NAME as VK_NV_SHADER_SM_BUILTINS_EXTENSION_NAME,
    VK_NV_SHADER_SM_BUILTINS_SPEC_VERSION as VK_NV_SHADER_SM_BUILTINS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_SM_BUILTINS_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_SM_BUILTINS_FEATURES_NV,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_SM_BUILTINS_PROPERTIES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_SM_BUILTINS_PROPERTIES_NV,
    VkPhysicalDeviceShaderSMBuiltinsFeaturesNV as VkPhysicalDeviceShaderSMBuiltinsFeaturesNV,
    VkPhysicalDeviceShaderSMBuiltinsPropertiesNV as VkPhysicalDeviceShaderSMBuiltinsPropertiesNV,
)

def vkInitShaderSmBuiltinsNV(physicalDevice: int | None = None) -> bool: ...
