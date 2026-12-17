"""The extension aliases of the copy_commands2, synchronization2 and private_data commands,
each read back from what it does."""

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
def copy2(api):
    """A device with the copy-commands2 extension enabled."""
    made = Device(api, extensions=('VK_KHR_copy_commands2',))
    yield made
    made.close()


@pytest.fixture
def sync2(api):
    """A device with the synchronization2 extension enabled."""
    made = Device(api, extensions=('VK_KHR_synchronization2',))
    yield made
    made.close()


@pytest.fixture
def private(api):
    """A device with the private-data extension and its feature enabled."""
    made = Device(api, extensions=('VK_EXT_private_data',), vulkan13={'privateData': True})
    yield made
    made.close()


class TestCmdResolveImage2KHR:
    def test_the_region_lands_at_the_destination_offset_it_names(self, copy2, api):
        """An MSAA image cleared white resolves 4x4 of its pixels into the bottom-right quadrant
        of an image pre-cleared red: the quadrant reads white and the other three quarters still
        read red, so the destination offset and the extent both reached the driver."""
        size = 8
        quadrant = size // 2
        white = b'\xff\xff\xff\xff'
        red = b'\xff\x00\x00\xff'
        msaa = api.vkCreateImage(copy2.handle, api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(size, size, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_4_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
            usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT))
        copy2.own(api.vkDestroyImage, msaa)
        api.vkBindImageMemory(copy2.handle, msaa, copy2.allocate(
            api.vkGetImageMemoryRequirements(copy2.handle, msaa),
            api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT), 0)
        resolved, _ = copy2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = copy2.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        range_ = api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                             levelCount=1, layerCount=1)
        layers = api.VkImageSubresourceLayers(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                              mipLevel=0, baseArrayLayer=0, layerCount=1)

        def record(command_buffer):
            copy2.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_UNDEFINED,
                             api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(1.0, 1.0, 1.0, 1.0)), 1, [range_])
            copy2.transition(command_buffer, msaa, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                             api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            copy2.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_UNDEFINED,
                             api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1, [range_])
            api.vkCmdResolveImage2KHR(command_buffer, api.VkResolveImageInfo2(
                srcImage=msaa, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstImage=resolved, dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                regionCount=1, pRegions=[api.VkImageResolve2(
                    srcSubresource=layers, srcOffset=api.VkOffset3D(0, 0, 0),
                    dstSubresource=layers, dstOffset=api.VkOffset3D(quadrant, quadrant, 0),
                    extent=api.VkExtent3D(quadrant, quadrant, 1))]))
            copy2.transition(command_buffer, resolved, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                             api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            copy2.copy_to_buffer(command_buffer, resolved, size, size, readback)

        copy2.run(record)
        pixels = copy2.read(memory, size * size * 4)
        white_pixels = {index for index in range(size * size)
                        if pixels[index * 4:index * 4 + 4] == white}
        red_pixels = {index for index in range(size * size)
                      if pixels[index * 4:index * 4 + 4] == red}
        assert white_pixels | red_pixels == set(range(size * size))
        assert white_pixels == {row * size + column for row in range(size) for column in range(size)
                                if row >= quadrant and column >= quadrant}
        assert not copy2.messages, 'the validation layer reported:\n%s' % '\n'.join(copy2.messages)


class TestCmdPipelineBarrier2KHR:
    def test_the_dependency_info_barriers_move_the_layout_and_order_the_copy(self, sync2, api):
        """One VkDependencyInfo carries a global barrier, a buffer barrier and an image barrier.
        The image barrier takes the image from UNDEFINED to TRANSFER_DST so that a clear lands in
        it, and a second one takes it to TRANSFER_SRC so that the copy out reads the clear colour
        and not undefined memory."""
        size = 8
        green = b'\x00\xff\x00\xff'
        source, _ = sync2.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = sync2.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT,
                                        data=bytes(size * size * 4))
        range_ = api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                             levelCount=1, layerCount=1)

        def image_barrier(old, new):
            return api.VkImageMemoryBarrier2(
                srcStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT,
                oldLayout=old, newLayout=new,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                image=source, subresourceRange=range_,
            )

        def record(command_buffer):
            api.vkCmdPipelineBarrier2KHR(command_buffer, api.VkDependencyInfo(
                dependencyFlags=api.VK_DEPENDENCY_BY_REGION_BIT, memoryBarrierCount=1,
                pMemoryBarriers=[api.VkMemoryBarrier2(
                    srcStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                    srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                    dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                    dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT)],
                bufferMemoryBarrierCount=1, pBufferMemoryBarriers=[api.VkBufferMemoryBarrier2(
                    srcStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                    srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
                    dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                    dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
                    srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                    dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                    buffer=readback, offset=0, size=api.VK_WHOLE_SIZE)],
                imageMemoryBarrierCount=1, pImageMemoryBarriers=[image_barrier(
                    api.VK_IMAGE_LAYOUT_UNDEFINED, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)],
            ))
            api.vkCmdClearColorImage(command_buffer, source,
                                     api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)), 1, [range_])
            api.vkCmdPipelineBarrier2KHR(command_buffer, api.VkDependencyInfo(
                imageMemoryBarrierCount=1, pImageMemoryBarriers=[image_barrier(
                    api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                    api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)],
            ))
            api.vkCmdCopyImageToBuffer2(command_buffer, api.VkCopyImageToBufferInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstBuffer=readback, regionCount=1, pRegions=[api.VkBufferImageCopy2(
                    imageSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                        layerCount=1),
                    imageExtent=api.VkExtent3D(size, size, 1))]))

        sync2.run(record)
        assert sync2.read(memory, size * size * 4) == green * (size * size)
        assert not sync2.messages, 'the validation layer reported:\n%s' % '\n'.join(sync2.messages)


class TestCmdResetEvent2KHR:
    def test_the_command_resets_only_the_event_it_is_given(self, sync2, api):
        """Two events the host has set; one command buffer resets the first with a stage mask of
        VK_PIPELINE_STAGE_ALL_COMMANDS_BIT. After the submission the first reads VK_EVENT_RESET and
        the second still reads VK_EVENT_SET, so both the event and the mask reached the driver."""
        first = api.vkCreateEvent(sync2.handle, api.VkEventCreateInfo())
        second = api.vkCreateEvent(sync2.handle, api.VkEventCreateInfo())
        try:
            api.vkSetEvent(sync2.handle, first)
            api.vkSetEvent(sync2.handle, second)
            assert api.vkGetEventStatus(sync2.handle, first) == api.VK_EVENT_SET
            assert api.vkGetEventStatus(sync2.handle, second) == api.VK_EVENT_SET
            sync2.run(lambda command_buffer: api.vkCmdResetEvent2KHR(
                command_buffer, first, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT))
            assert api.vkGetEventStatus(sync2.handle, first) == api.VK_EVENT_RESET
            assert api.vkGetEventStatus(sync2.handle, second) == api.VK_EVENT_SET
        finally:
            api.vkDestroyEvent(sync2.handle, first)
            api.vkDestroyEvent(sync2.handle, second)
        assert not sync2.messages, 'the validation layer reported:\n%s' % '\n'.join(sync2.messages)


def render_pass(device, api):
    """One graphics subpass over a colour attachment, cleared and left in the general layout."""
    return device.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, samples=api.VK_SAMPLE_COUNT_1_BIT,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        )],
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS,
            colorAttachmentCount=1,
            pColorAttachments=[api.VkAttachmentReference(
                attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)],
        )],
    )))


def pipeline_layout(device, api):
    """A layout with one 16 byte push constant range for the fragment stage."""
    return device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[
            api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))


def drawn_pipeline(device, api, size, pass_, layout):
    """A graphics pipeline drawing the vertices it is given, over one attachment."""
    [made] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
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
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(
            lineWidth=1.0, polygonMode=api.VK_POLYGON_MODE_FILL,
            cullMode=api.VK_CULL_MODE_NONE),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(pAttachments=[
            api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        renderPass=pass_,
    )])
    return device.own(api.vkDestroyPipeline, made)


def triangle(device, api):
    """The vertices covering the lower left half of a viewport."""
    corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
    return device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)[0]


class TestCmdSetEvent2KHR:
    def test_the_command_sets_the_event_and_the_barriers_it_names(self, sync2, api):
        """The event reads reset before the command buffer runs and set after it, and reset again
        after a second command buffer resets it. The dependency info holds a barrier on the buffer
        the draw is copied to."""
        size = 16
        event = sync2.own(api.vkDestroyEvent,
                         api.vkCreateEvent(sync2.handle, api.VkEventCreateInfo()))
        image, view = sync2.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = sync2.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pass_ = render_pass(sync2, api)
        layout = pipeline_layout(sync2, api)
        drawn = drawn_pipeline(sync2, api, size, pass_, layout)
        vertices = triangle(sync2, api)
        framebuffer = sync2.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(sync2.handle,
            api.VkFramebufferCreateInfo(renderPass=pass_, attachmentCount=1, pAttachments=[view],
                                         width=size, height=size, layers=1)))
        area = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size))
        dependency = api.VkDependencyInfo(
            bufferMemoryBarrierCount=1,
            pBufferMemoryBarriers=[api.VkBufferMemoryBarrier2(
                srcStageMask=api.VK_PIPELINE_STAGE_TRANSFER_BIT,
                srcAccessMask=api.VK_ACCESS_TRANSFER_WRITE_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                buffer=readback, offset=0, size=api.VK_WHOLE_SIZE)],
        )

        def record(command_buffer):
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=pass_, framebuffer=framebuffer, renderArea=area, clearValueCount=1,
                pClearValues=[api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 0.0)))],
            ), api.VK_SUBPASS_CONTENTS_INLINE)
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, drawn)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(
                command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                struct.pack('ffff', 1.0, 0.0, 0.0, 1.0))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRenderPass(command_buffer)
            sync2.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            sync2.copy_to_buffer(command_buffer, image, size, size, readback)
            api.vkCmdSetEvent2KHR(command_buffer, event, dependency)

        assert api.vkGetEventStatus(sync2.handle, event) == api.VK_EVENT_RESET
        sync2.run(record)
        assert api.vkGetEventStatus(sync2.handle, event) == api.VK_EVENT_SET
        drawn_colour = b'\xff\x00\x00\xff'
        data = sync2.read(memory, size * size * 4)
        drawn_pixels = [index for index in range(size * size)
                        if bytes(data[index * 4:index * 4 + 4]) == drawn_colour]
        assert len(drawn_pixels) == size * (size - 1) // 2
        assert all((index // size) + (index % size) < size for index in drawn_pixels)

        def reset(command_buffer):
            api.vkCmdResetEvent2KHR(command_buffer, event, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT)

        sync2.run(reset)
        assert api.vkGetEventStatus(sync2.handle, event) == api.VK_EVENT_RESET
        assert not sync2.messages, 'the validation layer reported:\n%s' % '\n'.join(sync2.messages)


class TestCmdWaitEvents2KHR:
    def test_the_command_waits_over_the_events_and_the_barriers_it_names(self, sync2, api):
        """Two events the host has set: the command buffer waits on both over one dependency
        info naming a buffer and an image barrier, then copies the buffer the host wrote, and
        the copy holds it byte for byte while the events stay set."""
        size = 8
        pattern = bytes(range(64)) * 4
        events = [sync2.own(api.vkDestroyEvent, api.vkCreateEvent(sync2.handle, api.VkEventCreateInfo()))
                  for _ in range(2)]
        for event in events:
            api.vkSetEvent(sync2.handle, event)
        buffer, memory = sync2.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=pattern)
        readback, read_memory = sync2.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        image, _ = sync2.image(size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        # The host sets the events, so the barriers of the wait name the host stage as their source.
        dependency = api.VkDependencyInfo(
            bufferMemoryBarrierCount=1,
            pBufferMemoryBarriers=[api.VkBufferMemoryBarrier2(
                srcStageMask=api.VK_PIPELINE_STAGE_HOST_BIT,
                srcAccessMask=api.VK_ACCESS_HOST_WRITE_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                buffer=buffer, offset=0, size=api.VK_WHOLE_SIZE)],
            imageMemoryBarrierCount=1,
            pImageMemoryBarriers=[api.VkImageMemoryBarrier2(
                srcStageMask=api.VK_PIPELINE_STAGE_HOST_BIT,
                srcAccessMask=api.VK_ACCESS_HOST_WRITE_BIT,
                dstStageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT,
                oldLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
                newLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                image=image,
                subresourceRange=api.VkImageSubresourceRange(
                    aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, levelCount=1, layerCount=1))],
        )

        def record(command_buffer):
            api.vkCmdWaitEvents2KHR(command_buffer, 2, events, [dependency, dependency])
            api.vkCmdCopyBuffer(command_buffer, buffer, readback, 1, [api.VkBufferCopy(
                srcOffset=0, dstOffset=0, size=len(pattern))])

        sync2.run(record)
        assert sync2.read(read_memory, len(pattern)) == pattern
        assert all(api.vkGetEventStatus(sync2.handle, event) == api.VK_EVENT_SET for event in events)
        assert not sync2.messages, 'the validation layer reported:\n%s' % '\n'.join(sync2.messages)


class Heap:
    """Host allocation callbacks over ctypes buffers, holding the blocks still allocated.

    A callback returns the address as an int: any other object fails ctypes'
    conversion, and the driver receives an undefined pointer.
    """

    def __init__(self, api):
        self.blocks = {}
        self.callbacks = api.VkAllocationCallbacks(
            pfnAllocation=api.PFN_vkAllocationFunction(self.allocate),
            pfnReallocation=api.PFN_vkReallocationFunction(self.reallocate),
            pfnFree=api.PFN_vkFreeFunction(self.free))

    def allocate(self, _user, size, alignment, _scope):
        buffer = ctypes.create_string_buffer(size + alignment)
        start = ctypes.addressof(buffer)
        address = start + (-start % alignment)
        self.blocks[address] = (buffer, size)
        return address

    def reallocate(self, user, original, size, alignment, scope):
        address = self.allocate(user, size, alignment, scope) if size else None
        if original and address:
            ctypes.memmove(address, original, min(size, self.blocks[original][1]))
        self.free(user, original)
        return address

    def free(self, _user, address):
        self.blocks.pop(address, None)


class TestCreatePrivateDataSlotEXT:
    def test_two_slots_are_made_as_distinct_handles_taken_from_the_callbacks(self, private, api):
        """Each slot the EXT command makes is a distinct non-zero handle, and its memory comes
        from pfnAllocation: every block the driver takes is returned through pfnFree when the
        slot is destroyed with the same callbacks."""
        heap = Heap(api)
        first = api.vkCreatePrivateDataSlotEXT(
            private.handle, api.VkPrivateDataSlotCreateInfo(), heap.callbacks)
        second = api.vkCreatePrivateDataSlotEXT(
            private.handle, api.VkPrivateDataSlotCreateInfo(), heap.callbacks)
        try:
            assert isinstance(first, api.VkPrivateDataSlot)
            assert isinstance(second, api.VkPrivateDataSlot)
            assert first != 0 and second != 0
            assert first != second
            assert heap.blocks, 'the driver did not call pfnAllocation'
        finally:
            api.vkDestroyPrivateDataSlotEXT(private.handle, first, heap.callbacks)
            api.vkDestroyPrivateDataSlotEXT(private.handle, second, heap.callbacks)
        assert not heap.blocks
        assert not private.messages, 'the validation layer reported:\n%s' % '\n'.join(private.messages)