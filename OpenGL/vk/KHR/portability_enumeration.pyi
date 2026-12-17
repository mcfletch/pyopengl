"""The names VK_KHR_portability_enumeration declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_INSTANCE_CREATE_ENUMERATE_PORTABILITY_BIT_KHR as VK_INSTANCE_CREATE_ENUMERATE_PORTABILITY_BIT_KHR,
    VK_KHR_PORTABILITY_ENUMERATION_EXTENSION_NAME as VK_KHR_PORTABILITY_ENUMERATION_EXTENSION_NAME,
    VK_KHR_PORTABILITY_ENUMERATION_SPEC_VERSION as VK_KHR_PORTABILITY_ENUMERATION_SPEC_VERSION,
)

def vkInitPortabilityEnumerationKHR(physicalDevice: int | None = None) -> bool: ...
