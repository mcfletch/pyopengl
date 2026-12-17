"""The names VK_KHR_calibrated_timestamps declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_CALIBRATED_TIMESTAMPS_EXTENSION_NAME as VK_KHR_CALIBRATED_TIMESTAMPS_EXTENSION_NAME,
    VK_KHR_CALIBRATED_TIMESTAMPS_SPEC_VERSION as VK_KHR_CALIBRATED_TIMESTAMPS_SPEC_VERSION,
    VK_STRUCTURE_TYPE_CALIBRATED_TIMESTAMP_INFO_KHR as VK_STRUCTURE_TYPE_CALIBRATED_TIMESTAMP_INFO_KHR,
    VK_TIME_DOMAIN_CLOCK_MONOTONIC_KHR as VK_TIME_DOMAIN_CLOCK_MONOTONIC_KHR,
    VK_TIME_DOMAIN_CLOCK_MONOTONIC_RAW_KHR as VK_TIME_DOMAIN_CLOCK_MONOTONIC_RAW_KHR,
    VK_TIME_DOMAIN_DEVICE_KHR as VK_TIME_DOMAIN_DEVICE_KHR,
    VK_TIME_DOMAIN_QUERY_PERFORMANCE_COUNTER_KHR as VK_TIME_DOMAIN_QUERY_PERFORMANCE_COUNTER_KHR,
    VkCalibratedTimestampInfoKHR as VkCalibratedTimestampInfoKHR,
    VkTimeDomainKHR as VkTimeDomainKHR,
    vkGetCalibratedTimestampsKHR as vkGetCalibratedTimestampsKHR,
    vkGetPhysicalDeviceCalibrateableTimeDomainsKHR as vkGetPhysicalDeviceCalibrateableTimeDomainsKHR,
)

def vkInitCalibratedTimestampsKHR(physicalDevice: int | None = None) -> bool: ...
