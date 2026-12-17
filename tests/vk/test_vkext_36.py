"""vkGetPipelineExecutableInternalRepresentationsKHR of VK_KHR_pipeline_executable_properties:
the intermediate forms a driver keeps of a compiled pipeline."""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


class TestPipelineExecutableInternalRepresentationsKHR:
    def test_a_pipeline_made_to_keep_them_lists_each_form_and_writes_its_text(self, api):
        """A compute pipeline made with VK_PIPELINE_CREATE_CAPTURE_INTERNAL_REPRESENTATIONS_BIT_KHR
        lists, for its executable, the sizes of its internal representations; asked again with a
        buffer of that size for each, the call writes the same names and the text of each
        form."""
        features = api.VkPhysicalDevicePipelineExecutablePropertiesFeaturesKHR(pipelineExecutableInfo=True)
        made = Device(api, extensions=('VK_KHR_pipeline_executable_properties',), features=features)
        try:
            set_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
                made.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[api.VkDescriptorSetLayoutBinding(
                    binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
            layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
                made.handle, api.VkPipelineLayoutCreateInfo(pSetLayouts=[set_layout], pPushConstantRanges=[
                    api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, offset=0, size=8)])))
            [pipeline] = api.vkCreateComputePipelines(made.handle, 0, 1, [api.VkComputePipelineCreateInfo(
                flags=api.VK_PIPELINE_CREATE_CAPTURE_INTERNAL_REPRESENTATIONS_BIT_KHR,
                stage=made.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
            made.own(api.vkDestroyPipeline, pipeline)
            executables = api.vkGetPipelineExecutablePropertiesKHR(made.handle, api.VkPipelineInfoKHR(pipeline=pipeline))
            assert executables
            for index in range(len(executables)):
                info = api.VkPipelineExecutableInfoKHR(pipeline=pipeline, executableIndex=index)
                sizes = api.vkGetPipelineExecutableInternalRepresentationsKHR(made.handle, info)
                assert sizes
                assert all(each.dataSize > 0 for each in sizes)
                buffers = [ctypes.create_string_buffer(each.dataSize) for each in sizes]
                for each, buffer in zip(sizes, buffers):
                    each.pData = ctypes.addressof(buffer)
                count = ctypes.c_uint32(len(sizes))
                written = (type(sizes[0]) * len(sizes))(*sizes)
                assert api.vkGetPipelineExecutableInternalRepresentationsKHR(
                    made.handle, info, ctypes.byref(count), written) in (api.VK_SUCCESS, api.VK_INCOMPLETE)
                assert count.value == len(sizes)
                for first, again, buffer in zip(sizes, written, buffers):
                    assert bytes(again.name) == bytes(first.name)
                    assert again.name[0]
                    if again.isText:
                        assert buffer.raw.rstrip(b'\0').decode('utf-8').strip(), 'a text form holds no text'
                    else:
                        assert any(buffer.raw)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()
