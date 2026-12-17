"""The Vulkan 1.4 commands of the bind, push-constant and push-descriptor family."""

import ctypes
import struct

import pytest
from vkdraw import compute_setup, flat_pipeline, single_attachment_render_pass


from vkharness import Device, filled



@pytest.fixture
def device(api):
    made = Device(api, version=api.VK_API_VERSION_1_4)
    yield made
    made.close()


def storage_write(api, buffer, dst_set=0):
    """One write of a whole storage buffer into binding 0."""
    return api.VkWriteDescriptorSet(
        dstSet=dst_set, dstBinding=0, descriptorCount=1,
        descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
        pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffer, offset=0,
                                                range=api.VK_WHOLE_SIZE)])


class TestCmdBindDescriptorSets2:
    def test_the_order_of_the_bound_sets_decides_which_buffer_the_dispatch_writes(self, device, api):
        """Two descriptor sets, each naming a different buffer, are bound by one
        vkCmdBindDescriptorSets2, first in one order and then in the other.  The
        buffer of set 0 is the one the compute shader writes; the other keeps what
        the host put into it."""
        set_layout, layout, pipeline = compute_setup(device, 2)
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
        render_pass = single_attachment_render_pass(device, owned=False)
        pipeline, layout = flat_pipeline(device, size, render_pass)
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
        set_layout, layout, pipeline = compute_setup(device, 1)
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
        set_layout, layout, pipeline = compute_setup(device, 1, push=True)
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
        set_layout, layout, pipeline = compute_setup(device, 1, push=True)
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