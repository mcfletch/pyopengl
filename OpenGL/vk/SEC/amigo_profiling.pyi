"""The names VK_SEC_amigo_profiling declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_SEC_AMIGO_PROFILING_EXTENSION_NAME as VK_SEC_AMIGO_PROFILING_EXTENSION_NAME,
    VK_SEC_AMIGO_PROFILING_SPEC_VERSION as VK_SEC_AMIGO_PROFILING_SPEC_VERSION,
    VK_STRUCTURE_TYPE_AMIGO_PROFILING_SUBMIT_INFO_SEC as VK_STRUCTURE_TYPE_AMIGO_PROFILING_SUBMIT_INFO_SEC,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_AMIGO_PROFILING_FEATURES_SEC as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_AMIGO_PROFILING_FEATURES_SEC,
    VkAmigoProfilingSubmitInfoSEC as VkAmigoProfilingSubmitInfoSEC,
    VkPhysicalDeviceAmigoProfilingFeaturesSEC as VkPhysicalDeviceAmigoProfilingFeaturesSEC,
)

def vkInitAmigoProfilingSEC(physicalDevice: int | None = None) -> bool: ...
