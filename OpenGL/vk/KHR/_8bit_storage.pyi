"""The names VK_KHR_8bit_storage declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_8BIT_STORAGE_EXTENSION_NAME as VK_KHR_8BIT_STORAGE_EXTENSION_NAME,
    VK_KHR_8BIT_STORAGE_SPEC_VERSION as VK_KHR_8BIT_STORAGE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_8BIT_STORAGE_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_8BIT_STORAGE_FEATURES_KHR,
    VkPhysicalDevice8BitStorageFeaturesKHR as VkPhysicalDevice8BitStorageFeaturesKHR,
)

def vkInit8bitStorageKHR(physicalDevice: int | None = None) -> bool: ...
