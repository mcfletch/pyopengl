"""The names VK_EXT_separate_stencil_usage declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_SEPARATE_STENCIL_USAGE_EXTENSION_NAME as VK_EXT_SEPARATE_STENCIL_USAGE_EXTENSION_NAME,
    VK_EXT_SEPARATE_STENCIL_USAGE_SPEC_VERSION as VK_EXT_SEPARATE_STENCIL_USAGE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IMAGE_STENCIL_USAGE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_IMAGE_STENCIL_USAGE_CREATE_INFO_EXT,
    VkImageStencilUsageCreateInfoEXT as VkImageStencilUsageCreateInfoEXT,
)

def vkInitSeparateStencilUsageEXT(physicalDevice: int | None = None) -> bool: ...
