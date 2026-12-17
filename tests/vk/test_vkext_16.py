"""The buffer-marker, colour-write-enable, feedback-loop and conditional-rendering commands."""

import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def compute_setup(device, api):
    """fill.comp over one storage buffer of set 0, binding 0, and the layout of it."""
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(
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


def dispatched(device, api, record):
    """A command buffer with one dispatch of fill.comp into a storage buffer of 64 dwords,
    run through ``record(command_buffer, storage_buffer)`` before it."""
    set_layout, layout, pipeline = compute_setup(device, api)
    pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
        device.handle, api.VkDescriptorPoolCreateInfo(
            maxSets=1, pPoolSizes=[api.VkDescriptorPoolSize(
                type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
    [descriptor_set] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
        descriptorPool=pool, pSetLayouts=[set_layout]))
    storage, memory = device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                    data=struct.pack('<64I', *([0] * 64)))
    api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
        dstSet=descriptor_set, dstBinding=0, descriptorCount=1,
        descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
        pBufferInfo=[api.VkDescriptorBufferInfo(buffer=storage, offset=0,
                                                 range=api.VK_WHOLE_SIZE)])], 0, None)

    def run():
        def recorded(command_buffer):
            record(command_buffer, storage)
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
            api.vkCmdBindDescriptorSets(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout,
                                         0, 1, [descriptor_set], 0, None)
            api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                    0, 8, struct.pack('<II', 3, 5))
            api.vkCmdDispatch(command_buffer, 1, 1, 1)

        device.run(recorded)

    return run, memory


def graphics_setup(device, api, size, outputs=1, fragment='flat.frag', dynamic=()):
    """A graphics pipeline drawing a full-screen triangle over ``outputs`` colour
    attachments, with the fragment colour in a 16 byte push constant and the
    ``dynamic`` states left to the command buffer."""
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
            stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
    corners = struct.pack('<6f', -1.0, -1.0, 3.0, -1.0, -1.0, 3.0)
    vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
    [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        pNext=api.VkPipelineRenderingCreateInfo(
            colorAttachmentCount=outputs, pColorAttachmentFormats=[api.VK_FORMAT_R8G8B8A8_UNORM] * outputs),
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
        pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
            topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(
            pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)] * outputs),
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(pDynamicStates=list(dynamic)) if dynamic else None,
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout, vertices


def drawn(device, api, size, pipeline, layout, vertices, colour, attachments, clear, inside=None):
    """Draw one triangle into ``attachments`` (image views) cleared to ``clear``, with
    ``inside(command_buffer)`` recorded just after the pass begins, and read each of
    them back as bytes."""
    readbacks = [device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
                 for _ in attachments]

    def record(command_buffer):
        for image, _ in attachments:
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_GENERAL)
        api.vkCmdBeginRendering(command_buffer, api.VkRenderingInfo(
            renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
            layerCount=1, colorAttachmentCount=len(attachments),
            pColorAttachments=[api.VkRenderingAttachmentInfo(
                imageView=view, imageLayout=api.VK_IMAGE_LAYOUT_GENERAL,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                clearValue=api.VkClearValue(color=api.VkClearColorValue(float32=clear)))
                for image, view in attachments]))
        if inside is not None:
            inside(command_buffer)
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
        api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
        api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                0, 16, struct.pack('<4f', *colour))
        api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
        api.vkCmdEndRendering(command_buffer)
        for (image, _), (readback, _) in zip(attachments, readbacks):
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

    device.run(record)
    return [device.read(memory, size * size * 4) for _, memory in readbacks]


class TestCmdWriteBufferMarkerAMD:
    @pytest.fixture
    def device(self, api):
        # Mesa names the command only on a device that enables VK_KHR_synchronization2
        # by name, though Vulkan 1.3 has the feature in core.
        made = Device(api, extensions=('VK_AMD_buffer_marker', 'VK_KHR_synchronization2'))
        yield made
        made.close()

    def test_the_marker_lands_at_the_offset_of_the_buffer_it_names(self, device, api):
        """A dispatch of fill.comp into a storage buffer, with the marker written at
        byte 16 of a buffer of its own: after the run the marker buffer holds the
        marker where the command named and nothing else, and the storage buffer
        holds what the shader computed."""
        markers, marker_memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        marker = 0xDEADBEEF

        def record(command_buffer, storage):
            api.vkCmdWriteBufferMarkerAMD(command_buffer, api.VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,
                                           markers, 16, marker)

        run, memory = dispatched(device, api, record)
        run()
        assert device.read(marker_memory, 64) == struct.pack('<16I', *([0] * 4 + [marker] + [0] * 11))
        assert device.read(memory, 64 * 4) == struct.pack('<64I', *[5 * index + 3 for index in range(64)])
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdWriteBufferMarker2AMD:
    @pytest.fixture
    def device(self, api):
        # Mesa names the command only on a device that enables VK_KHR_synchronization2
        # by name, though Vulkan 1.3 has the feature in core.
        made = Device(api, extensions=('VK_AMD_buffer_marker', 'VK_KHR_synchronization2'))
        yield made
        made.close()

    def test_each_run_writes_its_own_marker_at_its_own_offset(self, device, api):
        """Two dispatches, each writing one marker at a different byte offset of one
        buffer: after the first run the buffer holds its marker at offset 0 and zeros
        elsewhere; after the second it holds both, each at its own offset, so the
        offset and the value both came from the command."""
        markers, memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def run(marker, offset):
            def record(command_buffer, storage):
                api.vkCmdWriteBufferMarker2AMD(command_buffer, api.VK_PIPELINE_STAGE_COMPUTE_SHADER_BIT,
                                               markers, offset, marker)

            dispatched(device, api, record)[0]()

        run(0x11223344, 0)
        assert device.read(memory, 64) == struct.pack('<II', 0x11223344, 0) + bytes(56)
        run(0x55667788, 32)
        assert device.read(memory, 64) == (struct.pack('<I', 0x11223344) + bytes(28)
                                           + struct.pack('<I', 0x55667788) + bytes(28))
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetColorWriteEnableEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api, extensions=('VK_EXT_color_write_enable',),
                      features=api.VkPhysicalDeviceColorWriteEnableFeaturesEXT(colorWriteEnable=1))
        yield made
        made.close()

    def test_the_disabled_attachment_keeps_what_the_load_left_in_it(self, device, api):
        """pair.frag writes red to output 0 and blue to output 1.  With both write
        enables set each attachment takes its colour; with the first one cleared the
        first attachment still holds the black the load op cleared it to."""
        size = 8
        red = b'\xff\x00\x00\xff' * (size * size)
        blue = b'\x00\x00\xff\xff' * (size * size)
        black = b'\x00\x00\x00\xff' * (size * size)
        images = [device.image(size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
                               | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT) for _ in range(2)]
        pipeline, layout, vertices = graphics_setup(
            device, api, size, outputs=2, fragment='pair.frag',
            dynamic=[api.VK_DYNAMIC_STATE_COLOR_WRITE_ENABLE_EXT])

        def render(enables):
            return drawn(device, api, size, pipeline, layout, vertices, (1.0, 0.0, 0.0, 1.0),
                        images, (0.0, 0.0, 0.0, 1.0),
                        inside=lambda command_buffer: api.vkCmdSetColorWriteEnableEXT(
                            command_buffer, 2, enables))

        assert render((ctypes.c_uint32 * 2)(1, 1)) == [red, blue]
        assert render((ctypes.c_uint32 * 2)(1, 0)) == [red, black]
        assert render((ctypes.c_uint32 * 2)(0, 1)) == [black, blue]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdBeginConditionalRenderingEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api, extensions=('VK_EXT_conditional_rendering',))
        yield made
        made.close()

    def test_the_draw_happens_only_while_the_predicate_buffer_holds_a_value(self, device, api):
        """A red triangle is drawn inside conditional rendering.  With the predicate
        buffer holding 0 the draw is skipped and the attachment keeps the black the
        load op left; with it holding 1 every pixel is red."""
        size = 8
        image, view = device.image(size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
                                   | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        predicate, predicate_memory = device.buffer(
            16, api.VK_BUFFER_USAGE_CONDITIONAL_RENDERING_BIT_EXT, data=struct.pack('<4I', *([0] * 4)))
        pipeline, layout, vertices = graphics_setup(device, api, size)
        readback, readback_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        info = api.VkConditionalRenderingBeginInfoEXT(buffer=predicate, offset=0, flags=0)

        def record(command_buffer):
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_GENERAL)
            api.vkCmdBeginConditionalRenderingEXT(command_buffer, info)
            api.vkCmdBeginRendering(command_buffer, api.VkRenderingInfo(
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                layerCount=1, colorAttachmentCount=1,
                pColorAttachments=[api.VkRenderingAttachmentInfo(
                    imageView=view, imageLayout=api.VK_IMAGE_LAYOUT_GENERAL,
                    loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                    clearValue=api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0))))]))
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                    0, 16, struct.pack('<4f', 1.0, 0.0, 0.0, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRendering(command_buffer)
            api.vkCmdEndConditionalRenderingEXT(command_buffer)
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        assert device.read(readback_memory, size * size * 4) == b'\x00\x00\x00\xff' * (size * size)
        device.write(predicate_memory, struct.pack('<I', 1))
        device.run(record)
        assert device.read(readback_memory, size * size * 4) == b'\xff\x00\x00\xff' * (size * size)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetAttachmentFeedbackLoopEnableEXT:
    @pytest.fixture
    def device(self, api):
        # VK_EXT_attachment_feedback_loop_dynamic_state needs VK_EXT_attachment_feedback_loop_layout
        # beside it, and the two features of both enabled.
        made = Device(
            api,
            extensions=('VK_EXT_attachment_feedback_loop_dynamic_state',
                       'VK_EXT_attachment_feedback_loop_layout'),
            features=api.VkPhysicalDeviceAttachmentFeedbackLoopDynamicStateFeaturesEXT(
                attachmentFeedbackLoopDynamicState=1,
                pNext=api.VkPhysicalDeviceAttachmentFeedbackLoopLayoutFeaturesEXT(
                    attachmentFeedbackLoopLayout=1)))
        yield made
        made.close()

    def test_the_pass_with_the_feedback_loop_enabled_still_draws_its_colour(self, device, api):
        """The feedback loop is enabled for the colour aspect inside the pass; the
        triangle still covers every pixel with the red the fragment shader wrote, and
        the layer reports nothing about the enable or about the pass."""
        size = 8
        image, view = device.image(size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
                                   | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        pipeline, layout, vertices = graphics_setup(device, api, size)
        drawn_bytes = drawn(
            device, api, size, pipeline, layout, vertices, (1.0, 0.0, 0.0, 1.0), [(image, view)],
            (0.0, 0.0, 0.0, 1.0),
            inside=lambda command_buffer: api.vkCmdSetAttachmentFeedbackLoopEnableEXT(
                command_buffer, api.VK_IMAGE_ASPECT_COLOR_BIT))
        assert drawn_bytes == [b'\xff\x00\x00\xff' * (size * size)]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)