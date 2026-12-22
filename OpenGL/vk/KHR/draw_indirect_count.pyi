"""The names VK_KHR_draw_indirect_count declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_DRAW_INDIRECT_COUNT_EXTENSION_NAME as VK_KHR_DRAW_INDIRECT_COUNT_EXTENSION_NAME,
    VK_KHR_DRAW_INDIRECT_COUNT_SPEC_VERSION as VK_KHR_DRAW_INDIRECT_COUNT_SPEC_VERSION,
    vkCmdDrawIndexedIndirectCountKHR as vkCmdDrawIndexedIndirectCountKHR,
    vkCmdDrawIndirectCountKHR as vkCmdDrawIndirectCountKHR,
)

def vkInitDrawIndirectCountKHR(physicalDevice: int | None = None) -> bool: ...
