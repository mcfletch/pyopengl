"""The KHR and EXT aliases of the push-descriptor, line-stipple and dynamic-rendering commands."""

import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def compute_setup(device, api, push):
    """The fill.comp pipeline over one push-descriptor set layout, and the layout
    itself.  fill.comp writes values[i] = i * scale + offset, where offset and
    scale are the push constants, into the storage buffer of set 0, binding 0."""
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(
            flags=api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_PUSH_DESCRIPTOR_BIT if push else 0,
            pBindings=[api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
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


def filled(offset, scale, count=64):
    """The bytes fill.comp leaves in a buffer of ``count`` dwords: value i * scale + offset."""
    return struct.pack('<%dI' % count, *[scale * index + offset for index in range(count)])


def storage_write(api, buffer):
    """One write of a whole storage buffer into binding 0."""
    return api.VkWriteDescriptorSet(
        dstSet=0, dstBinding=0, descriptorCount=1,
        descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
        pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffer, offset=0,
                                                range=api.VK_WHOLE_SIZE)])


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


class TestCmdPushDescriptorSet2KHR:
    @pytest.fixture
    def device(self, api):
        # The push-descriptor set layout the command needs is made with
        # VK_DESCRIPTOR_SET_LAYOUT_CREATE_PUSH_DESCRIPTOR_BIT, which the
        # validation layer only accepts with VK_KHR_push_descriptor enabled.
        made = Device(api, extensions=('VK_KHR_maintenance6', 'VK_KHR_push_descriptor'))
        yield made
        made.close()

    def test_each_run_writes_through_the_buffer_its_pushed_set_names(self, device, api):
        """Two dispatches; each records its own vkCmdPushDescriptorSet2KHR naming a
        different storage buffer.  After each run the named buffer holds the values
        the shader computed and the other still holds what the host put into it."""
        set_layout, layout, pipeline = compute_setup(device, api, True)
        buffers = []
        for fill in (0x33333333, 0x44444444):
            buffer, memory = device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                          data=struct.pack('<64I', *([fill] * 64)))
            buffers.append((buffer, memory))

        def pushed(write, offset, scale):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdPushDescriptorSet2KHR(command_buffer, api.VkPushDescriptorSetInfo(
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, layout=layout, set=0,
                    descriptorWriteCount=1, pDescriptorWrites=[write]))
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        pushed(storage_write(api, buffers[1][0]), 11, 5)
        assert device.read(buffers[1][1], 64 * 4) == filled(11, 5)
        assert device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x33333333] * 64))
        pushed(storage_write(api, buffers[0][0]), 2, 9)
        assert device.read(buffers[0][1], 64 * 4) == filled(2, 9)
        assert device.read(buffers[1][1], 64 * 4) == filled(11, 5)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdPushDescriptorSetKHR:
    @pytest.fixture
    def device(self, api):
        made = Device(api, extensions=('VK_KHR_push_descriptor',))
        yield made
        made.close()

    def test_each_run_writes_through_the_buffer_its_pushed_set_names(self, device, api):
        """Two dispatches; each records its own vkCmdPushDescriptorSetKHR naming a
        different storage buffer.  After each run the named buffer holds the values
        the shader computed and the other still holds what the host put into it."""
        set_layout, layout, pipeline = compute_setup(device, api, True)
        buffers = []
        for fill in (0x55555555, 0x66666666):
            buffer, memory = device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                          data=struct.pack('<64I', *([fill] * 64)))
            buffers.append((buffer, memory))

        def pushed(write, offset, scale):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdPushDescriptorSetKHR(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE,
                                              layout, 0, 1, [write])
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        pushed(storage_write(api, buffers[1][0]), 7, 2)
        assert device.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x55555555] * 64))
        pushed(storage_write(api, buffers[0][0]), 100, 3)
        assert device.read(buffers[0][1], 64 * 4) == filled(100, 3)
        assert device.read(buffers[1][1], 64 * 4) == filled(7, 2)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetLineStippleEXT:
    @pytest.fixture(params=[
        ('rectangularLines', 'stippledRectangularLines', 'VK_LINE_RASTERIZATION_MODE_RECTANGULAR'),
        ('bresenhamLines', 'stippledBresenhamLines', 'VK_LINE_RASTERIZATION_MODE_BRESENHAM'),
    ], ids=['rectangular', 'bresenham'])
    def device(self, request, api):
        # The extension makes the commands available; the pipeline state names a line mode,
        # which needs the feature of that mode and the feature of its stipple.
        lines, stippled, mode = request.param
        try:
            made = Device(api, extensions=('VK_EXT_line_rasterization',),
                          features=api.VkPhysicalDeviceLineRasterizationFeaturesEXT(**{lines: 1, stippled: 1}))
        except api.VkErrorFeatureNotPresent:
            pytest.skip('no device offers %s' % stippled)
        made.line_mode = getattr(api, mode)
        yield made
        made.close()

    def test_the_pattern_and_factor_choose_which_fragments_of_the_line_are_drawn(self, device, api):
        """A horizontal line across the framebuffer is drawn with a stipple that is
        always on, and with the low byte of the pattern set at a factor of 1 and of
        2, through vkCmdSetLineStippleEXT.  The stippled draws leave part of the
        line, and the factor changes which part."""
        size = 64
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        stipple = api.VkPipelineRasterizationLineStateCreateInfo(
            lineRasterizationMode=device.line_mode, stippledLineEnable=1,
            lineStippleFactor=1, lineStipplePattern=0xFFFF)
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
                api.vkCmdSetLineStippleEXT(command_buffer, factor, pattern)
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


class TestCmdBeginRenderingKHR:
    @pytest.fixture
    def device(self, api):
        made = Device(api, extensions=('VK_KHR_dynamic_rendering',))
        yield made
        made.close()

    def test_the_pass_the_structure_describes_reaches_the_image(self, device, api):
        """A triangle drawn into the half of the framebuffer below the main
        diagonal, the pass begun with vkCmdBeginRenderingKHR and the attachment
        cleared to black.  The pixels the triangle covers are white; the rest stay
        the colour of the clear."""
        size = 64
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pipeline, layout = dynamic_pipeline(
            device, api, size, api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST)
        corners = struct.pack('<6f', -1.0, -1.0, 1.0, -1.0, -1.0, 1.0)
        vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)

        def record(command_buffer):
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_GENERAL)
            api.vkCmdBeginRenderingKHR(command_buffer, rendering_info(
                device, api, size, (view,), ((0.0, 0.0, 0.0, 0.0),)))
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                    0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRendering(command_buffer)
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        data = device.read(memory, size * size * 4)
        covered = {index for index in range(size * size)
                   if data[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}
        assert 0 < len(covered) < size * size
        assert all(data[index * 4:index * 4 + 4] in (b'\xff\xff\xff\xff', b'\x00\x00\x00\x00')
                   for index in range(size * size))
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdEndRenderingKHR:
    @pytest.fixture
    def device(self, api):
        made = Device(api, extensions=('VK_KHR_dynamic_rendering',))
        yield made
        made.close()

    def test_the_pass_ended_by_the_alias_stores_what_was_drawn(self, device, api):
        """The same triangle as for vkCmdBeginRenderingKHR, but the pass is begun
        with the core vkCmdBeginRendering and ended with vkCmdEndRenderingKHR.
        The pixels the triangle covers are white; the rest stay the colour of the
        clear, so the end of the pass really did store the render area."""
        size = 64
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pipeline, layout = dynamic_pipeline(
            device, api, size, api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST)
        corners = struct.pack('<6f', -1.0, -1.0, 1.0, -1.0, -1.0, 1.0)
        vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)

        def record(command_buffer):
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_GENERAL)
            api.vkCmdBeginRendering(command_buffer, rendering_info(
                device, api, size, (view,), ((0.0, 0.0, 0.0, 0.0),)))
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                    0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRenderingKHR(command_buffer)
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        data = device.read(memory, size * size * 4)
        covered = {index for index in range(size * size)
                   if data[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}
        assert 0 < len(covered) < size * size
        assert all(data[index * 4:index * 4 + 4] in (b'\xff\xff\xff\xff', b'\x00\x00\x00\x00')
                   for index in range(size * size))
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetRenderingAttachmentLocationsKHR:
    @pytest.fixture
    def device(self, api):
        try:
            # Vulkan 1.4 names the feature in its own structure and the extension is
            # enabled for the KHR command name; the validation layer of this machine
            # predates the KHR promotion, so the harness leaves it out at 1.4.
            made = Device(api, version=api.VK_API_VERSION_1_4,
                          extensions=('VK_KHR_dynamic_rendering_local_read',),
                          vulkan14={'dynamicRenderingLocalRead': True})
        except api.VkErrorFeatureNotPresent:
            pytest.skip('no device offers dynamicRenderingLocalRead')
        yield made
        made.close()

    def test_the_command_buffer_locations_exchange_the_two_outputs(self, device, api):
        """pair.frag writes red to output 0 and blue to output 1.  With the default
        locations the first image is red and the second blue.  A pipeline made with
        locations 1 and 0, drawn after vkCmdSetRenderingAttachmentLocationsKHR names
        the same 1 and 0, gives the first image blue and the second red."""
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
                    api.vkCmdSetRenderingAttachmentLocationsKHR(command_buffer, location_info)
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