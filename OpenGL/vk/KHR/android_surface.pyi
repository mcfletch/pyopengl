"""The names VK_KHR_android_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_ANDROID_SURFACE_EXTENSION_NAME as VK_KHR_ANDROID_SURFACE_EXTENSION_NAME,
    VK_KHR_ANDROID_SURFACE_SPEC_VERSION as VK_KHR_ANDROID_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_ANDROID_SURFACE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_ANDROID_SURFACE_CREATE_INFO_KHR,
    VkAndroidSurfaceCreateFlagsKHR as VkAndroidSurfaceCreateFlagsKHR,
    VkAndroidSurfaceCreateInfoKHR as VkAndroidSurfaceCreateInfoKHR,
    vkCreateAndroidSurfaceKHR as vkCreateAndroidSurfaceKHR,
)

def vkInitAndroidSurfaceKHR(physicalDevice: int | None = None) -> bool: ...
