"""The names VK_EXT_memory_budget declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_MEMORY_BUDGET_EXTENSION_NAME as VK_EXT_MEMORY_BUDGET_EXTENSION_NAME,
    VK_EXT_MEMORY_BUDGET_SPEC_VERSION as VK_EXT_MEMORY_BUDGET_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_BUDGET_PROPERTIES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_MEMORY_BUDGET_PROPERTIES_EXT,
    VkPhysicalDeviceMemoryBudgetPropertiesEXT as VkPhysicalDeviceMemoryBudgetPropertiesEXT,
)

def vkInitMemoryBudgetEXT(physicalDevice: int | None = None) -> bool: ...
