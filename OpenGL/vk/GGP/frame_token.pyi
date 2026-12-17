"""The names VK_GGP_frame_token declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_GGP_FRAME_TOKEN_EXTENSION_NAME as VK_GGP_FRAME_TOKEN_EXTENSION_NAME,
    VK_GGP_FRAME_TOKEN_SPEC_VERSION as VK_GGP_FRAME_TOKEN_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PRESENT_FRAME_TOKEN_GGP as VK_STRUCTURE_TYPE_PRESENT_FRAME_TOKEN_GGP,
    VkPresentFrameTokenGGP as VkPresentFrameTokenGGP,
)

def vkInitFrameTokenGGP(physicalDevice: int | None = None) -> bool: ...
