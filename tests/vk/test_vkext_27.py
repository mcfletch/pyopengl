"""The commands of VK_EXT_shader_object and VK_EXT_shader_module_identifier: shader objects
made, bound to a command buffer and destroyed, and the identifiers of shader modules."""

import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device, shader

#: The push constants ``fill.comp`` reads: values[index] = index * scale + offset.
OFFSET, SCALE = 7, 3
WORDS = 64


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def shader_object_device(api):
    """A device with VK_EXT_shader_object and its feature, a skip where no device has them."""
    return Device(api, extensions=('VK_EXT_shader_object',),
                  features=api.VkPhysicalDeviceShaderObjectFeaturesEXT(shaderObject=True))


def fill_interface(api, made):
    """The descriptor set layout, pipeline layout and push constant range ``fill.comp`` declares."""
    set_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        made.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
            api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    push_range = api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, offset=0, size=8)
    layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        made.handle, api.VkPipelineLayoutCreateInfo(pSetLayouts=[set_layout], pPushConstantRanges=[push_range])))
    return set_layout, layout, push_range


def create_fill_shaders(api, made, set_layout, push_range, count=1):
    """``count`` unlinked compute shader objects of ``fill.comp``; they are destroyed with ``made``."""
    code = shader('fill.comp')
    infos = [api.VkShaderCreateInfoEXT(
        stage=api.VK_SHADER_STAGE_COMPUTE_BIT, codeType=api.VK_SHADER_CODE_TYPE_SPIRV_EXT,
        codeSize=len(code), pCode=ctypes.cast(ctypes.c_char_p(code), ctypes.c_void_p).value, pName=b'main',
        setLayoutCount=1, pSetLayouts=[set_layout], pushConstantRangeCount=1, pPushConstantRanges=[push_range])
        for _ in range(count)]
    result, shaders = api.vkCreateShadersEXT(made.handle, count, infos)
    assert result == api.VK_SUCCESS
    assert len(shaders) == count
    for each in shaders:
        made.own(api.vkDestroyShaderEXT, each)
    return shaders


def descriptor_set(api, made, set_layout, buffer):
    """A descriptor set of ``set_layout`` whose binding 0 is the whole of ``buffer``."""
    pool = made.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
        made.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
            api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
    [handle] = api.vkAllocateDescriptorSets(made.handle, api.VkDescriptorSetAllocateInfo(
        descriptorPool=pool, descriptorSetCount=1, pSetLayouts=[set_layout]))
    api.vkUpdateDescriptorSets(made.handle, 1, [api.VkWriteDescriptorSet(
        dstSet=handle, dstBinding=0, descriptorCount=1, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
        pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffer, offset=0, range=api.VK_WHOLE_SIZE)])], 0, None)
    return handle


def filled(offset, scale):
    return struct.pack('<%dI' % WORDS, *[scale * index + offset for index in range(WORDS)])


class TestShaderObjects:
    def test_a_bound_shader_object_runs_in_place_of_a_pipeline(self, api):
        """vkCreateShadersEXT makes two compute shader objects of one module in one call;
        vkCmdBindShadersEXT binds the first and a dispatch fills the buffer from it, binds
        the stage empty and the second shader and a second dispatch overwrites it with other
        constants; vkDestroyShaderEXT removes them."""
        made = shader_object_device(api)
        try:
            set_layout, layout, push_range = fill_interface(api, made)
            first, second = create_fill_shaders(api, made, set_layout, push_range, count=2)
            assert isinstance(first, api.VkShaderEXT)
            assert first != second
            buffer, memory = made.buffer(WORDS * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                         data=bytes(WORDS * 4))
            target = descriptor_set(api, made, set_layout, buffer)
            stage = [api.VK_SHADER_STAGE_COMPUTE_BIT]

            def dispatched(bound, offset, scale):
                def record(command_buffer):
                    api.vkCmdBindShadersEXT(command_buffer, 1, stage, [bound])
                    api.vkCmdBindDescriptorSets(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE,
                                                layout, 0, 1, [target], 0, None)
                    api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                           0, 8, struct.pack('<II', offset, scale))
                    api.vkCmdDispatch(command_buffer, 1, 1, 1)

                made.run(record)
                return made.read(memory, WORDS * 4)

            assert dispatched(first, OFFSET, SCALE) == filled(OFFSET, SCALE)
            assert dispatched(second, 100, 2) == filled(100, 2)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()

    def test_a_shader_object_made_with_allocation_callbacks_returns_what_the_driver_took(self, api):
        """The shader objects of one call are made and destroyed through one set of
        allocation callbacks; every block the driver took is given back."""
        made = shader_object_device(api)
        blocks = {}

        def allocate(_user, size, alignment, _scope):
            block = ctypes.create_string_buffer(size + alignment)
            start = ctypes.addressof(block)
            address = start + (-start % alignment)
            blocks[address] = (block, size)
            return address

        def reallocate(user, original, size, alignment, scope):
            address = allocate(user, size, alignment, scope) if size else None
            if original and address:
                ctypes.memmove(address, original, min(size, blocks[original][1]))
            blocks.pop(original, None)
            return address

        callbacks = api.VkAllocationCallbacks(
            pfnAllocation=api.PFN_vkAllocationFunction(allocate),
            pfnReallocation=api.PFN_vkReallocationFunction(reallocate),
            pfnFree=api.PFN_vkFreeFunction(lambda _user, address: blocks.pop(address, None)))
        try:
            set_layout, _, push_range = fill_interface(api, made)
            code = shader('fill.comp')
            result, shaders = api.vkCreateShadersEXT(made.handle, 1, [api.VkShaderCreateInfoEXT(
                stage=api.VK_SHADER_STAGE_COMPUTE_BIT, codeType=api.VK_SHADER_CODE_TYPE_SPIRV_EXT,
                codeSize=len(code), pCode=ctypes.cast(ctypes.c_char_p(code), ctypes.c_void_p).value,
                pName=b'main', setLayoutCount=1, pSetLayouts=[set_layout],
                pushConstantRangeCount=1, pPushConstantRanges=[push_range])], callbacks)
            assert result == api.VK_SUCCESS
            assert blocks, 'the driver did not call pfnAllocation'
            api.vkDestroyShaderEXT(made.handle, shaders[0], callbacks)
            assert not blocks, '%d blocks were never returned' % len(blocks)
        finally:
            made.close()


    def test_a_shader_binary_made_by_the_driver_makes_the_same_shader_again(self, api):
        """vkGetShaderBinaryDataEXT returns a shader object's binary; vkCreateShadersEXT makes a
        shader of that binary with the code type binary, and it fills the buffer as the
        shader made from SPIR-V does."""
        made = shader_object_device(api)
        try:
            set_layout, layout, push_range = fill_interface(api, made)
            [original] = create_fill_shaders(api, made, set_layout, push_range)
            binary = api.vkGetShaderBinaryDataEXT(made.handle, original)
            assert isinstance(binary, bytes)
            assert binary
            code = ctypes.create_string_buffer(binary, len(binary))
            result, shaders = api.vkCreateShadersEXT(made.handle, 1, [api.VkShaderCreateInfoEXT(
                stage=api.VK_SHADER_STAGE_COMPUTE_BIT, codeType=api.VK_SHADER_CODE_TYPE_BINARY_EXT,
                codeSize=len(binary), pCode=ctypes.addressof(code), pName=b'main',
                setLayoutCount=1, pSetLayouts=[set_layout], pushConstantRangeCount=1,
                pPushConstantRanges=[push_range])])
            assert result == api.VK_SUCCESS
            [again] = shaders
            made.own(api.vkDestroyShaderEXT, again)
            buffer, memory = made.buffer(WORDS * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                         data=bytes(WORDS * 4))
            target = descriptor_set(api, made, set_layout, buffer)

            def record(command_buffer):
                api.vkCmdBindShadersEXT(command_buffer, 1, [api.VK_SHADER_STAGE_COMPUTE_BIT], [again])
                api.vkCmdBindDescriptorSets(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE,
                                            layout, 0, 1, [target], 0, None)
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                       0, 8, struct.pack('<II', OFFSET, SCALE))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            made.run(record)
            assert made.read(memory, WORDS * 4) == filled(OFFSET, SCALE)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestShaderModuleIdentifierEXT:
    @pytest.fixture
    def device(self, api):
        try:
            made = Device(api, extensions=('VK_EXT_shader_module_identifier',),
                          features=api.VkPhysicalDeviceShaderModuleIdentifierFeaturesEXT(
                              shaderModuleIdentifier=True))
        except api.VkErrorFeatureNotPresent:
            pytest.skip('no device offers shaderModuleIdentifier')
        yield made
        made.close()

    def test_a_module_and_its_create_info_name_the_same_identifier(self, device, api):
        """The identifier of a shader module is stable, has bytes, differs between two
        different modules, and is the one the device derives from the module's create info
        without making the module."""
        made = device
        modules = []
        infos = []
        for name in ('fill.comp', 'flat.vert'):
            code = shader(name)
            words = (ctypes.c_uint32 * (len(code) // 4)).from_buffer_copy(code)
            info = api.VkShaderModuleCreateInfo(codeSize=len(code), pCode=words)
            infos.append((info, words))
            modules.append(made.own(api.vkDestroyShaderModule, api.vkCreateShaderModule(made.handle, info)))
        first, second = (api.vkGetShaderModuleIdentifierEXT(made.handle, each) for each in modules)
        assert isinstance(first, api.VkShaderModuleIdentifierEXT)
        assert 0 < first.identifierSize <= api.VK_MAX_SHADER_MODULE_IDENTIFIER_SIZE_EXT
        assert bytes(first.identifier[:first.identifierSize]) \
            == bytes(api.vkGetShaderModuleIdentifierEXT(made.handle, modules[0]).identifier[:first.identifierSize])
        assert bytes(first.identifier[:first.identifierSize]) != bytes(second.identifier[:second.identifierSize])
        for (info, _words), module_identifier in zip(infos, (first, second)):
            from_info = api.vkGetShaderModuleCreateInfoIdentifierEXT(made.handle, info)
            assert from_info.identifierSize == module_identifier.identifierSize
            assert bytes(from_info.identifier[:from_info.identifierSize]) \
                == bytes(module_identifier.identifier[:module_identifier.identifierSize])
        assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
