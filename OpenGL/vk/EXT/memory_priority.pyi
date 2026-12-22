"""The names VK_EXT_memory_priority declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_MEMORY_PRIORITY_EXTENSION_NAME as VK_EXT_MEMORY_PRIORITY_EXTENSION_NAME,
    VK_EXT_MEMORY_PRIORITY_SPEC_VERSION as VK_EXT_MEMORY_PRIORITY_SPEC_VERSION,
    VK_STRUCTURE_TYPE_MEMORY_PRIORITY_ALLOCATE_INFO_EXT as VK_STRUCTURE_TYPE_MEMORY_PRIORITY_ALLOCATE_INFO_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_PRIORITY_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_PRIORITY_FEATURES_EXT,
    VkMemoryPriorityAllocateInfoEXT as VkMemoryPriorityAllocateInfoEXT,
    VkPhysicalDeviceMemoryPriorityFeaturesEXT as VkPhysicalDeviceMemoryPriorityFeaturesEXT,
)

def vkInitMemoryPriorityEXT(physicalDevice: int | None = None) -> bool: ...
