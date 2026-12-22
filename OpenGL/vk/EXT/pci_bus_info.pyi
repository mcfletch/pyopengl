"""The names VK_EXT_pci_bus_info declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_PCI_BUS_INFO_EXTENSION_NAME as VK_EXT_PCI_BUS_INFO_EXTENSION_NAME,
    VK_EXT_PCI_BUS_INFO_SPEC_VERSION as VK_EXT_PCI_BUS_INFO_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PCI_BUS_INFO_PROPERTIES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_PCI_BUS_INFO_PROPERTIES_EXT,
    VkPhysicalDevicePCIBusInfoPropertiesEXT as VkPhysicalDevicePCIBusInfoPropertiesEXT,
)

def vkInitPciBusInfoEXT(physicalDevice: int | None = None) -> bool: ...
