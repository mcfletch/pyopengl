"""The names VK_ARM_shader_core_properties declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_ARM_SHADER_CORE_PROPERTIES_EXTENSION_NAME as VK_ARM_SHADER_CORE_PROPERTIES_EXTENSION_NAME,
    VK_ARM_SHADER_CORE_PROPERTIES_SPEC_VERSION as VK_ARM_SHADER_CORE_PROPERTIES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CORE_PROPERTIES_ARM as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CORE_PROPERTIES_ARM,
    VkPhysicalDeviceShaderCorePropertiesARM as VkPhysicalDeviceShaderCorePropertiesARM,
)

def vkInitShaderCorePropertiesARM(physicalDevice: int | None = None) -> bool: ...
