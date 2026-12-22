"""The names VK_EXT_validation_flags declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_VALIDATION_FLAGS_EXTENSION_NAME as VK_EXT_VALIDATION_FLAGS_EXTENSION_NAME,
    VK_EXT_VALIDATION_FLAGS_SPEC_VERSION as VK_EXT_VALIDATION_FLAGS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_VALIDATION_FLAGS_EXT as VK_STRUCTURE_TYPE_VALIDATION_FLAGS_EXT,
    VK_VALIDATION_CHECK_ALL_EXT as VK_VALIDATION_CHECK_ALL_EXT,
    VK_VALIDATION_CHECK_SHADERS_EXT as VK_VALIDATION_CHECK_SHADERS_EXT,
    VkValidationCheckEXT as VkValidationCheckEXT,
    VkValidationFlagsEXT as VkValidationFlagsEXT,
)

def vkInitValidationFlagsEXT(physicalDevice: int | None = None) -> bool: ...
