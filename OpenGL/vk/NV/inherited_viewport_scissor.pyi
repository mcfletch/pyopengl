"""The names VK_NV_inherited_viewport_scissor declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_INHERITED_VIEWPORT_SCISSOR_EXTENSION_NAME as VK_NV_INHERITED_VIEWPORT_SCISSOR_EXTENSION_NAME,
    VK_NV_INHERITED_VIEWPORT_SCISSOR_SPEC_VERSION as VK_NV_INHERITED_VIEWPORT_SCISSOR_SPEC_VERSION,
    VK_STRUCTURE_TYPE_COMMAND_BUFFER_INHERITANCE_VIEWPORT_SCISSOR_INFO_NV as VK_STRUCTURE_TYPE_COMMAND_BUFFER_INHERITANCE_VIEWPORT_SCISSOR_INFO_NV,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_INHERITED_VIEWPORT_SCISSOR_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_INHERITED_VIEWPORT_SCISSOR_FEATURES_NV,
    VkCommandBufferInheritanceViewportScissorInfoNV as VkCommandBufferInheritanceViewportScissorInfoNV,
    VkPhysicalDeviceInheritedViewportScissorFeaturesNV as VkPhysicalDeviceInheritedViewportScissorFeaturesNV,
)

def vkInitInheritedViewportScissorNV(physicalDevice: int | None = None) -> bool: ...
