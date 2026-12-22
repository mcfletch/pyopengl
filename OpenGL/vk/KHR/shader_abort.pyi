"""The names VK_KHR_shader_abort declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_SHADER_ABORT_EXTENSION_NAME as VK_KHR_SHADER_ABORT_EXTENSION_NAME,
    VK_KHR_SHADER_ABORT_SPEC_VERSION as VK_KHR_SHADER_ABORT_SPEC_VERSION,
    VK_STRUCTURE_TYPE_DEVICE_FAULT_SHADER_ABORT_MESSAGE_INFO_KHR as VK_STRUCTURE_TYPE_DEVICE_FAULT_SHADER_ABORT_MESSAGE_INFO_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_ABORT_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_ABORT_FEATURES_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_ABORT_PROPERTIES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_ABORT_PROPERTIES_KHR,
    VkDeviceFaultShaderAbortMessageInfoKHR as VkDeviceFaultShaderAbortMessageInfoKHR,
    VkPhysicalDeviceShaderAbortFeaturesKHR as VkPhysicalDeviceShaderAbortFeaturesKHR,
    VkPhysicalDeviceShaderAbortPropertiesKHR as VkPhysicalDeviceShaderAbortPropertiesKHR,
)

def vkInitShaderAbortKHR(physicalDevice: int | None = None) -> bool: ...
