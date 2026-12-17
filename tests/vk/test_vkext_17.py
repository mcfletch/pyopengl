"""vkCmdEndConditionalRenderingEXT and the VK_EXT_debug_report / label commands."""

import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def _c_str(value):
    """The bytes behind a C string argument of any shape PyOpenGL delivers."""
    if value is None:
        return b''
    if isinstance(value, bytes):
        return value
    if isinstance(value, ctypes.c_char_p):
        return value.value or b''
    if isinstance(value, int):
        return ctypes.c_char_p(value).value or b''
    return bytes(value)


class TestCmdEndConditionalRenderingEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api, extensions=('VK_EXT_conditional_rendering',))
        yield made
        made.close()

    def test_the_region_ends_where_the_command_says_and_later_draws_are_unconditional(self, device, api):
        """A red triangle is drawn inside conditional rendering and the conditional
        rendering ends there: with the predicate buffer holding 0 the draw inside the
        region is skipped and the attachment keeps the black the load op left; with it
        holding 1 every pixel is red.  The same recording runs twice, so the end of the
        region leaves the state usable for the next run."""
        size = 8
        image, view = device.image(size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
                                   | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        predicate, predicate_memory = device.buffer(
            16, api.VK_BUFFER_USAGE_CONDITIONAL_RENDERING_BIT_EXT, data=struct.pack('<4I', *([0] * 4)))
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
        corners = struct.pack('<6f', -1.0, -1.0, 3.0, -1.0, -1.0, 3.0)
        vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
            pNext=api.VkPipelineRenderingCreateInfo(
                colorAttachmentCount=1, pColorAttachmentFormats=[api.VK_FORMAT_R8G8B8A8_UNORM]),
            layout=layout,
            pStages=[
                device.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
                device.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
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
                pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        )])
        device.own(api.vkDestroyPipeline, pipeline)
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


class DebugReportBase:
    """The VK_EXT_debug_report commands: one instance with the extension.  The
    create-info structs are kept alive beside their callbacks: the C function
    trampoline PyOpenGL makes for the callback belongs to the struct, and when
    the struct is collected the driver is left calling freed memory."""

    @pytest.fixture
    def device(self, api):
        made = Device(api, instance_extensions=('VK_EXT_debug_report',))
        yield made
        made.close()

    @pytest.fixture
    def instance(self, device):
        return device.instance

    @pytest.fixture
    def records(self):
        """The list the report callback appends each argument tuple to."""
        return []

    @pytest.fixture
    def callback(self, api, instance, records):
        def pfnCallback(severity, objtype, obj, location, code, prefix, message, user_data):
            records.append((severity, objtype, obj, location, code,
                            _c_str(prefix), _c_str(message), user_data))
            return 0

        info = api.VkDebugReportCallbackCreateInfoEXT(
            flags=api.VK_DEBUG_REPORT_ERROR_BIT_EXT | api.VK_DEBUG_REPORT_WARNING_BIT_EXT,
            pfnCallback=pfnCallback,
        )
        made = api.vkCreateDebugReportCallbackEXT(instance, info)
        yield made, info
        api.vkDestroyDebugReportCallbackEXT(instance, made)


class TestCreateDebugReportCallbackEXT(DebugReportBase):
    def test_the_callback_made_is_the_one_the_instance_calls(self, api, instance, callback, records):
        """A callback is made and is a typed, non-zero handle; a message injected with
        vkDebugReportMessageEXT reaches that callback with the layer prefix, the message
        text and the code the commands were given."""
        made, _info = callback
        assert isinstance(made, api.VkDebugReportCallbackEXT)
        assert made != 0
        api.vkDebugReportMessageEXT(
            instance, api.VK_DEBUG_REPORT_ERROR_BIT_EXT,
            api.VK_DEBUG_REPORT_OBJECT_TYPE_INSTANCE_EXT, 0, 0, 1234,
            b'PyOpenGL tests', b'hello from the test')
        assert records, 'the callback was never called'
        assert all(entry[:7] == (api.VK_DEBUG_REPORT_ERROR_BIT_EXT,
                                 api.VK_DEBUG_REPORT_OBJECT_TYPE_INSTANCE_EXT, 0, 0, 1234,
                                 b'PyOpenGL tests', b'hello from the test') for entry in records)


class TestDebugReportMessageEXT(DebugReportBase):
    def test_the_messages_arrive_at_the_callbacks_with_the_arguments_given(self, api, instance, records, callback):
        """Three messages injected with different codes, object types and texts all
        reach the callback on this instance with the arguments the commands were
        given, and the object and code of each arrive as they were sent."""
        for code, text in [(1, b'first'), (2, b'second'), (3, b'third')]:
            api.vkDebugReportMessageEXT(
                instance, api.VK_DEBUG_REPORT_WARNING_BIT_EXT,
                api.VK_DEBUG_REPORT_OBJECT_TYPE_DEVICE_EXT, 42, 0, code * 100,
                b'layer', text)
        assert records, 'the callback was never called'
        assert {entry[4] for entry in records} == {100, 200, 300}
        assert {entry[6] for entry in records} == {b'first', b'second', b'third'}
        assert {entry[1] for entry in records} == {api.VK_DEBUG_REPORT_OBJECT_TYPE_DEVICE_EXT}
        assert {entry[2] for entry in records} == {42}
        assert {entry[0] for entry in records} == {api.VK_DEBUG_REPORT_WARNING_BIT_EXT}


class TestDestroyDebugReportCallbackEXT(DebugReportBase):
    def test_the_destroyed_callback_is_not_called_again(self, api, instance, records):
        """A message reaches a live callback; after the callback is destroyed the same
        message no longer arrives."""
        def pfnCallback(severity, objtype, obj, location, code, prefix, message, user_data):
            records.append((severity, objtype, obj, location, code,
                            _c_str(prefix), _c_str(message), user_data))
            return 0

        info = api.VkDebugReportCallbackCreateInfoEXT(
            flags=api.VK_DEBUG_REPORT_ERROR_BIT_EXT, pfnCallback=pfnCallback)
        made = api.vkCreateDebugReportCallbackEXT(instance, info)
        api.vkDebugReportMessageEXT(instance, api.VK_DEBUG_REPORT_ERROR_BIT_EXT,
                                     api.VK_DEBUG_REPORT_OBJECT_TYPE_UNKNOWN_EXT, 0, 0, 7,
                                     b'layer', b'before')
        assert records, 'the callback was never called'
        before = len(records)
        api.vkDestroyDebugReportCallbackEXT(instance, made)
        api.vkDebugReportMessageEXT(instance, api.VK_DEBUG_REPORT_ERROR_BIT_EXT,
                                     api.VK_DEBUG_REPORT_OBJECT_TYPE_UNKNOWN_EXT, 0, 0, 8,
                                     b'layer', b'after')
        assert len(records) == before
        assert {entry[4] for entry in records} == {7}
        del info


class TestCmdBeginDebugUtilsLabelEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api)
        yield made
        made.close()

    def test_the_labelled_region_still_draws_its_colour(self, device, api):
        """Two labelled regions are recorded around a draw inside a render pass: the
        pixels the fragment shader wrote come back, and the validation layer says
        nothing about the labels or the pass."""
        size = 8
        image, view = device.image(size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
                                   | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
        corners = struct.pack('<6f', -1.0, -1.0, 3.0, -1.0, -1.0, 3.0)
        vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
            pNext=api.VkPipelineRenderingCreateInfo(
                colorAttachmentCount=1, pColorAttachmentFormats=[api.VK_FORMAT_R8G8B8A8_UNORM]),
            layout=layout,
            pStages=[
                device.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
                device.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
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
                pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        )])
        device.own(api.vkDestroyPipeline, pipeline)
        readback, readback_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        labels = [api.VkDebugUtilsLabelEXT(pLabelName=b'label one', color=(1.0, 0.0, 0.0, 1.0)),
                  api.VkDebugUtilsLabelEXT(pLabelName=b'label two', color=(0.0, 1.0, 0.0, 1.0))]

        def record(command_buffer):
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_GENERAL)
            api.vkCmdBeginRendering(command_buffer, api.VkRenderingInfo(
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                layerCount=1, colorAttachmentCount=1,
                pColorAttachments=[api.VkRenderingAttachmentInfo(
                    imageView=view, imageLayout=api.VK_IMAGE_LAYOUT_GENERAL,
                    loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                    clearValue=api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0))))]))
            api.vkCmdBeginDebugUtilsLabelEXT(command_buffer, labels[0])
            api.vkCmdEndDebugUtilsLabelEXT(command_buffer)
            api.vkCmdBeginDebugUtilsLabelEXT(command_buffer, labels[1])
            api.vkCmdEndDebugUtilsLabelEXT(command_buffer)
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                                    0, 16, struct.pack('<4f', 1.0, 0.0, 0.0, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRendering(command_buffer)
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        assert device.read(readback_memory, size * size * 4) == b'\xff\x00\x00\xff' * (size * size)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)