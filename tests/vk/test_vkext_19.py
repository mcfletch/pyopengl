"""The debug-utils naming, tagging and message-submission commands, the depth bias control
command of VK_EXT_depth_bias_control, and the embedded sampler binding of VK_EXT_descriptor_buffer.

The three debug-utils commands only annotate: naming and tagging answer a VkResult, and a
submitted message is observed through the messenger callback it reaches. The two device
extension commands change what a draw writes, read back from a buffer or an image.
"""

import array
import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def sampler_info(api):
    """A sampler that samples linearly and clamps at every edge."""
    return api.VkSamplerCreateInfo(
        magFilter=api.VK_FILTER_LINEAR, minFilter=api.VK_FILTER_LINEAR,
        mipmapMode=api.VK_SAMPLER_MIPMAP_MODE_NEAREST,
        addressModeU=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        addressModeV=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        addressModeW=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        mipLodBias=0.0, anisotropyEnable=0, maxAnisotropy=1.0,
        compareEnable=0, compareOp=api.VK_COMPARE_OP_ALWAYS,
        minLod=0.0, maxLod=1.0, borderColor=api.VK_BORDER_COLOR_INT_OPAQUE_BLACK,
        unnormalizedCoordinates=0,
    )


class TestSetDebugUtilsObjectNameEXT:
    def test_the_name_is_accepted_for_every_object_kind_and_the_objects_still_work(self, api):
        """vkSetDebugUtilsObjectNameEXT answers VK_SUCCESS for a buffer, an image, a sampler and
        a semaphore, and the named buffer still copies its bytes afterwards."""
        made = Device(api, instance_extensions=('VK_EXT_debug_utils',))
        try:
            buffer, memory = made.buffer(
                16, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_TRANSFER_DST_BIT,
                data=bytes(bytearray(range(16))))
            image, view = made.image(
                4, 4, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
                | api.VK_IMAGE_USAGE_SAMPLED_BIT)
            sampler = made.own(api.vkDestroySampler, api.vkCreateSampler(made.handle, sampler_info(api)))
            semaphore = made.own(
                api.vkDestroySemaphore, api.vkCreateSemaphore(made.handle, api.VkSemaphoreCreateInfo()))
            for object_type, handle in [
                    (api.VK_DEBUG_REPORT_OBJECT_TYPE_BUFFER_EXT, buffer),
                    (api.VK_DEBUG_REPORT_OBJECT_TYPE_IMAGE_EXT, image),
                    (api.VK_DEBUG_REPORT_OBJECT_TYPE_SAMPLER_EXT, sampler),
                    (api.VK_DEBUG_REPORT_OBJECT_TYPE_SEMAPHORE_EXT, semaphore)]:
                assert api.vkSetDebugUtilsObjectNameEXT(made.handle, api.VkDebugUtilsObjectNameInfoEXT(
                    objectType=object_type, objectHandle=handle,
                    pObjectName=b'named object')) == api.VK_SUCCESS
            # The named buffer still moves its bytes.
            destination, destination_memory = made.buffer(16, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

            def record(command_buffer):
                api.vkCmdCopyBuffer(command_buffer, buffer, destination, 1,
                                    [api.VkBufferCopy(srcOffset=0, dstOffset=0, size=16)])

            made.run(record)
            assert made.read(destination_memory, 16) == bytes(bytearray(range(16)))
        finally:
            made.close()


class TestSetDebugUtilsObjectTagEXT:
    def test_the_tag_is_accepted_for_the_objects_it_names(self, api):
        """vkSetDebugUtilsObjectTagEXT answers VK_SUCCESS for a tag on a buffer, an image and a
        sampler, each naming the tag by its own uint64 name, and the tagged buffer still copies
        its bytes afterwards."""
        made = Device(api, instance_extensions=('VK_EXT_debug_utils',))
        try:
            buffer, memory = made.buffer(
                16, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_TRANSFER_DST_BIT,
                data=bytes(bytearray(range(16))))
            image, view = made.image(
                4, 4, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
                | api.VK_IMAGE_USAGE_SAMPLED_BIT)
            sampler = made.own(api.vkDestroySampler, api.vkCreateSampler(made.handle, sampler_info(api)))
            tag = (ctypes.c_char * 8).from_buffer_copy(b'tag-data')
            for object_type, handle, name in [
                    (api.VK_DEBUG_REPORT_OBJECT_TYPE_BUFFER_EXT, buffer, 0x0102030405060708),
                    (api.VK_DEBUG_REPORT_OBJECT_TYPE_IMAGE_EXT, image, 0x1112131415161718),
                    (api.VK_DEBUG_REPORT_OBJECT_TYPE_SAMPLER_EXT, sampler, 0x2122232425262728)]:
                assert api.vkSetDebugUtilsObjectTagEXT(made.handle, api.VkDebugUtilsObjectTagInfoEXT(
                    objectType=object_type, objectHandle=handle, tagName=name,
                    tagSize=8, pTag=ctypes.addressof(tag))) == api.VK_SUCCESS
            # The tagged buffer still moves its bytes.
            destination, destination_memory = made.buffer(16, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

            def record(command_buffer):
                api.vkCmdCopyBuffer(command_buffer, buffer, destination, 1,
                                    [api.VkBufferCopy(srcOffset=0, dstOffset=0, size=16)])

            made.run(record)
            assert made.read(destination_memory, 16) == bytes(bytearray(range(16)))
        finally:
            made.close()


class TestSubmitDebugUtilsMessageEXT:
    def test_the_submitted_message_reaches_the_messenger_with_its_fields(self, api):
        """A message submitted with vkSubmitDebugUtilsMessageEXT reaches the messenger callback
        with every field of the callback data the submitter wrote: the message id name and number,
        the message, a queue label and a named object."""
        made = Device(api, instance_extensions=('VK_EXT_debug_utils',))
        try:
            received = []

            def callback(severity, types, data, _user):
                record = api.VkDebugUtilsMessengerCallbackDataEXT.from_address(data)
                received.append((severity, types, record))
                return 0

            # The harness' own messenger watches errors of the validation kind; this one watches
            # the verbose general message the test submits, and nothing else reaches device.messages.
            info = api.VkDebugUtilsMessengerCreateInfoEXT(
                messageSeverity=api.VK_DEBUG_UTILS_MESSAGE_SEVERITY_VERBOSE_BIT_EXT,
                messageType=api.VK_DEBUG_UTILS_MESSAGE_TYPE_GENERAL_BIT_EXT,
                pfnUserCallback=callback,
            )
            messenger = api.vkCreateDebugUtilsMessengerEXT(made.instance, info)
            try:
                buffer, _ = made.buffer(16, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=bytes(16))
                data = api.VkDebugUtilsMessengerCallbackDataEXT(
                    flags=0,
                    pMessageIdName=b'the message id',
                    messageIdNumber=42,
                    pMessage=b'the submitted message',
                    queueLabelCount=1,
                    pQueueLabels=[api.VkDebugUtilsLabelEXT(
                        pLabelName=b'queue label', color=(1.0, 0.0, 0.0, 1.0))],
                    cmdBufLabelCount=0,
                    pCmdBufLabels=None,
                    objectCount=1,
                    pObjects=[api.VkDebugUtilsObjectNameInfoEXT(
                        objectType=api.VK_DEBUG_REPORT_OBJECT_TYPE_BUFFER_EXT,
                        objectHandle=buffer, pObjectName=b'named buffer')],
                )
                assert api.vkSubmitDebugUtilsMessageEXT(
                    made.instance, api.VK_DEBUG_UTILS_MESSAGE_SEVERITY_VERBOSE_BIT_EXT,
                    api.VK_DEBUG_UTILS_MESSAGE_TYPE_GENERAL_BIT_EXT, data) is None
                assert len(received) == 1
                severity, types, record = received[0]
                assert severity == api.VK_DEBUG_UTILS_MESSAGE_SEVERITY_VERBOSE_BIT_EXT
                assert types == api.VK_DEBUG_UTILS_MESSAGE_TYPE_GENERAL_BIT_EXT
                assert record.pMessageIdName == b'the message id'
                assert record.messageIdNumber == 42
                assert record.pMessage == b'the submitted message'
                assert record.queueLabelCount == 1
                assert record.pQueueLabels[0].pLabelName == b'queue label'
                assert record.cmdBufLabelCount == 0
                assert record.objectCount == 1
                assert record.pObjects[0].objectType == api.VK_DEBUG_REPORT_OBJECT_TYPE_BUFFER_EXT
                assert record.pObjects[0].objectHandle == buffer
                assert record.pObjects[0].pObjectName == b'named buffer'
            finally:
                api.vkDestroyDebugUtilsMessengerEXT(made.instance, messenger)
        finally:
            made.close()


def depth_image(device, api, size, format, usage):
    """A device-local depth image and a view of its depth aspect."""
    image = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=format, extent=api.VkExtent3D(size, size, 1),
        mipLevels=1, arrayLayers=1, samples=api.VK_SAMPLE_COUNT_1_BIT,
        tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage))
    device.own(api.vkDestroyImage, image)
    memory = device.allocate(api.vkGetImageMemoryRequirements(device.handle, image),
                             api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
    api.vkBindImageMemory(device.handle, image, memory, 0)
    view = device.own(api.vkDestroyImageView, api.vkCreateImageView(device.handle, api.VkImageViewCreateInfo(
        image=image, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=format,
        subresourceRange=api.VkImageSubresourceRange(
            aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT, levelCount=1, layerCount=1))))
    return image, view


def copy_depth(device, command_buffer, image, size, buffer, api):
    """The depth aspect of ``image`` into ``buffer``."""
    api.vkCmdPipelineBarrier(
        command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
        0, 0, None, 0, None, 1, [api.VkImageMemoryBarrier(
            srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT, dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
            oldLayout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL,
            newLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
            srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
            image=image, subresourceRange=api.VkImageSubresourceRange(
                aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT, levelCount=1, layerCount=1))])
    api.vkCmdCopyImageToBuffer(
        command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, buffer, 1,
        [api.VkBufferImageCopy(
            imageSubresource=api.VkImageSubresourceLayers(
                aspectMask=api.VK_IMAGE_ASPECT_DEPTH_BIT, layerCount=1),
            imageExtent=api.VkExtent3D(size, size, 1))])


def depth_bias_control_features(api):
    """The extension's depthBiasControl feature, chained after the core depthBiasClamp feature
    that VUID-VkDepthBiasInfoEXT-depthBiasClamp-08950 requires before the clamp is non-zero."""
    extension = api.VkPhysicalDeviceDepthBiasControlFeaturesEXT(depthBiasControl=1)
    core = api.VkPhysicalDeviceFeatures2(features=api.VkPhysicalDeviceFeatures(depthBiasClamp=1))
    core.pNext = extension
    return core


class TestCmdSetDepthBias2EXT:
    def test_the_struct_moves_the_depth_the_fragments_write(self, api):
        """A D16 attachment cleared to 0.5 under a triangle at the near plane: the constant factor
        of the struct moves the depth the covered texels hold, and the clamp bounds it."""
        made = Device(api, extensions=('VK_EXT_depth_bias_control',),
                      features=depth_bias_control_features(api))
        try:
            size = 16
            image, view = depth_image(
                made, api, size, api.VK_FORMAT_D16_UNORM,
                api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
            readback, memory = made.buffer(size * size * 2, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
            pass_ = made.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(made.handle, api.VkRenderPassCreateInfo(
                attachmentCount=1,
                pAttachments=[api.VkAttachmentDescription(
                    format=api.VK_FORMAT_D16_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
                    loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                    stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
                    stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
                    initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
                    finalLayout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL)],
                subpassCount=1,
                pSubpasses=[api.VkSubpassDescription(
                    pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
                    pDepthStencilAttachment=api.VkAttachmentReference(
                        attachment=0, layout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL))],
            )))
            layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
                made.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
                    stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
            ops = api.VkStencilOpState(
                failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_ALWAYS,
                passOp=api.VK_STENCIL_OP_KEEP, depthFailOp=api.VK_STENCIL_OP_KEEP)
            [pipeline] = api.vkCreateGraphicsPipelines(made.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
                layout=layout,
                pStages=[
                    made.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
                    made.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
                ],
                pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(
                    pVertexBindingDescriptions=[api.VkVertexInputBindingDescription(
                        stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
                    pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                        format=api.VK_FORMAT_R32G32_SFLOAT)]),
                pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
                    topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
                pViewportState=api.VkPipelineViewportStateCreateInfo(
                    pViewports=[api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)],
                    pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))]),
                pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
                    lineWidth=1.0, depthBiasEnable=True),
                pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
                    rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
                pDepthStencilState=api.VkPipelineDepthStencilStateCreateInfo(
                    depthTestEnable=1, depthWriteEnable=1, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
                    stencilTestEnable=0, front=ops, back=ops),
                pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
                    api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
                pDynamicState=api.VkPipelineDynamicStateCreateInfo(
                    pDynamicStates=[api.VK_DYNAMIC_STATE_DEPTH_BIAS]),
                renderPass=pass_,
            )])
            made.own(api.vkDestroyPipeline, pipeline)
            corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
            vertices, _ = made.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
            framebuffer = made.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(
                made.handle, api.VkFramebufferCreateInfo(
                    renderPass=pass_, attachmentCount=1, pAttachments=[view],
                    width=size, height=size, layers=1)))
            area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

            def written(constant, clamp, slope):
                def record(command_buffer):
                    api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                        renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                        pClearValues=[api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(
                            depth=0.5, stencil=0))],
                    ), api.VK_SUBPASS_CONTENTS_INLINE)
                    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                    api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                    api.vkCmdPushConstants(
                        command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                        b'\x00\x00\x80?\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x80?')
                    api.vkCmdSetDepthBias2EXT(command_buffer, api.VkDepthBiasInfoEXT(
                        depthBiasConstantFactor=constant, depthBiasClamp=clamp,
                        depthBiasSlopeFactor=slope))
                    api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                    api.vkCmdEndRenderPass(command_buffer)
                    copy_depth(made, command_buffer, image, size, readback, api)

                made.run(record)
                return set(array.array('H', made.read(memory, size * size * 2)))

            base = written(0.0, 0.0, 0.0)
            biased = written(16384.0, 65535.0, 0.0)
            clamped = written(16384.0, 0.125, 0.0)
            zeroed = written(16384.0, 0.0, 0.0)
            assert biased != base
            assert clamped != biased
            # A clamp of 0.0 leaves the bias unclamped, as the core tests' vkCmdSetDepthBias
            # calls with a zero clamp also leave it; only a clamp below the depth bounds it.
            assert zeroed == biased
        finally:
            made.close()