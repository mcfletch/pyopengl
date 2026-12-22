"""The names VK_QCOM_elapsed_timer_query declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_QCOM_ELAPSED_TIMER_QUERY_EXTENSION_NAME as VK_QCOM_ELAPSED_TIMER_QUERY_EXTENSION_NAME,
    VK_QCOM_ELAPSED_TIMER_QUERY_SPEC_VERSION as VK_QCOM_ELAPSED_TIMER_QUERY_SPEC_VERSION,
    VK_QUERY_TYPE_TIME_ELAPSED_QCOM as VK_QUERY_TYPE_TIME_ELAPSED_QCOM,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ELAPSED_TIMER_QUERY_FEATURES_QCOM as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_ELAPSED_TIMER_QUERY_FEATURES_QCOM,
    VkPhysicalDeviceElapsedTimerQueryFeaturesQCOM as VkPhysicalDeviceElapsedTimerQueryFeaturesQCOM,
)

def vkInitElapsedTimerQueryQCOM(physicalDevice: int | None = None) -> bool: ...
