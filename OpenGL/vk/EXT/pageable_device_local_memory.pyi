"""The names VK_EXT_pageable_device_local_memory declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_PAGEABLE_DEVICE_LOCAL_MEMORY_EXTENSION_NAME as VK_EXT_PAGEABLE_DEVICE_LOCAL_MEMORY_EXTENSION_NAME,
    VK_EXT_PAGEABLE_DEVICE_LOCAL_MEMORY_SPEC_VERSION as VK_EXT_PAGEABLE_DEVICE_LOCAL_MEMORY_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PAGEABLE_DEVICE_LOCAL_MEMORY_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PAGEABLE_DEVICE_LOCAL_MEMORY_FEATURES_EXT,
    VkPhysicalDevicePageableDeviceLocalMemoryFeaturesEXT as VkPhysicalDevicePageableDeviceLocalMemoryFeaturesEXT,
    vkSetDeviceMemoryPriorityEXT as vkSetDeviceMemoryPriorityEXT,
)

def vkInitPageableDeviceLocalMemoryEXT(physicalDevice: int | None = None) -> bool: ...
