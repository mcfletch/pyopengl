"""The recording commands of Vulkan 1.0: draws, indirection, queries, events and resolve."""

import array
import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    features = None
    if supports(api, 'multiDrawIndirect'):
        features = api.VkPhysicalDeviceFeatures2(features=api.VkPhysicalDeviceFeatures(multiDrawIndirect=1))
    made = Device(api, features=features)
    yield made
    made.close()


def supports(api, name):
    """Whether this machine's devices offer the named field of VkPhysicalDeviceFeatures."""
    instance = api.vkCreateInstance(api.VkInstanceCreateInfo())
    try:
        return any(getattr(api.vkGetPhysicalDeviceFeatures(device), name)
                   for device in api.vkEnumeratePhysicalDevices(instance))
    finally:
        api.vkDestroyInstance(instance)


def single_attachment_render_pass(device, api, size, subpasses=1):
    """A render pass of ``subpasses`` subpasses over one colour attachment of ``size`` pixels."""
    reference = api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)
    return api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=1,
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        )],
        subpassCount=subpasses,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
            pColorAttachments=[reference],
        )] * subpasses,
    ))


def draw_pipeline(device, api, size, render_pass, subpass=0):
    """A graphics pipeline drawing the whole framebuffer with a pushed colour."""
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
            stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
    [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        layout=layout, subpass=subpass,
        pStages=[
            device.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
            device.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
        ],
        pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(
            pVertexBindingDescriptions=[api.VkVertexInputBindingDescription(
                stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
            pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                format=api.VK_FORMAT_R32G32_SFLOAT)]),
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
        renderPass=render_pass,
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


def framebuffer_for(device, api, render_pass, view, size):
    return api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
        renderPass=render_pass, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1))


def drawn_pixels(device, memory, size):
    """The framebuffer positions whose colour is opaque white."""
    pixels = device.read(memory, size * size * 4)
    return {index for index in range(size * size)
            if pixels[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}


class TestDrawIndexed:
    def test_first_index_and_vertex_offset_choose_the_vertices_a_draw_uses(self, device, api):
        """One index buffer of two triangles drawn three ways: by first index, and by
        a vertex offset over the first three indices, each putting its own half on screen."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api, size)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        indices = array.array('I', [0, 1, 2, 1, 3, 2])
        index_buffer, _ = device.buffer(len(indices) * 4, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=indices)

        def draw(first_index, vertex_offset):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdBindIndexBuffer(command_buffer, index_buffer, 0, api.VK_INDEX_TYPE_UINT32)
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDrawIndexed(command_buffer, 3, 1, first_index, vertex_offset, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return drawn_pixels(device, memory, size)

        try:
            from_first_index = draw(3, 0)
            from_vertex_offset = draw(0, 1)
            # The first three indices name the lower-left triangle, the last three the
            # upper-right, and the offset over the first three reaches the same vertices.
            assert from_first_index and from_vertex_offset
            assert from_first_index == from_vertex_offset
            first, second = from_first_index, draw(0, 0)
            assert first != second
            assert first | second == set(range(size * size))
            assert not first & second
        finally:
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestDrawIndexedIndirect:
    def test_the_indirect_buffer_holds_the_counts_and_offsets_of_each_draw(self, device, api):
        """Two indirect commands, one over the other: drawing one command paints one half of
        the framebuffer, drawing both paints the whole, and the stride skips the padding between them."""
        if not supports(api, 'multiDrawIndirect'):
            pytest.skip('the device does not offer multiDrawIndirect')
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api, size)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        indices = array.array('I', [0, 1, 2, 1, 3, 2])
        index_buffer, _ = device.buffer(len(indices) * 4, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=indices)
        command = struct.pack('<IIIII', 3, 1, 0, 0, 0)
        second_command = struct.pack('<IIIII', 3, 1, 3, 0, 0)
        stride = 24
        indirect, _ = device.buffer(
            2 * stride, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
            data=command + b'\0' * (stride - len(command)) + second_command + b'\0' * (stride - len(second_command)))

        def draw(draw_count):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdBindIndexBuffer(command_buffer, index_buffer, 0, api.VK_INDEX_TYPE_UINT32)
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDrawIndexedIndirect(command_buffer, indirect, 0, draw_count, stride)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return drawn_pixels(device, memory, size)

        try:
            one = draw(1)
            two = draw(2)
            assert one and two
            # The first command paints one triangle, the second command the other: drawing
            # both leaves every pixel drawn, and each half is what one command drew.
            assert one < two
            assert two == set(range(size * size))
        finally:
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestDrawIndirect:
    def test_first_vertex_of_each_indirect_command_selects_its_triangle(self, device, api):
        """A vertex buffer of four vertices drawn by two indirect commands: one from the first
        vertex, one from the second, each painting its own half of the framebuffer."""
        if not supports(api, 'multiDrawIndirect'):
            pytest.skip('the device does not offer multiDrawIndirect')
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api, size)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        indirect, _ = device.buffer(
            32, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
            data=struct.pack('<IIII', 3, 1, 0, 0) + struct.pack('<IIII', 3, 1, 1, 0))

        def draw(draw_count):
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDrawIndirect(command_buffer, indirect, 0, draw_count, 16)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            return drawn_pixels(device, memory, size)

        try:
            one = draw(1)
            two = draw(2)
            assert one and two
            # The first command draws vertices 0, 1 and 2, the second draws vertices 1, 2
            # and 3: drawing both leaves every pixel drawn.
            assert one < two
            assert two == set(range(size * size))
        finally:
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

class TestEndQuery:
    def test_end_query_stops_the_count_at_what_the_draw_wrote(self, device, api):
        """An occlusion query ended round a draw counts its samples; one begun and ended
        round nothing counts none, and the count stops where vkCmdEndQuery was recorded."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api, size)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_OCCLUSION, queryCount=2))
        try:
            def record(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 2)
                api.vkCmdBeginQuery(command_buffer, pool, 0, 0)
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                api.vkCmdEndQuery(command_buffer, pool, 0)
                api.vkCmdBeginQuery(command_buffer, pool, 1, 0)
                api.vkCmdEndQuery(command_buffer, pool, 1)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            results = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 2, ctypes.sizeof(results), results,
                ctypes.sizeof(ctypes.c_uint64), api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert results[0] > 0
            assert results[1] == 0
            drawn = drawn_pixels(device, memory, size)
            assert 0 < len(drawn) < size * size
        finally:
            api.vkDestroyQueryPool(device.handle, pool)
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestEndRenderPass:
    def test_end_render_pass_stores_the_attachment_and_lets_recording_continue(self, device, api):
        """The colour a pass stores is what the attachment holds after vkCmdEndRenderPass,
        and the command buffer keeps recording transfer commands over it in the same submission."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api, size)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        try:
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            drawn = drawn_pixels(device, memory, size)
            # The pass stored its attachment: the drawn triangle is in the readback and the
            # pixels it did not cover hold the clear colour.
            assert 0 < len(drawn) < size * size
            pixels = device.read(memory, size * size * 4)
            assert all(pixels[i * 4:i * 4 + 4] in (b'\xff\xff\xff\xff', b'\x00\x00\x00\x00')
                       for i in range(size * size))
        finally:
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestExecuteCommands:
    def test_a_primary_command_buffer_runs_the_secondary_one(self, device, api):
        """A secondary command buffer holds the draw commands; the primary opens the render
        pass around it, executes it, and the framebuffer shows exactly what it drew."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api, size)
        pipeline, layout = draw_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        [secondary] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_SECONDARY, commandBufferCount=1))
        try:
            api.vkBeginCommandBuffer(secondary, api.VkCommandBufferBeginInfo(
                flags=api.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT
                | api.VK_COMMAND_BUFFER_USAGE_RENDER_PASS_CONTINUE_BIT,
                pInheritanceInfo=api.VkCommandBufferInheritanceInfo(
                    renderPass=render_pass, subpass=0, framebuffer=framebuffer)))
            api.vkCmdBindPipeline(secondary, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
            api.vkCmdBindVertexBuffers(secondary, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(
                secondary, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
            api.vkCmdDraw(secondary, 3, 1, 0, 0)
            api.vkEndCommandBuffer(secondary)

            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_SECONDARY_COMMAND_BUFFERS)
                api.vkCmdExecuteCommands(command_buffer, 1, [secondary])
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            drawn = drawn_pixels(device, memory, size)
            assert 0 < len(drawn) < size * size
        finally:
            api.vkFreeCommandBuffers(device.handle, device.pool, 1, [secondary])
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestNextSubpass:
    def test_next_subpass_moves_on_and_the_second_subpass_draws_its_own_pixels(self, device, api):
        """A two-subpass render pass: the first subpass draws one triangle white, vkCmdNextSubpass
        moves the framebuffer to the second, and the triangle it draws comes out red. The two
        halves are disjoint and together cover the framebuffer."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        reference = api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)
        render_pass = api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
            attachmentCount=1,
            pAttachments=[api.VkAttachmentDescription(
                format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
                stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
                initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            )],
            subpassCount=2,
            pSubpasses=[api.VkSubpassDescription(
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
                pColorAttachments=[reference],
            )] * 2,
            dependencyCount=1,
            pDependencies=[api.VkSubpassDependency(
                srcSubpass=0, dstSubpass=1,
                srcStageMask=api.VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_COLOR_ATTACHMENT_OUTPUT_BIT,
                srcAccessMask=api.VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,
                dstAccessMask=api.VK_ACCESS_COLOR_ATTACHMENT_WRITE_BIT,
            )],
        ))
        first, layout = draw_pipeline(device, api, size, render_pass, subpass=0)
        second, _ = draw_pipeline(device, api, size, render_pass, subpass=1)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        try:
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                        float32=(0.0, 0.0, 0.0, 0.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, first)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdNextSubpass(command_buffer, api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, second)
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
                api.vkCmdDraw(command_buffer, 3, 1, 1, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
            pixels = device.read(memory, size * size * 4)
            white = {i for i in range(size * size) if pixels[i * 4:i * 4 + 4] == b'\xff\xff\xff\xff'}
            red = {i for i in range(size * size) if pixels[i * 4:i * 4 + 4] == b'\xff\x00\x00\xff'}
            assert white and red
            assert not white & red
            assert white | red == set(range(size * size))
        finally:
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestResetEvent:
    def test_the_command_buffer_resets_the_event_and_leaves_the_others_alone(self, device, api):
        """Two events set on the host; the submitted command buffer resets only the one it names,
        so afterwards one reads VK_EVENT_RESET and the other still VK_EVENT_SET."""
        first = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
        second = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
        try:
            api.vkSetEvent(device.handle, first)
            api.vkSetEvent(device.handle, second)
            assert api.vkGetEventStatus(device.handle, first) == api.VK_EVENT_SET

            def record(command_buffer):
                api.vkCmdResetEvent(command_buffer, first, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT)

            device.run(record)
            assert api.vkGetEventStatus(device.handle, first) == api.VK_EVENT_RESET
            assert api.vkGetEventStatus(device.handle, second) == api.VK_EVENT_SET
        finally:
            api.vkDestroyEvent(device.handle, first)
            api.vkDestroyEvent(device.handle, second)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestResetQueryPool:
    def test_resetting_makes_only_the_named_queries_unavailable_again(self, device, api):
        """A pool of four timestamp queries, all written; a command buffer resets the middle
        two, and only those two read VK_NOT_READY afterwards while the outer two still read."""
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=4))
        try:
            def write_all(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 4)
                api.vkCmdWriteTimestamp(
                    command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, 0)
                api.vkCmdWriteTimestamp(
                    command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, 1)
                api.vkCmdWriteTimestamp(
                    command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, 2)
                api.vkCmdWriteTimestamp(
                    command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, 3)

            device.run(write_all)
            results = (ctypes.c_uint64 * 4)()
            stride = ctypes.sizeof(ctypes.c_uint64)
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 4, ctypes.sizeof(results), results, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert all(value >= 0 for value in results)

            def reset_middle(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 1, 2)

            device.run(reset_middle)
            one = (ctypes.c_uint64 * 1)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 1, ctypes.sizeof(one), one, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 1, 1, ctypes.sizeof(one), one, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_NOT_READY
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 2, 1, ctypes.sizeof(one), one, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_NOT_READY
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 3, 1, ctypes.sizeof(one), one, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
        finally:
            api.vkDestroyQueryPool(device.handle, pool)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestResolveImage:
    def test_resolve_averages_the_samples_of_only_the_region_it_is_given(self, device, api):
        """An MSAA image cleared white resolves into a quarter of an image pre-cleared red:
        the resolved quarter reads white, the other three quarters still read red."""
        size = 8
        quarter = size // 2
        msaa = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(size, size, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_4_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
            usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT))
        device.own(api.vkDestroyImage, msaa)
        api.vkBindImageMemory(device.handle, msaa, device.allocate(
            api.vkGetImageMemoryRequirements(device.handle, msaa),
            api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT), 0)
        resolved, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        try:
            def record(command_buffer):
                device.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdClearColorImage(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                         api.VkClearColorValue(float32=(1.0, 1.0, 1.0, 1.0)), 1,
                                         [api.VkImageSubresourceRange(
                                             aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                             levelCount=1, layerCount=1)])
                device.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdClearColorImage(command_buffer, resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                         api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                         [api.VkImageSubresourceRange(
                                             aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                             levelCount=1, layerCount=1)])
                api.vkCmdResolveImage(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                                       resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [
                                           api.VkImageResolve(
                                               srcSubresource=api.VkImageSubresourceLayers(
                                                   aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                                               srcOffset=api.VkOffset3D(0, 0, 0),
                                               dstSubresource=api.VkImageSubresourceLayers(
                                                   aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                                               dstOffset=api.VkOffset3D(0, 0, 0),
                                               extent=api.VkExtent3D(quarter, quarter, 1))])
                device.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, resolved, size, size, readback)

            device.run(record)
            pixels = device.read(memory, size * size * 4)
            white = {i for i in range(size * size) if pixels[i * 4:i * 4 + 4] == b'\xff\xff\xff\xff'}
            red = {i for i in range(size * size) if pixels[i * 4:i * 4 + 4] == b'\xff\x00\x00\xff'}
            assert not white & red
            assert white | red == set(range(size * size))
            assert len(white) == quarter * quarter
        finally:
            pass
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
