"""The draws of VK_EXT_mesh_shader: vkCmdDrawMeshTasksEXT, vkCmdDrawMeshTasksIndirectEXT and
vkCmdDrawMeshTasksIndirectCountEXT, each launching mesh shader workgroups that write their own
index into a storage buffer."""

import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

WORDS = 8
#: The bytes of one VkDrawMeshTasksIndirectCommandEXT: the group counts in x, y and z.
COMMAND = 12


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    try:
        made = Device(api, extensions=('VK_EXT_mesh_shader',), features=api.VkPhysicalDeviceFeatures2(
            features=api.VkPhysicalDeviceFeatures(multiDrawIndirect=True),
            pNext=api.VkPhysicalDeviceMeshShaderFeaturesEXT(meshShader=True)))
    except api.VkErrorFeatureNotPresent:
        pytest.skip('no device offers mesh shaders')
    yield made
    made.close()


class Counting:
    """A mesh pipeline whose workgroup ``index`` writes ``3 * index + 1`` to word ``index`` of the
    storage buffer at binding 0, and the buffer and descriptor set it writes through."""

    def __init__(self, device):
        api = self.api = device.api
        self.device = device
        set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                api.VkDescriptorSetLayoutBinding(
                    binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                    stageFlags=api.VK_SHADER_STAGE_MESH_BIT_EXT)])))
        self.layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(pSetLayouts=[set_layout])))
        [self.pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
            pNext=api.VkPipelineRenderingCreateInfo(), layout=self.layout,
            pStages=[device.stage('count.mesh', api.VK_SHADER_STAGE_MESH_BIT_EXT)],
            pViewportState=api.VkPipelineViewportStateCreateInfo(
                pViewports=[api.VkViewport(0.0, 0.0, 8, 8, 0.0, 1.0)],
                pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(8, 8))]),
            pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
                rasterizerDiscardEnable=api.VK_TRUE, lineWidth=1.0),
            pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
                rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        )])
        device.own(api.vkDestroyPipeline, self.pipeline)
        self.buffer, self.memory = device.buffer(
            WORDS * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=bytes(WORDS * 4))
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
                api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
        [self.descriptors] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
            dstSet=self.descriptors, dstBinding=0, descriptorCount=1,
            descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=self.buffer, offset=0, range=api.VK_WHOLE_SIZE)])],
            0, None)

    def draw(self, draw):
        """The words the storage buffer holds after ``draw(command_buffer)`` ran inside rendering."""
        api, device = self.api, self.device

        def record(command_buffer):
            api.vkCmdBeginRendering(command_buffer, api.VkRenderingInfo(
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(8, 8)), layerCount=1))
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, self.pipeline)
            api.vkCmdBindDescriptorSets(
                command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, self.layout, 0, 1, [self.descriptors], 0, None)
            draw(command_buffer)
            api.vkCmdEndRendering(command_buffer)

        device.run(record)
        return struct.unpack('<%dI' % WORDS, device.read(self.memory, WORDS * 4))


def commands(device, *counts):
    """A buffer of the indirect draw commands for ``counts``, each the (x, y, z) group counts."""
    api = device.api
    data = b''.join(struct.pack('<III', *each) for each in counts)
    buffer, _ = device.buffer(len(data), api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT, data=data)
    return buffer


def silent(made):
    assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)


class TestDrawMeshTasksEXT:
    def test_each_workgroup_launched_writes_its_own_word(self, device, api):
        """vkCmdDrawMeshTasksEXT with 4 groups in x runs four workgroups, the first four words
        take their index, and the others stay empty; with 2 groups in x and 2 in y it runs
        four again, counted through x and then y."""
        counting = Counting(device)
        assert counting.draw(lambda command_buffer: api.vkCmdDrawMeshTasksEXT(command_buffer, 4, 1, 1)) == (
            1, 4, 7, 10, 0, 0, 0, 0)
        counting = Counting(device)
        assert counting.draw(lambda command_buffer: api.vkCmdDrawMeshTasksEXT(command_buffer, 2, 2, 1)) == (
            1, 4, 7, 10, 0, 0, 0, 0)
        silent(device)


class TestDrawMeshTasksIndirectEXT:
    def test_the_group_counts_are_read_from_the_buffer_for_each_draw(self, device, api):
        """vkCmdDrawMeshTasksIndirectEXT runs the two draws of the buffer, of 2 and of 3
        workgroups, so the first three words are written and the rest are not."""
        counting = Counting(device)
        buffer = commands(device, (2, 1, 1), (3, 1, 1))
        assert counting.draw(lambda command_buffer: api.vkCmdDrawMeshTasksIndirectEXT(
            command_buffer, buffer, 0, 2, COMMAND)) == (1, 4, 7, 0, 0, 0, 0, 0)
        silent(device)

    def test_the_offset_and_stride_choose_the_commands(self, device, api):
        """A draw at an offset into the buffer reads the command there, and a stride
        larger than a command steps over the bytes between them."""
        counting = Counting(device)
        padded = struct.pack('<III', 1, 1, 1) + bytes(4) + struct.pack('<III', 2, 1, 1) + bytes(4) \
            + struct.pack('<III', 5, 1, 1)
        buffer, _ = device.buffer(len(padded), api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT, data=padded)
        assert counting.draw(lambda command_buffer: api.vkCmdDrawMeshTasksIndirectEXT(
            command_buffer, buffer, 0, 2, COMMAND + 4)) == (1, 4, 0, 0, 0, 0, 0, 0)
        counting = Counting(device)
        assert counting.draw(lambda command_buffer: api.vkCmdDrawMeshTasksIndirectEXT(
            command_buffer, buffer, 2 * (COMMAND + 4), 1, COMMAND)) == (1, 4, 7, 10, 13, 0, 0, 0)
        silent(device)


class TestDrawMeshTasksIndirectCountEXT:
    def test_the_count_buffer_limits_how_many_draws_run(self, device, api):
        """vkCmdDrawMeshTasksIndirectCountEXT with a count of 1 in the count buffer and room for
        2 runs only the first draw, of 2 workgroups."""
        counting = Counting(device)
        buffer = commands(device, (2, 1, 1), (4, 1, 1))
        count, _ = device.buffer(8, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT, data=struct.pack('<II', 7, 1))
        assert counting.draw(lambda command_buffer: api.vkCmdDrawMeshTasksIndirectCountEXT(
            command_buffer, buffer, 0, count, 4, 2, COMMAND)) == (1, 4, 0, 0, 0, 0, 0, 0)
        silent(device)
