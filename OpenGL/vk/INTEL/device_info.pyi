"""The names VK_INTEL_device_info declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_INTEL_DEVICE_INFO_EXTENSION_NAME as VK_INTEL_DEVICE_INFO_EXTENSION_NAME,
    VK_INTEL_DEVICE_INFO_SPEC_VERSION as VK_INTEL_DEVICE_INFO_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_INFO_PROPERTIES_INTEL as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_INFO_PROPERTIES_INTEL,
    VkPhysicalDeviceInfoPropertiesINTEL as VkPhysicalDeviceInfoPropertiesINTEL,
)

def vkInitDeviceInfoINTEL(physicalDevice: int | None = None) -> bool: ...
