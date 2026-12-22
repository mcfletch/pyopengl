"""The names VK_KHR_maintenance4 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_IMAGE_ASPECT_NONE_KHR as VK_IMAGE_ASPECT_NONE_KHR,
    VK_KHR_MAINTENANCE_4_EXTENSION_NAME as VK_KHR_MAINTENANCE_4_EXTENSION_NAME,
    VK_KHR_MAINTENANCE_4_SPEC_VERSION as VK_KHR_MAINTENANCE_4_SPEC_VERSION,
    VK_STRUCTURE_TYPE_DEVICE_BUFFER_MEMORY_REQUIREMENTS_KHR as VK_STRUCTURE_TYPE_DEVICE_BUFFER_MEMORY_REQUIREMENTS_KHR,
    VK_STRUCTURE_TYPE_DEVICE_IMAGE_MEMORY_REQUIREMENTS_KHR as VK_STRUCTURE_TYPE_DEVICE_IMAGE_MEMORY_REQUIREMENTS_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MAINTENANCE_4_FEATURES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MAINTENANCE_4_FEATURES_KHR,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MAINTENANCE_4_PROPERTIES_KHR as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MAINTENANCE_4_PROPERTIES_KHR,
    VkDeviceBufferMemoryRequirementsKHR as VkDeviceBufferMemoryRequirementsKHR,
    VkDeviceImageMemoryRequirementsKHR as VkDeviceImageMemoryRequirementsKHR,
    VkPhysicalDeviceMaintenance4FeaturesKHR as VkPhysicalDeviceMaintenance4FeaturesKHR,
    VkPhysicalDeviceMaintenance4PropertiesKHR as VkPhysicalDeviceMaintenance4PropertiesKHR,
    vkGetDeviceBufferMemoryRequirementsKHR as vkGetDeviceBufferMemoryRequirementsKHR,
    vkGetDeviceImageMemoryRequirementsKHR as vkGetDeviceImageMemoryRequirementsKHR,
    vkGetDeviceImageSparseMemoryRequirementsKHR as vkGetDeviceImageSparseMemoryRequirementsKHR,
)

def vkInitMaintenance4KHR(physicalDevice: int | None = None) -> bool: ...
