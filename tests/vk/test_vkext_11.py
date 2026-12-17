"""The extension aliases of the tooling-info, maintenance4, maintenance5, maintenance6 and
synchronization2 commands, each read back from what it does."""

import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def tooling(api):
    """A device with the tooling-info extension enabled."""
    made = Device(api, extensions=('VK_EXT_tooling_info',))
    yield made
    made.close()


@pytest.fixture
def sync2(api):
    """A device with the synchronization2 extension enabled."""
    made = Device(api, extensions=('VK_KHR_synchronization2',))
    yield made
    made.close()


@pytest.fixture
def sparse(api):
    """A device with the maintenance4 extension and the sparse features."""
    features = api.VkPhysicalDeviceFeatures2(
        features=api.VkPhysicalDeviceFeatures(sparseResidencyImage2D=1, sparseBinding=1))
    made = Device(api, features=features, extensions=('VK_KHR_maintenance4',))
    yield made
    made.close()


@pytest.fixture
def maintenance5(api):
    """A device with the maintenance5 device extension enabled."""
    made = Device(api, extensions=('VK_KHR_maintenance5',))
    yield made
    made.close()


@pytest.fixture
def maintenance6(api):
    """A device with the maintenance6 device extension enabled."""
    made = Device(api, extensions=('VK_KHR_maintenance6',))
    yield made
    made.close()


def compute_setup(device, api, set_count, push=False):
    """The fill.comp pipeline over ``set_count`` copies of one set layout, and the
    layout itself.  fill.comp writes values[i] = i * scale + offset, where offset
    and scale are the push constants, into the storage buffer of set 0, binding 0."""
    flags = api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_PUSH_DESCRIPTOR_BIT if push else 0
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(flags=flags, pBindings=[
            api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                                            descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(
            pSetLayouts=[set_layout] * set_count,
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
        stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
    device.own(api.vkDestroyPipeline, pipeline)
    return set_layout, layout, pipeline


def filled(offset, scale, count=64):
    """The bytes fill.comp leaves in a buffer of ``count`` dwords: value i * scale + offset."""
    return struct.pack('<%dI' % count, *[scale * index + offset for index in range(count)])


def storage_write(api, buffer, dst_set=0):
    """One write of a whole storage buffer into binding 0."""
    return api.VkWriteDescriptorSet(
        dstSet=dst_set, dstBinding=0, descriptorCount=1,
        descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
        pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffer, offset=0,
                                                range=api.VK_WHOLE_SIZE)])


def single_attachment_render_pass(device, api, size):
    """A render pass of one colour attachment of ``size`` pixels."""
    reference = api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)
    return api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=1,
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        )],
        subpassCount=1,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
            pColorAttachments=[reference],
        )],
    ))


def flat_pipeline(device, api, size, render_pass):
    """A graphics pipeline drawing a triangle whose positions come from binding 0 and
    whose colour comes from the push constants of the fragment stage."""
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
            stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
    [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        layout=layout, subpass=0,
        pStages=[
            device.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
            device.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
        ],
        pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(
            pVertexBindingDescriptions=[api.VkVertexInputBindingDescription(
                binding=0, stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
            pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                binding=0, location=0, format=api.VK_FORMAT_R32G32_SFLOAT, offset=0)]),
        pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
            topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(
            pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        renderPass=render_pass,
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


class TestGetPhysicalDeviceToolPropertiesEXT:
    def test_the_tools_are_listed_the_same_way_by_both_call_forms(self, tooling, api):
        """The instance command lists the tools of the physical device: the list it
        returns on its own has the length the count argument says, and the array the
        caller provides holds the same names, versions, purposes, descriptions and
        layers."""
        tools = api.vkGetPhysicalDeviceToolPropertiesEXT(tooling.physical)
        assert isinstance(tools, list)
        assert all(isinstance(each, api.VkPhysicalDeviceToolProperties) for each in tools)

        # The same list the core command of Vulkan 1.3 gives.
        def fields(each):
            return (each.name, each.version, each.purposes, each.description, each.layer)

        assert [fields(each) for each in tools] == [
            fields(each) for each in api.vkGetPhysicalDeviceToolProperties(tooling.physical)
        ]

        count = ctypes.c_uint32(len(tools))
        caller = (api.VkPhysicalDeviceToolProperties * len(tools))()
        for each in caller:
            each.sType = api.VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TOOL_PROPERTIES
        api.vkGetPhysicalDeviceToolPropertiesEXT(tooling.physical, count, caller)
        assert count.value == len(tools)
        assert [fields(each) for each in caller] == [fields(each) for each in tools]

        # Every listed tool names itself, and its purposes are known bits.
        purposes = (api.VK_TOOL_PURPOSE_MODIFYING_FEATURES_BIT | api.VK_TOOL_PURPOSE_ADDITIONAL_FEATURES_BIT
                    | api.VK_TOOL_PURPOSE_DEBUG_REPORTING_BIT_EXT | api.VK_TOOL_PURPOSE_DEBUG_MARKERS_BIT_EXT
                    | api.VK_TOOL_PURPOSE_PROFILING_BIT | api.VK_TOOL_PURPOSE_TRACING_BIT
                    | api.VK_TOOL_PURPOSE_VALIDATION_BIT)
        for each in tools:
            name = each.name
            assert isinstance(name, bytes)
            assert not name or name.decode('utf-8')
            assert each.purposes & ~purposes == 0
        assert not tooling.messages, 'the validation layer reported:\n%s' % '\n'.join(tooling.messages)


class TestGetDeviceImageSparseMemoryRequirementsKHR:
    def test_the_requirements_match_the_sparse_image_they_describe(self, sparse, api):
        """The command answers the sparse requirements of the create info it is given:
        the same numbers the image itself reports, and the same through the count the
        caller manages."""
        create_info = api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
            usage=api.VK_IMAGE_USAGE_SAMPLED_BIT,
            flags=api.VK_IMAGE_CREATE_SPARSE_BINDING_BIT | api.VK_IMAGE_CREATE_SPARSE_RESIDENCY_BIT,
        )
        image = api.vkCreateImage(sparse.handle, create_info)
        sparse.own(api.vkDestroyImage, image)

        info = api.VkDeviceImageMemoryRequirements(
            pCreateInfo=create_info, planeAspect=api.VK_IMAGE_ASPECT_COLOR_BIT)
        requirements = api.vkGetDeviceImageSparseMemoryRequirementsKHR(sparse.handle, info)
        assert requirements
        assert all(isinstance(each, api.VkSparseImageMemoryRequirements2) for each in requirements)

        # The same answers the image itself gives.
        actual = api.vkGetImageSparseMemoryRequirements(sparse.handle, image)
        assert len(requirements) == len(actual)

        def numbers(each):
            return (
                each.formatProperties.aspectMask, each.formatProperties.imageGranularity.width,
                each.formatProperties.imageGranularity.height, each.formatProperties.imageGranularity.depth,
                each.imageMipTailFirstLod, each.imageMipTailSize,
                each.imageMipTailOffset, each.imageMipTailStride,
            )

        assert [numbers(each.memoryRequirements) for each in requirements] == [
            numbers(each) for each in actual
        ]

        # The count the caller manages is the count of the list, and the array the
        # caller provides holds the same answers.
        count = ctypes.c_uint32(len(requirements))
        caller = (api.VkSparseImageMemoryRequirements2 * len(requirements))()
        for each in caller:
            each.sType = api.VK_STRUCTURE_TYPE_SPARSE_IMAGE_MEMORY_REQUIREMENTS_2
        api.vkGetDeviceImageSparseMemoryRequirementsKHR(sparse.handle, info, count, caller)
        assert count.value == len(requirements)
        assert [numbers(each.memoryRequirements) for each in caller] == [
            numbers(each.memoryRequirements) for each in requirements
        ]
        assert not sparse.messages, 'the validation layer reported:\n%s' % '\n'.join(sparse.messages)


class TestQueueSubmit2KHR:
    def test_the_submissions_run_in_the_order_the_semaphore_sets(self, sync2, api):
        """Two submissions joined by one semaphore complete: the fence signals, each
        buffer holds what its command buffer wrote, and the timestamps come back in
        the order the submissions ran."""
        pattern0 = struct.pack('<16I', *([0x11111111] * 16))
        pattern1 = struct.pack('<16I', *([0x22222222] * 16))
        buffer0, memory0 = sync2.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(64))
        buffer1, memory1 = sync2.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pool = api.vkCreateQueryPool(sync2.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=2))
        semaphore = api.vkCreateSemaphore(sync2.handle, api.VkSemaphoreCreateInfo())
        command_buffers = api.vkAllocateCommandBuffers(sync2.handle, api.VkCommandBufferAllocateInfo(
            commandPool=sync2.pool, level=api.VK_COMMAND_BUFFER_LEVEL_PRIMARY, commandBufferCount=2,
        ))
        fence = api.vkCreateFence(sync2.handle, api.VkFenceCreateInfo())
        try:
            for command_buffer, buffer, pattern, query in [
                (command_buffers[0], buffer0, pattern0, 0),
                (command_buffers[1], buffer1, pattern1, 1),
            ]:
                api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo(
                    flags=api.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT
                ))
                if query == 0:
                    api.vkCmdResetQueryPool(command_buffer, pool, 0, 2)
                api.vkCmdWriteTimestamp(command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, query)
                api.vkCmdFillBuffer(command_buffer, buffer, 0, 64, int.from_bytes(pattern[:4], 'little'))
                api.vkEndCommandBuffer(command_buffer)

            wait = api.VkSemaphoreSubmitInfo(
                semaphore=semaphore, value=0,
                stageMask=api.VK_PIPELINE_STAGE_2_ALL_COMMANDS_BIT, deviceIndex=0)
            signal = api.VkSemaphoreSubmitInfo(semaphore=semaphore, value=0, deviceIndex=0)
            submits = [
                api.VkSubmitInfo2(
                    flags=0,
                    signalSemaphoreInfoCount=1, pSignalSemaphoreInfos=[signal],
                    commandBufferInfoCount=1,
                    pCommandBufferInfos=[api.VkCommandBufferSubmitInfo(
                        commandBuffer=command_buffers[0], deviceMask=1)],
                ),
                api.VkSubmitInfo2(
                    flags=0,
                    waitSemaphoreInfoCount=1, pWaitSemaphoreInfos=[wait],
                    commandBufferInfoCount=1,
                    pCommandBufferInfos=[api.VkCommandBufferSubmitInfo(
                        commandBuffer=command_buffers[1], deviceMask=1)],
                ),
            ]
            assert api.vkQueueSubmit2KHR(sync2.queue, 2, submits, fence) == api.VK_SUCCESS
            assert api.vkWaitForFences(sync2.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS

            # Each buffer holds the pattern its own command buffer filled it with.
            assert sync2.read(memory0, 64) == pattern0
            assert sync2.read(memory1, 64) == pattern1

            # Both timestamps are available, and the second submission's is not earlier.
            stride = ctypes.sizeof(ctypes.c_uint64)
            results = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                sync2.handle, pool, 0, 2, ctypes.sizeof(results), results, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert results[1] >= results[0]
        finally:
            api.vkDestroyFence(sync2.handle, fence)
            api.vkDestroySemaphore(sync2.handle, semaphore)
            api.vkDestroyQueryPool(sync2.handle, pool)
            api.vkFreeCommandBuffers(sync2.handle, sync2.pool, 2, command_buffers)
        assert not sync2.messages, 'the validation layer reported:\n%s' % '\n'.join(sync2.messages)

class TestCmdBindIndexBuffer2KHR:
    def test_the_index_type_and_offset_choose_the_triangle_the_draw_covers(self, maintenance5, api):
        """One index buffer of four dwords [1, 2, 3, 0] is bound three ways: as UINT32 from
        its start, as UINT16 from its start, and as UINT32 from byte 4. The first two draws
        cover the two halves the anti-diagonal cuts the framebuffer into, and the third
        covers a different half, so an ignored index type or offset would make two of
        the three equal."""
        size = 8
        image, view = maintenance5.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = maintenance5.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(maintenance5, api, size)
        pipeline, layout = flat_pipeline(maintenance5, api, size, render_pass)
        framebuffer = api.vkCreateFramebuffer(maintenance5.handle, api.VkFramebufferCreateInfo(
            renderPass=render_pass, attachmentCount=1, pAttachments=[view],
            width=size, height=size, layers=1))
        corners = struct.pack('<8f', -1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0)
        vertices, _ = maintenance5.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        indices, _ = maintenance5.buffer(16, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT,
                                         data=struct.pack('<4I', 1, 2, 3, 0))
        try:
            def drawn(index_type, offset, length):
                def record(command_buffer):
                    api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                        renderPass=render_pass, framebuffer=framebuffer,
                        renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                        clearValueCount=1,
                        pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                            float32=(0.0, 0.0, 0.0, 0.0)))],
                    ), api.VK_SUBPASS_CONTENTS_INLINE)
                    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                    api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                    api.vkCmdBindIndexBuffer2KHR(command_buffer, indices, offset, length, index_type)
                    api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                           0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                    api.vkCmdDrawIndexed(command_buffer, 3, 1, 0, 0, 0)
                    api.vkCmdEndRenderPass(command_buffer)
                    maintenance5.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                            api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                    maintenance5.copy_to_buffer(command_buffer, image, size, size, readback)

                maintenance5.run(record)
                pixels = maintenance5.read(memory, size * size * 4)
                return {index for index in range(size * size)
                        if pixels[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}

            from_the_start = drawn(api.VK_INDEX_TYPE_UINT32, 0, 16)
            from_the_start_as_uint16 = drawn(api.VK_INDEX_TYPE_UINT16, 0, 16)
            from_byte_four = drawn(api.VK_INDEX_TYPE_UINT32, 4, 12)
            # The dwords read as UINT32 name the vertices 1, 2, 3: the half of the
            # framebuffer above the anti-diagonal.  The same bytes read as UINT16
            # name 1, 0, 2: the half below it.  The two halves are disjoint and
            # together cover every pixel.
            assert from_the_start and from_the_start_as_uint16
            assert not from_the_start & from_the_start_as_uint16
            assert from_the_start | from_the_start_as_uint16 == set(range(size * size))
            # The offset skipped the first dword, so the draw read 2, 3, 0: the half
            # above the main diagonal, which neither of the other two covers whole.
            assert from_byte_four != from_the_start
            assert from_byte_four != from_the_start_as_uint16
            assert from_byte_four & from_the_start
            assert from_byte_four & from_the_start_as_uint16
        finally:
            api.vkDestroyFramebuffer(maintenance5.handle, framebuffer)
            api.vkDestroyRenderPass(maintenance5.handle, render_pass)
        assert not maintenance5.messages, 'the validation layer reported:\n%s' % '\n'.join(maintenance5.messages)


class TestCmdBindDescriptorSets2KHR:
    def test_the_order_of_the_bound_sets_decides_which_buffer_the_dispatch_writes(self, maintenance6, api):
        """Two descriptor sets, each naming a different buffer, are bound by one
        vkCmdBindDescriptorSets2KHR, first in one order and then in the other.  The
        buffer of set 0 is the one the compute shader writes; the other keeps what
        the host put into it."""
        set_layout, layout, pipeline = compute_setup(maintenance6, api, 2)
        pool = maintenance6.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            maintenance6.handle, api.VkDescriptorPoolCreateInfo(maxSets=2, pPoolSizes=[
                api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=2)])))
        sets = api.vkAllocateDescriptorSets(maintenance6.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout, set_layout]))
        buffers = []
        for fill in (0x11111111, 0x22222222):
            buffer, memory = maintenance6.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                                data=struct.pack('<64I', *([fill] * 64)))
            buffers.append((buffer, memory))
        for (buffer, _), descriptor_set in zip(buffers, sets):
            api.vkUpdateDescriptorSets(maintenance6.handle, 1,
                                       [storage_write(api, buffer, descriptor_set)], 0, None)

        def bound(ordered, offset, scale):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdBindDescriptorSets2KHR(command_buffer, api.VkBindDescriptorSetsInfo(
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, layout=layout, firstSet=0,
                    descriptorSetCount=2, pDescriptorSets=ordered,
                    dynamicOffsetCount=0, pDynamicOffsets=None))
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            maintenance6.run(record)

        bound([sets[1], sets[0]], 7, 2)
        # The first run wrote through set 0, which named the second buffer.
        assert maintenance6.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert maintenance6.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x11111111] * 64))
        bound([sets[0], sets[1]], 100, 3)
        # The second run wrote through set 0, which now names the first buffer;
        # the second buffer still holds the values of the first run.
        assert maintenance6.read(buffers[0][1], 64 * 4) == filled(100, 3)
        assert maintenance6.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert not maintenance6.messages, 'the validation layer reported:\n%s' % '\n'.join(maintenance6.messages)


class TestCmdPushConstants2KHR:
    def test_the_values_of_the_structure_reach_the_shader(self, maintenance6, api):
        """Two dispatches of fill.comp, each pushing its own pair of dwords through a
        VkPushConstantsInfo: the buffer after each run holds i * scale + offset for
        the pair that run pushed."""
        set_layout, layout, pipeline = compute_setup(maintenance6, api, 1)
        pool = maintenance6.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            maintenance6.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
                api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
        [descriptors] = api.vkAllocateDescriptorSets(maintenance6.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        buffer, memory = maintenance6.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                             data=bytes(64 * 4))
        api.vkUpdateDescriptorSets(maintenance6.handle, 1, [storage_write(api, buffer, descriptors)], 0, None)

        def pushed(offset, scale):
            values = (ctypes.c_uint * 2)(offset, scale)

            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdBindDescriptorSets(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE,
                                            layout, 0, 1, [descriptors], 0, None)
                api.vkCmdPushConstants2KHR(command_buffer, api.VkPushConstantsInfo(
                    layout=layout, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT,
                    offset=0, size=8, pValues=ctypes.addressof(values)))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            maintenance6.run(record)

        pushed(1000, 7)
        assert maintenance6.read(memory, 64 * 4) == filled(1000, 7)
        pushed(5, 1)
        assert maintenance6.read(memory, 64 * 4) == filled(5, 1)
        assert not maintenance6.messages, 'the validation layer reported:\n%s' % '\n'.join(maintenance6.messages)
