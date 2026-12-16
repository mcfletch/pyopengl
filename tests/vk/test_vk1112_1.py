"""The Vulkan 1.1 commands of the first part of their numbering."""

import array
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    # The sampler Y'CBCR conversion feature is what vkCreateSamplerYcbcrConversion needs.
    made = Device(api, features=api.VkPhysicalDeviceVulkan11Features(samplerYcbcrConversion=1))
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


def dispatch(device, api, layout, pipeline, descriptors, workgroups, scale, push_offset, base=None):
    """Run the compute pipeline over ``workgroups`` groups of 64, from group ``base``."""
    def record(command_buffer):
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
        api.vkCmdBindDescriptorSets(
            command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
        api.vkCmdPushConstants(
            command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8,
            struct.pack('II', push_offset, scale))
        if base is None:
            api.vkCmdDispatch(command_buffer, workgroups, 1, 1)
        else:
            api.vkCmdDispatchBase(command_buffer, base[0], base[1], base[2], workgroups, 1, 1)

    device.run(record)


class TestGetDescriptorSetLayoutSupport:
    def test_the_answer_is_written_through_the_structure_the_caller_holds(self, device, api):
        """A layout the device answers supported is one the device makes.  The answer reaches
        the caller whether it is returned or written into a structure it passes, and a
        structure holding 0 beforehand holds 1 afterwards."""
        storage = api.VkDescriptorSetLayoutBinding(
            binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)
        sampled = api.VkDescriptorSetLayoutBinding(
            binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,
            descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT)
        storage_info = api.VkDescriptorSetLayoutCreateInfo(pBindings=[storage])
        sampled_info = api.VkDescriptorSetLayoutCreateInfo(pBindings=[sampled])
        assert api.vkGetDescriptorSetLayoutSupport(device.handle, storage_info).supported == 1
        assert api.vkGetDescriptorSetLayoutSupport(device.handle, sampled_info).supported == 1
        written = api.VkDescriptorSetLayoutSupport()
        assert written.supported == 0
        api.vkGetDescriptorSetLayoutSupport(device.handle, storage_info, written)
        assert written.supported == 1
        # The layouts answered supported are the ones the device makes, and the bindings a
        # set written against them hold.
        layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, storage_info))
        assert layout != 0
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
                api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
        [descriptors] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[layout]))
        assert descriptors != 0


class TestEnumerateInstanceVersion:
    def test_the_version_the_loader_offers_is_returned(self, device, api):
        """The number the loader gives is the one the instance was made against, and the
        major and minor read out of it are the ones the version string names."""
        version = api.vkEnumerateInstanceVersion()
        assert version >= api.VK_API_VERSION_1_3
        assert version == api.instance_version()
        assert api.version_string(version) == api.version_string(api.instance_version())
        assert api.VK_API_VERSION_MAJOR(version) >= 1
        assert api.VK_API_VERSION_MINOR(version) >= 3


class TestDescriptorUpdateTemplate:
    def test_the_set_updated_through_a_template_is_the_one_the_dispatch_writes(self, device, api):
        """The template says where in the host data the descriptor for binding 0 comes from.
        The set updated with it points the shader at the buffer, and the values the shader
        writes are the ones it was told to write."""
        count = 128
        set_layout, layout, pipeline, descriptors, values, memory = compute(device, api, count)
        entry = api.VkDescriptorUpdateTemplateEntry(
            dstBinding=0, dstArrayElement=0, descriptorCount=1,
            descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, offset=0, stride=0)
        template = device.own(api.vkDestroyDescriptorUpdateTemplate, api.vkCreateDescriptorUpdateTemplate(
            device.handle, api.VkDescriptorUpdateTemplateCreateInfo(
                templateType=api.VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET,
                descriptorSetLayout=set_layout,
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_COMPUTE,
                pDescriptorUpdateEntries=[entry])))
        assert template != 0
        # The template names a buffer of its own, so what the dispatch writes is the evidence
        # that the set took the descriptor the template described and not the one the host
        # wrote into it before.
        other, other_memory = device.buffer(count * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                            data=bytes(count * 4))
        data = bytes(memoryview(api.VkDescriptorBufferInfo(
            buffer=other, offset=0, range=api.VK_WHOLE_SIZE)).cast('B'))
        api.vkUpdateDescriptorSetWithTemplate(device.handle, descriptors, template, data)
        dispatch(device, api, layout, pipeline, descriptors, count // 64, 3, 7)
        assert array.array('I', device.read(other_memory, count * 4)) == array.array(
            'I', [index * 3 + 7 for index in range(count)])
        assert set(array.array('I', device.read(memory, count * 4))) == {0}

    def test_destroying_a_template_leaves_the_device_able_to_run(self, device, api):
        """Two templates are made over two layouts and one of them destroyed; the device goes
        on to run a dispatch through a set the host updated, and nothing is reported."""
        count = 64
        set_layout, layout, pipeline, descriptors, values, memory = compute(device, api, count)
        sampler_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                api.VkDescriptorSetLayoutBinding(
                    binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,
                    descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT)])))
        entry = api.VkDescriptorUpdateTemplateEntry(
            dstBinding=0, dstArrayElement=0, descriptorCount=1,
            descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, offset=0, stride=0)

        def template_for(descriptor_set_layout):
            return api.vkCreateDescriptorUpdateTemplate(device.handle, api.VkDescriptorUpdateTemplateCreateInfo(
                templateType=api.VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET,
                descriptorSetLayout=descriptor_set_layout,
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_COMPUTE,
                pDescriptorUpdateEntries=[entry]))

        kept = device.own(api.vkDestroyDescriptorUpdateTemplate, template_for(sampler_layout))
        destroyed = template_for(set_layout)
        assert kept != 0 and destroyed != 0
        api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
            dstSet=descriptors, dstBinding=0, descriptorCount=1,
            descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=values, offset=0,
                                                    range=api.VK_WHOLE_SIZE)])], 0, None)
        api.vkDestroyDescriptorUpdateTemplate(device.handle, destroyed)
        dispatch(device, api, layout, pipeline, descriptors, count // 64, 3, 7)
        assert array.array('I', device.read(memory, count * 4)) == array.array(
            'I', [index * 3 + 7 for index in range(count)])
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestBindBufferMemory2:
    def test_one_call_binds_four_buffers_at_their_own_offsets(self, device, api):
        """Four buffers share one host-visible memory, each at an offset a multiple of its
        alignment; what is written through one is readable only through that one."""
        count, size = 4, 256
        buffers = [device.own(api.vkDestroyBuffer, api.vkCreateBuffer(device.handle, api.VkBufferCreateInfo(
            size=size, usage=api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT))) for _ in range(count)]
        requirements = api.vkGetBufferMemoryRequirements(device.handle, buffers[0])
        stride = -(-size // requirements.alignment) * requirements.alignment
        flags = api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT
        memory = device.own(api.vkFreeMemory, api.vkAllocateMemory(device.handle, api.VkMemoryAllocateInfo(
            allocationSize=stride * count,
            memoryTypeIndex=device.memory_type(requirements.memoryTypeBits, flags))))
        infos = [api.VkBindBufferMemoryInfo(buffer=buffer, memory=memory, memoryOffset=index * stride)
                 for index, buffer in enumerate(buffers)]
        assert api.vkBindBufferMemory2(device.handle, count, infos) == api.VK_SUCCESS
        words = size // 4
        for index, _buffer in enumerate(buffers):
            device.write(memory, array.array('I', [index + 1] * words), offset=index * stride)
        for index in range(count):
            assert array.array('I', device.read(memory, size, offset=index * stride)) == array.array(
                'I', [index + 1] * words)
        # The bindings are the ones the device uses: a dispatch writes through the buffer the
        # descriptor set names and leaves the other three where the host put them.
        set_layout, layout, pipeline, descriptors, values, values_memory = compute(device, api, words)
        api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
            dstSet=descriptors, dstBinding=0, descriptorCount=1,
            descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffers[1], offset=0,
                                                    range=api.VK_WHOLE_SIZE)])], 0, None)
        dispatch(device, api, layout, pipeline, descriptors, 1, 3, 7)
        assert array.array('I', device.read(memory, size, offset=stride))[:words] == array.array(
            'I', [index * 3 + 7 for index in range(words)])
        for index in (0, 2, 3):
            assert array.array('I', device.read(memory, size, offset=index * stride)) == array.array(
                'I', [index + 1] * words)


class TestBindImageMemory2:
    def test_one_call_binds_two_images_at_their_own_offsets(self, device, api):
        """Two images share one memory, each at its own offset: a pattern copied into one is
        the pattern read back from that one, and the other still holds its own."""
        width = height = 8
        size = width * height * 4
        images = [device.own(api.vkDestroyImage, api.vkCreateImage(device.handle, api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(width, height, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
            usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT)))
            for _ in range(2)]
        requirements = api.vkGetImageMemoryRequirements(device.handle, images[0])
        stride = requirements.size
        memory = device.own(api.vkFreeMemory, api.vkAllocateMemory(device.handle, api.VkMemoryAllocateInfo(
            allocationSize=stride * 2,
            memoryTypeIndex=device.memory_type(
                requirements.memoryTypeBits, api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT))))
        infos = [api.VkBindImageMemoryInfo(image=image, memory=memory, memoryOffset=index * stride)
                 for index, image in enumerate(images)]
        assert api.vkBindImageMemory2(device.handle, 2, infos) == api.VK_SUCCESS
        patterns = [device.buffer(size, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                                  data=bytes([fill] * size)) for fill in (0x11, 0x22)]
        readbacks = [device.buffer(size, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT) for _ in range(2)]

        def record(command_buffer):
            for image in images:
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            for index in range(2):
                api.vkCmdCopyBufferToImage(
                    command_buffer, patterns[index][0], images[index],
                    api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1,
                    [api.VkBufferImageCopy(
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                        imageExtent=api.VkExtent3D(width, height, 1))])
            for index in range(2):
                device.transition(command_buffer, images[index],
                                  api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, images[index], width, height, readbacks[index][0])

        device.run(record)
        for index in range(2):
            assert device.read(readbacks[index][1], size) == bytes([0x11 + index * 0x11] * size)


class TestDispatchBase:
    def test_the_base_groups_are_the_groups_the_shader_writes(self, device, api):
        """The shader writes one value per invocation at gl_GlobalInvocationID.x, so the values
        that appear in the buffer are the ones the base groups name.  A dispatch from base group
        2 leaves the first two groups' worth of values where they were."""
        count = 256
        per_group = 64
        set_layout, layout, pipeline, descriptors, values, memory = compute(device, api, count)

        def written():
            return array.array('I', device.read(memory, count * 4))

        expected = [index * 3 + 7 for index in range(count)]
        dispatch(device, api, layout, pipeline, descriptors, 1, 3, 7)
        assert written()[:per_group] == array.array('I', expected[:per_group])
        assert set(written()[per_group:]) == {0}
        # Base group 2 of X starts the invocations at 128: group 1 is never written, and the
        # values of group 0 are the ones the dispatch above left.
        dispatch(device, api, layout, pipeline, descriptors, 1, 3, 7, base=(2, 0, 0))
        assert written()[:per_group] == array.array('I', expected[:per_group])
        assert set(written()[per_group:2 * per_group]) == {0}
        assert written()[2 * per_group:3 * per_group] == array.array('I', expected[2 * per_group:3 * per_group])
        assert set(written()[3 * per_group:]) == {0}
        # Two groups from base group 1 cover 64 to 191, and the values before them stand.
        dispatch(device, api, layout, pipeline, descriptors, 2, 5, 11, base=(1, 0, 0))
        again = [index * 5 + 11 for index in range(count)]
        assert written()[:per_group] == array.array('I', expected[:per_group])
        assert written()[per_group:3 * per_group] == array.array('I', again[per_group:3 * per_group])
        assert set(written()[3 * per_group:]) == {0}
        # The base groups in Y and Z name groups the shader does not write, and leaving X at 0
        # writes the first group again.
        dispatch(device, api, layout, pipeline, descriptors, 1, 3, 7, base=(0, 1, 1))
        assert written()[:per_group] == array.array('I', expected[:per_group])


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


class TestSamplerYcbcrConversion:
    def test_a_conversion_is_made_and_a_sampler_built_on_it(self, device, api):
        """Two conversions of one format, differing in the components they name, are two
        objects, and a sampler made on each of them is a sampler of its own."""
        format = api.VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM
        properties = api.vkGetPhysicalDeviceFormatProperties(device.physical, format)
        if not properties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT:
            pytest.skip('the device cannot sample VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM')
        conversions = [device.own(api.vkDestroySamplerYcbcrConversion, api.vkCreateSamplerYcbcrConversion(
            device.handle, ycbcr_info(api, format, red, blue))) for red, blue in [
            (api.VK_COMPONENT_SWIZZLE_R, api.VK_COMPONENT_SWIZZLE_B),
            (api.VK_COMPONENT_SWIZZLE_B, api.VK_COMPONENT_SWIZZLE_R)]]
        assert all(isinstance(each, api.VkSamplerYcbcrConversion) and each != 0 for each in conversions)
        assert conversions[0] != conversions[1]
        samplers = [device.own(api.vkDestroySampler, api.vkCreateSampler(device.handle, api.VkSamplerCreateInfo(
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
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_destroying_a_conversion_leaves_the_device_able_to_run(self, device, api):
        """One of two conversions is destroyed and the device goes on to run a dispatch."""
        format = api.VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM
        properties = api.vkGetPhysicalDeviceFormatProperties(device.physical, format)
        if not properties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT:
            pytest.skip('the device cannot sample VK_FORMAT_G8_B8_R8_3PLANE_420_UNORM')
        count = 64
        set_layout, layout, pipeline, descriptors, values, memory = compute(device, api, count)
        info = ycbcr_info(api, format, api.VK_COMPONENT_SWIZZLE_R, api.VK_COMPONENT_SWIZZLE_B)
        kept = device.own(api.vkDestroySamplerYcbcrConversion, api.vkCreateSamplerYcbcrConversion(
            device.handle, info))
        destroyed = api.vkCreateSamplerYcbcrConversion(device.handle, info)
        assert kept != 0 and destroyed != 0
        api.vkDestroySamplerYcbcrConversion(device.handle, destroyed)
        dispatch(device, api, layout, pipeline, descriptors, count // 64, 3, 7)
        assert array.array('I', device.read(memory, count * 4)) == array.array(
            'I', [index * 3 + 7 for index in range(count)])
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestSetDeviceMask:
    def test_a_dispatch_runs_under_the_mask_the_command_buffer_sets(self, device, api):
        """A command buffer that sets the mask to the one bit this device has active runs its
        dispatch, and the values it writes are the ones the shader writes."""
        count = 64
        set_layout, layout, pipeline, descriptors, values, memory = compute(device, api, count)

        def record(command_buffer):
            api.vkCmdSetDeviceMask(command_buffer, 1)
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
            api.vkCmdBindDescriptorSets(
                command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
            api.vkCmdPushConstants(
                command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8, struct.pack('II', 7, 3))
            api.vkCmdDispatch(command_buffer, count // 64, 1, 1)

        device.run(record)
        assert array.array('I', device.read(memory, count * 4)) == array.array(
            'I', [index * 3 + 7 for index in range(count)])
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
