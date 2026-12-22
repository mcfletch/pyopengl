"""The names VK_ARM_cooperative_matrix_layouts declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_ARM_COOPERATIVE_MATRIX_LAYOUTS_EXTENSION_NAME as VK_ARM_COOPERATIVE_MATRIX_LAYOUTS_EXTENSION_NAME,
    VK_ARM_COOPERATIVE_MATRIX_LAYOUTS_SPEC_VERSION as VK_ARM_COOPERATIVE_MATRIX_LAYOUTS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COOPERATIVE_MATRIX_LAYOUTS_FEATURES_ARM as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COOPERATIVE_MATRIX_LAYOUTS_FEATURES_ARM,
    VkPhysicalDeviceCooperativeMatrixLayoutsFeaturesARM as VkPhysicalDeviceCooperativeMatrixLayoutsFeaturesARM,
)

def vkInitCooperativeMatrixLayoutsARM(physicalDevice: int | None = None) -> bool: ...
