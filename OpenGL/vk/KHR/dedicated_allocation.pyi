"""The names VK_KHR_dedicated_allocation declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_DEDICATED_ALLOCATION_EXTENSION_NAME as VK_KHR_DEDICATED_ALLOCATION_EXTENSION_NAME,
    VK_KHR_DEDICATED_ALLOCATION_SPEC_VERSION as VK_KHR_DEDICATED_ALLOCATION_SPEC_VERSION,
    VK_STRUCTURE_TYPE_MEMORY_DEDICATED_ALLOCATE_INFO_KHR as VK_STRUCTURE_TYPE_MEMORY_DEDICATED_ALLOCATE_INFO_KHR,
    VK_STRUCTURE_TYPE_MEMORY_DEDICATED_REQUIREMENTS_KHR as VK_STRUCTURE_TYPE_MEMORY_DEDICATED_REQUIREMENTS_KHR,
    VkMemoryDedicatedAllocateInfoKHR as VkMemoryDedicatedAllocateInfoKHR,
    VkMemoryDedicatedRequirementsKHR as VkMemoryDedicatedRequirementsKHR,
)

def vkInitDedicatedAllocationKHR(physicalDevice: int | None = None) -> bool: ...
