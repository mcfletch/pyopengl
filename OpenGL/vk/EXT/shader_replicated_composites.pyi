"""The names VK_EXT_shader_replicated_composites declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_SHADER_REPLICATED_COMPOSITES_EXTENSION_NAME as VK_EXT_SHADER_REPLICATED_COMPOSITES_EXTENSION_NAME,
    VK_EXT_SHADER_REPLICATED_COMPOSITES_SPEC_VERSION as VK_EXT_SHADER_REPLICATED_COMPOSITES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_REPLICATED_COMPOSITES_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_REPLICATED_COMPOSITES_FEATURES_EXT,
    VkPhysicalDeviceShaderReplicatedCompositesFeaturesEXT as VkPhysicalDeviceShaderReplicatedCompositesFeaturesEXT,
)

def vkInitShaderReplicatedCompositesEXT(physicalDevice: int | None = None) -> bool: ...
