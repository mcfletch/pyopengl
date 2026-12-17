"""The names VK_KHR_device_group_creation declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_DEVICE_GROUP_CREATION_EXTENSION_NAME as VK_KHR_DEVICE_GROUP_CREATION_EXTENSION_NAME,
    VK_KHR_DEVICE_GROUP_CREATION_SPEC_VERSION as VK_KHR_DEVICE_GROUP_CREATION_SPEC_VERSION,
    VK_MAX_DEVICE_GROUP_SIZE_KHR as VK_MAX_DEVICE_GROUP_SIZE_KHR,
    VK_MEMORY_HEAP_MULTI_INSTANCE_BIT_KHR as VK_MEMORY_HEAP_MULTI_INSTANCE_BIT_KHR,
    VK_STRUCTURE_TYPE_DEVICE_GROUP_DEVICE_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_DEVICE_GROUP_DEVICE_CREATE_INFO_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_GROUP_PROPERTIES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_GROUP_PROPERTIES_KHR,
    VkDeviceGroupDeviceCreateInfoKHR as VkDeviceGroupDeviceCreateInfoKHR,
    VkPhysicalDeviceGroupPropertiesKHR as VkPhysicalDeviceGroupPropertiesKHR,
    vkEnumeratePhysicalDeviceGroupsKHR as vkEnumeratePhysicalDeviceGroupsKHR,
)

def vkInitDeviceGroupCreationKHR(physicalDevice: int | None = None) -> bool: ...
