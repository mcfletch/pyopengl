"""The names VK_KHR_ray_query declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_RAY_QUERY_EXTENSION_NAME as VK_KHR_RAY_QUERY_EXTENSION_NAME,
    VK_KHR_RAY_QUERY_SPEC_VERSION as VK_KHR_RAY_QUERY_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_QUERY_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_RAY_QUERY_FEATURES_KHR,
    VkPhysicalDeviceRayQueryFeaturesKHR as VkPhysicalDeviceRayQueryFeaturesKHR,
)

def vkInitRayQueryKHR(physicalDevice: int | None = None) -> bool: ...
