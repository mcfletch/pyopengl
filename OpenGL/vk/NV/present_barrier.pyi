"""The names VK_NV_present_barrier declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_PRESENT_BARRIER_EXTENSION_NAME as VK_NV_PRESENT_BARRIER_EXTENSION_NAME,
    VK_NV_PRESENT_BARRIER_SPEC_VERSION as VK_NV_PRESENT_BARRIER_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_BARRIER_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PRESENT_BARRIER_FEATURES_NV,
    VK_STRUCTURE_TYPE_SURFACE_CAPABILITIES_PRESENT_BARRIER_NV as VK_STRUCTURE_TYPE_SURFACE_CAPABILITIES_PRESENT_BARRIER_NV,
    VK_STRUCTURE_TYPE_SWAPCHAIN_PRESENT_BARRIER_CREATE_INFO_NV as VK_STRUCTURE_TYPE_SWAPCHAIN_PRESENT_BARRIER_CREATE_INFO_NV,
    VkPhysicalDevicePresentBarrierFeaturesNV as VkPhysicalDevicePresentBarrierFeaturesNV,
    VkSurfaceCapabilitiesPresentBarrierNV as VkSurfaceCapabilitiesPresentBarrierNV,
    VkSwapchainPresentBarrierCreateInfoNV as VkSwapchainPresentBarrierCreateInfoNV,
)

def vkInitPresentBarrierNV(physicalDevice: int | None = None) -> bool: ...
