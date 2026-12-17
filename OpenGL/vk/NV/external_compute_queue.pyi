"""The names VK_NV_external_compute_queue declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_EXTERNAL_COMPUTE_QUEUE_EXTENSION_NAME as VK_NV_EXTERNAL_COMPUTE_QUEUE_EXTENSION_NAME,
    VK_NV_EXTERNAL_COMPUTE_QUEUE_SPEC_VERSION as VK_NV_EXTERNAL_COMPUTE_QUEUE_SPEC_VERSION,
    VK_OBJECT_TYPE_EXTERNAL_COMPUTE_QUEUE_NV as VK_OBJECT_TYPE_EXTERNAL_COMPUTE_QUEUE_NV,
    VK_STRUCTURE_TYPE_EXTERNAL_COMPUTE_QUEUE_CREATE_INFO_NV as VK_STRUCTURE_TYPE_EXTERNAL_COMPUTE_QUEUE_CREATE_INFO_NV,
    VK_STRUCTURE_TYPE_EXTERNAL_COMPUTE_QUEUE_DATA_PARAMS_NV as VK_STRUCTURE_TYPE_EXTERNAL_COMPUTE_QUEUE_DATA_PARAMS_NV,
    VK_STRUCTURE_TYPE_EXTERNAL_COMPUTE_QUEUE_DEVICE_CREATE_INFO_NV as VK_STRUCTURE_TYPE_EXTERNAL_COMPUTE_QUEUE_DEVICE_CREATE_INFO_NV,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_EXTERNAL_COMPUTE_QUEUE_PROPERTIES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_EXTERNAL_COMPUTE_QUEUE_PROPERTIES_NV,
    VkExternalComputeQueueCreateInfoNV as VkExternalComputeQueueCreateInfoNV,
    VkExternalComputeQueueDataParamsNV as VkExternalComputeQueueDataParamsNV,
    VkExternalComputeQueueDeviceCreateInfoNV as VkExternalComputeQueueDeviceCreateInfoNV,
    VkExternalComputeQueueNV as VkExternalComputeQueueNV,
    VkPhysicalDeviceExternalComputeQueuePropertiesNV as VkPhysicalDeviceExternalComputeQueuePropertiesNV,
    vkCreateExternalComputeQueueNV as vkCreateExternalComputeQueueNV,
    vkDestroyExternalComputeQueueNV as vkDestroyExternalComputeQueueNV,
    vkGetExternalComputeQueueDataNV as vkGetExternalComputeQueueDataNV,
)

def vkInitExternalComputeQueueNV(physicalDevice: int | None = None) -> bool: ...
