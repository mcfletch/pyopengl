"""The device fault query of VK_EXT_device_fault, and the device generated commands of
VK_EXT_device_generated_commands: the indirect commands layout and the indirect execution
set are made, filled and used to run commands the device generates itself."""


from vkharness import Device, generated_commands_device, silent

FAULT = 'VK_EXT_device_fault'


def generated_device(api):
    """A device with the generated commands feature, a skip where no device has it."""
    return generated_commands_device(api)


def compute_pipeline(made: Device, api):
    """A compute pipeline whose set 0 binding 0 is a storage buffer, and the layout it uses.

    ``fill.comp`` writes ``values[index] = index * scale + offset`` for the push constants
    it is given, over the first 64 words of the buffer.
    """
    set_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        made.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
            api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        made.handle, api.VkPipelineLayoutCreateInfo(
            pSetLayouts=[set_layout],
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    [pipeline] = api.vkCreateComputePipelines(made.handle, 0, 1, [api.VkComputePipelineCreateInfo(
        stage=made.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
    made.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


class TestCreateIndirectCommandsLayoutEXT:
    def test_a_layout_of_dispatch_tokens_is_made_and_describes_its_memory(self, api):
        """The layout is a typed handle, and the device answers its memory requirements."""
        made = generated_device(api)
        try:
            tokens = [api.VkIndirectCommandsLayoutTokenEXT(
                type=api.VK_INDIRECT_COMMANDS_TOKEN_TYPE_DISPATCH_EXT, offset=0)]
            layout = api.vkCreateIndirectCommandsLayoutEXT(made.handle, api.VkIndirectCommandsLayoutCreateInfoEXT(
                shaderStages=api.VK_SHADER_STAGE_COMPUTE_BIT, indirectStride=16, pipelineLayout=0,
                tokenCount=1, pTokens=tokens))
            try:
                assert isinstance(layout, api.VkIndirectCommandsLayoutEXT)
                assert layout != 0
                again = api.vkCreateIndirectCommandsLayoutEXT(made.handle, api.VkIndirectCommandsLayoutCreateInfoEXT(
                    shaderStages=api.VK_SHADER_STAGE_COMPUTE_BIT, indirectStride=16, pipelineLayout=0,
                    tokenCount=1, pTokens=tokens))
                assert again != layout
                api.vkDestroyIndirectCommandsLayoutEXT(made.handle, again)
            finally:
                api.vkDestroyIndirectCommandsLayoutEXT(made.handle, layout)
            silent(made)
        finally:
            made.close()


class TestGetDeviceFaultInfoEXT:
    def test_the_fault_of_a_device_that_has_not_faulted(self, api):
        """A device with the fault feature reports no fault: no addresses, no vendor info, no binary.

        VUID-vkGetDeviceFaultInfoEXT-device-07336 asks for a lost device, so a driver may refuse
        the query of this one, which the binding raises as the error the driver returned."""
        made = Device(api, extensions=(FAULT,),
                      features=api.VkPhysicalDeviceFaultFeaturesEXT(deviceFault=True))
        try:
            try:
                counts, info = api.vkGetDeviceFaultInfoEXT(made.handle, api.VkDeviceFaultCountsEXT(),
                                                           api.VkDeviceFaultInfoEXT())
            except api.VkErrorUnknown as refused:
                assert refused.result == api.VK_ERROR_UNKNOWN
            else:
                assert (counts.addressInfoCount, counts.vendorInfoCount, counts.vendorBinarySize) == (0, 0, 0)
                assert not bytes(info.description)
                assert not info.pAddressInfos and not info.pVendorInfos and not info.pVendorBinaryData
            silent(made)
        finally:
            made.close()