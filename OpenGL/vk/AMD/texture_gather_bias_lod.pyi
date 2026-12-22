"""The names VK_AMD_texture_gather_bias_lod declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_AMD_TEXTURE_GATHER_BIAS_LOD_EXTENSION_NAME as VK_AMD_TEXTURE_GATHER_BIAS_LOD_EXTENSION_NAME,
    VK_AMD_TEXTURE_GATHER_BIAS_LOD_SPEC_VERSION as VK_AMD_TEXTURE_GATHER_BIAS_LOD_SPEC_VERSION,
    VK_STRUCTURE_TYPE_TEXTURE_LOD_GATHER_FORMAT_PROPERTIES_AMD as VK_STRUCTURE_TYPE_TEXTURE_LOD_GATHER_FORMAT_PROPERTIES_AMD,
    VkTextureLODGatherFormatPropertiesAMD as VkTextureLODGatherFormatPropertiesAMD,
)

def vkInitTextureGatherBiasLodAMD(physicalDevice: int | None = None) -> bool: ...
