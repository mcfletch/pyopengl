"""The names VK_KHR_variable_pointers declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_VARIABLE_POINTERS_EXTENSION_NAME as VK_KHR_VARIABLE_POINTERS_EXTENSION_NAME,
    VK_KHR_VARIABLE_POINTERS_SPEC_VERSION as VK_KHR_VARIABLE_POINTERS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VARIABLE_POINTERS_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VARIABLE_POINTERS_FEATURES_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VARIABLE_POINTER_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VARIABLE_POINTER_FEATURES_KHR,
    VkPhysicalDeviceVariablePointerFeaturesKHR as VkPhysicalDeviceVariablePointerFeaturesKHR,
    VkPhysicalDeviceVariablePointersFeaturesKHR as VkPhysicalDeviceVariablePointersFeaturesKHR,
)

def vkInitVariablePointersKHR(physicalDevice: int | None = None) -> bool: ...
