"""The names VK_KHR_external_fence_fd declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_EXTERNAL_FENCE_FD_EXTENSION_NAME as VK_KHR_EXTERNAL_FENCE_FD_EXTENSION_NAME,
    VK_KHR_EXTERNAL_FENCE_FD_SPEC_VERSION as VK_KHR_EXTERNAL_FENCE_FD_SPEC_VERSION,
    VK_STRUCTURE_TYPE_FENCE_GET_FD_INFO_KHR as VK_STRUCTURE_TYPE_FENCE_GET_FD_INFO_KHR,
    VK_STRUCTURE_TYPE_IMPORT_FENCE_FD_INFO_KHR as VK_STRUCTURE_TYPE_IMPORT_FENCE_FD_INFO_KHR,
    VkFenceGetFdInfoKHR as VkFenceGetFdInfoKHR,
    VkImportFenceFdInfoKHR as VkImportFenceFdInfoKHR,
    vkGetFenceFdKHR as vkGetFenceFdKHR,
    vkImportFenceFdKHR as vkImportFenceFdKHR,
)

def vkInitExternalFenceFdKHR(physicalDevice: int | None = None) -> bool: ...
