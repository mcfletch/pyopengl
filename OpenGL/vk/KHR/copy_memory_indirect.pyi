"""The names VK_KHR_copy_memory_indirect declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_ADDRESS_COPY_DEVICE_LOCAL_BIT_KHR as VK_ADDRESS_COPY_DEVICE_LOCAL_BIT_KHR,
    VK_ADDRESS_COPY_PROTECTED_BIT_KHR as VK_ADDRESS_COPY_PROTECTED_BIT_KHR,
    VK_ADDRESS_COPY_SPARSE_BIT_KHR as VK_ADDRESS_COPY_SPARSE_BIT_KHR,
    VK_FORMAT_FEATURE_2_COPY_IMAGE_INDIRECT_DST_BIT_KHR as VK_FORMAT_FEATURE_2_COPY_IMAGE_INDIRECT_DST_BIT_KHR,
    VK_KHR_COPY_MEMORY_INDIRECT_EXTENSION_NAME as VK_KHR_COPY_MEMORY_INDIRECT_EXTENSION_NAME,
    VK_KHR_COPY_MEMORY_INDIRECT_SPEC_VERSION as VK_KHR_COPY_MEMORY_INDIRECT_SPEC_VERSION,
    VK_PIPELINE_STAGE_2_COPY_INDIRECT_BIT_KHR as VK_PIPELINE_STAGE_2_COPY_INDIRECT_BIT_KHR,
    VK_STRUCTURE_TYPE_COPY_MEMORY_INDIRECT_INFO_KHR as VK_STRUCTURE_TYPE_COPY_MEMORY_INDIRECT_INFO_KHR,
    VK_STRUCTURE_TYPE_COPY_MEMORY_TO_IMAGE_INDIRECT_INFO_KHR as VK_STRUCTURE_TYPE_COPY_MEMORY_TO_IMAGE_INDIRECT_INFO_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COPY_MEMORY_INDIRECT_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COPY_MEMORY_INDIRECT_FEATURES_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COPY_MEMORY_INDIRECT_PROPERTIES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_COPY_MEMORY_INDIRECT_PROPERTIES_KHR,
    VkAddressCopyFlagBitsKHR as VkAddressCopyFlagBitsKHR,
    VkAddressCopyFlagsKHR as VkAddressCopyFlagsKHR,
    VkCopyMemoryIndirectCommandKHR as VkCopyMemoryIndirectCommandKHR,
    VkCopyMemoryIndirectInfoKHR as VkCopyMemoryIndirectInfoKHR,
    VkCopyMemoryToImageIndirectCommandKHR as VkCopyMemoryToImageIndirectCommandKHR,
    VkCopyMemoryToImageIndirectInfoKHR as VkCopyMemoryToImageIndirectInfoKHR,
    VkPhysicalDeviceCopyMemoryIndirectFeaturesKHR as VkPhysicalDeviceCopyMemoryIndirectFeaturesKHR,
    VkPhysicalDeviceCopyMemoryIndirectPropertiesKHR as VkPhysicalDeviceCopyMemoryIndirectPropertiesKHR,
    VkStridedDeviceAddressRangeKHR as VkStridedDeviceAddressRangeKHR,
    vkCmdCopyMemoryIndirectKHR as vkCmdCopyMemoryIndirectKHR,
    vkCmdCopyMemoryToImageIndirectKHR as vkCmdCopyMemoryToImageIndirectKHR,
)

def vkInitCopyMemoryIndirectKHR(physicalDevice: int | None = None) -> bool: ...
