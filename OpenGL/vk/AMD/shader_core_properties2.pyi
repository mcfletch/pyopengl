"""The names VK_AMD_shader_core_properties2 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_AMD_SHADER_CORE_PROPERTIES_2_EXTENSION_NAME as VK_AMD_SHADER_CORE_PROPERTIES_2_EXTENSION_NAME,
    VK_AMD_SHADER_CORE_PROPERTIES_2_SPEC_VERSION as VK_AMD_SHADER_CORE_PROPERTIES_2_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CORE_PROPERTIES_2_AMD as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CORE_PROPERTIES_2_AMD,
    VkPhysicalDeviceShaderCoreProperties2AMD as VkPhysicalDeviceShaderCoreProperties2AMD,
    VkShaderCorePropertiesFlagBitsAMD as VkShaderCorePropertiesFlagBitsAMD,
    VkShaderCorePropertiesFlagsAMD as VkShaderCorePropertiesFlagsAMD,
)

def vkInitShaderCoreProperties2AMD(physicalDevice: int | None = None) -> bool: ...
