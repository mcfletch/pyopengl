"""The names VK_NV_external_memory declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_EXTERNAL_MEMORY_EXTENSION_NAME as VK_NV_EXTERNAL_MEMORY_EXTENSION_NAME,
    VK_NV_EXTERNAL_MEMORY_SPEC_VERSION as VK_NV_EXTERNAL_MEMORY_SPEC_VERSION,
    VK_STRUCTURE_TYPE_EXPORT_MEMORY_ALLOCATE_INFO_NV as VK_STRUCTURE_TYPE_EXPORT_MEMORY_ALLOCATE_INFO_NV,
    VK_STRUCTURE_TYPE_EXTERNAL_MEMORY_IMAGE_CREATE_INFO_NV as VK_STRUCTURE_TYPE_EXTERNAL_MEMORY_IMAGE_CREATE_INFO_NV,
    VkExportMemoryAllocateInfoNV as VkExportMemoryAllocateInfoNV,
    VkExternalMemoryImageCreateInfoNV as VkExternalMemoryImageCreateInfoNV,
)

def vkInitExternalMemoryNV(physicalDevice: int | None = None) -> bool: ...
