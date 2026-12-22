"""The names VK_EXT_border_color_swizzle declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_BORDER_COLOR_SWIZZLE_EXTENSION_NAME as VK_EXT_BORDER_COLOR_SWIZZLE_EXTENSION_NAME,
    VK_EXT_BORDER_COLOR_SWIZZLE_SPEC_VERSION as VK_EXT_BORDER_COLOR_SWIZZLE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_BORDER_COLOR_SWIZZLE_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_BORDER_COLOR_SWIZZLE_FEATURES_EXT,
    VK_STRUCTURE_TYPE_SAMPLER_BORDER_COLOR_COMPONENT_MAPPING_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_SAMPLER_BORDER_COLOR_COMPONENT_MAPPING_CREATE_INFO_EXT,
    VkPhysicalDeviceBorderColorSwizzleFeaturesEXT as VkPhysicalDeviceBorderColorSwizzleFeaturesEXT,
    VkSamplerBorderColorComponentMappingCreateInfoEXT as VkSamplerBorderColorComponentMappingCreateInfoEXT,
)

def vkInitBorderColorSwizzleEXT(physicalDevice: int | None = None) -> bool: ...
