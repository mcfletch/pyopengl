"""The names VK_EXT_non_seamless_cube_map declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_NON_SEAMLESS_CUBE_MAP_EXTENSION_NAME as VK_EXT_NON_SEAMLESS_CUBE_MAP_EXTENSION_NAME,
    VK_EXT_NON_SEAMLESS_CUBE_MAP_SPEC_VERSION as VK_EXT_NON_SEAMLESS_CUBE_MAP_SPEC_VERSION,
    VK_SAMPLER_CREATE_NON_SEAMLESS_CUBE_MAP_BIT_EXT as VK_SAMPLER_CREATE_NON_SEAMLESS_CUBE_MAP_BIT_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_NON_SEAMLESS_CUBE_MAP_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_NON_SEAMLESS_CUBE_MAP_FEATURES_EXT,
    VkPhysicalDeviceNonSeamlessCubeMapFeaturesEXT as VkPhysicalDeviceNonSeamlessCubeMapFeaturesEXT,
)

def vkInitNonSeamlessCubeMapEXT(physicalDevice: int | None = None) -> bool: ...
