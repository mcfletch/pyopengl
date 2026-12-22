"""The names VK_KHR_image_format_list declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_IMAGE_FORMAT_LIST_EXTENSION_NAME as VK_KHR_IMAGE_FORMAT_LIST_EXTENSION_NAME,
    VK_KHR_IMAGE_FORMAT_LIST_SPEC_VERSION as VK_KHR_IMAGE_FORMAT_LIST_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IMAGE_FORMAT_LIST_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_IMAGE_FORMAT_LIST_CREATE_INFO_KHR,
    VkImageFormatListCreateInfoKHR as VkImageFormatListCreateInfoKHR,
)

def vkInitImageFormatListKHR(physicalDevice: int | None = None) -> bool: ...
