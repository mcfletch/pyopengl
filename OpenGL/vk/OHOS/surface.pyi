"""The names VK_OHOS_surface declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_OHOS_SURFACE_EXTENSION_NAME as VK_OHOS_SURFACE_EXTENSION_NAME,
    VK_OHOS_SURFACE_SPEC_VERSION as VK_OHOS_SURFACE_SPEC_VERSION,
    VK_STRUCTURE_TYPE_SURFACE_CREATE_INFO_OHOS as VK_STRUCTURE_TYPE_SURFACE_CREATE_INFO_OHOS,
    VkSurfaceCreateFlagsOHOS as VkSurfaceCreateFlagsOHOS,
    VkSurfaceCreateInfoOHOS as VkSurfaceCreateInfoOHOS,
    vkCreateSurfaceOHOS as vkCreateSurfaceOHOS,
)

def vkInitSurfaceOHOS(physicalDevice: int | None = None) -> bool: ...
