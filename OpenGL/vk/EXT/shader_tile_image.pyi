"""The names VK_EXT_shader_tile_image declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_SHADER_TILE_IMAGE_EXTENSION_NAME as VK_EXT_SHADER_TILE_IMAGE_EXTENSION_NAME,
    VK_EXT_SHADER_TILE_IMAGE_SPEC_VERSION as VK_EXT_SHADER_TILE_IMAGE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_TILE_IMAGE_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_TILE_IMAGE_FEATURES_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_TILE_IMAGE_PROPERTIES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_SHADER_TILE_IMAGE_PROPERTIES_EXT,
    VkPhysicalDeviceShaderTileImageFeaturesEXT as VkPhysicalDeviceShaderTileImageFeaturesEXT,
    VkPhysicalDeviceShaderTileImagePropertiesEXT as VkPhysicalDeviceShaderTileImagePropertiesEXT,
)

def vkInitShaderTileImageEXT(physicalDevice: int | None = None) -> bool: ...
