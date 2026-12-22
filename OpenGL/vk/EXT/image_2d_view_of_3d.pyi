"""The names VK_EXT_image_2d_view_of_3d declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_EXT_IMAGE_2D_VIEW_OF_3D_EXTENSION_NAME as VK_EXT_IMAGE_2D_VIEW_OF_3D_EXTENSION_NAME,
    VK_EXT_IMAGE_2D_VIEW_OF_3D_SPEC_VERSION as VK_EXT_IMAGE_2D_VIEW_OF_3D_SPEC_VERSION,
    VK_IMAGE_CREATE_2D_VIEW_COMPATIBLE_BIT_EXT as VK_IMAGE_CREATE_2D_VIEW_COMPATIBLE_BIT_EXT,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_IMAGE_2D_VIEW_OF_3D_FEATURES_EXT as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_IMAGE_2D_VIEW_OF_3D_FEATURES_EXT,
    VkPhysicalDeviceImage2DViewOf3DFeaturesEXT as VkPhysicalDeviceImage2DViewOf3DFeaturesEXT,
)

def vkInitImage2dViewOf3dEXT(physicalDevice: int | None = None) -> bool: ...
