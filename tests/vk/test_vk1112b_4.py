"""The Vulkan 1.2 creation, recording and query commands, read back from what they do.

Each test records the command into a command buffer, submits it, and reads the effect
out of an image, a buffer or a counter, so a struct PyOpenGL filled with the wrong
field fails on a value rather than on a handle.
"""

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


def corners():
    """The lower left half of a viewport."""
    return array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])


def draw_triangle(api, command_buffer, pipeline, layout, vertices, colour):
    """One triangle in the pushed colour."""
    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
    api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
    api.vkCmdPushConstants(
        command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16, struct.pack('4f', *colour))
    api.vkCmdDraw(command_buffer, 3, 1, 0, 0)


def draw_pipeline(device, api, size, render_pass, subpass=0):
    """A graphics pipeline drawing the vertices it is given, in the pushed colour."""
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


def framebuffer_for(device, api, render_pass, views, size):
    return device.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
        renderPass=render_pass, attachmentCount=len(views), pAttachments=list(views),
        width=size, height=size, layers=1)))


def colour_pixels(device, memory, size, colour):
    """The framebuffer positions holding exactly these four bytes."""
    pixels = device.read(memory, size * size * 4)
    return {index for index in range(size * size) if pixels[index * 4:index * 4 + 4] == colour}


class TestCreateRenderPass2:
    def test_a_two_subpass_render_pass_stores_each_subpass_in_its_own_attachment(self, device, api):
        """A render pass made with vkCreateRenderPass2 has as many subpasses and attachments
        as it was told: the pipeline made for subpass 1 draws into the second attachment and
        the pipeline made for subpass 0 into the first, each leaving the clear value elsewhere."""
        size = 8
        views, memories = [], []
        for _ in range(2):
            image, view = device.image(
                size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
            readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
            views.append(view)
            memories.append((image, readback, memory))
        def subpass(index):
            return api.VkSubpassDescription2(
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
                colorAttachmentCount=1,
                pColorAttachments=[api.VkAttachmentReference2(
                    attachment=index, layout=api.VK_IMAGE_LAYOUT_GENERAL, aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT)],
            )
        render_pass = device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass2(device.handle, api.VkRenderPassCreateInfo2(
            attachmentCount=2,
            pAttachments=[api.VkAttachmentDescription2(
                format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
                stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
                initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            ) for _ in range(2)],
            subpassCount=2, pSubpasses=[subpass(0), subpass(1)],
            dependencyCount=1,
            pDependencies=[api.VkSubpassDependency2(
                srcSubpass=0, dstSubpass=1,
                srcStageMask=api.VK_PIPELINE_STAGE_ALL_GRAPHICS_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_GRAPHICS_BIT,
                srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT,
            )],
            correlatedViewMaskCount=0,
        )))
        first, first_layout = draw_pipeline(device, api, size, render_pass, subpass=0)
        second, second_layout = draw_pipeline(device, api, size, render_pass, subpass=1)
        framebuffer = framebuffer_for(device, api, render_pass, views, size)
        vertices, _ = device.buffer(len(corners()) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners())
        clear = api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0)))

        def record(command_buffer):
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=2, pClearValues=[clear, clear],
            ), api.VK_SUBPASS_CONTENTS_INLINE)
            draw_triangle(api, command_buffer, first, first_layout, vertices, (1.0, 0.0, 0.0, 1.0))
            api.vkCmdNextSubpass(command_buffer, api.VK_SUBPASS_CONTENTS_INLINE)
            draw_triangle(api, command_buffer, second, second_layout, vertices, (0.0, 1.0, 0.0, 1.0))
            api.vkCmdEndRenderPass(command_buffer)
            for image, readback, _memory in memories:
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        drawn = []
        for index, (_image, _readback, memory) in enumerate(memories):
            colour = (b'\xff\x00\x00\xff', b'\x00\xff\x00\xff')[index]
            pixels = colour_pixels(device, memory, size, colour)
            assert pixels, 'attachment %d holds no %r' % (index, colour)
            assert pixels < set(range(size * size))
            cleared = colour_pixels(device, memory, size, b'\x00\x00\x00\xff')
            assert cleared == set(range(size * size)) - pixels
            drawn.append(pixels)
        assert drawn[0] == drawn[1]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdNextSubpass2:
    def test_the_subpass_begun_with_next_subpass_2_is_filled_by_what_follows(self, device, api):
        """Advancing between the subpasses of a render pass with vkCmdNextSubpass2 stores the
        drawing of each subpass in that subpass's attachment: the first subpass, begun inline,
        holds the triangle drawn after it, and the second, begun with secondary command buffer
        contents, holds what the secondary drew."""
        size = 8
        images, readbacks = [], []
        for _ in range(2):
            image, view = device.image(
                size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
            readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
            images.append((image, view))
            readbacks.append((readback, memory))
        render_pass = device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass2(device.handle, api.VkRenderPassCreateInfo2(
            attachmentCount=2,
            pAttachments=[api.VkAttachmentDescription2(
                format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
                loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
                stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
                initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            ) for _ in range(2)],
            subpassCount=2,
            pSubpasses=[api.VkSubpassDescription2(
                pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
                colorAttachmentCount=1,
                pColorAttachments=[api.VkAttachmentReference2(
                    attachment=index, layout=api.VK_IMAGE_LAYOUT_GENERAL, aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT)],
            ) for index in range(2)],
            dependencyCount=1,
            pDependencies=[api.VkSubpassDependency2(
                srcSubpass=0, dstSubpass=1,
                srcStageMask=api.VK_PIPELINE_STAGE_ALL_GRAPHICS_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_GRAPHICS_BIT,
                srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT,
            )],
        )))
        pipeline, layout = draw_pipeline(device, api, size, render_pass, subpass=0)
        second, second_layout = draw_pipeline(device, api, size, render_pass, subpass=1)
        framebuffer = framebuffer_for(device, api, render_pass, [view for _image, view in images], size)
        vertices, _ = device.buffer(len(corners()) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners())
        [secondary] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_SECONDARY, commandBufferCount=1))
        api.vkBeginCommandBuffer(secondary, api.VkCommandBufferBeginInfo(
            flags=api.VK_COMMAND_BUFFER_USAGE_RENDER_PASS_CONTINUE_BIT,
            pInheritanceInfo=api.VkCommandBufferInheritanceInfo(
                renderPass=render_pass, subpass=1, framebuffer=framebuffer)))
        draw_triangle(api, secondary, second, second_layout, vertices, (0.0, 0.0, 1.0, 1.0))
        api.vkEndCommandBuffer(secondary)
        clear = api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0)))

        def record(command_buffer):
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                clearValueCount=2, pClearValues=[clear, clear],
            ), api.VK_SUBPASS_CONTENTS_INLINE)
            draw_triangle(api, command_buffer, pipeline, layout, vertices, (1.0, 0.0, 0.0, 1.0))
            # The second subpass is filled by the secondary command buffer, as the begin info says.
            api.vkCmdNextSubpass2(command_buffer, api.VkSubpassBeginInfo(
                contents=api.VK_SUBPASS_CONTENTS_SECONDARY_COMMAND_BUFFERS), api.VkSubpassEndInfo())
            api.vkCmdExecuteCommands(command_buffer, 1, [secondary])
            api.vkCmdEndRenderPass2(command_buffer, api.VkSubpassEndInfo())
            for (image, _view), (readback, _memory) in zip(images, readbacks):
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        drawn = []
        for index, ((_image, _view), (_readback, memory)) in enumerate(zip(images, readbacks)):
            colour = (b'\xff\x00\x00\xff', b'\x00\x00\xff\xff')[index]
            pixels = colour_pixels(device, memory, size, colour)
            assert pixels, 'attachment %d holds no %r' % (index, colour)
            assert pixels < set(range(size * size))
            cleared = colour_pixels(device, memory, size, b'\x00\x00\x00\xff')
            assert cleared == set(range(size * size)) - pixels
            drawn.append(pixels)
        assert drawn[0] == drawn[1]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


@pytest.fixture
def replay(api):
    """A device whose buffer addresses can be captured and replayed."""
    require_device()
    instance = api.vkCreateInstance(api.VkInstanceCreateInfo(
        pApplicationInfo=api.VkApplicationInfo(apiVersion=api.VK_API_VERSION_1_3)))
    try:
        offered = api.VkPhysicalDeviceVulkan12Features()
        api.vkGetPhysicalDeviceFeatures2(
            api.vkEnumeratePhysicalDevices(instance)[0], api.VkPhysicalDeviceFeatures2(pNext=offered))
    finally:
        api.vkDestroyInstance(instance)
    if not offered.bufferDeviceAddressCaptureReplay:
        pytest.skip('the first device has no bufferDeviceAddressCaptureReplay feature')
    made = Device(api, vulkan12={'bufferDeviceAddressCaptureReplay': True})
    yield made
    made.close()


def replayable(device, api, size):
    """A buffer and its memory, both made for their addresses to be captured."""
    buffer = api.vkCreateBuffer(device.handle, api.VkBufferCreateInfo(
        flags=api.VK_BUFFER_CREATE_DEVICE_ADDRESS_CAPTURE_REPLAY_BIT, size=size,
        usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT))
    needed = api.vkGetBufferMemoryRequirements(device.handle, buffer)
    memory = device.own(api.vkFreeMemory, api.vkAllocateMemory(device.handle, api.VkMemoryAllocateInfo(
        allocationSize=needed.size,
        memoryTypeIndex=device.memory_type(needed.memoryTypeBits, api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT),
        pNext=api.VkMemoryAllocateFlagsInfo(
            flags=api.VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_BIT
            | api.VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_CAPTURE_REPLAY_BIT))))
    device.own(api.vkDestroyBuffer, buffer)
    api.vkBindBufferMemory(device.handle, buffer, memory, 0)
    return buffer, memory


class TestOpaqueCaptureAddresses:
    def test_each_buffer_answers_with_an_address_of_its_own(self, replay, api):
        buffers = [replayable(replay, api, size)[0] for size in (16, 32, 64)]
        infos = [api.VkBufferDeviceAddressInfo(buffer=buffer) for buffer in buffers]
        addresses = [api.vkGetBufferOpaqueCaptureAddress(replay.handle, info) for info in infos]
        assert all(addresses) and len(set(addresses)) == 3, addresses
        assert api.vkGetBufferOpaqueCaptureAddress(replay.handle, infos[1]) == addresses[1]

    def test_each_memory_answers_with_an_address_of_its_own(self, replay, api):
        memories = [replayable(replay, api, size)[1] for size in (16, 64)]
        infos = [api.VkDeviceMemoryOpaqueCaptureAddressInfo(memory=memory) for memory in memories]
        addresses = [api.vkGetDeviceMemoryOpaqueCaptureAddress(replay.handle, info) for info in infos]
        assert all(addresses) and len(set(addresses)) == 2, addresses
        assert api.vkGetDeviceMemoryOpaqueCaptureAddress(replay.handle, infos[0]) == addresses[0]


@pytest.fixture
def timeline(api):
    """A device with the timeline semaphore feature of Vulkan 1.2 enabled."""
    made = Device(api, vulkan12={'timelineSemaphore': True})
    yield made
    made.close()


class TestGetSemaphoreCounterValue:
    def test_a_timeline_semaphore_counts_what_it_has_been_signalled(self, timeline, api):
        """A timeline semaphore made with an initial value counts from there: vkGetSemaphore
        CounterValue reads the initial value before anything is signalled, the value each
        submission signals after a submission has been waited for, and the two semaphores
        count independently."""
        def made(initial):
            kind = api.VkSemaphoreTypeCreateInfo(
                semaphoreType=api.VK_SEMAPHORE_TYPE_TIMELINE, initialValue=initial)
            return api.vkCreateSemaphore(timeline.handle, api.VkSemaphoreCreateInfo(pNext=kind))

        first = made(0)
        second = made(3)
        try:
            assert api.vkGetSemaphoreCounterValue(timeline.handle, first) == 0
            assert api.vkGetSemaphoreCounterValue(timeline.handle, second) == 3
            for value in (5, 7):
                assert api.vkSignalSemaphore(timeline.handle, api.VkSemaphoreSignalInfo(
                    semaphore=first, value=value)) == api.VK_SUCCESS
                assert api.vkGetSemaphoreCounterValue(timeline.handle, first) == value
                # Signalling one says nothing about the other.
                assert api.vkGetSemaphoreCounterValue(timeline.handle, second) == 3
        finally:
            api.vkDestroySemaphore(timeline.handle, first)
            api.vkDestroySemaphore(timeline.handle, second)
        assert not timeline.messages, 'the validation layer reported:\n%s' % '\n'.join(timeline.messages)