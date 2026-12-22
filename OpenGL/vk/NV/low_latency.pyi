"""The names VK_NV_low_latency declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_LOW_LATENCY_EXTENSION_NAME as VK_NV_LOW_LATENCY_EXTENSION_NAME,
    VK_NV_LOW_LATENCY_SPEC_VERSION as VK_NV_LOW_LATENCY_SPEC_VERSION,
    VK_STRUCTURE_TYPE_QUERY_LOW_LATENCY_SUPPORT_NV as VK_STRUCTURE_TYPE_QUERY_LOW_LATENCY_SUPPORT_NV,
    VkQueryLowLatencySupportNV as VkQueryLowLatencySupportNV,
    vkGetLatencyTimingsLegacyNV as vkGetLatencyTimingsLegacyNV,
    vkGetSleepStatusLegacyNV as vkGetSleepStatusLegacyNV,
    vkLatencySleepLegacyNV as vkLatencySleepLegacyNV,
    vkQueueNotifyOutOfBandLegacyNV as vkQueueNotifyOutOfBandLegacyNV,
    vkSetLatencyMarkerLegacyNV as vkSetLatencyMarkerLegacyNV,
    vkSetLatencySleepModeLegacyNV as vkSetLatencySleepModeLegacyNV,
    vkShutdownLatencyDeviceLegacyNV as vkShutdownLatencyDeviceLegacyNV,
)

def vkInitLowLatencyNV(physicalDevice: int | None = None) -> bool: ...
