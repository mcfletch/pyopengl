"""The names VK_KHR_shader_clock declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_SHADER_CLOCK_EXTENSION_NAME as VK_KHR_SHADER_CLOCK_EXTENSION_NAME,
    VK_KHR_SHADER_CLOCK_SPEC_VERSION as VK_KHR_SHADER_CLOCK_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CLOCK_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_CLOCK_FEATURES_KHR,
    VkPhysicalDeviceShaderClockFeaturesKHR as VkPhysicalDeviceShaderClockFeaturesKHR,
)

def vkInitShaderClockKHR(physicalDevice: int | None = None) -> bool: ...
