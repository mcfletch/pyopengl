"""The KHR aliases of the commands the core files test under their core names:
the device group family and the sampler Y'CBCR conversion family."""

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


def compute(device, api, count):
    """A storage buffer of ``count`` dwords, the pipeline that writes into it, and the
    descriptor set that points the pipeline at that buffer."""
    values, memory = device.buffer(count * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                   data=bytes(count * 4))
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
            api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                                            descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(
            pSetLayouts=[set_layout],
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    # The pipeline is made with DISPATCH_BASE, which is what lets a dispatch name base groups.
    [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
        flags=api.VK_PIPELINE_CREATE_DISPATCH_BASE,
        stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
    device.own(api.vkDestroyPipeline, pipeline)
    pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
        device.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
            api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
    [descriptors] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
        descriptorPool=pool, pSetLayouts=[set_layout]))
    api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
        dstSet=descriptors, dstBinding=0, descriptorCount=1,
        descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
        pBufferInfo=[api.VkDescriptorBufferInfo(buffer=values, offset=0,
                                                range=api.VK_WHOLE_SIZE)])], 0, None)
    return set_layout, layout, pipeline, descriptors, values, memory


def dispatch_base(device, api, layout, pipeline, descriptors, workgroups, scale, push_offset, base):
    """Run the compute pipeline over ``workgroups`` groups of 64, from group ``base``."""
    def record(command_buffer):
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
        api.vkCmdBindDescriptorSets(
            command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
        api.vkCmdPushConstants(
            command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8,
            struct.pack('II', push_offset, scale))
        api.vkCmdDispatchBaseKHR(command_buffer, base[0], base[1], base[2], workgroups, 1, 1)

    device.run(record)


def ycbcr_info(api, format, red, blue):
    """A conversion of ``format`` naming ``red`` and ``blue`` as its first two components."""
    return api.VkSamplerYcbcrConversionCreateInfo(
        format=format, ycbcrModel=api.VK_SAMPLER_YCBCR_MODEL_CONVERSION_RGB_IDENTITY,
        ycbcrRange=api.VK_SAMPLER_YCBCR_RANGE_ITU_FULL,
        components=api.VkComponentMapping(red, api.VK_COMPONENT_SWIZZLE_G, blue,
                                          api.VK_COMPONENT_SWIZZLE_A),
        xChromaOffset=api.VK_CHROMA_LOCATION_COSITED_EVEN,
        yChromaOffset=api.VK_CHROMA_LOCATION_COSITED_EVEN, chromaFilter=api.VK_FILTER_NEAREST,
        forceExplicitReconstruction=0)


class TestCmdDispatchBaseKHR:
    def test_the_base_groups_are_the_groups_the_shader_writes(self, api):
        """VK_KHR_device_group: the shader writes one value per invocation at
        gl_GlobalInvocationID.x, so the values that appear in the buffer are the ones
        the base groups name.  A dispatch from base group 2 leaves the first two
        groups' worth of values where they were."""
        made = Device(api, extensions=('VK_KHR_device_group',))
        try:
            count = 256
            per_group = 64
            set_layout, layout, pipeline, descriptors, values, memory = compute(made, api, count)

            def written():
                return array.array('I', made.read(memory, count * 4))

            expected = [index * 3 + 7 for index in range(count)]
            dispatch_base(made, api, layout, pipeline, descriptors, 1, 3, 7, (0, 0, 0))
            assert written()[:per_group] == array.array('I', expected[:per_group])
            assert set(written()[per_group:]) == {0}
            # Base group 2 of X starts the invocations at 128: group 1 is never written, and the
            # values of group 0 are the ones the dispatch above left.
            dispatch_base(made, api, layout, pipeline, descriptors, 1, 3, 7, (2, 0, 0))
            assert written()[:per_group] == array.array('I', expected[:per_group])
            assert set(written()[per_group:2 * per_group]) == {0}
            assert written()[2 * per_group:3 * per_group] == array.array(
                'I', expected[2 * per_group:3 * per_group])
            assert set(written()[3 * per_group:]) == {0}
            # Two groups from base group 1 cover 64 to 191, and the values before them stand.
            dispatch_base(made, api, layout, pipeline, descriptors, 2, 5, 11, (1, 0, 0))
            again = [index * 5 + 11 for index in range(count)]
            assert written()[:per_group] == array.array('I', expected[:per_group])
            assert written()[per_group:3 * per_group] == array.array(
                'I', again[per_group:3 * per_group])
            assert set(written()[3 * per_group:]) == {0}
            # The base groups in Y and Z name groups the shader does not write, and leaving X at 0
            # writes the first group again.
            dispatch_base(made, api, layout, pipeline, descriptors, 1, 3, 7, (0, 1, 1))
            assert written()[:per_group] == array.array('I', expected[:per_group])
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestCmdSetDeviceMaskKHR:
    def test_a_dispatch_runs_under_the_mask_the_command_buffer_sets(self, api):
        """VK_KHR_device_group: a command buffer that sets the mask to the one bit this
        device has active runs its dispatch, and the values it writes are the ones the
        shader writes."""
        made = Device(api, extensions=('VK_KHR_device_group',))
        try:
            count = 64
            set_layout, layout, pipeline, descriptors, values, memory = compute(made, api, count)

            def record(command_buffer):
                api.vkCmdSetDeviceMaskKHR(command_buffer, 1)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdBindDescriptorSets(
                    command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8,
                    struct.pack('II', 7, 3))
                api.vkCmdDispatch(command_buffer, count // 64, 1, 1)

            made.run(record)
            assert array.array('I', made.read(memory, count * 4)) == array.array(
                'I', [index * 3 + 7 for index in range(count)])
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestGetDescriptorSetLayoutSupportKHR:
    def test_the_answer_is_written_through_the_structure_the_caller_holds(self, api):
        """VK_KHR_maintenance3: a layout the device answers supported is one the device
        makes.  The answer reaches the caller whether it is returned or written into a
        structure it passes, and a structure holding 0 beforehand holds 1 afterwards."""
        made = Device(api, extensions=('VK_KHR_maintenance3',))
        try:
            storage = api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)
            sampled = api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,
                descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT)
            storage_info = api.VkDescriptorSetLayoutCreateInfo(pBindings=[storage])
            sampled_info = api.VkDescriptorSetLayoutCreateInfo(pBindings=[sampled])
            assert api.vkGetDescriptorSetLayoutSupportKHR(made.handle, storage_info).supported == 1
            assert api.vkGetDescriptorSetLayoutSupportKHR(made.handle, sampled_info).supported == 1
            written = api.VkDescriptorSetLayoutSupport()
            assert written.supported == 0
            api.vkGetDescriptorSetLayoutSupportKHR(made.handle, storage_info, written)
            assert written.supported == 1
            # The layouts answered supported are the ones the device makes, and the bindings a
            # set written against them hold.
            layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
                made.handle, storage_info))
            assert layout != 0
            pool = made.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
                made.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
                    api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
            [descriptors] = api.vkAllocateDescriptorSets(made.handle, api.VkDescriptorSetAllocateInfo(
                descriptorPool=pool, pSetLayouts=[layout]))
            assert descriptors != 0
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestCreateSamplerYcbcrConversionKHR:
    def test_a_conversion_is_made_and_a_sampler_built_on_it(self, api):
        """VK_KHR_sampler_ycbcr_conversion: two conversions of one format, differing in the
        components they name, are two objects, and a sampler made on each of them is a
        sampler of its own."""
        made = Device(api, extensions=('VK_KHR_sampler_ycbcr_conversion',),
                      features=api.VkPhysicalDeviceVulkan11Features(samplerYcbcrConversion=1))
        try:
            format = api.VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM
            properties = api.vkGetPhysicalDeviceFormatProperties(made.physical, format)
            if not properties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT:
                pytest.skip('the device cannot sample VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM')
            conversions = [made.own(api.vkDestroySamplerYcbcrConversionKHR, api.vkCreateSamplerYcbcrConversionKHR(
                made.handle, ycbcr_info(api, format, red, blue))) for red, blue in [
                (api.VK_COMPONENT_SWIZZLE_R, api.VK_COMPONENT_SWIZZLE_B),
                (api.VK_COMPONENT_SWIZZLE_B, api.VK_COMPONENT_SWIZZLE_R)]]
            assert all(isinstance(each, api.VkSamplerYcbcrConversion) and each != 0 for each in conversions)
            assert conversions[0] != conversions[1]
            samplers = [made.own(api.vkDestroySampler, api.vkCreateSampler(made.handle, api.VkSamplerCreateInfo(
                magFilter=api.VK_FILTER_NEAREST, minFilter=api.VK_FILTER_NEAREST,
                mipmapMode=api.VK_SAMPLER_MIPMAP_MODE_NEAREST,
                addressModeU=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
                addressModeV=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
                addressModeW=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
                mipLodBias=0.0, anisotropyEnable=0, maxAnisotropy=1.0,
                compareEnable=0, compareOp=api.VK_COMPARE_OP_ALWAYS,
                minLod=0.0, maxLod=1.0, borderColor=api.VK_BORDER_COLOR_INT_OPAQUE_BLACK,
                unnormalizedCoordinates=0,
                pNext=api.VkSamplerYcbcrConversionInfo(conversion=conversion))))
                for conversion in conversions]
            assert all(isinstance(each, api.VkSampler) and each != 0 for each in samplers)
            assert samplers[0] != samplers[1]
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestDestroySamplerYcbcrConversionKHR:
    def test_destroying_a_conversion_with_the_khr_command_leaves_the_device_able_to_run(self, api):
        """VK_KHR_sampler_ycbcr_conversion: one of two conversions is destroyed with the
        KHR command and the device goes on to run a dispatch."""
        made = Device(api, extensions=('VK_KHR_sampler_ycbcr_conversion',),
                      features=api.VkPhysicalDeviceVulkan11Features(samplerYcbcrConversion=1))
        try:
            format = api.VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM
            properties = api.vkGetPhysicalDeviceFormatProperties(made.physical, format)
            if not properties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT:
                pytest.skip('the device cannot sample VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM')
            count = 64
            set_layout, layout, pipeline, descriptors, values, memory = compute(made, api, count)
            info = ycbcr_info(api, format, api.VK_COMPONENT_SWIZZLE_R, api.VK_COMPONENT_SWIZZLE_B)
            kept = made.own(api.vkDestroySamplerYcbcrConversionKHR, api.vkCreateSamplerYcbcrConversionKHR(
                made.handle, info))
            destroyed = api.vkCreateSamplerYcbcrConversionKHR(made.handle, info)
            assert kept != 0 and destroyed != 0
            api.vkDestroySamplerYcbcrConversionKHR(made.handle, destroyed)

            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdBindDescriptorSets(
                    command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8,
                    struct.pack('II', 7, 3))
                api.vkCmdDispatch(command_buffer, count // 64, 1, 1)

            made.run(record)
            assert array.array('I', made.read(memory, count * 4)) == array.array(
                'I', [index * 3 + 7 for index in range(count)])
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestGetDeviceGroupPeerMemoryFeaturesKHR:
    def test_every_heap_answers_with_the_features_the_device_supports(self, api):
        """VK_KHR_device_group: each memory heap of the device answers with a set of peer
        memory features drawn from the flags the specification names, and the answer
        reaches the caller both as a return value and through the value it passes."""
        made = Device(api, extensions=('VK_KHR_device_group',))
        try:
            properties = api.vkGetPhysicalDeviceMemoryProperties(made.physical)
            known = (api.VK_PEER_MEMORY_FEATURE_COPY_SRC_BIT | api.VK_PEER_MEMORY_FEATURE_COPY_DST_BIT
                     | api.VK_PEER_MEMORY_FEATURE_GENERIC_SRC_BIT | api.VK_PEER_MEMORY_FEATURE_GENERIC_DST_BIT)
            answers = []
            for heap in range(properties.memoryHeapCount):
                returned = api.vkGetDeviceGroupPeerMemoryFeaturesKHR(made.handle, heap, 0, 0)
                written = ctypes.c_uint(0xDEAD)
                api.vkGetDeviceGroupPeerMemoryFeaturesKHR(made.handle, heap, 0, 0, written)
                assert written.value == returned
                assert returned & ~known == 0
                answers.append(returned)
            assert len(answers) == properties.memoryHeapCount
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()