"""The Vulkan 1.4 commands of the bind, push-constant and push-descriptor family."""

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
    made = Device(api, version=api.VK_API_VERSION_1_4)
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
            stencilStoreOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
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


class TestCmdBindDescriptorSets2:
    def test_the_order_of_the_bound_sets_decides_which_buffer_the_dispatch_writes(self, device, api):
        """Two descriptor sets, each naming a different buffer, are bound by one
        vkCmdBindDescriptorSets2, first in one order and then in the other.  The
        buffer of set 0 is the one the compute shader writes; the other keeps what
        the host put into it."""
        set_layout, layout, pipeline = compute_setup(device, api, 2)
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(maxSets=2, pPoolSizes=[
                api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=2)])))
        sets = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout, set_layout]))
        buffers = []
        for fill in (0x11111111, 0x22222222):
            buffer, memory = device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                          data=struct.pack('<64I', *([fill] * 64)))
            buffers.append((buffer, memory))
        for (buffer, _), descriptor_set in zip(buffers, sets):
            api.vkUpdateDescriptorSets(device.handle, 1, [storage_write(api, buffer, descriptor_set)], 0, None)

        def bound(ordered, offset, scale):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdBindDescriptorSets2(command_buffer, api.VkBindDescriptorSetsInfo(
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, layout=layout, firstSet=0,
                    descriptorSetCount=2, pDescriptorSets=ordered,
                    dynamicOffsetCount=0, pDynamicOffsets=None))
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        bound([sets[1], sets[0]], 7, 2)
        # The first run wrote through set 0, which named the second buffer.
        assert device.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x11111111] * 64))
        bound([sets[0], sets[1]], 100, 3)
        # The second run wrote through set 0, which now names the first buffer;
        # the second buffer still holds the values of the first run.
        assert device.read(buffers[0][1], 64 * 4) == filled(100, 3)
        assert device.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdBindIndexBuffer2:
    def test_the_index_type_and_offset_choose_the_triangle_the_draw_covers(self, device, api):
        """One index buffer of four dwords [1, 2, 3, 0] is bound three ways: as UINT32 from
        its start, as UINT16 from its start, and as UINT32 from byte 4. The first two draws
        cover the two halves the anti-diagonal cuts the framebuffer into, and the third
        covers a different half, so an ignored index type or offset would make two of
        the three equal."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api, size)
        pipeline, layout = flat_pipeline(device, api, size, render_pass)
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=render_pass, attachmentCount=1, pAttachments=[view],
            width=size, height=size, layers=1))
        corners = struct.pack('<8f', -1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0)
        vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        indices, _ = device.buffer(16, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT,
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
                    api.vkCmdBindIndexBuffer2(command_buffer, indices, offset, length, index_type)
                    api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                           0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                    api.vkCmdDrawIndexed(command_buffer, 3, 1, 0, 0, 0)
                    api.vkCmdEndRenderPass(command_buffer)
                    device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                      api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                    device.copy_to_buffer(command_buffer, image, size, size, readback)

                device.run(record)
                pixels = device.read(memory, size * size * 4)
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
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdPushConstants2:
    def test_the_values_of_the_structure_reach_the_shader(self, device, api):
        """Two dispatches of fill.comp, each pushing its own pair of dwords through a
        VkPushConstantsInfo: the buffer after each run holds i * scale + offset for
        the pair that run pushed."""
        set_layout, layout, pipeline = compute_setup(device, api, 1)
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
                api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
        [descriptors] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        buffer, memory = device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=bytes(64 * 4))
        api.vkUpdateDescriptorSets(device.handle, 1, [storage_write(api, buffer, descriptors)], 0, None)

        def pushed(offset, scale):
            values = (ctypes.c_uint * 2)(offset, scale)

            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdBindDescriptorSets(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE,
                                            layout, 0, 1, [descriptors], 0, None)
                api.vkCmdPushConstants2(command_buffer, api.VkPushConstantsInfo(
                    layout=layout, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT,
                    offset=0, size=8, pValues=ctypes.addressof(values)))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        pushed(1000, 7)
        assert device.read(memory, 64 * 4) == filled(1000, 7)
        pushed(5, 1)
        assert device.read(memory, 64 * 4) == filled(5, 1)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdPushDescriptorSet:
    @pytest.fixture
    def device(self, api):
        made = Device(api, version=api.VK_API_VERSION_1_4, vulkan14={'pushDescriptor': True})
        yield made
        made.close()

    def test_each_run_writes_through_the_buffer_its_pushed_set_names(self, device, api):
        """Two dispatches; each records its own vkCmdPushDescriptorSet naming a
        different buffer.  After each run the named buffer holds the values the
        shader computed and the other still holds what the host put into it."""
        set_layout, layout, pipeline = compute_setup(device, api, 1, push=True)
        buffers = []
        for fill in (0x11111111, 0x22222222):
            buffer, memory = device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                          data=struct.pack('<64I', *([fill] * 64)))
            buffers.append((buffer, memory))

        def pushed(write, offset, scale):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdPushDescriptorSet(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE,
                                           layout, 0, 1, [write])
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        pushed(storage_write(api, buffers[1][0]), 7, 2)
        assert device.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x11111111] * 64))
        pushed(storage_write(api, buffers[0][0]), 100, 3)
        assert device.read(buffers[0][1], 64 * 4) == filled(100, 3)
        assert device.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdPushDescriptorSet2:
    @pytest.fixture
    def device(self, api):
        made = Device(api, version=api.VK_API_VERSION_1_4, vulkan14={'pushDescriptor': True})
        yield made
        made.close()

    def test_the_structure_of_the_second_run_reaches_the_shader_too(self, device, api):
        """The same two runs as for vkCmdPushDescriptorSet, but the descriptor set is
        pushed through a VkPushDescriptorSet2 structure: each run's buffer holds the
        computed values of that run, and the other buffer keeps its own."""
        set_layout, layout, pipeline = compute_setup(device, api, 1, push=True)
        buffers = []
        for fill in (0x33333333, 0x44444444):
            buffer, memory = device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                          data=struct.pack('<64I', *([fill] * 64)))
            buffers.append((buffer, memory))

        def pushed(write, offset, scale):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdPushDescriptorSet2(command_buffer, api.VkPushDescriptorSetInfo(
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, layout=layout, set=0,
                    descriptorWriteCount=1, pDescriptorWrites=[write]))
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        pushed(storage_write(api, buffers[1][0]), 11, 5)
        assert device.read(buffers[1][1], 64 * 4) == filled(11, 5)
        assert device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x33333333] * 64))
        pushed(storage_write(api, buffers[0][0]), 2, 9)
        assert device.read(buffers[0][1], 64 * 4) == filled(2, 9)
        assert device.read(buffers[1][1], 64 * 4) == filled(11, 5)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)