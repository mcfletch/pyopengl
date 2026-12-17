"""The commands VK_EXT_device_generated_commands leaves to the application to fill and to
undo: the indirect commands layout and the indirect execution set are destroyed, the execution
set is given its pipelines and its shaders, and the memory its generated commands need is
asked for.
"""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, generated_commands_device, require_device, shader

GENERATED = 'VK_EXT_device_generated_commands'
SHADER_OBJECT = 'VK_EXT_shader_object'


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def generated_device(api, extensions=(), features=()):
    """A device with the generated commands feature, a skip where no device has it."""
    return generated_commands_device(api, extensions, features)


class Heap:
    """Host allocation callbacks over ctypes buffers, holding the blocks still allocated.

    A callback returns the address as an int: any other object fails ctypes'
    conversion, and the driver receives an undefined pointer.
    """

    def __init__(self, api):
        self.blocks = {}
        self.callbacks = api.VkAllocationCallbacks(
            pfnAllocation=api.PFN_vkAllocationFunction(self.allocate),
            pfnReallocation=api.PFN_vkReallocationFunction(self.reallocate),
            pfnFree=api.PFN_vkFreeFunction(self.free))

    def allocate(self, _user, size, alignment, _scope):
        buffer = ctypes.create_string_buffer(size + alignment)
        start = ctypes.addressof(buffer)
        address = start + (-start % alignment)
        self.blocks[address] = (buffer, size)
        return address

    def reallocate(self, user, original, size, alignment, scope):
        address = self.allocate(user, size, alignment, scope) if size else None
        if original and address:
            ctypes.memmove(address, original, min(size, self.blocks[original][1]))
        self.free(user, original)
        return address

    def free(self, _user, address):
        self.blocks.pop(address, None)


def dispatch_token(api, offset):
    return api.VkIndirectCommandsLayoutTokenEXT(
        type=api.VK_INDIRECT_COMMANDS_TOKEN_TYPE_DISPATCH_EXT, offset=offset)


def compute_pipeline(made, api):
    """A compute pipeline whose set 0 binding 0 is a storage buffer, and the layout it uses.

    ``fill.comp`` writes ``values[index] = index * scale + offset`` for the push constants
    it is given, over the first 64 words of the buffer.
    """
    set_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        made.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
            api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    pipeline_layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        made.handle, api.VkPipelineLayoutCreateInfo(
            pSetLayouts=[set_layout],
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    [pipeline] = api.vkCreateComputePipelines(made.handle, 0, 1, [api.VkComputePipelineCreateInfo(
        pNext=api.VkPipelineCreateFlags2CreateInfo(flags=api.VK_PIPELINE_CREATE_2_INDIRECT_BINDABLE_BIT_EXT),
        stage=made.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=pipeline_layout)])
    made.own(api.vkDestroyPipeline, pipeline)
    return pipeline, pipeline_layout, set_layout


def dispatch_layout(api, made, pipeline_layout=0):
    """An indirect commands layout of one dispatch token per sequence element."""
    return made.own(api.vkDestroyIndirectCommandsLayoutEXT, api.vkCreateIndirectCommandsLayoutEXT(
        made.handle, api.VkIndirectCommandsLayoutCreateInfoEXT(
            shaderStages=api.VK_SHADER_STAGE_COMPUTE_BIT, indirectStride=16,
            pipelineLayout=pipeline_layout, tokenCount=1, pTokens=[dispatch_token(api, 0)])))


def pipeline_execution_set(api, made, initial, callbacks=None, count=1, own=True):
    """An indirect execution set of the pipeline type, started with ``initial`` and able to hold ``count`` pipelines."""
    handle = api.vkCreateIndirectExecutionSetEXT(made.handle, api.VkIndirectExecutionSetCreateInfoEXT(
        type=api.VK_INDIRECT_EXECUTION_SET_INFO_TYPE_PIPELINES_EXT,
        info=api.VkIndirectExecutionSetInfoEXT(pPipelineInfo=api.VkIndirectExecutionSetPipelineInfoEXT(
            initialPipeline=initial, maxPipelineCount=count))), callbacks)
    return made.own(api.vkDestroyIndirectExecutionSetEXT, handle) if own else handle


def fill_interface(api, made):
    """The descriptor set layout and push constant range that ``fill.comp`` declares."""
    layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        made.handle, api.VkDescriptorSetLayoutCreateInfo(bindingCount=1, pBindings=[
            api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                                             descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    return layout, api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, offset=0, size=8)


def fill_shaders(api, made, count=2):
    """``count`` compute shader objects of ``fill.comp``, each with the interface it declares."""
    layout, push_range = fill_interface(api, made)
    code = shader('fill.comp')
    infos = [api.VkShaderCreateInfoEXT(
        stage=api.VK_SHADER_STAGE_COMPUTE_BIT, codeType=api.VK_SHADER_CODE_TYPE_SPIRV_EXT,
        codeSize=len(code), pCode=ctypes.cast(ctypes.c_char_p(code), ctypes.c_void_p).value, pName=b'main',
        setLayoutCount=1, pSetLayouts=[layout], pushConstantRangeCount=1, pPushConstantRanges=[push_range])
        for _ in range(count)]
    result, shaders = api.vkCreateShadersEXT(made.handle, count, infos)
    assert result == api.VK_SUCCESS
    for each in shaders:
        made.own(api.vkDestroyShaderEXT, each)
    return shaders


def shader_execution_set(api, made, shaders, callbacks=None):
    """An indirect execution set of the shader object type, holding ``shaders`` made by ``fill_shaders``."""
    layout, push_range = fill_interface(api, made)
    return made.own(api.vkDestroyIndirectExecutionSetEXT, api.vkCreateIndirectExecutionSetEXT(
        made.handle, api.VkIndirectExecutionSetCreateInfoEXT(
            type=api.VK_INDIRECT_EXECUTION_SET_INFO_TYPE_SHADER_OBJECTS_EXT,
            info=api.VkIndirectExecutionSetInfoEXT(pShaderInfo=api.VkIndirectExecutionSetShaderInfoEXT(
                shaderCount=len(shaders), pInitialShaders=shaders, maxShaderCount=len(shaders),
                pSetLayoutInfos=[api.VkIndirectExecutionSetShaderLayoutInfoEXT(
                    setLayoutCount=1, pSetLayouts=[layout])] * len(shaders),
                pushConstantRangeCount=1, pPushConstantRanges=[push_range]))), callbacks))


def requirements_of(api, made, execution_set, commands_layout, sequence=4, draws=1):
    """What the device says the generated commands of this pair need."""
    found = api.vkGetGeneratedCommandsMemoryRequirementsEXT(made.handle, api.VkGeneratedCommandsMemoryRequirementsInfoEXT(
        indirectExecutionSet=execution_set, indirectCommandsLayout=commands_layout,
        maxSequenceCount=sequence, maxDrawCount=draws)).memoryRequirements
    assert found.size > 0
    assert found.alignment > 0 and not (found.alignment & (found.alignment - 1))
    assert found.memoryTypeBits
    return found


def host_memory_holds_what_is_written(api, made, found):
    """Memory of the size and of one of the types the query named maps and keeps its bytes."""
    memory = made.allocate(
        api.VkMemoryRequirements(size=found.size, alignment=found.alignment,
                                 memoryTypeBits=found.memoryTypeBits),
        api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
    written = bytes(bytearray(range(min(found.size, 64))))
    made.write(memory, written)
    assert made.read(memory, min(found.size, 64)) == written


class TestDestroyIndirectCommandsLayoutEXT:
    def test_destroying_the_layouts_gives_back_what_making_them_took(self, api):
        """Two layouts of one and of two dispatch tokens are distinct typed handles; destroying
        each returns every block the driver took for it through pfnFree, and the device still
        makes layouts afterwards."""
        made = generated_device(api)
        try:
            heap = Heap(api)
            one = api.vkCreateIndirectCommandsLayoutEXT(made.handle, api.VkIndirectCommandsLayoutCreateInfoEXT(
                shaderStages=api.VK_SHADER_STAGE_COMPUTE_BIT, indirectStride=16, pipelineLayout=0,
                tokenCount=1, pTokens=[dispatch_token(api, 0)]), heap.callbacks)
            two = api.vkCreateIndirectCommandsLayoutEXT(made.handle, api.VkIndirectCommandsLayoutCreateInfoEXT(
                shaderStages=api.VK_SHADER_STAGE_COMPUTE_BIT, indirectStride=32, pipelineLayout=0,
                tokenCount=2, pTokens=[dispatch_token(api, 0), dispatch_token(api, 16)]), heap.callbacks)
            assert isinstance(one, api.VkIndirectCommandsLayoutEXT)
            assert isinstance(two, api.VkIndirectCommandsLayoutEXT)
            assert one != two
            assert heap.blocks, 'the driver did not call pfnAllocation'
            taken = len(heap.blocks)
            api.vkDestroyIndirectCommandsLayoutEXT(made.handle, one, heap.callbacks)
            api.vkDestroyIndirectCommandsLayoutEXT(made.handle, two, heap.callbacks)
            assert not heap.blocks, '%d blocks were never returned' % len(heap.blocks)
            # The device is still usable: a layout made after the destroys describes its memory.
            again = api.vkCreateIndirectCommandsLayoutEXT(made.handle, api.VkIndirectCommandsLayoutCreateInfoEXT(
                shaderStages=api.VK_SHADER_STAGE_COMPUTE_BIT, indirectStride=16, pipelineLayout=0,
                tokenCount=1, pTokens=[dispatch_token(api, 0)]), heap.callbacks)
            assert taken >= len(heap.blocks)
            api.vkDestroyIndirectCommandsLayoutEXT(made.handle, again, heap.callbacks)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestGetGeneratedCommandsMemoryRequirementsEXT:
    def test_the_requirements_it_reports_name_memory_the_device_holds(self, api):
        """The query answers with a size, an alignment and a set of memory types; the size buys
        memory the device really maps, the alignment is a power of two, and asking again --
        once into a structure the caller made -- gives the same numbers."""
        made = generated_device(api)
        try:
            heap = Heap(api)
            commands_layout = api.vkCreateIndirectCommandsLayoutEXT(made.handle, api.VkIndirectCommandsLayoutCreateInfoEXT(
                shaderStages=api.VK_SHADER_STAGE_COMPUTE_BIT, indirectStride=16, pipelineLayout=0,
                tokenCount=1, pTokens=[dispatch_token(api, 0)]), heap.callbacks)
            pipeline, _, _ = compute_pipeline(made, api)
            execution_set = pipeline_execution_set(api, made, pipeline, heap.callbacks, own=False)
            info = api.VkGeneratedCommandsMemoryRequirementsInfoEXT(
                indirectExecutionSet=execution_set, indirectCommandsLayout=commands_layout,
                maxSequenceCount=4, maxDrawCount=1)
            requirements = api.vkGetGeneratedCommandsMemoryRequirementsEXT(made.handle, info)
            into_the_callers_structure = api.vkGetGeneratedCommandsMemoryRequirementsEXT(
                made.handle, info, api.VkMemoryRequirements2())
            found = requirements.memoryRequirements
            assert isinstance(requirements, api.VkMemoryRequirements2)
            assert found.size > 0
            assert found.alignment > 0 and not (found.alignment & (found.alignment - 1))
            assert found.memoryTypeBits
            assert (into_the_callers_structure.memoryRequirements.size,
                    into_the_callers_structure.memoryRequirements.alignment,
                    into_the_callers_structure.memoryRequirements.memoryTypeBits) == (
                found.size, found.alignment, found.memoryTypeBits)
            host_memory_holds_what_is_written(api, made, found)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            api.vkDestroyIndirectExecutionSetEXT(made.handle, execution_set, heap.callbacks)
            api.vkDestroyIndirectCommandsLayoutEXT(made.handle, commands_layout, heap.callbacks)
            made.close()


class TestUpdateIndirectExecutionSetPipelineEXT:
    def test_the_pipelines_written_to_the_set_leave_the_device_able_to_answer_for_it(self, api):
        """Two compute pipelines are written to the two slots of one execution set; the set is
        a typed handle, the writes are quiet, and the device still answers the memory
        requirements query for the set, and for one made afterwards."""
        made = generated_device(api)
        try:
            first, first_layout, first_set_layout = compute_pipeline(made, api)
            second, second_layout, second_set_layout = compute_pipeline(made, api)
            assert first != second
            execution_set = pipeline_execution_set(api, made, first, count=2)
            assert isinstance(execution_set, api.VkIndirectExecutionSetEXT)
            assert execution_set != 0
            commands_layout = dispatch_layout(api, made, first_layout)
            api.vkUpdateIndirectExecutionSetPipelineEXT(made.handle, execution_set, 2, [
                api.VkWriteIndirectExecutionSetPipelineEXT(index=0, pipeline=first),
                api.VkWriteIndirectExecutionSetPipelineEXT(index=1, pipeline=second)])
            found = requirements_of(api, made, execution_set, commands_layout)
            # The device is still its own: another set is made, written and answered for, and
            # the memory the query names maps and keeps its bytes.
            another = pipeline_execution_set(api, made, second, count=1)
            assert another != execution_set
            api.vkUpdateIndirectExecutionSetPipelineEXT(made.handle, another, 1, [
                api.VkWriteIndirectExecutionSetPipelineEXT(index=0, pipeline=second)])
            requirements_of(api, made, another, commands_layout)
            host_memory_holds_what_is_written(api, made, found)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestDestroyIndirectExecutionSetEXT:
    def test_destroying_the_sets_leaves_the_device_able_to_make_and_answer_for_more(self, api):
        """Two execution sets of the pipeline type are destroyed; the device still makes a set,
        writes a pipeline to it and answers the memory requirements query for it."""
        made = generated_device(api)
        try:
            pipeline, pipeline_layout, set_layout = compute_pipeline(made, api)
            commands_layout = dispatch_layout(api, made, pipeline_layout)
            sets = [pipeline_execution_set(api, made, pipeline, count=1, own=False) for _ in range(2)]
            assert all(isinstance(each, api.VkIndirectExecutionSetEXT) for each in sets)
            assert sets[0] != sets[1]
            for each in sets:
                requirements_of(api, made, each, commands_layout)
            for each in sets:
                api.vkDestroyIndirectExecutionSetEXT(made.handle, each)
            # The device is still usable after both destroys: a set made now takes the place of
            # the ones destroyed, and answers the query.
            after = pipeline_execution_set(api, made, pipeline, count=1)
            assert isinstance(after, api.VkIndirectExecutionSetEXT)
            api.vkUpdateIndirectExecutionSetPipelineEXT(made.handle, after, 1, [
                api.VkWriteIndirectExecutionSetPipelineEXT(index=0, pipeline=pipeline)])
            found = requirements_of(api, made, after, commands_layout)
            host_memory_holds_what_is_written(api, made, found)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestUpdateIndirectExecutionSetShaderEXT:
    def test_the_shaders_written_to_the_set_leave_the_device_able_to_answer_for_it(self, api):
        """Two shader objects are written to the two slots of one execution set of the shader
        object type; the set is a typed handle, the writes are quiet, and the device still
        answers the memory requirements query for the set."""
        made = generated_device(api, (SHADER_OBJECT,),
                                (api.VkPhysicalDeviceShaderObjectFeaturesEXT(shaderObject=True),))
        try:
            shaders = fill_shaders(api, made)
            assert all(isinstance(each, api.VkShaderEXT) for each in shaders)
            assert shaders[0] != shaders[1]
            execution_set = shader_execution_set(api, made, shaders)
            assert isinstance(execution_set, api.VkIndirectExecutionSetEXT)
            assert execution_set != 0
            commands_layout = dispatch_layout(api, made)
            api.vkUpdateIndirectExecutionSetShaderEXT(made.handle, execution_set, 2, [
                api.VkWriteIndirectExecutionSetShaderEXT(index=0, shader=shaders[0]),
                api.VkWriteIndirectExecutionSetShaderEXT(index=1, shader=shaders[1])])
            found = requirements_of(api, made, execution_set, commands_layout)
            host_memory_holds_what_is_written(api, made, found)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()