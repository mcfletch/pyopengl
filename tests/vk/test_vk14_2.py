"""The Vulkan 1.4 command-buffer state and structured-record commands."""

import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, feature_device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = Device(api, version=api.VK_API_VERSION_1_4)
    yield made
    made.close()


def compute_setup(device, api):
    """The fill.comp pipeline over one push-descriptor set layout, and the layout
    itself.  fill.comp writes values[i] = i * scale + offset, where offset and
    scale are the push constants, into the storage buffer of set 0, binding 0."""
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(
            flags=api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_PUSH_DESCRIPTOR_BIT, pBindings=[
                api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                                                descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(
            pSetLayouts=[set_layout],
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
        stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
    device.own(api.vkDestroyPipeline, pipeline)
    return set_layout, layout, pipeline


def push_template(device, api, set_layout, layout):
    """A descriptor update template for the one storage-buffer descriptor of set 0,
    binding 0; the data it consumes is one VkDescriptorBufferInfo."""
    return device.own(api.vkDestroyDescriptorUpdateTemplate, api.vkCreateDescriptorUpdateTemplate(
        device.handle, api.VkDescriptorUpdateTemplateCreateInfo(
            templateType=api.VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_PUSH_DESCRIPTORS,
            descriptorSetLayout=set_layout,
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_COMPUTE,
            pipelineLayout=layout,
            descriptorUpdateEntryCount=1,
            pDescriptorUpdateEntries=[api.VkDescriptorUpdateTemplateEntry(
                dstBinding=0, dstArrayElement=0, descriptorCount=1,
                descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                offset=0, stride=ctypes.sizeof(api.VkDescriptorBufferInfo))],
        )))


def filled(offset, scale, count=64):
    """The bytes fill.comp leaves in a buffer of ``count`` dwords: value i * scale + offset."""
    return struct.pack('<%dI' % count, *[scale * index + offset for index in range(count)])


def two_buffers(device, api, fills):
    """One host-visible storage buffer per fill value, preloaded with it."""
    return [device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                          data=struct.pack('<64I', *([fill] * 64)))
            for fill in fills]


def dynamic_pipeline(device, api, size, topology, outputs=1, fragment='flat.frag', chained=(),
                     rasterization=None, dynamic=()):
    """A graphics pipeline for dynamic rendering over ``outputs`` colour attachments.

    Positions come from binding 0 and the colour from the fragment push constants.
    ``chained`` structures follow the pipeline's VkPipelineRenderingCreateInfo, and
    ``rasterization`` is chained to its rasterisation state.
    """
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
            stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
    rendering = api.VkPipelineRenderingCreateInfo(
        colorAttachmentCount=outputs, pColorAttachmentFormats=[api.VK_FORMAT_R8G8B8A8_UNORM] * outputs)
    [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        pNext=api.chain(rendering, *chained),
        layout=layout,
        pStages=[
            device.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
            device.stage(fragment, api.VK_SHADER_STAGE_FRAGMENT_BIT),
        ],
        pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(
            pVertexBindingDescriptions=[api.VkVertexInputBindingDescription(
                binding=0, stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
            pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                binding=0, location=0, format=api.VK_FORMAT_R32G32_SFLOAT, offset=0)]),
        pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(topology=topology),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
            pNext=rasterization, lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(
            pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)] * outputs),
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(pDynamicStates=list(dynamic)) if dynamic else None,
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


def rendering_info(device, api, size, attachments, clear_colours):
    """The VkRenderingInfo of a pass over one attachment per ``(view, colour)``
    pair, each cleared to its colour."""
    infos = [api.VkRenderingAttachmentInfo(
        imageView=view, imageLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
        clearValue=api.VkClearValue(color=api.VkClearColorValue(float32=colour)))
        for view, colour in zip(attachments, clear_colours)]
    return api.VkRenderingInfo(
        renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
        layerCount=1, colorAttachmentCount=len(infos), pColorAttachments=infos)


class TestCmdPushDescriptorSetWithTemplate:
    def test_the_template_pushes_the_descriptor_the_data_names(self, device, api):
        """Two dispatches push a descriptor set through one descriptor update
        template; each run's pData names a different storage buffer, and after each
        run that buffer holds the values the shader computed while the other still
        holds what the host put into it."""
        set_layout, layout, pipeline = compute_setup(device, api)
        template = push_template(device, api, set_layout, layout)
        buffers = two_buffers(device, api, (0x11111111, 0x22222222))
        pushed = []

        def run(offset, scale, data):
            pushed.append(data)

            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdPushDescriptorSetWithTemplate(command_buffer, template, layout, 0,
                                                        ctypes.addressof(data))
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        run(7, 2, api.VkDescriptorBufferInfo(buffer=buffers[1][0], offset=0,
                                              range=api.VK_WHOLE_SIZE))
        assert device.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x11111111] * 64))
        run(100, 3, api.VkDescriptorBufferInfo(buffer=buffers[0][0], offset=0,
                                               range=api.VK_WHOLE_SIZE))
        assert device.read(buffers[0][1], 64 * 4) == filled(100, 3)
        assert device.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdPushDescriptorSetWithTemplate2:
    def test_the_structure_carries_the_same_descriptor(self, device, api):
        """The same two dispatches as for vkCmdPushDescriptorSetWithTemplate, but
        the template, the layout, the set and the data travel in one
        VkPushDescriptorSetWithTemplateInfo; each run's buffer holds the computed
        values of that run and the other keeps its own."""
        set_layout, layout, pipeline = compute_setup(device, api)
        template = push_template(device, api, set_layout, layout)
        buffers = two_buffers(device, api, (0x33333333, 0x44444444))
        pushed = []

        def run(offset, scale, data):
            pushed.append(data)

            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdPushDescriptorSetWithTemplate2(command_buffer, api.VkPushDescriptorSetWithTemplateInfo(
                    descriptorUpdateTemplate=template, layout=layout, set=0,
                    pData=ctypes.addressof(data)))
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        run(11, 5, api.VkDescriptorBufferInfo(buffer=buffers[1][0], offset=0,
                                               range=api.VK_WHOLE_SIZE))
        assert device.read(buffers[1][1], 64 * 4) == filled(11, 5)
        assert device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x33333333] * 64))
        run(2, 9, api.VkDescriptorBufferInfo(buffer=buffers[0][0], offset=0,
                                             range=api.VK_WHOLE_SIZE))
        assert device.read(buffers[0][1], 64 * 4) == filled(2, 9)
        assert device.read(buffers[1][1], 64 * 4) == filled(11, 5)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetLineStipple:
    @pytest.fixture(params=[
        ('stippledRectangularLines', 'VK_LINE_RASTERIZATION_MODE_RECTANGULAR'),
        ('stippledBresenhamLines', 'VK_LINE_RASTERIZATION_MODE_BRESENHAM'),
    ], ids=['rectangular', 'bresenham'])
    def device(self, request, api):
        feature, mode = request.param
        made = feature_device(api, **{feature: True})
        made.line_mode = getattr(api, mode)
        yield made
        made.close()

    def test_the_pattern_and_factor_choose_which_fragments_of_the_line_are_drawn(self, device, api):
        """A horizontal line across the framebuffer is drawn with a stipple that is
        always on, and with the low byte of the pattern set at a factor of 1 and of 2.
        The stippled draws leave part of the line, and the factor changes which part."""
        size = 64
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        stipple = api.VkPipelineRasterizationLineStateCreateInfo(
            lineRasterizationMode=device.line_mode, stippledLineEnable=1)
        pipeline, layout = dynamic_pipeline(
            device, api, size, api.VK_PRIMITIVE_TOPOLOGY_LINE_LIST, rasterization=stipple,
            dynamic=[api.VK_DYNAMIC_STATE_LINE_STIPPLE])
        line = struct.pack('<4f', -1.0, -0.9, 1.0, -0.9)
        vertices, _ = device.buffer(len(line), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=line)

        def drawn(factor, pattern):
            def record(command_buffer):
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_GENERAL)
                api.vkCmdBeginRendering(command_buffer, rendering_info(
                    device, api, size, (view,), ((0.0, 0.0, 0.0, 0.0),)))
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdSetLineStipple(command_buffer, factor, pattern)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                        0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDraw(command_buffer, 2, 1, 0, 0)
                api.vkCmdEndRendering(command_buffer)
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            data = device.read(memory, size * size * 4)
            return {index for index in range(size * size)
                    if data[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}

        every = drawn(1, 0xFFFF)
        short = drawn(1, 0x00FF)
        long = drawn(2, 0x00FF)
        assert len(every) >= size - 2
        assert 0 < len(short) < len(every)
        assert short <= every
        assert 0 < len(long) < len(every)
        assert short != long
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetRenderingAttachmentLocations:
    @pytest.fixture
    def device(self, api):
        made = feature_device(api, dynamicRenderingLocalRead=True)
        yield made
        made.close()

    def test_the_locations_decide_which_shader_output_each_attachment_receives(self, device, api):
        """The fragment shader writes red to output 0 and blue to output 1. The pipeline
        and the command buffer both say attachment 0 reads output 1 and attachment 1
        reads output 0, so the first image ends blue and the second red. With the
        default locations it is the other way round."""
        size = 8
        red = b'\xff\x00\x00\xff' * (size * size)
        blue = b'\x00\x00\xff\xff' * (size * size)
        images = [device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
            for _ in range(2)]
        readbacks = [device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
                     for _ in range(2)]
        corners = struct.pack('<6f', -1.0, -1.0, 3.0, -1.0, -1.0, 3.0)
        vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        exchanged = (ctypes.c_uint32 * 2)(1, 0)
        location_info = api.VkRenderingAttachmentLocationInfo(
            colorAttachmentCount=2, pColorAttachmentLocations=exchanged)
        default = dynamic_pipeline(device, api, size, api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST,
                                   outputs=2, fragment='pair.frag')
        remapped = dynamic_pipeline(device, api, size, api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST,
                                    outputs=2, fragment='pair.frag', chained=[location_info])

        def drawn(pipeline, layout, set_locations):
            def record(command_buffer):
                for image, _ in images:
                    device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                      api.VK_IMAGE_LAYOUT_GENERAL)
                api.vkCmdBeginRendering(command_buffer, rendering_info(
                    device, api, size, [view for _, view in images],
                    ((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0, 1.0))))
                if set_locations:
                    api.vkCmdSetRenderingAttachmentLocations(command_buffer, location_info)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                        0, 16, struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRendering(command_buffer)
                for (image, _), (readback, _) in zip(images, readbacks):
                    device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                      api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                    device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return [device.read(memory, size * size * 4) for _, memory in readbacks]

        assert drawn(*default, set_locations=False) == [red, blue]
        assert drawn(*remapped, set_locations=True) == [blue, red]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetRenderingInputAttachmentIndices:
    @pytest.fixture
    def device(self, api):
        made = feature_device(api, dynamicRenderingLocalRead=True)
        yield made
        made.close()

    def test_the_command_is_accepted_beside_a_pipeline_that_names_the_same_indices(self, device, api):
        """The pipeline and the command buffer both give the two attachments no input
        attachment index, and the pass still draws its two outputs. No shader reads an
        input attachment here, so this checks that the structure is passed and that
        drawing with it does not change the result."""
        size = 8
        images = [device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
            for _ in range(2)]
        readbacks = [device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
                     for _ in range(2)]
        corners = struct.pack('<6f', -1.0, -1.0, 3.0, -1.0, -1.0, 3.0)
        vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        unused = (ctypes.c_uint32 * 2)(api.VK_ATTACHMENT_UNUSED, api.VK_ATTACHMENT_UNUSED)
        index_info = api.VkRenderingInputAttachmentIndexInfo(
            colorAttachmentCount=2, pColorAttachmentInputIndices=unused)
        pipeline, layout = dynamic_pipeline(
            device, api, size, api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST, outputs=2,
            fragment='pair.frag', chained=[index_info])

        def record(command_buffer):
            for image, _ in images:
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_GENERAL)
            api.vkCmdBeginRendering(command_buffer, rendering_info(
                device, api, size, [view for _, view in images],
                ((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0, 1.0))))
            api.vkCmdSetRenderingInputAttachmentIndices(command_buffer, index_info)
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                    0, 16, struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRendering(command_buffer)
            for (image, _), (readback, _) in zip(images, readbacks):
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        assert [device.read(memory, size * size * 4) for _, memory in readbacks] == [
            b'\xff\x00\x00\xff' * (size * size), b'\x00\x00\xff\xff' * (size * size)]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
