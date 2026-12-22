"""The names VK_KHR_incremental_present declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_INCREMENTAL_PRESENT_EXTENSION_NAME as VK_KHR_INCREMENTAL_PRESENT_EXTENSION_NAME,
    VK_KHR_INCREMENTAL_PRESENT_SPEC_VERSION as VK_KHR_INCREMENTAL_PRESENT_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PRESENT_REGIONS_KHR as VK_STRUCTURE_TYPE_PRESENT_REGIONS_KHR,
    VkPresentRegionKHR as VkPresentRegionKHR,
    VkPresentRegionsKHR as VkPresentRegionsKHR,
    VkRectLayerKHR as VkRectLayerKHR,
)

def vkInitIncrementalPresentKHR(physicalDevice: int | None = None) -> bool: ...
