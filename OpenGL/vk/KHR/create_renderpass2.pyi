"""The names VK_KHR_create_renderpass2 declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_CREATE_RENDERPASS_2_EXTENSION_NAME as VK_KHR_CREATE_RENDERPASS_2_EXTENSION_NAME,
    VK_KHR_CREATE_RENDERPASS_2_SPEC_VERSION as VK_KHR_CREATE_RENDERPASS_2_SPEC_VERSION,
    VK_STRUCTURE_TYPE_ATTACHMENT_DESCRIPTION_2_KHR as VK_STRUCTURE_TYPE_ATTACHMENT_DESCRIPTION_2_KHR,
    VK_STRUCTURE_TYPE_ATTACHMENT_REFERENCE_2_KHR as VK_STRUCTURE_TYPE_ATTACHMENT_REFERENCE_2_KHR,
    VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO_2_KHR as VK_STRUCTURE_TYPE_RENDER_PASS_CREATE_INFO_2_KHR,
    VK_STRUCTURE_TYPE_SUBPASS_BEGIN_INFO_KHR as VK_STRUCTURE_TYPE_SUBPASS_BEGIN_INFO_KHR,
    VK_STRUCTURE_TYPE_SUBPASS_DEPENDENCY_2_KHR as VK_STRUCTURE_TYPE_SUBPASS_DEPENDENCY_2_KHR,
    VK_STRUCTURE_TYPE_SUBPASS_DESCRIPTION_2_KHR as VK_STRUCTURE_TYPE_SUBPASS_DESCRIPTION_2_KHR,
    VK_STRUCTURE_TYPE_SUBPASS_END_INFO_KHR as VK_STRUCTURE_TYPE_SUBPASS_END_INFO_KHR,
    VkAttachmentDescription2KHR as VkAttachmentDescription2KHR,
    VkAttachmentReference2KHR as VkAttachmentReference2KHR,
    VkRenderPassCreateInfo2KHR as VkRenderPassCreateInfo2KHR,
    VkSubpassBeginInfoKHR as VkSubpassBeginInfoKHR,
    VkSubpassDependency2KHR as VkSubpassDependency2KHR,
    VkSubpassDescription2KHR as VkSubpassDescription2KHR,
    VkSubpassEndInfoKHR as VkSubpassEndInfoKHR,
    vkCmdBeginRenderPass2KHR as vkCmdBeginRenderPass2KHR,
    vkCmdEndRenderPass2KHR as vkCmdEndRenderPass2KHR,
    vkCmdNextSubpass2KHR as vkCmdNextSubpass2KHR,
    vkCreateRenderPass2KHR as vkCreateRenderPass2KHR,
)

def vkInitCreateRenderpass2KHR(physicalDevice: int | None = None) -> bool: ...
