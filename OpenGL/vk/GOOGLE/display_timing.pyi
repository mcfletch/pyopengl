"""The names VK_GOOGLE_display_timing declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_GOOGLE_DISPLAY_TIMING_EXTENSION_NAME as VK_GOOGLE_DISPLAY_TIMING_EXTENSION_NAME,
    VK_GOOGLE_DISPLAY_TIMING_SPEC_VERSION as VK_GOOGLE_DISPLAY_TIMING_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PRESENT_TIMES_INFO_GOOGLE as VK_STRUCTURE_TYPE_PRESENT_TIMES_INFO_GOOGLE,
    VkPastPresentationTimingGOOGLE as VkPastPresentationTimingGOOGLE,
    VkPresentTimeGOOGLE as VkPresentTimeGOOGLE,
    VkPresentTimesInfoGOOGLE as VkPresentTimesInfoGOOGLE,
    VkRefreshCycleDurationGOOGLE as VkRefreshCycleDurationGOOGLE,
    vkGetPastPresentationTimingGOOGLE as vkGetPastPresentationTimingGOOGLE,
    vkGetRefreshCycleDurationGOOGLE as vkGetRefreshCycleDurationGOOGLE,
)

def vkInitDisplayTimingGOOGLE(physicalDevice: int | None = None) -> bool: ...
