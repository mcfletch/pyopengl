"""The names VK_QCOM_tile_properties declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_QCOM_TILE_PROPERTIES_EXTENSION_NAME as VK_QCOM_TILE_PROPERTIES_EXTENSION_NAME,
    VK_QCOM_TILE_PROPERTIES_SPEC_VERSION as VK_QCOM_TILE_PROPERTIES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TILE_PROPERTIES_FEATURES_QCOM as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TILE_PROPERTIES_FEATURES_QCOM,
    VK_STRUCTURE_TYPE_TILE_PROPERTIES_QCOM as VK_STRUCTURE_TYPE_TILE_PROPERTIES_QCOM,
    VkPhysicalDeviceTilePropertiesFeaturesQCOM as VkPhysicalDeviceTilePropertiesFeaturesQCOM,
    VkRenderingInfoKHR as VkRenderingInfoKHR,
    VkTilePropertiesQCOM as VkTilePropertiesQCOM,
    vkGetDynamicRenderingTilePropertiesQCOM as vkGetDynamicRenderingTilePropertiesQCOM,
    vkGetFramebufferTilePropertiesQCOM as vkGetFramebufferTilePropertiesQCOM,
)

def vkInitTilePropertiesQCOM(physicalDevice: int | None = None) -> bool: ...
