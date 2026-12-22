"""The names VK_AMD_shader_info declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_AMD_SHADER_INFO_EXTENSION_NAME as VK_AMD_SHADER_INFO_EXTENSION_NAME,
    VK_AMD_SHADER_INFO_SPEC_VERSION as VK_AMD_SHADER_INFO_SPEC_VERSION,
    VK_SHADER_INFO_TYPE_BINARY_AMD as VK_SHADER_INFO_TYPE_BINARY_AMD,
    VK_SHADER_INFO_TYPE_DISASSEMBLY_AMD as VK_SHADER_INFO_TYPE_DISASSEMBLY_AMD,
    VK_SHADER_INFO_TYPE_STATISTICS_AMD as VK_SHADER_INFO_TYPE_STATISTICS_AMD,
    VkShaderInfoTypeAMD as VkShaderInfoTypeAMD,
    VkShaderResourceUsageAMD as VkShaderResourceUsageAMD,
    VkShaderStatisticsInfoAMD as VkShaderStatisticsInfoAMD,
    vkGetShaderInfoAMD as vkGetShaderInfoAMD,
)

def vkInitShaderInfoAMD(physicalDevice: int | None = None) -> bool: ...
