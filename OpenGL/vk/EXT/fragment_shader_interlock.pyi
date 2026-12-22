"""The names VK_EXT_fragment_shader_interlock declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_FRAGMENT_SHADER_INTERLOCK_EXTENSION_NAME as VK_EXT_FRAGMENT_SHADER_INTERLOCK_EXTENSION_NAME,
    VK_EXT_FRAGMENT_SHADER_INTERLOCK_SPEC_VERSION as VK_EXT_FRAGMENT_SHADER_INTERLOCK_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FRAGMENT_SHADER_INTERLOCK_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_FRAGMENT_SHADER_INTERLOCK_FEATURES_EXT,
    VkPhysicalDeviceFragmentShaderInterlockFeaturesEXT as VkPhysicalDeviceFragmentShaderInterlockFeaturesEXT,
)

def vkInitFragmentShaderInterlockEXT(physicalDevice: int | None = None) -> bool: ...
