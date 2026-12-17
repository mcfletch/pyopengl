"""The names VK_EXT_display_control declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_DEVICE_EVENT_TYPE_DISPLAY_HOTPLUG_EXT as VK_DEVICE_EVENT_TYPE_DISPLAY_HOTPLUG_EXT,
    VK_DISPLAY_EVENT_TYPE_FIRST_PIXEL_OUT_EXT as VK_DISPLAY_EVENT_TYPE_FIRST_PIXEL_OUT_EXT,
    VK_DISPLAY_POWER_STATE_OFF_EXT as VK_DISPLAY_POWER_STATE_OFF_EXT,
    VK_DISPLAY_POWER_STATE_ON_EXT as VK_DISPLAY_POWER_STATE_ON_EXT,
    VK_DISPLAY_POWER_STATE_SUSPEND_EXT as VK_DISPLAY_POWER_STATE_SUSPEND_EXT,
    VK_EXT_DISPLAY_CONTROL_EXTENSION_NAME as VK_EXT_DISPLAY_CONTROL_EXTENSION_NAME,
    VK_EXT_DISPLAY_CONTROL_SPEC_VERSION as VK_EXT_DISPLAY_CONTROL_SPEC_VERSION,
    VK_STRUCTURE_TYPE_DEVICE_EVENT_INFO_EXT as VK_STRUCTURE_TYPE_DEVICE_EVENT_INFO_EXT,
    VK_STRUCTURE_TYPE_DISPLAY_EVENT_INFO_EXT as VK_STRUCTURE_TYPE_DISPLAY_EVENT_INFO_EXT,
    VK_STRUCTURE_TYPE_DISPLAY_POWER_INFO_EXT as VK_STRUCTURE_TYPE_DISPLAY_POWER_INFO_EXT,
    VK_STRUCTURE_TYPE_SWAPCHAIN_COUNTER_CREATE_INFO_EXT as VK_STRUCTURE_TYPE_SWAPCHAIN_COUNTER_CREATE_INFO_EXT,
    VkDeviceEventInfoEXT as VkDeviceEventInfoEXT,
    VkDeviceEventTypeEXT as VkDeviceEventTypeEXT,
    VkDisplayEventInfoEXT as VkDisplayEventInfoEXT,
    VkDisplayEventTypeEXT as VkDisplayEventTypeEXT,
    VkDisplayPowerInfoEXT as VkDisplayPowerInfoEXT,
    VkDisplayPowerStateEXT as VkDisplayPowerStateEXT,
    VkSwapchainCounterCreateInfoEXT as VkSwapchainCounterCreateInfoEXT,
    vkDisplayPowerControlEXT as vkDisplayPowerControlEXT,
    vkGetSwapchainCounterEXT as vkGetSwapchainCounterEXT,
    vkRegisterDeviceEventEXT as vkRegisterDeviceEventEXT,
    vkRegisterDisplayEventEXT as vkRegisterDisplayEventEXT,
)

def vkInitDisplayControlEXT(physicalDevice: int | None = None) -> bool: ...
