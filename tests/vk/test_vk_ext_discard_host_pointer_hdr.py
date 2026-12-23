"""Five commands of three extensions: the discard rectangles of VK_EXT_discard_rectangles,
the host pointer properties of VK_EXT_external_memory_host, and the HDR metadata of
VK_EXT_hdr_metadata.

The discard rectangle commands are read back from the pixels a full-screen triangle leaves
in the framebuffer; the host pointer properties from the memory type bits they name; the
HDR metadata from the swapchain that keeps answering after it is set.
"""

from __future__ import annotations

import ctypes
import struct

from vkharness import Device, silent

DISCARD = 'VK_EXT_discard_rectangles'
HOST = 'VK_EXT_external_memory_host'
HDR = 'VK_EXT_hdr_metadata'

SIZE = 32
WHITE = struct.pack('ffff', 1.0, 1.0, 1.0, 1.0)
BLACK = (0, 0, 0, 255)
FULL = (255, 255, 255, 255)


def scene(api, extensions=(), instance_extensions=(), dynamic_states=(), rectangles=1):
    """A device with the named extensions, a 32x32 colour image, a render pass over it and
    a pipeline drawing the whole framebuffer, made for ``rectangles`` dynamic discard
    rectangles where it has that state.  Returns the pieces the tests record with."""
    made = Device(api, extensions=extensions, instance_extensions=instance_extensions)
    image, view = made.image(SIZE, SIZE, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
                             | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
    render_pass = made.own(api.vkDestroyRenderPass, api.vkCreateRenderPass(made.handle,
        api.VkRenderPassCreateInfo(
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
        )))
    framebuffer = made.own(api.vkDestroyFramebuffer, api.vkCreateFramebuffer(made.handle,
        api.VkFramebufferCreateInfo(
            renderPass=render_pass, attachmentCount=1, pAttachments=[view],
            width=SIZE, height=SIZE, layers=1)))
    # A triangle whose edges all fall outside the pixel centers of the 32x32
    # framebuffer, so that every pixel is covered.
    corners = struct.pack('ffffff', -1.0, -1.0, 3.0, -1.0, -1.0, 3.0)
    vertices, _ = made.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
    layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        made.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
            stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
    discard = (api.VkPipelineDiscardRectangleStateCreateInfoEXT(
        discardRectangleMode=api.VK_DISCARD_RECTANGLE_MODE_EXCLUSIVE_EXT, discardRectangleCount=rectangles)
        if api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_EXT in dynamic_states else None)
    [pipeline] = api.vkCreateGraphicsPipelines(made.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        pNext=discard, layout=layout,
        pStages=[
            made.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
            made.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
        ],
        pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(
            pVertexBindingDescriptions=[api.VkVertexInputBindingDescription(
                stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
            pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                format=api.VK_FORMAT_R32G32_SFLOAT)]),
        pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
            topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
        pViewportState=api.VkPipelineViewportStateCreateInfo(
            pViewports=[api.VkViewport(0.0, 0.0, SIZE, SIZE, 0.0, 1.0)],
            pScissors=[api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(SIZE, SIZE))]),
        pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(lineWidth=1.0),
        pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(
            pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(
            dynamicStateCount=len(dynamic_states), pDynamicStates=list(dynamic_states))
        if dynamic_states else None,
        renderPass=render_pass,
    )])
    made.own(api.vkDestroyPipeline, pipeline)
    return made, image, render_pass, framebuffer, pipeline, layout, vertices


def draw(api, made: Device, image, render_pass, framebuffer, pipeline, layout, vertices, record):
    """Run ``record`` inside a full-screen white draw over a black clear, and read the
    framebuffer back as RGBA pixels."""
    readback, memory = made.buffer(SIZE * SIZE * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

    def run(command_buffer):
        api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
            renderPass=render_pass, framebuffer=framebuffer,
            renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(SIZE, SIZE)),
            clearValueCount=1,
            pClearValues=[api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 0.0, 1.0)))],
        ), api.VK_SUBPASS_CONTENTS_INLINE)
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
        api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
        api.vkCmdPushConstants(
            command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16, WHITE)
        record(command_buffer)
        api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
        api.vkCmdEndRenderPass(command_buffer)
        made.transition(command_buffer, image,
                        api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
        made.copy_to_buffer(command_buffer, image, SIZE, SIZE, readback)

    made.run(run)
    pixels = made.read(memory, SIZE * SIZE * 4)
    return [tuple(pixels[(y * SIZE + x) * 4:(y * SIZE + x) * 4 + 4])
            for y in range(SIZE) for x in range(SIZE)]


class TestDiscardRectangles:
    def test_exclusive_mode_discards_the_pixels_inside_the_rectangle(self, api):
        """With the rectangles enabled in EXCLUSIVE mode, the fragments inside the one
        rectangle set stay discarded: the left half keeps the black clear."""
        states = [api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_ENABLE_EXT,
                  api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_MODE_EXT,
                  api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_EXT]
        made, image, render_pass, framebuffer, pipeline, layout, vertices = scene(
            api, extensions=(DISCARD,), dynamic_states=states)
        try:
            def record(command_buffer):
                api.vkCmdSetDiscardRectangleEnableEXT(command_buffer, api.VK_TRUE)
                api.vkCmdSetDiscardRectangleModeEXT(command_buffer,
                                                    api.VK_DISCARD_RECTANGLE_MODE_EXCLUSIVE_EXT)
                api.vkCmdSetDiscardRectangleEXT(command_buffer, 0, 1, [api.VkRect2D(
                    offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(SIZE // 2, SIZE))])

            pixels = draw(api, made, image, render_pass, framebuffer, pipeline, layout, vertices, record)
        finally:
            made.close()
        left = [pixels[y * SIZE + x] for y in range(SIZE) for x in range(SIZE // 2)]
        right = [p for y in range(SIZE) for x in range(SIZE // 2, SIZE) for p in [pixels[y * SIZE + x]]]
        assert all(p == BLACK for p in left), 'the left half was not discarded'
        assert all(p == FULL for p in right), 'the right half was not drawn'

    def test_inclusive_mode_keeps_only_the_pixels_inside_the_rectangle(self, api):
        """In INCLUSIVE mode the fragments outside the rectangle are discarded instead:
        the left half is drawn, the right half keeps the black clear."""
        states = [api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_ENABLE_EXT,
                  api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_MODE_EXT,
                  api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_EXT]
        made, image, render_pass, framebuffer, pipeline, layout, vertices = scene(
            api, extensions=(DISCARD,), dynamic_states=states)
        try:
            def record(command_buffer):
                api.vkCmdSetDiscardRectangleEnableEXT(command_buffer, api.VK_TRUE)
                api.vkCmdSetDiscardRectangleModeEXT(command_buffer,
                                                    api.VK_DISCARD_RECTANGLE_MODE_INCLUSIVE_EXT)
                api.vkCmdSetDiscardRectangleEXT(command_buffer, 0, 1, [api.VkRect2D(
                    offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(SIZE // 2, SIZE))])

            pixels = draw(api, made, image, render_pass, framebuffer, pipeline, layout, vertices, record)
        finally:
            made.close()
        left = [pixels[y * SIZE + x] for y in range(SIZE) for x in range(SIZE // 2)]
        right = [pixels[y * SIZE + x] for y in range(SIZE) for x in range(SIZE // 2, SIZE)]
        assert all(p == FULL for p in left), 'the left half was not kept'
        assert all(p == BLACK for p in right), 'the right half was not discarded'

    def test_the_first_discard_rectangle_names_which_rectangle_is_set(self, api):
        """The pipeline has two rectangles and one command sets each of them: the right half
        in one, nothing (an empty rectangle) in the other.  Setting the right half at index 0
        and the empty one at index 1 leaves the same picture as the other way round, the right
        half discarded and the left half drawn, so each command set the index it named."""
        states = [api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_ENABLE_EXT,
                  api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_MODE_EXT,
                  api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_EXT]
        made, image, render_pass, framebuffer, pipeline, layout, vertices = scene(
            api, extensions=(DISCARD,), dynamic_states=states, rectangles=2)
        right_half = api.VkRect2D(offset=api.VkOffset2D(SIZE // 2, 0), extent=api.VkExtent2D(SIZE // 2, SIZE))
        nothing = api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(0, 0))
        try:
            def recorded(right_index):
                def record(command_buffer):
                    api.vkCmdSetDiscardRectangleEnableEXT(command_buffer, api.VK_TRUE)
                    api.vkCmdSetDiscardRectangleModeEXT(command_buffer,
                                                        api.VK_DISCARD_RECTANGLE_MODE_EXCLUSIVE_EXT)
                    api.vkCmdSetDiscardRectangleEXT(command_buffer, right_index, 1, [right_half])
                    api.vkCmdSetDiscardRectangleEXT(command_buffer, 1 - right_index, 1, [nothing])

                return draw(api, made, image, render_pass, framebuffer, pipeline, layout, vertices, record)

            results = [recorded(0), recorded(1)]
        finally:
            made.close()
        for pixels in results:
            left = [pixels[y * SIZE + x] for y in range(SIZE) for x in range(SIZE // 2)]
            right = [pixels[y * SIZE + x] for y in range(SIZE) for x in range(SIZE // 2, SIZE)]
            assert all(p == FULL for p in left), 'the left half was discarded although it was not named'
            assert all(p == BLACK for p in right), 'the named rectangle did not discard the right half'

    def test_disabling_the_rectangles_draws_every_fragment(self, api):
        """With the rectangles disabled the state set for them changes nothing: the whole
        framebuffer is drawn."""
        states = [api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_ENABLE_EXT,
                  api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_MODE_EXT,
                  api.VK_DYNAMIC_STATE_DISCARD_RECTANGLE_EXT]
        made, image, render_pass, framebuffer, pipeline, layout, vertices = scene(
            api, extensions=(DISCARD,), dynamic_states=states)
        try:
            def record(command_buffer):
                api.vkCmdSetDiscardRectangleEnableEXT(command_buffer, api.VK_FALSE)
                api.vkCmdSetDiscardRectangleModeEXT(command_buffer,
                                                    api.VK_DISCARD_RECTANGLE_MODE_EXCLUSIVE_EXT)
                api.vkCmdSetDiscardRectangleEXT(command_buffer, 0, 1, [api.VkRect2D(
                    offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(SIZE, SIZE))])

            pixels = draw(api, made, image, render_pass, framebuffer, pipeline, layout, vertices, record)
        finally:
            made.close()
        assert all(p == FULL for p in pixels), 'disabling the rectangles discarded fragments anyway'


class TestMemoryHostPointerProperties:
    def test_the_host_allocation_is_described_and_then_imported_as_device_memory(self, api):
        """A page-aligned host allocation is described by the memory types it can be
        imported as, and memory imported from it under one of those types takes the bytes a
        transfer writes. A host-visible type is preferred, and the bytes appear in the host
        allocation. A device may name only types that are not host visible (they "should"
        be, not "must"); the host does not touch an allocation imported as one of those, so
        the bytes are read back by a second transfer."""
        made = Device(api, extensions=(HOST,))
        try:
            properties = api.VkPhysicalDeviceExternalMemoryHostPropertiesEXT()
            api.vkGetPhysicalDeviceProperties2(made.physical, api.VkPhysicalDeviceProperties2(pNext=properties))
            alignment = properties.minImportedHostPointerAlignment
            size = max(alignment, 4096)
            # Private memory: the AMD driver does not import a shared mapping.
            allocation = ctypes.create_string_buffer(size + alignment)
            address = (ctypes.addressof(allocation) + alignment - 1) & -alignment
            kind = api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_HOST_ALLOCATION_BIT_EXT
            bits = api.vkGetMemoryHostPointerPropertiesEXT(made.handle, kind, address).memoryTypeBits
            assert bits != 0
            target = api.vkCreateBuffer(made.handle, api.VkBufferCreateInfo(
                pNext=api.VkExternalMemoryBufferCreateInfo(handleTypes=kind), size=size,
                usage=api.VK_BUFFER_USAGE_TRANSFER_DST_BIT | api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT))
            made.own(api.vkDestroyBuffer, target)
            usable = api.vkGetBufferMemoryRequirements(made.handle, target).memoryTypeBits & bits
            named = [index for index in range(made.memory.memoryTypeCount) if usable >> index & 1]
            assert named, 'no memory type the host pointer names holds the buffer'
            visible = [index for index in named if made.memory.memoryTypes[index].propertyFlags
                       & api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT]
            imported = made.own(api.vkFreeMemory, api.vkAllocateMemory(made.handle, api.VkMemoryAllocateInfo(
                pNext=api.VkImportMemoryHostPointerInfoEXT(handleType=kind, pHostPointer=address),
                allocationSize=size, memoryTypeIndex=(visible or named)[0])))
            source, source_memory = made.buffer(
                16, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=struct.pack('<4I', 1, 2, 3, 4))
            api.vkBindBufferMemory(made.handle, target, imported, 0)

            def record(command_buffer):
                api.vkCmdCopyBuffer(command_buffer, source, target, 1, [api.VkBufferCopy(size=16)])

            made.run(record)
            written = struct.pack('<4I', 1, 2, 3, 4)
            if visible:
                assert ctypes.string_at(address, 16) == written
            else:
                back, back_memory = made.buffer(16, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

                def read_back(command_buffer):
                    api.vkCmdCopyBuffer(command_buffer, target, back, 1, [api.VkBufferCopy(size=16)])

                made.run(read_back)
                assert made.read(back_memory, 16) == written
            silent(made)
        finally:
            made.close()


class TestSetHdrMetadata:
    def test_the_metadata_leaves_the_swapchain_answering(self, api):
        """HDR metadata set on a headless swapchain leaves the swapchain working: an image
        can still be acquired and presented, and the queue still answers."""
        made = Device(api, extensions=(HDR, 'VK_KHR_swapchain'),
                      instance_extensions=('VK_EXT_headless_surface', 'VK_KHR_surface'))
        surface = swapchain = None
        try:
            surface = api.vkCreateHeadlessSurfaceEXT(made.instance, api.VkHeadlessSurfaceCreateInfoEXT())
            capabilities = api.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(made.physical, surface)
            formats = api.vkGetPhysicalDeviceSurfaceFormatsKHR(made.physical, surface)
            swapchain = api.vkCreateSwapchainKHR(made.handle,
                api.VkSwapchainCreateInfoKHR(
                    surface=surface, minImageCount=capabilities.minImageCount or 2,
                    imageFormat=formats[0].format, imageColorSpace=formats[0].colorSpace,
                    imageExtent=capabilities.minImageExtent, imageArrayLayers=1,
                    imageUsage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
                    imageSharingMode=api.VK_SHARING_MODE_EXCLUSIVE, queueFamilyIndexCount=0,
                    pQueueFamilyIndices=None, preTransform=capabilities.currentTransform,
                    compositeAlpha=api.VK_COMPOSITE_ALPHA_OPAQUE_BIT_KHR,
                    presentMode=api.VK_PRESENT_MODE_FIFO_KHR, clipped=api.VK_TRUE,
                    oldSwapchain=api.VK_NULL_HANDLE))
            metadata = api.VkHdrMetadataEXT(
                displayPrimaryRed=api.VkXYColorEXT(x=0.708, y=0.292),
                displayPrimaryGreen=api.VkXYColorEXT(x=0.170, y=0.797),
                displayPrimaryBlue=api.VkXYColorEXT(x=0.131, y=0.046),
                whitePoint=api.VkXYColorEXT(x=0.3127, y=0.3290),
                maxLuminance=1000.0, minLuminance=0.001,
                maxContentLightLevel=1.0, maxFrameAverageLightLevel=0.4)
            api.vkSetHdrMetadataEXT(made.handle, 1, [swapchain], [metadata])
            # The swapchain still hands out images and still presents them.
            images = api.vkGetSwapchainImagesKHR(made.handle, swapchain)
            fence = api.vkCreateFence(made.handle, api.VkFenceCreateInfo())
            try:
                result, index = api.vkAcquireNextImageKHR(
                    made.handle, swapchain, 10 ** 10, 0, fence)
                assert result == api.VK_SUCCESS
                assert 0 <= index < len(images)
                assert api.vkWaitForFences(made.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
                api.vkResetFences(made.handle, 1, [fence])

                def record(command_buffer):
                    barrier = api.VkImageMemoryBarrier(
                        srcAccessMask=0, dstAccessMask=0,
                        oldLayout=api.VK_IMAGE_LAYOUT_UNDEFINED,
                        newLayout=api.VK_IMAGE_LAYOUT_PRESENT_SRC_KHR,
                        srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                        dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
                        image=images[index],
                        subresourceRange=api.VkImageSubresourceRange(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                            levelCount=api.VK_REMAINING_MIP_LEVELS,
                            layerCount=api.VK_REMAINING_ARRAY_LAYERS),
                    )
                    api.vkCmdPipelineBarrier(
                        command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                        api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
                        0, 0, None, 0, None, 1, [barrier])

                made.run(record)
                result = api.vkQueuePresentKHR(made.queue, api.VkPresentInfoKHR(
                    waitSemaphoreCount=0, pWaitSemaphores=None, swapchainCount=1,
                    pSwapchains=[swapchain], pImageIndices=[index], pResults=None))
                assert result in (api.VK_SUCCESS, api.VK_SUBOPTIMAL_KHR)
            finally:
                api.vkDestroyFence(made.handle, fence)
        finally:
            if swapchain is not None:
                api.vkDestroySwapchainKHR(made.handle, swapchain)
            if surface is not None:
                api.vkDestroySurfaceKHR(made.instance, surface)
            made.close()