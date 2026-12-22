"""The names VK_GGP_stream_descriptor_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_GGP_STREAM_DESCRIPTOR_SURFACE_EXTENSION_NAME as VK_GGP_STREAM_DESCRIPTOR_SURFACE_EXTENSION_NAME,
    VK_GGP_STREAM_DESCRIPTOR_SURFACE_SPEC_VERSION as VK_GGP_STREAM_DESCRIPTOR_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_STREAM_DESCRIPTOR_SURFACE_CREATE_INFO_GGP as VK_STRUCTURE_TYPE_STREAM_DESCRIPTOR_SURFACE_CREATE_INFO_GGP,
    VkStreamDescriptorSurfaceCreateFlagsGGP as VkStreamDescriptorSurfaceCreateFlagsGGP,
    VkStreamDescriptorSurfaceCreateInfoGGP as VkStreamDescriptorSurfaceCreateInfoGGP,
    vkCreateStreamDescriptorSurfaceGGP as vkCreateStreamDescriptorSurfaceGGP,
)

def vkInitStreamDescriptorSurfaceGGP(physicalDevice: int | None = None) -> bool: ...
