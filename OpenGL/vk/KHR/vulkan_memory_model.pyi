"""The names VK_KHR_vulkan_memory_model declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_VULKAN_MEMORY_MODEL_EXTENSION_NAME as VK_KHR_VULKAN_MEMORY_MODEL_EXTENSION_NAME,
    VK_KHR_VULKAN_MEMORY_MODEL_SPEC_VERSION as VK_KHR_VULKAN_MEMORY_MODEL_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_MEMORY_MODEL_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_MEMORY_MODEL_FEATURES_KHR,
    VkPhysicalDeviceVulkanMemoryModelFeaturesKHR as VkPhysicalDeviceVulkanMemoryModelFeaturesKHR,
)

def vkInitVulkanMemoryModelKHR(physicalDevice: int | None = None) -> bool: ...
