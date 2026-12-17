"""The names VK_KHR_unified_image_layouts declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_UNIFIED_IMAGE_LAYOUTS_EXTENSION_NAME as VK_KHR_UNIFIED_IMAGE_LAYOUTS_EXTENSION_NAME,
    VK_KHR_UNIFIED_IMAGE_LAYOUTS_SPEC_VERSION as VK_KHR_UNIFIED_IMAGE_LAYOUTS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_ATTACHMENT_FEEDBACK_LOOP_INFO_EXT as VK_STRUCTURE_TYPE_ATTACHMENT_FEEDBACK_LOOP_INFO_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_UNIFIED_IMAGE_LAYOUTS_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_UNIFIED_IMAGE_LAYOUTS_FEATURES_KHR,
    VkAttachmentFeedbackLoopInfoEXT as VkAttachmentFeedbackLoopInfoEXT,
    VkPhysicalDeviceUnifiedImageLayoutsFeaturesKHR as VkPhysicalDeviceUnifiedImageLayoutsFeaturesKHR,
)

def vkInitUnifiedImageLayoutsKHR(physicalDevice: int | None = None) -> bool: ...
