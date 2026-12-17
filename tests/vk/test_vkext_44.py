"""Running device generated commands: vkCmdPreprocessGeneratedCommandsEXT and
vkCmdExecuteGeneratedCommandsEXT run sequences of push constants and dispatches that the
device reads from a buffer, with and without a preprocess step."""

import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, generated_commands_device, require_device

WORDS = 64
#: Per sequence: two push constant words (offset, scale) and the three words of a dispatch command.
STRIDE = 32
SEQUENCES = ((7, 3), (100, 2))


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def filled(offset, scale):
    return struct.pack('<%dI' % WORDS, *[scale * index + offset for index in range(WORDS)])


class Generated:
    """The pipeline ``fill.comp`` makes, the layout of a push constant token followed by a dispatch
    token, a buffer of two sequences of those and the buffer the pipeline fills."""

    def __init__(self, api, made, explicit):
        self.api, self.made, self.explicit = api, made, explicit
        stage = api.VK_SHADER_STAGE_COMPUTE_BIT
        set_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            made.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                stageFlags=stage)])))
        push_range = api.VkPushConstantRange(stageFlags=stage, offset=0, size=8)
        self.layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            made.handle, api.VkPipelineLayoutCreateInfo(pSetLayouts=[set_layout], pPushConstantRanges=[push_range])))
        [self.pipeline] = api.vkCreateComputePipelines(made.handle, 0, 1, [api.VkComputePipelineCreateInfo(
            stage=made.stage('fill.comp', stage), layout=self.layout)])
        made.own(api.vkDestroyPipeline, self.pipeline)
        tokens = [
            api.VkIndirectCommandsLayoutTokenEXT(
                type=api.VK_INDIRECT_COMMANDS_TOKEN_TYPE_PUSH_CONSTANT_EXT, offset=0,
                data=api.VkIndirectCommandsTokenDataEXT(pPushConstant=api.VkIndirectCommandsPushConstantTokenEXT(
                    updateRange=push_range))),
            api.VkIndirectCommandsLayoutTokenEXT(type=api.VK_INDIRECT_COMMANDS_TOKEN_TYPE_DISPATCH_EXT, offset=8),
        ]
        self.commands_layout = made.own(api.vkDestroyIndirectCommandsLayoutEXT, api.vkCreateIndirectCommandsLayoutEXT(
            made.handle, api.VkIndirectCommandsLayoutCreateInfoEXT(
                flags=api.VK_INDIRECT_COMMANDS_LAYOUT_USAGE_EXPLICIT_PREPROCESS_BIT_EXT if explicit else 0,
                shaderStages=stage, indirectStride=STRIDE, pipelineLayout=self.layout,
                tokenCount=len(tokens), pTokens=tokens)))
        data = b''.join(struct.pack('<5I', offset, scale, 1, 1, 1) + bytes(STRIDE - 20) for offset, scale in SEQUENCES)
        self.indirect, _ = made.buffer(
            len(data), api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT, data=data, device_address=True)
        # Two sequences are described and the count buffer says one runs: the sequences write the same
        # words, and dispatches without a barrier between them have no order, so the count is what
        # tells which one the buffer holds the result of.
        self.count, _ = made.buffer(
            4, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT, data=struct.pack('<I', 1), device_address=True)
        self.target, self.memory = made.buffer(
            WORDS * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=bytes(WORDS * 4))
        pool = made.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            made.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
                api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
        [self.descriptors] = api.vkAllocateDescriptorSets(made.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        api.vkUpdateDescriptorSets(made.handle, 1, [api.VkWriteDescriptorSet(
            dstSet=self.descriptors, dstBinding=0, descriptorCount=1,
            descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=self.target, offset=0, range=api.VK_WHOLE_SIZE)])], 0, None)
        requirements = api.vkGetGeneratedCommandsMemoryRequirementsEXT(
            made.handle, api.VkGeneratedCommandsMemoryRequirementsInfoEXT(
                pNext=self.pipeline_info(), indirectCommandsLayout=self.commands_layout,
                maxSequenceCount=len(SEQUENCES)))
        self.preprocess_size = requirements.memoryRequirements.size
        self.preprocess, _ = made.buffer(
            max(self.preprocess_size, 16), api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, device_address=True,
            usage2=api.VK_BUFFER_USAGE_2_PREPROCESS_BUFFER_BIT_EXT)

    def pipeline_info(self):
        """Names the pipeline the sequences run, which the layout does not."""
        return self.api.VkGeneratedCommandsPipelineInfoEXT(pipeline=self.pipeline)

    def info(self):
        api, made = self.api, self.made
        return api.VkGeneratedCommandsInfoEXT(
            pNext=self.pipeline_info(), shaderStages=api.VK_SHADER_STAGE_COMPUTE_BIT, indirectCommandsLayout=self.commands_layout,
            indirectAddress=made.address(self.indirect), indirectAddressSize=len(SEQUENCES) * STRIDE,
            preprocessAddress=made.address(self.preprocess), preprocessSize=self.preprocess_size,
            maxSequenceCount=len(SEQUENCES), sequenceCountAddress=made.address(self.count))

    def run(self):
        """The words the generated dispatches left in the buffer."""
        api, made = self.api, self.made
        info = self.info()

        def record(command_buffer):
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, self.pipeline)
            api.vkCmdBindDescriptorSets(
                command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, self.layout, 0, 1, [self.descriptors], 0, None)
            if self.explicit:
                api.vkCmdPreprocessGeneratedCommandsEXT(command_buffer, info, command_buffer)
                api.vkCmdPipelineBarrier(
                    command_buffer, api.VK_PIPELINE_STAGE_COMMAND_PREPROCESS_BIT_EXT,
                    api.VK_PIPELINE_STAGE_COMMAND_PREPROCESS_BIT_EXT, 0, 1, [api.VkMemoryBarrier(
                        srcAccessMask=api.VK_ACCESS_COMMAND_PREPROCESS_WRITE_BIT_EXT,
                        dstAccessMask=api.VK_ACCESS_COMMAND_PREPROCESS_READ_BIT_EXT)], 0, None, 0, None)
            api.vkCmdExecuteGeneratedCommandsEXT(command_buffer, self.explicit, info)

        made.run(record)
        return made.read(self.memory, WORDS * 4)


class TestExecuteGeneratedCommandsEXT:
    def test_the_sequences_in_the_buffer_run_up_to_the_count(self, api):
        """vkCmdExecuteGeneratedCommandsEXT reads the sequences of a push constant token and a
        dispatch token from a buffer, up to the count in the count buffer: two are described and
        one is counted, so the buffer holds what the first one filled."""
        made = generated_commands_device(api)
        try:
            assert Generated(api, made, explicit=False).run() == filled(*SEQUENCES[0])
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestPreprocessGeneratedCommandsEXT:
    def test_commands_preprocessed_into_a_buffer_run_as_commands_generated_in_place(self, api):
        """vkCmdPreprocessGeneratedCommandsEXT writes the commands of the same sequences into the
        preprocess buffer, and vkCmdExecuteGeneratedCommandsEXT told they are preprocessed runs
        them with the result the run in place has."""
        made = generated_commands_device(api)
        try:
            assert Generated(api, made, explicit=True).run() == filled(*SEQUENCES[0])
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()
