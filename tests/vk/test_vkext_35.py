"""vkCmdSetDescriptorBufferOffsets2EXT of VK_KHR_maintenance6, and the pipeline binaries of
VK_KHR_pipeline_binary: the binaries of a pipeline read out, and a pipeline made again from them."""

import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

WORDS = 64
STRIDE = 64
#: The push constants ``fill.comp`` reads: values[index] = index * scale + offset.
OFFSET, SCALE = 7, 3


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def silent(made):
    assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)


def fill_pipeline(made, api, descriptor_buffer=False, flags=0, chain=None):
    """A compute pipeline of ``fill.comp`` whose set 0 binding 0 is a storage buffer, and its
    layout.  ``descriptor_buffer`` makes the set live in a descriptor buffer."""
    set_flags = api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_DESCRIPTOR_BUFFER_BIT_EXT if descriptor_buffer else 0
    set_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        made.handle, api.VkDescriptorSetLayoutCreateInfo(flags=set_flags, pBindings=[
            api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        made.handle, api.VkPipelineLayoutCreateInfo(pSetLayouts=[set_layout], pPushConstantRanges=[
            api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    info = api.VkComputePipelineCreateInfo(
        flags=flags | (api.VK_PIPELINE_CREATE_DESCRIPTOR_BUFFER_BIT_EXT if descriptor_buffer else 0),
        stage=made.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)
    if chain is not None:
        info.pNext = chain
    return info, set_layout, layout


def filled():
    return struct.pack('<%dI' % WORDS, *[SCALE * index + OFFSET for index in range(WORDS)])


class TestCmdSetDescriptorBufferOffsets2EXT:
    def test_the_offset_chooses_which_descriptor_of_the_buffer_the_dispatch_uses(self, api):
        """One descriptor buffer holds the descriptors of two storage buffers, one at each end.
        vkCmdSetDescriptorBufferOffsets2EXT names the descriptor a dispatch writes through:
        offset 0 fills the first buffer and leaves the second as it was, offset ``STRIDE`` does
        the reverse."""
        try:
            made = Device(
                api, extensions=('VK_EXT_descriptor_buffer', 'VK_KHR_maintenance6'),
                features=api.chain(api.VkPhysicalDeviceDescriptorBufferFeaturesEXT(descriptorBuffer=True),
                                   api.VkPhysicalDeviceMaintenance6FeaturesKHR(maintenance6=True)))
        except api.VkErrorFeatureNotPresent:
            pytest.skip('no device offers descriptor buffers and maintenance6')
        try:
            info, _, layout = fill_pipeline(made, api, descriptor_buffer=True)
            [pipeline] = api.vkCreateComputePipelines(made.handle, 0, 1, [info])
            made.own(api.vkDestroyPipeline, pipeline)
            pattern = struct.pack('<%dI' % WORDS, *([0x11111111] * WORDS))
            targets = [made.buffer(WORDS * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=pattern,
                                   device_address=True) for _ in range(2)]
            descriptors, memory = made.buffer(
                2 * STRIDE, api.VK_BUFFER_USAGE_RESOURCE_DESCRIPTOR_BUFFER_BIT_EXT, data=bytes(2 * STRIDE),
                device_address=True)
            size = api.VkPhysicalDeviceDescriptorBufferPropertiesEXT()
            api.vkGetPhysicalDeviceProperties2(made.physical, api.VkPhysicalDeviceProperties2(pNext=size))
            for index, (buffer, _) in enumerate(targets):
                data = api.VkDescriptorDataEXT()
                data.pStorageBuffer = api.VkDescriptorAddressInfoEXT(address=made.address(buffer), range=WORDS * 4)
                made.write(memory, api.vkGetDescriptorEXT(made.handle, api.VkDescriptorGetInfoEXT(
                    type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, data=data), size.storageBufferDescriptorSize),
                    index * STRIDE)

            def dispatch(offset):
                def record(command_buffer):
                    api.vkCmdBindDescriptorBuffersEXT(command_buffer, 1, [api.VkDescriptorBufferBindingInfoEXT(
                        address=made.address(descriptors), usage=api.VK_BUFFER_USAGE_RESOURCE_DESCRIPTOR_BUFFER_BIT_EXT)])
                    api.vkCmdSetDescriptorBufferOffsets2EXT(command_buffer, api.VkSetDescriptorBufferOffsetsInfoEXT(
                        stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, layout=layout, firstSet=0, setCount=1,
                        pBufferIndices=[0], pOffsets=[offset]))
                    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                    api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8,
                                           struct.pack('<II', OFFSET, SCALE))
                    api.vkCmdDispatch(command_buffer, 1, 1, 1)

                made.run(record)

            (first, first_memory), (second, second_memory) = targets
            dispatch(0)
            assert made.read(first_memory, WORDS * 4) == filled()
            assert made.read(second_memory, WORDS * 4) == pattern
            made.write(first_memory, pattern)
            dispatch(STRIDE)
            assert made.read(first_memory, WORDS * 4) == pattern
            assert made.read(second_memory, WORDS * 4) == filled()
            silent(made)
        finally:
            made.close()


def binary_device(api):
    try:
        return Device(api, extensions=('VK_KHR_pipeline_binary', 'VK_KHR_maintenance5'), validation=False,
                      features=api.chain(api.VkPhysicalDevicePipelineBinaryFeaturesKHR(pipelineBinaries=True),
                                         api.VkPhysicalDeviceMaintenance5FeaturesKHR(maintenance5=True)))
    except api.VkErrorFeatureNotPresent:
        pytest.skip('no device offers pipeline binaries')


def dispatch_fill(made, api, pipeline, set_layout, layout):
    """The words ``fill.comp`` leaves in a buffer when ``pipeline`` runs over it."""
    buffer, memory = made.buffer(WORDS * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=bytes(WORDS * 4))
    pool = made.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
        made.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
            api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
    [descriptors] = api.vkAllocateDescriptorSets(made.handle, api.VkDescriptorSetAllocateInfo(
        descriptorPool=pool, pSetLayouts=[set_layout]))
    api.vkUpdateDescriptorSets(made.handle, 1, [api.VkWriteDescriptorSet(
        dstSet=descriptors, dstBinding=0, descriptorCount=1, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
        pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffer, offset=0, range=api.VK_WHOLE_SIZE)])], 0, None)

    def record(command_buffer):
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
        api.vkCmdBindDescriptorSets(
            command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
        api.vkCmdPushConstants(
            command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8, struct.pack('<II', OFFSET, SCALE))
        api.vkCmdDispatch(command_buffer, 1, 1, 1)

    made.run(record)
    return made.read(memory, WORDS * 4)


def create_binaries(made, api, create_info):
    """The binary handles vkCreatePipelineBinariesKHR makes for ``create_info``: it is asked how
    many there are, and then for that many."""
    count = api.vkCreatePipelineBinariesKHR(made.handle, create_info).pipelineBinaryCount
    handles = (ctypes.c_uint64 * count)()
    made_handles = api.vkCreatePipelineBinariesKHR(made.handle, create_info, None, api.VkPipelineBinaryHandlesInfoKHR(
        pipelineBinaryCount=count, pPipelineBinaries=handles))
    assert made_handles.pipelineBinaryCount == count
    return [api.VkPipelineBinaryKHR(handle) for handle in handles]


class TestPipelineBinariesKHR:
    def test_the_binaries_of_a_pipeline_are_read_out_and_make_a_pipeline_that_runs(self, api):
        """A pipeline made with the capture flag gives, through vkCreatePipelineBinariesKHR, the
        binaries of its code, each with a key that vkGetPipelineBinaryDataKHR returns beside
        its bytes.  vkGetPipelineKeyKHR gives the key of the pipeline's create info, a second
        vkCreatePipelineBinariesKHR from the keys and bytes makes binaries of the same keys, a
        pipeline made from those binaries fills a buffer as the first does,
        vkDestroyPipelineBinaryKHR destroys them and vkReleaseCapturedPipelineDataKHR releases
        what the capture held.  The device is made without the validation layer, which
        predates the extension and passes the driver the handles it wrapped."""
        made = binary_device(api)
        try:
            capture = api.VkPipelineCreateFlags2CreateInfo(flags=api.VK_PIPELINE_CREATE_2_CAPTURE_DATA_BIT_KHR)
            info, set_layout, layout = fill_pipeline(made, api, chain=capture)
            [original] = api.vkCreateComputePipelines(made.handle, 0, 1, [info])
            made.own(api.vkDestroyPipeline, original)
            assert api.vkGetPipelineKeyKHR(made.handle, api.VkPipelineCreateInfoKHR(pNext=info)).keySize > 0
            handles = create_binaries(made, api, api.VkPipelineBinaryCreateInfoKHR(pipeline=original))
            assert handles
            keys, blobs = [], []
            for handle in handles:
                key, blob = api.vkGetPipelineBinaryDataKHR(made.handle, api.VkPipelineBinaryDataInfoKHR(
                    pipelineBinary=handle))
                assert key.keySize > 0
                assert blob
                keys.append(key)
                blobs.append(ctypes.create_string_buffer(blob, len(blob)))
            assert api.vkReleaseCapturedPipelineDataKHR(
                made.handle, api.VkReleaseCapturedPipelineDataInfoKHR(pipeline=original)) == api.VK_SUCCESS
            for handle in handles:
                api.vkDestroyPipelineBinaryKHR(made.handle, handle)

            rebuilt = create_binaries(made, api, api.VkPipelineBinaryCreateInfoKHR(
                pKeysAndDataInfo=api.VkPipelineBinaryKeysAndDataKHR(
                    binaryCount=len(keys), pPipelineBinaryKeys=keys,
                    pPipelineBinaryData=[api.VkPipelineBinaryDataKHR(dataSize=len(blob.raw), pData=ctypes.addressof(blob))
                                         for blob in blobs])))
            assert len(rebuilt) == len(keys)
            for handle, key in zip(rebuilt, keys):
                found, _ = api.vkGetPipelineBinaryDataKHR(made.handle, api.VkPipelineBinaryDataInfoKHR(
                    pipelineBinary=handle))
                assert bytes(found.key[:found.keySize]) == bytes(key.key[:key.keySize])
            made_from, _, _ = fill_pipeline(made, api, chain=api.VkPipelineBinaryInfoKHR(
                binaryCount=len(rebuilt), pPipelineBinaries=rebuilt))
            [replayed] = api.vkCreateComputePipelines(made.handle, 0, 1, [made_from])
            made.own(api.vkDestroyPipeline, replayed)
            assert dispatch_fill(made, api, replayed, set_layout, layout) == filled()
            for handle in rebuilt:
                api.vkDestroyPipelineBinaryKHR(made.handle, handle)
            silent(made)
        finally:
            made.close()
