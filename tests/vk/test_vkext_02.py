"""The KHR aliases of the commands the core files test under their core names:
the physical device features query, the two bind memory commands and the
descriptor update template family."""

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


def dispatch(device, api, layout, pipeline, descriptors, workgroups, scale, push_offset):
    """Run the compute pipeline over ``workgroups`` groups of 64."""
    def record(command_buffer):
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
        api.vkCmdBindDescriptorSets(
            command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
        api.vkCmdPushConstants(
            command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8,
            struct.pack('II', push_offset, scale))
        api.vkCmdDispatch(command_buffer, workgroups, 1, 1)

    device.run(record)


class TestGetPhysicalDeviceFeatures2KHR:
    def test_the_khr_command_answers_the_features_the_core_command_answers(self, api):
        """VK_KHR_get_physical_device_properties2: the features the KHR command names are
        the ones the core command names, written into the structure the caller holds."""
        made = Device(api, instance_extensions=('VK_KHR_get_physical_device_properties2',))
        try:
            features = api.vkGetPhysicalDeviceFeatures(made.physical)
            assert isinstance(features, api.VkPhysicalDeviceFeatures)
            assert all(getattr(features, name) in (0, 1) for name, _ in features._fields_)
            structured = api.VkPhysicalDeviceFeatures2()
            assert api.vkGetPhysicalDeviceFeatures2KHR(made.physical, structured) is structured
            assert [getattr(structured.features, name) for name, _ in features._fields_] == [
                getattr(features, name) for name, _ in features._fields_
            ]
            # The same structure filled through the core command holds the same features.
            core = api.VkPhysicalDeviceFeatures2()
            api.vkGetPhysicalDeviceFeatures2(made.physical, core)
            assert [getattr(structured.features, name) for name, _ in features._fields_] == [
                getattr(core.features, name) for name, _ in features._fields_
            ]
        finally:
            made.close()


class TestBindBufferMemory2KHR:
    def test_one_call_binds_four_buffers_at_their_own_offsets(self, api):
        """VK_KHR_bind_memory2: four buffers share one host-visible memory, each at an
        offset a multiple of its alignment; what is written through one is readable only
        through that one."""
        made = Device(api, extensions=('VK_KHR_bind_memory2',))
        try:
            count, size = 4, 256
            buffers = [made.own(api.vkDestroyBuffer, api.vkCreateBuffer(made.handle, api.VkBufferCreateInfo(
                size=size, usage=api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT))) for _ in range(count)]
            requirements = api.vkGetBufferMemoryRequirements(made.handle, buffers[0])
            stride = -(-size // requirements.alignment) * requirements.alignment
            flags = api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT
            memory = made.own(api.vkFreeMemory, api.vkAllocateMemory(made.handle, api.VkMemoryAllocateInfo(
                allocationSize=stride * count,
                memoryTypeIndex=made.memory_type(requirements.memoryTypeBits, flags))))
            infos = [api.VkBindBufferMemoryInfo(buffer=buffer, memory=memory, memoryOffset=index * stride)
                     for index, buffer in enumerate(buffers)]
            assert api.vkBindBufferMemory2KHR(made.handle, count, infos) == api.VK_SUCCESS
            words = size // 4
            for index, _buffer in enumerate(buffers):
                made.write(memory, array.array('I', [index + 1] * words), offset=index * stride)
            for index in range(count):
                assert array.array('I', made.read(memory, size, offset=index * stride)) == array.array(
                    'I', [index + 1] * words)
            # The bindings are the ones the device uses: a dispatch writes through the buffer the
            # descriptor set names and leaves the other three where the host put them.
            set_layout, layout, pipeline, descriptors, values, values_memory = compute(made, api, words)
            api.vkUpdateDescriptorSets(made.handle, 1, [api.VkWriteDescriptorSet(
                dstSet=descriptors, dstBinding=0, descriptorCount=1,
                descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffers[1], offset=0,
                                                        range=api.VK_WHOLE_SIZE)])], 0, None)
            dispatch(made, api, layout, pipeline, descriptors, 1, 3, 7)
            assert array.array('I', made.read(memory, size, offset=stride))[:words] == array.array(
                'I', [index * 3 + 7 for index in range(words)])
            for index in (0, 2, 3):
                assert array.array('I', made.read(memory, size, offset=index * stride)) == array.array(
                    'I', [index + 1] * words)
        finally:
            made.close()


class TestBindImageMemory2KHR:
    def test_one_call_binds_two_images_at_their_own_offsets(self, api):
        """VK_KHR_bind_memory2: two images share one memory, each at its own offset: a
        pattern copied into one is the pattern read back from that one, and the other
        still holds its own."""
        made = Device(api, extensions=('VK_KHR_bind_memory2',))
        try:
            width = height = 8
            size = width * height * 4
            images = [made.own(api.vkDestroyImage, api.vkCreateImage(made.handle, api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
                extent=api.VkExtent3D(width, height, 1), mipLevels=1, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT)))
                for _ in range(2)]
            requirements = api.vkGetImageMemoryRequirements(made.handle, images[0])
            stride = requirements.size
            memory = made.own(api.vkFreeMemory, api.vkAllocateMemory(made.handle, api.VkMemoryAllocateInfo(
                allocationSize=stride * 2,
                memoryTypeIndex=made.memory_type(
                    requirements.memoryTypeBits, api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT))))
            infos = [api.VkBindImageMemoryInfo(image=image, memory=memory, memoryOffset=index * stride)
                     for index, image in enumerate(images)]
            assert api.vkBindImageMemory2KHR(made.handle, 2, infos) == api.VK_SUCCESS
            patterns = [made.buffer(size, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                                    data=bytes([fill] * size)) for fill in (0x11, 0x22)]
            readbacks = [made.buffer(size, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT) for _ in range(2)]

            def record(command_buffer):
                for image in images:
                    made.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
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
                    made.transition(command_buffer, images[index],
                                    api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                    api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                    made.copy_to_buffer(command_buffer, images[index], width, height, readbacks[index][0])

            made.run(record)
            for index in range(2):
                assert made.read(readbacks[index][1], size) == bytes([0x11 + index * 0x11] * size)
        finally:
            made.close()


class TestCreateDescriptorUpdateTemplateKHR:
    def test_the_template_the_khr_command_makes_updates_a_set_that_dispatches(self, api):
        """VK_KHR_descriptor_update_template: the template says where in the host data the
        descriptor for binding 0 comes from.  The set updated with it points the shader at
        the buffer, and the values the shader writes are the ones it was told to write."""
        made = Device(api, extensions=('VK_KHR_descriptor_update_template',))
        try:
            count = 128
            set_layout, layout, pipeline, descriptors, values, memory = compute(made, api, count)
            entry = api.VkDescriptorUpdateTemplateEntry(
                dstBinding=0, dstArrayElement=0, descriptorCount=1,
                descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, offset=0, stride=0)
            template = made.own(api.vkDestroyDescriptorUpdateTemplateKHR,
                                api.vkCreateDescriptorUpdateTemplateKHR(
                                    made.handle, api.VkDescriptorUpdateTemplateCreateInfo(
                                        templateType=api.VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET,
                                        descriptorSetLayout=set_layout,
                                        pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_COMPUTE,
                                        pDescriptorUpdateEntries=[entry])))
            assert template != 0
            # The template names a buffer of its own, so what the dispatch writes is the
            # evidence that the set took the descriptor the template described and not the
            # one the host wrote into it before.
            other, other_memory = made.buffer(count * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                              data=bytes(count * 4))
            data = bytes(memoryview(api.VkDescriptorBufferInfo(
                buffer=other, offset=0, range=api.VK_WHOLE_SIZE)).cast('B'))
            api.vkUpdateDescriptorSetWithTemplate(made.handle, descriptors, template, data)
            dispatch(made, api, layout, pipeline, descriptors, count // 64, 3, 7)
            assert array.array('I', made.read(other_memory, count * 4)) == array.array(
                'I', [index * 3 + 7 for index in range(count)])
            assert set(array.array('I', made.read(memory, count * 4))) == {0}
        finally:
            made.close()


class TestDestroyDescriptorUpdateTemplateKHR:
    def test_destroying_a_template_with_the_khr_command_leaves_the_device_able_to_run(self, api):
        """Two templates are made over two layouts and one of them destroyed with the KHR
        command; the device goes on to run a dispatch through a set the host updated, and
        nothing is reported."""
        made = Device(api, extensions=('VK_KHR_descriptor_update_template',))
        try:
            count = 64
            set_layout, layout, pipeline, descriptors, values, memory = compute(made, api, count)
            sampler_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
                made.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                    api.VkDescriptorSetLayoutBinding(
                        binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_COMBINED_IMAGE_SAMPLER,
                        descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT)])))
            entry = api.VkDescriptorUpdateTemplateEntry(
                dstBinding=0, dstArrayElement=0, descriptorCount=1,
                descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, offset=0, stride=0)

            def template_for(descriptor_set_layout):
                return api.vkCreateDescriptorUpdateTemplateKHR(made.handle, api.VkDescriptorUpdateTemplateCreateInfo(
                    templateType=api.VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET,
                    descriptorSetLayout=descriptor_set_layout,
                    pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_COMPUTE,
                    pDescriptorUpdateEntries=[entry]))

            kept = made.own(api.vkDestroyDescriptorUpdateTemplate, template_for(sampler_layout))
            destroyed = template_for(set_layout)
            assert kept != 0 and destroyed != 0
            api.vkUpdateDescriptorSets(made.handle, 1, [api.VkWriteDescriptorSet(
                dstSet=descriptors, dstBinding=0, descriptorCount=1,
                descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                pBufferInfo=[api.VkDescriptorBufferInfo(buffer=values, offset=0,
                                                        range=api.VK_WHOLE_SIZE)])], 0, None)
            api.vkDestroyDescriptorUpdateTemplateKHR(made.handle, destroyed)
            dispatch(made, api, layout, pipeline, descriptors, count // 64, 3, 7)
            assert array.array('I', made.read(memory, count * 4)) == array.array(
                'I', [index * 3 + 7 for index in range(count)])
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestUpdateDescriptorSetWithTemplateKHR:
    def test_the_set_updated_with_the_khr_command_is_the_one_the_dispatch_writes(self, api):
        """VK_KHR_descriptor_update_template: the set updated through the KHR command with
        a template points the shader at the buffer the template describes, and the values
        the shader writes are the ones it was told to write."""
        made = Device(api, extensions=('VK_KHR_descriptor_update_template',))
        try:
            count = 128
            set_layout, layout, pipeline, descriptors, values, memory = compute(made, api, count)
            entry = api.VkDescriptorUpdateTemplateEntry(
                dstBinding=0, dstArrayElement=0, descriptorCount=1,
                descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, offset=0, stride=0)
            template = made.own(api.vkDestroyDescriptorUpdateTemplate, api.vkCreateDescriptorUpdateTemplate(
                made.handle, api.VkDescriptorUpdateTemplateCreateInfo(
                    templateType=api.VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_DESCRIPTOR_SET,
                    descriptorSetLayout=set_layout,
                    pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_COMPUTE,
                    pDescriptorUpdateEntries=[entry])))
            assert template != 0
            # The template names a buffer of its own, so what the dispatch writes is the
            # evidence that the set took the descriptor the template described and not the
            # one the host wrote into it before.
            other, other_memory = made.buffer(count * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                              data=bytes(count * 4))
            data = bytes(memoryview(api.VkDescriptorBufferInfo(
                buffer=other, offset=0, range=api.VK_WHOLE_SIZE)).cast('B'))
            api.vkUpdateDescriptorSetWithTemplateKHR(made.handle, descriptors, template, data)
            dispatch(made, api, layout, pipeline, descriptors, count // 64, 3, 7)
            assert array.array('I', made.read(other_memory, count * 4)) == array.array(
                'I', [index * 3 + 7 for index in range(count)])
            assert set(array.array('I', made.read(memory, count * 4))) == {0}
        finally:
            made.close()