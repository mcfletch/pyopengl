"""The names VK_NV_fragment_coverage_to_color declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_NV_FRAGMENT_COVERAGE_TO_COLOR_EXTENSION_NAME as VK_NV_FRAGMENT_COVERAGE_TO_COLOR_EXTENSION_NAME,
    VK_NV_FRAGMENT_COVERAGE_TO_COLOR_SPEC_VERSION as VK_NV_FRAGMENT_COVERAGE_TO_COLOR_SPEC_VERSION,
    VK_STRUCTURE_TYPE_PIPELINE_COVERAGE_TO_COLOR_STATE_CREATE_INFO_NV as VK_STRUCTURE_TYPE_PIPELINE_COVERAGE_TO_COLOR_STATE_CREATE_INFO_NV,
    VkPipelineCoverageToColorStateCreateFlagsNV as VkPipelineCoverageToColorStateCreateFlagsNV,
    VkPipelineCoverageToColorStateCreateInfoNV as VkPipelineCoverageToColorStateCreateInfoNV,
)

def vkInitFragmentCoverageToColorNV(physicalDevice: int | None = None) -> bool: ...
