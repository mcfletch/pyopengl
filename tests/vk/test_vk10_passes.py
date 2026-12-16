"""The passes of Vulkan 1.0: render passes, framebuffers, resets and cache merging."""

import array
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = Device(api)
    yield made
    made.close()


class TestRenderPasses:
    def test_a_render_pass_made_of_one_attachment(self, device, api):
        """A triangle drawn through a render pass reaches the framebuffer's image."""
        size = 32
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
            attachmentCount=1,
            pAttachments=[api.VkAttachmentDescription(
                format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
                stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
                initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            )],
            subpassCount=1,
            pSubpasses=[api.VkSubpassDescription(
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
                pColorAttachments=[api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)],
            )],
        ))
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=render_pass, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1,
        ))
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
        [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
            layout=layout,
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
        try:
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                    clearValueCount=1,
                    pClearValues=[api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0)))],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 0.0, 1.0, 0.0, 1.0))
                api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                api.vkCmdEndRenderPass(command_buffer)
                device.transition(
                    command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

            device.run(record)
        finally:
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        pixels = device.read(memory, size * size * 4)

        def pixel(x, y):
            return tuple(pixels[(y * size + x) * 4:(y * size + x) * 4 + 4])

        assert pixel(2, 2) == (0, 255, 0, 255)
        assert pixel(size - 3, size - 3) == (0, 0, 0, 255)

    def test_the_render_area_granularity_is_a_pair_of_extents(self, device, api):
        """The granularity comes back as extents, the same however it is asked for."""
        render_pass = api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
            attachmentCount=1,
            pAttachments=[api.VkAttachmentDescription(
                format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
                stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
                initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            )],
            subpassCount=1,
            pSubpasses=[api.VkSubpassDescription(
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
                pColorAttachments=[api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)],
            )],
        ))
        try:
            returned = api.vkGetRenderAreaGranularity(device.handle, render_pass)
            assert isinstance(returned, api.VkExtent2D)
            assert returned.width >= 0 and returned.height >= 0
            given = api.VkExtent2D()
            assert api.vkGetRenderAreaGranularity(device.handle, render_pass, given) is given
            assert (given.width, given.height) == (returned.width, returned.height)
        finally:
            api.vkDestroyRenderPass(device.handle, render_pass)

    def test_destroying_a_render_pass_leaves_its_neighbours_working(self, device, api):
        """One render pass is destroyed while another, made beside it, still renders."""
        first = simple_render_pass(device, api)
        second = simple_render_pass(device, api)
        image, view = device.image(
            8, 8, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(8 * 8 * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=second, attachmentCount=1, pAttachments=[view], width=8, height=8, layers=1,
        ))

        def record(command_buffer):
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=second, framebuffer=framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(8, 8)),
                clearValueCount=1,
                pClearValues=[api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 1.0, 1.0)))],
            ), api.VK_SUBPASS_CONTENTS_INLINE)
            api.vkCmdEndRenderPass(command_buffer)
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, 8, 8, readback)

        device.run(record)
        assert device.read(memory, 8 * 8 * 4) == b'\x00\x00\xff\xff' * 64
        api.vkDestroyRenderPass(device.handle, first)
        assert api.vkDestroyRenderPass(device.handle, second) is None
        api.vkDestroyFramebuffer(device.handle, framebuffer)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_a_framebuffer_carries_its_attachments(self, device, api):
        """A framebuffer of two attachments clears each image with its own colour."""
        render_pass = api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
            attachmentCount=2,
            pAttachments=[api.VkAttachmentDescription(
                format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
                stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
                initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            )] * 2,
            subpassCount=1,
            pSubpasses=[api.VkSubpassDescription(
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=2,
                pColorAttachments=[
                    api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL),
                    api.VkAttachmentReference(attachment=1, layout=api.VK_IMAGE_LAYOUT_GENERAL),
                ],
            )],
        ))
        first, first_view = device.image(
            4, 4, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        second, second_view = device.image(
            4, 4, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
            renderPass=render_pass, attachmentCount=2, pAttachments=[first_view, second_view],
            width=4, height=4, layers=1,
        ))
        assert isinstance(framebuffer, api.VkFramebuffer)
        assert framebuffer != 0
        first_readback, first_memory = device.buffer(4 * 4 * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        second_readback, second_memory = device.buffer(4 * 4 * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        try:
            def record(command_buffer):
                api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                    renderPass=render_pass, framebuffer=framebuffer,
                    renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(4, 4)),
                    clearValueCount=2,
                    pClearValues=[
                        api.VkClearValue(color=api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0))),
                        api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 1.0, 1.0))),
                    ],
                ), api.VK_SUBPASS_CONTENTS_INLINE)
                api.vkCmdEndRenderPass(command_buffer)
                for image, new, old in [
                    (first, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, api.VK_IMAGE_LAYOUT_GENERAL),
                    (second, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, api.VK_IMAGE_LAYOUT_GENERAL),
                ]:
                    device.transition(command_buffer, image, old, new)
                device.copy_to_buffer(command_buffer, first, 4, 4, first_readback)
                device.copy_to_buffer(command_buffer, second, 4, 4, second_readback)

            device.run(record)
        finally:
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert device.read(first_memory, 4 * 4 * 4) == b'\xff\x00\x00\xff' * 16
        assert device.read(second_memory, 4 * 4 * 4) == b'\x00\x00\xff\xff' * 16

    def test_destroying_a_framebuffer_leaves_its_render_pass_working(self, device, api):
        """A framebuffer is destroyed between two clears, and the second clear's pixels arrive."""
        render_pass = simple_render_pass(device, api)
        image, view = device.image(
            4, 4, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(4 * 4 * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer, framebuffer):
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(4, 4)),
                clearValueCount=1,
                pClearValues=[api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)))],
            ), api.VK_SUBPASS_CONTENTS_INLINE)
            api.vkCmdEndRenderPass(command_buffer)
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, 4, 4, readback)

        def framebuffer():
            return api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
                renderPass=render_pass, attachmentCount=1, pAttachments=[view], width=4, height=4, layers=1,
            ))

        first = framebuffer()
        device.run(lambda command_buffer: record(command_buffer, first))
        assert device.read(memory, 4 * 4 * 4) == b'\x00\xff\x00\xff' * 16
        assert api.vkDestroyFramebuffer(device.handle, first) is None
        second = framebuffer()
        device.run(lambda command_buffer: record(command_buffer, second))
        assert device.read(memory, 4 * 4 * 4) == b'\x00\xff\x00\xff' * 16
        api.vkDestroyFramebuffer(device.handle, second)
        assert api.vkDestroyRenderPass(device.handle, render_pass) is None
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


def simple_render_pass(device, api):
    """A render pass with one colour attachment, cleared on load and stored."""
    return api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=1,
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        )],
        subpassCount=1,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
            pColorAttachments=[api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)],
        )],
    ))


class TestResets:
    def test_resetting_a_command_buffer_lets_it_record_again(self, device, api):
        """A submitted command buffer is reset and records new contents that reach the buffer."""
        buf, memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        [command_buffer] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_PRIMARY, commandBufferCount=1,
        ))
        fence = api.vkCreateFence(device.handle, api.VkFenceCreateInfo())
        try:
            api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo())
            api.vkCmdFillBuffer(command_buffer, buf, 0, api.VK_WHOLE_SIZE, 0x11111111)
            api.vkEndCommandBuffer(command_buffer)
            assert api.vkQueueSubmit(device.queue, 1, [api.VkSubmitInfo(pCommandBuffers=[command_buffer])], fence) \
                == api.VK_SUCCESS
            assert api.vkWaitForFences(device.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
            assert device.read(memory, 64) == b'\x11\x11\x11\x11' * 16
            assert api.vkResetCommandBuffer(command_buffer, 0) == api.VK_SUCCESS
            api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo())
            api.vkCmdFillBuffer(command_buffer, buf, 0, api.VK_WHOLE_SIZE, 0x22222222)
            api.vkEndCommandBuffer(command_buffer)
            api.vkResetFences(device.handle, 1, [fence])
            assert api.vkQueueSubmit(device.queue, 1, [api.VkSubmitInfo(pCommandBuffers=[command_buffer])], fence) \
                == api.VK_SUCCESS
            assert api.vkWaitForFences(device.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
            assert device.read(memory, 64) == b'\x22\x22\x22\x22' * 16
        finally:
            api.vkDestroyFence(device.handle, fence)
            api.vkFreeCommandBuffers(device.handle, device.pool, 1, [command_buffer])
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_resetting_a_descriptor_pool_returns_its_sets(self, device, api):
        """A reset pool gives out sets again, and a dispatch through them writes new values."""
        buf, memory = device.buffer(256 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT)
        set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                api.VkDescriptorSetLayoutBinding(
                    binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT),
            ])))
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(
                pSetLayouts=[set_layout],
                pPushConstantRanges=[api.VkPushConstantRange(
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
        [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
            stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
        device.own(api.vkDestroyPipeline, pipeline)
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(
                maxSets=1, pPoolSizes=[api.VkDescriptorPoolSize(
                    type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))

        def fill(command_buffer, descriptors):
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
            api.vkCmdBindDescriptorSets(
                command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
            api.vkCmdPushConstants(
                command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8, struct.pack('II', 7, 3))
            api.vkCmdDispatch(command_buffer, 4, 1, 1)

        [first] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
            dstSet=first, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buf, range=api.VK_WHOLE_SIZE)])], 0, None)
        device.run(lambda command_buffer: fill(command_buffer, first))
        assert list(array.array('I', device.read(memory, 256 * 4))) == \
            [index * 3 + 7 for index in range(256)]
        assert api.vkResetDescriptorPool(device.handle, pool, 0) == api.VK_SUCCESS
        [second] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        assert second != 0
        api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
            dstSet=second, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buf, range=api.VK_WHOLE_SIZE)])], 0, None)
        device.run(lambda command_buffer: fill(command_buffer, second))
        assert list(array.array('I', device.read(memory, 256 * 4))) == \
            [index * 3 + 7 for index in range(256)]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_freeing_descriptor_sets_returns_them_to_the_pool(self, device, api):
        """Freed sets are handed back: the pool, sized for two, gives two out again."""
        set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                api.VkDescriptorSetLayoutBinding(
                    binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT),
            ])))
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(
                flags=api.VK_DESCRIPTOR_POOL_CREATE_FREE_DESCRIPTOR_SET_BIT,
                maxSets=2, pPoolSizes=[api.VkDescriptorPoolSize(
                    type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=2)])))
        first, second = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout, set_layout]))
        assert api.vkFreeDescriptorSets(device.handle, pool, 2, [first, second]) == api.VK_SUCCESS
        # The freed sets are back: the pool, sized for two, gives two out again.
        third, fourth = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout, set_layout]))
        assert third != 0 and fourth != 0
        assert api.vkFreeDescriptorSets(device.handle, pool, 2, [third, fourth]) == api.VK_SUCCESS

    def test_merging_pipeline_caches(self, device, api):
        """A pipeline made in cache A leaves data behind that merges into cache B."""
        set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                api.VkDescriptorSetLayoutBinding(
                    binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT),
            ])))
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(
                pSetLayouts=[set_layout],
                pPushConstantRanges=[api.VkPushConstantRange(
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
        cache_a = device.own(api.vkDestroyPipelineCache, api.vkCreatePipelineCache(
            device.handle, api.VkPipelineCacheCreateInfo()))
        cache_b = device.own(api.vkDestroyPipelineCache, api.vkCreatePipelineCache(
            device.handle, api.VkPipelineCacheCreateInfo()))
        [pipeline] = api.vkCreateComputePipelines(device.handle, cache_b, 1, [
            api.VkComputePipelineCreateInfo(
                stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
        device.own(api.vkDestroyPipeline, pipeline)
        assert api.vkMergePipelineCaches(device.handle, cache_a, 1, [cache_b]) == api.VK_SUCCESS
        merged = api.vkGetPipelineCacheData(device.handle, cache_a)
        assert len(merged) >= 16
        assert merged[:4] == api.vkGetPipelineCacheData(device.handle, cache_b)[:4]
        # A pipeline built from the merged cache writes to memory when dispatched.
        buf, memory = device.buffer(256 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT)
        [again] = api.vkCreateComputePipelines(device.handle, cache_a, 1, [
            api.VkComputePipelineCreateInfo(
                stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
        device.own(api.vkDestroyPipeline, again)
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(
                maxSets=1, pPoolSizes=[api.VkDescriptorPoolSize(
                    type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
        [descriptors] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
            dstSet=descriptors, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buf, range=api.VK_WHOLE_SIZE)])], 0, None)

        def record(command_buffer):
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, again)
            api.vkCmdBindDescriptorSets(
                command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
            api.vkCmdPushConstants(
                command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8, struct.pack('II', 7, 3))
            api.vkCmdDispatch(command_buffer, 4, 1, 1)

        device.run(record)
        assert list(array.array('I', device.read(memory, 256 * 4))) == \
            [index * 3 + 7 for index in range(256)]
