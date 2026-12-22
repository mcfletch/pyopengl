"""The names VK_KHR_pipeline_library declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_PIPELINE_LIBRARY_EXTENSION_NAME as VK_KHR_PIPELINE_LIBRARY_EXTENSION_NAME,
    VK_KHR_PIPELINE_LIBRARY_SPEC_VERSION as VK_KHR_PIPELINE_LIBRARY_SPEC_VERSION,
    VK_PIPELINE_CREATE_LIBRARY_BIT_KHR as VK_PIPELINE_CREATE_LIBRARY_BIT_KHR,
    VK_STRUCTURE_TYPE_PIPELINE_LIBRARY_CREATE_INFO_KHR as VK_STRUCTURE_TYPE_PIPELINE_LIBRARY_CREATE_INFO_KHR,
    VkPipelineLibraryCreateInfoKHR as VkPipelineLibraryCreateInfoKHR,
)

def vkInitPipelineLibraryKHR(physicalDevice: int | None = None) -> bool: ...
