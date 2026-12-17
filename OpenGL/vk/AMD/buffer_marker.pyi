"""The names VK_AMD_buffer_marker declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_AMD_BUFFER_MARKER_EXTENSION_NAME as VK_AMD_BUFFER_MARKER_EXTENSION_NAME,
    VK_AMD_BUFFER_MARKER_SPEC_VERSION as VK_AMD_BUFFER_MARKER_SPEC_VERSION,
    vkCmdWriteBufferMarker2AMD as vkCmdWriteBufferMarker2AMD,
    vkCmdWriteBufferMarkerAMD as vkCmdWriteBufferMarkerAMD,
)

def vkInitBufferMarkerAMD(physicalDevice: int | None = None) -> bool: ...
