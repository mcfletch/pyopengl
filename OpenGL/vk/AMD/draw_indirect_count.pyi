"""The names VK_AMD_draw_indirect_count declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_AMD_DRAW_INDIRECT_COUNT_EXTENSION_NAME as VK_AMD_DRAW_INDIRECT_COUNT_EXTENSION_NAME,
    VK_AMD_DRAW_INDIRECT_COUNT_SPEC_VERSION as VK_AMD_DRAW_INDIRECT_COUNT_SPEC_VERSION,
    vkCmdDrawIndexedIndirectCountAMD as vkCmdDrawIndexedIndirectCountAMD,
    vkCmdDrawIndirectCountAMD as vkCmdDrawIndirectCountAMD,
)

def vkInitDrawIndirectCountAMD(physicalDevice: int | None = None) -> bool: ...
