"""The names VK_EXT_validation_cache declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_VALIDATION_CACHE_EXTENSION_NAME as VK_EXT_VALIDATION_CACHE_EXTENSION_NAME,
    VK_EXT_VALIDATION_CACHE_SPEC_VERSION as VK_EXT_VALIDATION_CACHE_SPEC_VERSION,
    VK_OBJECT_TYPE_VALIDATION_CACHE_EXT as VK_OBJECT_TYPE_VALIDATION_CACHE_EXT,
    VK_STRUCTURE_TYPE_SHADER_MODULE_VALIDATION_CACHE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_SHADER_MODULE_VALIDATION_CACHE_CREATE_INFO_EXT,
    VK_STRUCTURE_TYPE_VALIDATION_CACHE_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_VALIDATION_CACHE_CREATE_INFO_EXT,
    VK_VALIDATION_CACHE_HEADER_VERSION_ONE_EXT as VK_VALIDATION_CACHE_HEADER_VERSION_ONE_EXT,
    VkShaderModuleValidationCacheCreateInfoEXT as VkShaderModuleValidationCacheCreateInfoEXT,
    VkValidationCacheCreateFlagsEXT as VkValidationCacheCreateFlagsEXT,
    VkValidationCacheCreateInfoEXT as VkValidationCacheCreateInfoEXT,
    VkValidationCacheEXT as VkValidationCacheEXT,
    VkValidationCacheHeaderVersionEXT as VkValidationCacheHeaderVersionEXT,
    vkCreateValidationCacheEXT as vkCreateValidationCacheEXT,
    vkDestroyValidationCacheEXT as vkDestroyValidationCacheEXT,
    vkGetValidationCacheDataEXT as vkGetValidationCacheDataEXT,
    vkMergeValidationCachesEXT as vkMergeValidationCachesEXT,
)

def vkInitValidationCacheEXT(physicalDevice: int | None = None) -> bool: ...
