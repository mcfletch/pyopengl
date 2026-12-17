"""vkCmdBindDescriptorBufferEmbeddedSamplersEXT and vkCmdBindDescriptorBufferEmbeddedSamplers2EXT:
a sampler fixed in a descriptor set layout is bound without a descriptor buffer of its own, and a
dispatch samples a texture through it."""

import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

EXTENSION = 'VK_EXT_descriptor_buffer'
#: The RGBA8 texels of the 2x2 texture, row by row.
TEXELS = ((255, 0, 0, 255), (0, 255, 0, 255), (0, 0, 255, 255), (255, 255, 0, 255))


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture(params=('maintenance6', 'plain'))
def device(api, request):
    """A device with descriptor buffers, and with VK_KHR_maintenance6 for the 2 form of the commands."""
    features = [api.VkPhysicalDeviceDescriptorBufferFeaturesEXT(descriptorBuffer=True)]
    extensions = [EXTENSION]
    if request.param == 'maintenance6':
        features.append(api.VkPhysicalDeviceMaintenance6FeaturesKHR(maintenance6=True))
        extensions.append('VK_KHR_maintenance6')
    try:
        made = Device(api, extensions=extensions, features=api.chain(*features))
    except api.VkErrorFeatureNotPresent:
        pytest.skip('no device offers descriptor buffers%s' % (' and maintenance6' if len(features) > 1 else ''))
    made.second_form = request.param == 'maintenance6'
    yield made
    made.close()


def packed(texel):
    return struct.unpack('<I', bytes(texel))[0]


def texture(made, api):
    """A 2x2 image of ``TEXELS`` in the shader read layout, and its view."""
    image, view = made.image(2, 2, api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT)
    staging, _ = made.buffer(16, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=bytes(sum(TEXELS, ())))

    def record(command_buffer):
        made.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
        api.vkCmdCopyBufferToImage(command_buffer, staging, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [
            api.VkBufferImageCopy(
                imageSubresource=api.VkImageSubresourceLayers(
                    aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                imageExtent=api.VkExtent3D(2, 2, 1))])
        made.transition(
            command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, api.VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL)

    made.run(record)
    return view


class TestCmdBindDescriptorBufferEmbeddedSamplersEXT:
    def test_a_dispatch_samples_a_texture_through_the_embedded_sampler(self, device, api):
        """Set 0 of the pipeline layout holds one sampler fixed in the layout, nearest and
        clamped; set 1 lives in a descriptor buffer and holds the texture and the output
        buffer.  The sampler is bound with vkCmdBindDescriptorBufferEmbeddedSamplersEXT and
        the dispatch writes the four texel colours.  The 2 forms of the bind and of the offsets
        command, which take their arguments in a structure, run on a device with VK_KHR_maintenance6.
        On llvmpipe the same dispatch dumps core in the
        shader it compiles, with a sampler in a descriptor buffer instead working, so the test
        runs on other drivers."""
        driver = api.VkPhysicalDeviceDriverProperties()
        api.vkGetPhysicalDeviceProperties2(device.physical, api.VkPhysicalDeviceProperties2(pNext=driver))
        if driver.driverID == api.VK_DRIVER_ID_MESA_LLVMPIPE:
            pytest.skip('llvmpipe dumps core in the dispatch that samples through an embedded sampler')
        sampler = device.own(api.vkDestroySampler, api.vkCreateSampler(device.handle, api.VkSamplerCreateInfo(
            magFilter=api.VK_FILTER_NEAREST, minFilter=api.VK_FILTER_NEAREST,
            addressModeU=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
            addressModeV=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
            addressModeW=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE)))
        stage = api.VK_SHADER_STAGE_COMPUTE_BIT
        embedded = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(
                flags=api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_EMBEDDED_IMMUTABLE_SAMPLERS_BIT_EXT
                | api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_DESCRIPTOR_BUFFER_BIT_EXT, pBindings=[
                    api.VkDescriptorSetLayoutBinding(
                        binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_SAMPLER, descriptorCount=1,
                        stageFlags=stage, pImmutableSamplers=[sampler])])))
        resources = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(
                flags=api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_DESCRIPTOR_BUFFER_BIT_EXT, pBindings=[
                    api.VkDescriptorSetLayoutBinding(
                        binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE, descriptorCount=1,
                        stageFlags=stage),
                    api.VkDescriptorSetLayoutBinding(
                        binding=1, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                        stageFlags=stage)])))
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(pSetLayouts=[embedded, resources])))
        [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
            flags=api.VK_PIPELINE_CREATE_DESCRIPTOR_BUFFER_BIT_EXT,
            stage=device.stage('embed.comp', stage), layout=layout)])
        device.own(api.vkDestroyPipeline, pipeline)

        properties = api.VkPhysicalDeviceDescriptorBufferPropertiesEXT()
        api.vkGetPhysicalDeviceProperties2(device.physical, api.VkPhysicalDeviceProperties2(pNext=properties))
        view = texture(device, api)
        output, output_memory = device.buffer(16, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=bytes(16),
                                              device_address=True)
        image_data = api.VkDescriptorDataEXT()
        image_data.pSampledImage = api.VkDescriptorImageInfo(
            imageView=view, imageLayout=api.VK_IMAGE_LAYOUT_SHADER_READ_ONLY_OPTIMAL)
        buffer_data = api.VkDescriptorDataEXT()
        buffer_data.pStorageBuffer = api.VkDescriptorAddressInfoEXT(address=device.address(output), range=16)
        size = api.vkGetDescriptorSetLayoutSizeEXT(device.handle, resources)
        table = bytearray(size)
        for binding, kind, data, length in (
                (0, api.VK_DESCRIPTOR_TYPE_SAMPLED_IMAGE, image_data, properties.sampledImageDescriptorSize),
                (1, api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, buffer_data, properties.storageBufferDescriptorSize)):
            offset = api.vkGetDescriptorSetLayoutBindingOffsetEXT(device.handle, resources, binding)
            table[offset:offset + length] = api.vkGetDescriptorEXT(
                device.handle, api.VkDescriptorGetInfoEXT(type=kind, data=data), length)
        descriptors, _ = device.buffer(
            size, api.VK_BUFFER_USAGE_RESOURCE_DESCRIPTOR_BUFFER_BIT_EXT | api.VK_BUFFER_USAGE_SAMPLER_DESCRIPTOR_BUFFER_BIT_EXT,
            data=bytes(table), device_address=True)

        def record(command_buffer):
            api.vkCmdBindDescriptorBuffersEXT(command_buffer, 1, [api.VkDescriptorBufferBindingInfoEXT(
                address=device.address(descriptors),
                usage=api.VK_BUFFER_USAGE_RESOURCE_DESCRIPTOR_BUFFER_BIT_EXT
                | api.VK_BUFFER_USAGE_SAMPLER_DESCRIPTOR_BUFFER_BIT_EXT)])
            if device.second_form:
                api.vkCmdBindDescriptorBufferEmbeddedSamplers2EXT(
                    command_buffer, api.VkBindDescriptorBufferEmbeddedSamplersInfoEXT(
                        stageFlags=stage, layout=layout, set=0))
                api.vkCmdSetDescriptorBufferOffsets2EXT(command_buffer, api.VkSetDescriptorBufferOffsetsInfoEXT(
                    stageFlags=stage, layout=layout, firstSet=1, setCount=1, pBufferIndices=[0], pOffsets=[0]))
            else:
                api.vkCmdBindDescriptorBufferEmbeddedSamplersEXT(
                    command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0)
                api.vkCmdSetDescriptorBufferOffsetsEXT(
                    command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 1, 1, [0], [0])
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
            api.vkCmdDispatch(command_buffer, 1, 1, 1)

        device.run(record)
        assert struct.unpack('<4I', device.read(output_memory, 16)) == tuple(packed(texel) for texel in TEXELS)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
