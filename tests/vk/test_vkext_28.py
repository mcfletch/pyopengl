"""The commands of VK_EXT_transform_feedback: vertices captured into a buffer, the primitives the
capture counted through an indexed query, and a draw whose vertex count is the captured byte count."""

import array
import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

VERTICES = [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0, -1.0, 1.0, 1.0, -1.0]
STRIDE = 16


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = Device(api, extensions=('VK_EXT_transform_feedback',),
                  features=api.VkPhysicalDeviceTransformFeedbackFeaturesEXT(transformFeedback=1))
    properties = api.VkPhysicalDeviceTransformFeedbackPropertiesEXT()
    api.vkGetPhysicalDeviceProperties2(made.physical, api.VkPhysicalDeviceProperties2(pNext=properties))
    if not (properties.transformFeedbackQueries and properties.transformFeedbackDraw):
        made.close()
        pytest.skip('the device has no transform feedback queries or indirect byte count draws')
    yield made
    made.close()


def capture_pipeline(device, api):
    """A pipeline of the ``xfb.vert`` stage alone, drawing triangles from binding 0 into
    nothing but the transform feedback buffer."""
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo()))
    [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        pNext=api.VkPipelineRenderingCreateInfo(), layout=layout,
        pStages=[device.stage('xfb.vert', api.VK_SHADER_STAGE_VERTEX_BIT)],
        pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(
            pVertexBindingDescriptions=[api.VkVertexInputBindingDescription(
                binding=0, stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
            pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                binding=0, location=0, format=api.VK_FORMAT_R32G32_SFLOAT, offset=0)]),
        pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
            topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, 8, 8, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(8, 8))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
            rasterizerDiscardEnable=api.VK_TRUE, lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline


def captured_words(data):
    return struct.unpack('<%df' % (len(data) // 4), data)


class TestTransformFeedback:
    def test_the_captured_vertices_the_count_and_the_byte_count_draw_agree(self, device, api):
        """Six vertices are drawn into a transform feedback buffer between
        vkCmdBeginTransformFeedbackEXT and vkCmdEndTransformFeedbackEXT, the buffer bound by
        vkCmdBindTransformFeedbackBuffersEXT, the primitives counted by an indexed query
        around them and the byte count written to a counter buffer.  vkCmdDrawIndirectByteCountEXT
        then draws as many vertices as that count says into a second buffer, which holds what the
        first one does."""
        pipeline = capture_pipeline(device, api)
        positions = array.array('f', VERTICES)
        vertices, _ = device.buffer(len(positions) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=positions)
        usage = api.VK_BUFFER_USAGE_TRANSFORM_FEEDBACK_BUFFER_BIT_EXT
        size = 6 * STRIDE
        first, first_memory = device.buffer(size, usage, data=bytes(size))
        second, second_memory = device.buffer(size, usage, data=bytes(size))
        counter, counter_memory = device.buffer(
            16, api.VK_BUFFER_USAGE_TRANSFORM_FEEDBACK_COUNTER_BUFFER_BIT_EXT | api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
            data=bytes(16))
        pool = device.own(api.vkDestroyQueryPool, api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TRANSFORM_FEEDBACK_STREAM_EXT, queryCount=2)))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(8, 8))

        def record(command_buffer):
            api.vkCmdResetQueryPool(command_buffer, pool, 0, 2)
            for target, query, counted in ((first, 0, True), (second, 1, False)):
                api.vkCmdBeginRendering(command_buffer, api.VkRenderingInfo(renderArea=area, layerCount=1))
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdBindTransformFeedbackBuffersEXT(command_buffer, 0, 1, [target], [0], [size])
                api.vkCmdBeginQueryIndexedEXT(command_buffer, pool, query, 0, 0)
                api.vkCmdBeginTransformFeedbackEXT(command_buffer, 0, 1, None, None)
                if counted:
                    api.vkCmdDraw(command_buffer, 6, 1, 0, 0)
                else:
                    api.vkCmdDrawIndirectByteCountEXT(command_buffer, 1, 0, counter, 0, 0, STRIDE)
                api.vkCmdEndTransformFeedbackEXT(command_buffer, 0, 1, [counter] if counted else None,
                                                 [0] if counted else None)
                api.vkCmdEndQueryIndexedEXT(command_buffer, pool, query, 0)
                api.vkCmdEndRendering(command_buffer)
                api.vkCmdPipelineBarrier(
                    command_buffer, api.VK_PIPELINE_STAGE_TRANSFORM_FEEDBACK_BIT_EXT,
                    api.VK_PIPELINE_STAGE_DRAW_INDIRECT_BIT, 0, 1, [api.VkMemoryBarrier(
                        srcAccessMask=api.VK_ACCESS_TRANSFORM_FEEDBACK_COUNTER_WRITE_BIT_EXT,
                        dstAccessMask=api.VK_ACCESS_INDIRECT_COMMAND_READ_BIT
                        | api.VK_ACCESS_TRANSFORM_FEEDBACK_COUNTER_READ_BIT_EXT)], 0, None, 0, None)

        device.run(record)
        expected = []
        for index in range(6):
            expected += [VERTICES[2 * index], VERTICES[2 * index + 1], float(index), 1.0]
        assert captured_words(device.read(first_memory, size)) == tuple(expected)
        assert struct.unpack('<I', device.read(counter_memory, 4))[0] == size
        assert captured_words(device.read(second_memory, size)) == tuple(expected)
        results = (ctypes.c_uint64 * 4)()
        assert api.vkGetQueryPoolResults(
            device.handle, pool, 0, 2, ctypes.sizeof(results), results, 2 * ctypes.sizeof(ctypes.c_uint64),
            api.VK_QUERY_RESULT_64_BIT | api.VK_QUERY_RESULT_WAIT_BIT) == api.VK_SUCCESS
        # Each capture wrote two triangles and needed two.
        assert list(results) == [2, 2, 2, 2]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
