"""The commands of Vulkan 1.0 left over, each run on a device and read back."""

import array
import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = Device(api)
    yield made
    made.close()


class TestCopyQueryPoolResults:
    def test_the_results_are_copied_at_the_offset_and_stride_asked_for(self, device, api):
        """Four timestamps are copied into the buffer 16 bytes apart, from byte 8, and the
        bytes between them keep what was written there.  A second copy takes two of the same
        queries as 32-bit values."""
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=4))
        wide, wide_memory = device.buffer(80, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT,
                                         data=bytes([0xAA] * 80))
        narrow, narrow_memory = device.buffer(8, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        try:
            def record(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 4)
                for index, stage in enumerate([
                        api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT,
                        api.VK_PIPELINE_STAGE_DRAW_INDIRECT_BIT,
                        api.VK_PIPELINE_STAGE_VERTEX_SHADER_BIT,
                        api.VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT]):
                    api.vkCmdWriteTimestamp(command_buffer, stage, pool, index)

            device.run(record)

            def copy(command_buffer):
                api.vkCmdCopyQueryPoolResults(
                    command_buffer, pool, 0, 4, wide, 8, 16, api.VK_QUERY_RESULT_64_BIT)
                api.vkCmdCopyQueryPoolResults(command_buffer, pool, 1, 2, narrow, 0, 4, 0)

            device.run(copy)
            copied = array.array('Q', device.read(wide_memory, 80))
            # The results sit at bytes 8, 24, 40 and 56; the eight bytes between each pair
            # are the ones the buffer was filled with.
            assert [copied[i] for i in (0, 2, 4, 6, 8, 9)] == [0xAAAAAAAAAAAAAAAA] * 6
            values = [copied[i] for i in (1, 3, 5, 7)]
            assert values == sorted(values)
            # The 32-bit copy of queries 1 and 2 is the low half of those two results.
            assert array.array('I', device.read(narrow_memory, 8)) == array.array(
                'I', [value & 0xFFFFFFFF for value in values[1:3]])
            # And what the host reads of the pool is what was copied.
            host = (ctypes.c_uint64 * 4)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 4, ctypes.sizeof(host), host, 8,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert list(host) == values
        finally:
            api.vkDestroyQueryPool(device.handle, pool)


class TestDispatchIndirect:
    COUNT = 512

    def test_the_dispatch_counts_come_from_the_buffer_at_the_offset_named(self, device, api):
        """The compute shader writes one value per workgroup item, so the number of values
        that appear in the storage buffer is the number the indirect buffer asks for.  Two
        commands sit in that buffer, 24 bytes apart, and each offset dispatches its own."""
        commands, commands_memory = device.buffer(
            48, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT, data=bytes(48))
        values, values_memory = device.buffer(
            self.COUNT * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=bytes(self.COUNT * 4))
        set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                                                descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(
                pSetLayouts=[set_layout],
                pPushConstantRanges=[api.VkPushConstantRange(
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
        [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
            stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
        device.own(api.vkDestroyPipeline, pipeline)
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
                api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
        [descriptors] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
            dstSet=descriptors, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=values, range=api.VK_WHOLE_SIZE)])], 0, None)

        def dispatch(offset, scale):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdBindDescriptorSets(
                    command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8, struct.pack('II', 7, scale))
                api.vkCmdDispatchIndirect(command_buffer, commands, offset)

            device.run(record)
            return array.array('I', device.read(values_memory, self.COUNT * 4))

        # The command at byte 0 asks for two workgroups of 64; the one at byte 24 for four.
        device.write(commands_memory, struct.pack('III', 2, 1, 1) + bytes(12) + struct.pack('III', 4, 1, 1))
        written = dispatch(0, 3)
        assert list(written[:128]) == [index * 3 + 7 for index in range(128)]
        assert set(written[128:]) == {0}
        # The command at byte 24 asks for four workgroups, and the bytes after it are not
        # a command the dispatch reads.
        written = dispatch(24, 5)
        assert list(written[:256]) == [index * 5 + 7 for index in range(256)]
        assert set(written[256:]) == {0}
        # Changing the command in the buffer changes what runs, without re-recording anything:
        # the first 64 values are the new ones and the rest are the ones left standing.
        device.write(commands_memory, struct.pack('III', 1, 1, 1), offset=24)
        written = dispatch(24, 3)
        assert list(written[:64]) == [index * 3 + 7 for index in range(64)]
        assert list(written[64:256]) == [index * 5 + 7 for index in range(64, 256)]
        assert set(written[256:]) == {0}


def stencil_image(device, api, size):
    """An S8_UINT image, a view of its stencil aspect, and device-local memory for it."""
    image = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_S8_UINT,
        extent=api.VkExtent3D(size, size, 1), mipLevels=1, arrayLayers=1,
        samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
        usage=api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT))
    device.own(api.vkDestroyImage, image)
    memory = device.allocate(
        api.vkGetImageMemoryRequirements(device.handle, image),
        api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
    api.vkBindImageMemory(device.handle, image, memory, 0)
    view = device.own(api.vkDestroyImageView, api.vkCreateImageView(device.handle, api.VkImageViewCreateInfo(
        image=image, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=api.VK_FORMAT_S8_UINT,
        subresourceRange=api.VkImageSubresourceRange(
            aspectMask=api.VK_IMAGE_ASPECT_STENCIL_BIT, levelCount=1, layerCount=1))))
    return image, view


def stencil_pass(device, api, size):
    """One subpass over a single S8_UINT attachment, left readable as a transfer source."""
    return device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=1,
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_S8_UINT, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
            finalLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)],
        subpassCount=1,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
            pDepthStencilAttachment=api.VkAttachmentReference(
                attachment=0, layout=api.VK_IMAGE_LAYOUT_DEPTH_STENCIL_ATTACHMENT_OPTIMAL))],
    )))


def stencil_pipeline(device, api, size, pass_):
    """Draws the vertices it is given, with the stencil compare mask and reference dynamic."""
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
    states = api.VkStencilOpState(
        compareMask=0xFF, writeMask=0xFF, failOp=api.VK_STENCIL_OP_KEEP, compareOp=api.VK_COMPARE_OP_EQUAL,
        passOp=api.VK_STENCIL_OP_REPLACE, depthFailOp=api.VK_STENCIL_OP_KEEP)
    [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        layout=layout,
        pStages=[
            device.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
            device.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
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
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pDepthStencilState=api.VkPipelineDepthStencilStateCreateInfo(
            depthTestEnable=0, depthWriteEnable=0, depthCompareOp=api.VK_COMPARE_OP_ALWAYS,
            stencilTestEnable=1, front=states, back=states),
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(pDynamicStates=[
            api.VK_DYNAMIC_STATE_STENCIL_COMPARE_MASK, api.VK_DYNAMIC_STATE_STENCIL_REFERENCE]),
        renderPass=pass_,
    )])
    return device.own(api.vkDestroyPipeline, pipeline), layout


def triangle(device, api):
    """The vertices covering the lower left half of a viewport."""
    corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
    return device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)[0]


class TestSetStencilCompareMask:
    SIZE = 16

    def test_the_compare_mask_masks_what_the_stencil_test_compares(self, device, api):
        """The stencil attachment is cleared to 0 and the reference is 0xF0, so an EQUAL test
        passes exactly when the mask leaves nothing of the reference to compare: the mask
        chooses which fragments write, and the face mask chooses which faces obey it."""
        size = self.SIZE
        image, view = stencil_image(device, api, size)
        readback, memory = device.buffer(size * size, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = stencil_pass(device, api, size)
        drawn, layout = stencil_pipeline(device, api, size, pass_)
        vertices = triangle(device, api)
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=pass_, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1))
        device.own(api.vkDestroyFramebuffer, framebuffer)
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))

        def written(compare_mask, face_mask=api.VK_STENCIL_FACE_FRONT_AND_BACK):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                    pClearValues=[api.VkClearValue(depthStencil=api.VkClearDepthStencilValue(
                        depth=0, stencil=0))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16, bytes(16))
                # Both faces start at 0xFF, then the faces named take the mask under test.
                api.vkCmdSetStencilCompareMask(command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK, 0xFF)
                api.vkCmdSetStencilCompareMask(command_buffer, face_mask, compare_mask)
                api.vkCmdSetStencilReference(command_buffer, api.VK_STENCIL_FACE_FRONT_AND_BACK, 0xF0)
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                api.vkCmdCopyImageToBuffer(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, readback, 1,
                    [api.VkBufferImageCopy(
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_STENCIL_BIT, layerCount=1),
                        imageExtent=api.VkExtent3D(size, size, 1))])

            device.run(record)
            return array.array('B', device.read(memory, size * size))

        # A mask of nothing compares 0 against 0 and every fragment passes, writing the
        # reference; a mask holding any of the reference's bits fails them all.
        for compare_mask in (0x00, 0x0F):
            assert set(written(compare_mask)) == {0x00, 0xF0}
        for compare_mask in (0xF0, 0xFF):
            assert set(written(compare_mask)) == {0x00}
        # Naming only the front faces leaves the back-facing triangle comparing under 0xFF.
        assert set(written(0x00, api.VK_STENCIL_FACE_FRONT_BIT)) == {0x00}
        assert set(written(0x00, api.VK_STENCIL_FACE_BACK_BIT)) == {0x00, 0xF0}
