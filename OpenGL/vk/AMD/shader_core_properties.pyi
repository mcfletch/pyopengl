"""The names VK_AMD_shader_core_properties declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_AMD_SHADER_CORE_PROPERTIES_EXTENSION_NAME as VK_AMD_SHADER_CORE_PROPERTIES_EXTENSION_NAME,
    VK_AMD_SHADER_CORE_PROPERTIES_SPEC_VERSION as VK_AMD_SHADER_CORE_PROPERTIES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CORE_PROPERTIES_AMD as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CORE_PROPERTIES_AMD,
    VkPhysicalDeviceShaderCorePropertiesAMD as VkPhysicalDeviceShaderCorePropertiesAMD,
)

def vkInitShaderCorePropertiesAMD(physicalDevice: int | None = None) -> bool: ...
