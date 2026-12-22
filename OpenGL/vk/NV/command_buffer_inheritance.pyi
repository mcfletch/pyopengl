"""The names VK_NV_command_buffer_inheritance declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_COMMAND_BUFFER_INHERITANCE_EXTENSION_NAME as VK_NV_COMMAND_BUFFER_INHERITANCE_EXTENSION_NAME,
    VK_NV_COMMAND_BUFFER_INHERITANCE_SPEC_VERSION as VK_NV_COMMAND_BUFFER_INHERITANCE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COMMAND_BUFFER_INHERITANCE_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COMMAND_BUFFER_INHERITANCE_FEATURES_NV,
    VkPhysicalDeviceCommandBufferInheritanceFeaturesNV as VkPhysicalDeviceCommandBufferInheritanceFeaturesNV,
)

def vkInitCommandBufferInheritanceNV(physicalDevice: int | None = None) -> bool: ...
