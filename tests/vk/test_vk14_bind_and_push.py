"""The Vulkan 1.4 commands of the bind, push-constant and push-descriptor family."""

import array
import ctypes
import struct
from collections.abc import Iterator

import pytest
from vkdraw import Scene, compute_setup, drawn_pixels
from vkharness import Api, Device, filled, silent

#: The side of the square attachment the indexed draw covers, in pixels.
SIZE = 8


@pytest.fixture
def device(api: Api) -> Iterator[Device]:
    """A Vulkan 1.4 device."""
    made = Device(api, version=api.VK_API_VERSION_1_4)
    yield made
    made.close()


@pytest.fixture
def push_device(api: Api) -> Iterator[Device]:
    """A Vulkan 1.4 device with the pushDescriptor feature, which the pushed descriptor
    set commands need."""
    made = Device(api, version=api.VK_API_VERSION_1_4, vulkan14={'pushDescriptor': True})
    yield made
    made.close()


def storage_write(api: Api, buffer, dst_set=0):
    """One write of a whole storage buffer into binding 0."""
    return api.VkWriteDescriptorSet(
        dstSet=dst_set, dstBinding=0, descriptorCount=1,
        descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
        pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffer, offset=0,
                                                range=api.VK_WHOLE_SIZE)])


class TestCmdBindDescriptorSets2:
    def test_the_order_of_the_bound_sets_decides_which_buffer_the_dispatch_writes(self, device: Device, api: Api):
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
        silent(device)


class TestCmdBindIndexBuffer2:
    def test_the_index_type_and_offset_choose_the_triangle_the_draw_covers(self, device: Device, api: Api):
        """One index buffer of four dwords [1, 2, 3, 0] is bound three ways: as UINT32 from
        its start, as UINT16 from its start, and as UINT32 from byte 4. The first two draws
        cover the two halves the anti-diagonal cuts the framebuffer into, and the third
        covers a different half, so an ignored index type or offset would make two of
        the three equal."""
        indices = array.array('I', [1, 2, 3, 0])
        scene = Scene(device, api, SIZE, indices=indices)

        def drawn(index_type, offset, length):
            def contents(command_buffer):
                api.vkCmdBindIndexBuffer2(command_buffer, scene.index_buffer, offset, length, index_type)
                api.vkCmdDrawIndexed(command_buffer, 3, 1, 0, 0, 0)

            scene.record(contents=contents)
            return drawn_pixels(device, scene.memory, SIZE)

        from_the_start = drawn(api.VK_INDEX_TYPE_UINT32, 0, 16)
        from_the_start_as_uint16 = drawn(api.VK_INDEX_TYPE_UINT16, 0, 16)
        from_byte_four = drawn(api.VK_INDEX_TYPE_UINT32, 4, 12)
        # The dwords read as UINT32 name the vertices 1, 2, 3: the half of the
        # framebuffer above the anti-diagonal.  The same bytes read as UINT16
        # name 1, 0, 2: the half below it.  The two halves are disjoint and
        # together cover every pixel.
        assert from_the_start and from_the_start_as_uint16
        assert not from_the_start & from_the_start_as_uint16
        assert from_the_start | from_the_start_as_uint16 == set(range(SIZE * SIZE))
        # The offset skipped the first dword, so the draw read 2, 3, 0: the half
        # above the main diagonal, which neither of the other two covers whole.
        assert from_byte_four != from_the_start
        assert from_byte_four != from_the_start_as_uint16
        assert from_byte_four & from_the_start
        assert from_byte_four & from_the_start_as_uint16
        silent(device)


class TestCmdPushConstants2:
    def test_the_values_of_the_structure_reach_the_shader(self, device: Device, api: Api):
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
        silent(device)


def pushed_arguments(api: Api, layout, write, command) -> tuple:
    """The arguments after the command buffer of the pushed descriptor set command
    ``command``: vkCmdPushDescriptorSet names the set, the count and the writes itself,
    vkCmdPushDescriptorSet2 takes them in one structure."""
    if command == 'vkCmdPushDescriptorSet':
        return (api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [write])
    return (api.VkPushDescriptorSetInfo(
        stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, layout=layout, set=0,
        descriptorWriteCount=1, pDescriptorWrites=[write]),)


class TestPushDescriptorSets:
    @pytest.mark.parametrize('command, fills, pairs', [
        ('vkCmdPushDescriptorSet', (0x11111111, 0x22222222), ((7, 2), (100, 3))),
        ('vkCmdPushDescriptorSet2', (0x33333333, 0x44444444), ((11, 5), (2, 9))),
    ], ids=['vkCmdPushDescriptorSet', 'vkCmdPushDescriptorSet2'])
    def test_each_run_writes_through_the_buffer_its_pushed_set_names(self, push_device: Device, api: Api,
                                                                    command, fills, pairs):
        """Two dispatches; each records its own vkCmdPushDescriptorSet or
        vkCmdPushDescriptorSet2 naming a different buffer.  After each run the
        named buffer holds the values the shader computed and the other still
        holds what the host put into it."""
        set_layout, layout, pipeline = compute_setup(push_device, 1, push=True)
        buffers = []
        for fill in fills:
            buffer, memory = push_device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                               data=struct.pack('<64I', *([fill] * 64)))
            buffers.append((buffer, memory))

        def pushed(write, offset, scale):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                getattr(api, command)(command_buffer, *pushed_arguments(api, layout, write, command))
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            push_device.run(record)

        pushed(storage_write(api, buffers[1][0]), *pairs[0])
        assert push_device.read(buffers[1][1], 64 * 4) == filled(*pairs[0])
        assert push_device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([fills[0]] * 64))
        pushed(storage_write(api, buffers[0][0]), *pairs[1])
        assert push_device.read(buffers[0][1], 64 * 4) == filled(*pairs[1])
        assert push_device.read(buffers[1][1], 64 * 4) == filled(*pairs[0])
        silent(push_device)
