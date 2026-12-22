"""The names VK_NV_copy_memory_indirect declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_COPY_MEMORY_INDIRECT_EXTENSION_NAME as VK_NV_COPY_MEMORY_INDIRECT_EXTENSION_NAME,
    VK_NV_COPY_MEMORY_INDIRECT_SPEC_VERSION as VK_NV_COPY_MEMORY_INDIRECT_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COPY_MEMORY_INDIRECT_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COPY_MEMORY_INDIRECT_FEATURES_NV,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COPY_MEMORY_INDIRECT_PROPERTIES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COPY_MEMORY_INDIRECT_PROPERTIES_NV,
    VkCopyMemoryIndirectCommandNV as VkCopyMemoryIndirectCommandNV,
    VkCopyMemoryToImageIndirectCommandNV as VkCopyMemoryToImageIndirectCommandNV,
    VkPhysicalDeviceCopyMemoryIndirectFeaturesNV as VkPhysicalDeviceCopyMemoryIndirectFeaturesNV,
    VkPhysicalDeviceCopyMemoryIndirectPropertiesNV as VkPhysicalDeviceCopyMemoryIndirectPropertiesNV,
    vkCmdCopyMemoryIndirectNV as vkCmdCopyMemoryIndirectNV,
    vkCmdCopyMemoryToImageIndirectNV as vkCmdCopyMemoryToImageIndirectNV,
)

def vkInitCopyMemoryIndirectNV(physicalDevice: int | None = None) -> bool: ...
