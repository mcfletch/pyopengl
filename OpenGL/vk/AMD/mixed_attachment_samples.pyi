"""The names VK_AMD_mixed_attachment_samples declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_AMD_MIXED_ATTACHMENT_SAMPLES_EXTENSION_NAME as VK_AMD_MIXED_ATTACHMENT_SAMPLES_EXTENSION_NAME,
    VK_AMD_MIXED_ATTACHMENT_SAMPLES_SPEC_VERSION as VK_AMD_MIXED_ATTACHMENT_SAMPLES_SPEC_VERSION,
    VK_STRUCTURE_TYPE_ATTACHMENT_SAMPLE_COUNT_INFO_AMD as VK_STRUCTURE_TYPE_ATTACHMENT_SAMPLE_COUNT_INFO_AMD,
    VkAttachmentSampleCountInfoAMD as VkAttachmentSampleCountInfoAMD,
)

def vkInitMixedAttachmentSamplesAMD(physicalDevice: int | None = None) -> bool: ...
