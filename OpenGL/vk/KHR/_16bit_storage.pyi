"""The names VK_KHR_16bit_storage declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_16BIT_STORAGE_EXTENSION_NAME as VK_KHR_16BIT_STORAGE_EXTENSION_NAME,
    VK_KHR_16BIT_STORAGE_SPEC_VERSION as VK_KHR_16BIT_STORAGE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_16BIT_STORAGE_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_16BIT_STORAGE_FEATURES_KHR,
    VkPhysicalDevice16BitStorageFeaturesKHR as VkPhysicalDevice16BitStorageFeaturesKHR,
)

def vkInit16bitStorageKHR(physicalDevice: int | None = None) -> bool: ...
