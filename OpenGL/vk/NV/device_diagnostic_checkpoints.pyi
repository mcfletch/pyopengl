"""The names VK_NV_device_diagnostic_checkpoints declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_DEVICE_DIAGNOSTIC_CHECKPOINTS_EXTENSION_NAME as VK_NV_DEVICE_DIAGNOSTIC_CHECKPOINTS_EXTENSION_NAME,
    VK_NV_DEVICE_DIAGNOSTIC_CHECKPOINTS_SPEC_VERSION as VK_NV_DEVICE_DIAGNOSTIC_CHECKPOINTS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_CHECKPOINT_DATA_2_NV as VK_STRUCTURE_TYPE_CHECKPOINT_DATA_2_NV,
    VK_STRUCTURE_TYPE_CHECKPOINT_DATA_NV as VK_STRUCTURE_TYPE_CHECKPOINT_DATA_NV,
    VK_STRUCTURE_TYPE_QUEUE_FAMILY_CHECKPOINT_PROPERTIES_2_NV as VK_STRUCTURE_TYPE_QUEUE_FAMILY_CHECKPOINT_PROPERTIES_2_NV,
    VK_STRUCTURE_TYPE_QUEUE_FAMILY_CHECKPOINT_PROPERTIES_NV as VK_STRUCTURE_TYPE_QUEUE_FAMILY_CHECKPOINT_PROPERTIES_NV,
    VkCheckpointData2NV as VkCheckpointData2NV,
    VkCheckpointDataNV as VkCheckpointDataNV,
    VkQueueFamilyCheckpointProperties2NV as VkQueueFamilyCheckpointProperties2NV,
    VkQueueFamilyCheckpointPropertiesNV as VkQueueFamilyCheckpointPropertiesNV,
    vkCmdSetCheckpointNV as vkCmdSetCheckpointNV,
    vkGetQueueCheckpointData2NV as vkGetQueueCheckpointData2NV,
    vkGetQueueCheckpointDataNV as vkGetQueueCheckpointDataNV,
)

def vkInitDeviceDiagnosticCheckpointsNV(physicalDevice: int | None = None) -> bool: ...
