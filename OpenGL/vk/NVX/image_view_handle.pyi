"""The names VK_NVX_image_view_handle declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NVX_IMAGE_VIEW_HANDLE_EXTENSION_NAME as VK_NVX_IMAGE_VIEW_HANDLE_EXTENSION_NAME,
    VK_NVX_IMAGE_VIEW_HANDLE_SPEC_VERSION as VK_NVX_IMAGE_VIEW_HANDLE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_IMAGE_VIEW_ADDRESS_PROPERTIES_NVX as VK_STRUCTURE_TYPE_IMAGE_VIEW_ADDRESS_PROPERTIES_NVX,
    VK_STRUCTURE_TYPE_IMAGE_VIEW_HANDLE_INFO_NVX as VK_STRUCTURE_TYPE_IMAGE_VIEW_HANDLE_INFO_NVX,
    VkImageViewAddressPropertiesNVX as VkImageViewAddressPropertiesNVX,
    VkImageViewHandleInfoNVX as VkImageViewHandleInfoNVX,
    vkGetDeviceCombinedImageSamplerIndexNVX as vkGetDeviceCombinedImageSamplerIndexNVX,
    vkGetImageViewAddressNVX as vkGetImageViewAddressNVX,
    vkGetImageViewHandle64NVX as vkGetImageViewHandle64NVX,
    vkGetImageViewHandleNVX as vkGetImageViewHandleNVX,
)

def vkInitImageViewHandleNVX(physicalDevice: int | None = None) -> bool: ...
