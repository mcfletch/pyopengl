"""The Vulkan 1.3 commands of the copy_commands2 and vertex input family."""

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


class TestCmdCopyBuffer2:
    def test_each_region_copies_its_own_bytes_between_the_offsets_it_names(self, device, api):
        """Two regions of one command: the first moves bytes 16..48 of the source to the
        start of the destination, the second moves bytes 48..64 to the end. The bytes no
        region names stay as the host left them."""
        source_data = bytes(bytearray(range(64)))
        source, _ = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=source_data)
        destination, memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(64))

        def record(command_buffer):
            api.vkCmdCopyBuffer2(command_buffer, api.VkCopyBufferInfo2(
                srcBuffer=source, dstBuffer=destination, regionCount=2, pRegions=[
                    api.VkBufferCopy2(srcOffset=16, dstOffset=0, size=32),
                    api.VkBufferCopy2(srcOffset=48, dstOffset=48, size=16),
                ]))

        device.run(record)
        copied = device.read(memory, 64)
        assert copied[:32] == source_data[16:48]
        assert copied[48:64] == source_data[48:64]
        assert copied[32:48] == bytes(16)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdCopyBufferToImage2:
    def test_the_region_lands_at_the_image_offset_and_the_buffer_offset_skips_what_it_names(
            self, device, api):
        """An image cleared opaque red takes a 4x4 block of bytes from the middle of a buffer,
        placed at image offset (2, 2); every other pixel of the image still reads red."""
        size = 8
        side = 4
        pattern = bytes(bytearray(range(side * side * 4)))
        source_data = pattern + bytes(bytearray(reversed(range(len(pattern)))))
        source, _ = device.buffer(len(source_data), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                                  data=source_data)
        image, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        def record(command_buffer):
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                     [api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                                                levelCount=1, layerCount=1)])
            api.vkCmdCopyBufferToImage2(command_buffer, api.VkCopyBufferToImageInfo2(
                srcBuffer=source, dstImage=image,
                dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, regionCount=1, pRegions=[
                    api.VkBufferImageCopy2(
                        bufferOffset=len(pattern),
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        imageOffset=api.VkOffset3D(2, 2, 0),
                        imageExtent=api.VkExtent3D(side, side, 1),
                    )]))
            device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        pixels = device.read(memory, size * size * 4)
        red = b'\xff\x00\x00\xff'
        copied = {index for index in range(size * size)
                  if pixels[index * 4:index * 4 + 4] != red}
        # The block covers rows 2 to 5 and columns 2 to 5 of the image, and holds the bytes
        # of the second copy of the pattern in the buffer.
        assert copied == {row * size + column for row in range(2, 6) for column in range(2, 6)}
        for row in range(size):
            for column in range(size):
                index = row * size + column
                if 2 <= row < 6 and 2 <= column < 6:
                    expected = source_data[len(pattern) + ((row - 2) * side + (column - 2)) * 4:][:4]
                    assert pixels[index * 4:index * 4 + 4] == expected
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdCopyImage2:
    def test_two_regions_move_their_own_pixels_to_their_own_offsets(self, device, api):
        """A source image cleared green and a destination cleared red; one command copies the
        top-left 4x4 of the source to the bottom-right 4x4 of the destination, and the
        bottom-right 4x4 to the top-left. Every pixel that no region names still reads red."""
        size = 8
        side = 4
        green = b'\x00\xff\x00\xff'
        source, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        destination, memory = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        readback, read_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        def record(command_buffer):
            device.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(0.0, 1.0, 0.0, 1.0)), 1,
                                     [api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                                                levelCount=1, layerCount=1)])
            device.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.transition(command_buffer, destination, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdClearColorImage(command_buffer, destination,
                                     api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                     api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                     [api.VkImageSubresourceRange(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                                                levelCount=1, layerCount=1)])
            api.vkCmdCopyImage2(command_buffer, api.VkCopyImageInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstImage=destination, dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                regionCount=2, pRegions=[
                    api.VkImageCopy2(
                        srcSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        srcOffset=api.VkOffset3D(0, 0, 0),
                        dstSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        dstOffset=api.VkOffset3D(4, 4, 0),
                        extent=api.VkExtent3D(side, side, 1),
                    ),
                    api.VkImageCopy2(
                        srcSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        srcOffset=api.VkOffset3D(4, 4, 0),
                        dstSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        dstOffset=api.VkOffset3D(0, 0, 0),
                        extent=api.VkExtent3D(side, side, 1),
                    ),
                ]))
            device.transition(command_buffer, destination, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, destination, size, size, readback)

        device.run(record)
        pixels = device.read(read_memory, size * size * 4)
        green_pixels = {index for index in range(size * size)
                        if pixels[index * 4:index * 4 + 4] == green}
        # The first region fills the bottom-right 4x4, the second the top-left; the band
        # between them was never written and still reads red.
        assert green_pixels == {row * size + column for row in range(size)
                                for column in range(size)
                                if (row < side and column < side)
                                or (row >= size - side and column >= size - side)}
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


def blit_supported(device, api):
    """Whether this device can blit the format the harness images use."""
    properties = api.vkGetPhysicalDeviceFormatProperties(
        device.physical, api.VK_FORMAT_R8G8B8A8_UNORM)
    return (properties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_BLIT_SRC_BIT
            and properties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_BLIT_DST_BIT)


class TestCmdBlitImage2:
    def test_the_filter_field_decides_whether_the_regions_between_the_offsets_are_resampled(
            self, device, api):
        """A checkerboard source is blitted twice into images cleared red: once with
        VK_FILTER_NEAREST, which duplicates whole texels, and once with VK_FILTER_LINEAR,
        which blends them. The nearest blit writes only the two source colours; the linear
        one also writes a grey that neither source colour is."""
        if not blit_supported(device, api):
            pytest.skip('the format does not support blitting')
        size = 8
        black = b'\x00\x00\x00\xff'
        white = b'\xff\xff\xff\xff'
        red = b'\xff\x00\x00\xff'
        source, _ = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        nearest, nearest_memory = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        linear, linear_memory = device.image(
            size, size, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)
        nearest_readback, read_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        linear_readback, linear_read_memory = device.buffer(
            size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        checker = b''.join(
            black if (row + column) % 2 == 0 else white
            for row in range(size) for column in range(size))
        pattern, _ = device.buffer(len(checker), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=checker)
        def record(command_buffer):
            device.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdCopyBufferToImage2(command_buffer, api.VkCopyBufferToImageInfo2(
                srcBuffer=pattern, dstImage=source,
                dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, regionCount=1, pRegions=[
                    api.VkBufferImageCopy2(
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                            layerCount=1),
                        imageExtent=api.VkExtent3D(size, size, 1),
                    )]))
            device.transition(command_buffer, source, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            for image in (nearest, linear):
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdClearColorImage(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                         api.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)), 1,
                                         [api.VkImageSubresourceRange(
                                             aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                             levelCount=1, layerCount=1)])

            def regions(src_lo, src_hi, dst_lo, dst_hi):
                return api.VkImageBlit2(
                    srcSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                        layerCount=1),
                    srcOffsets=[api.VkOffset3D(src_lo, src_lo, 0), api.VkOffset3D(src_hi, src_hi, 1)],
                    dstSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, baseArrayLayer=0,
                        layerCount=1),
                    dstOffsets=[api.VkOffset3D(dst_lo, dst_lo, 0), api.VkOffset3D(dst_hi, dst_hi, 1)],
                )

            api.vkCmdBlitImage2(command_buffer, api.VkBlitImageInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstImage=nearest, dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                regionCount=1, filter=api.VK_FILTER_NEAREST, pRegions=[
                    regions(0, 3, 2, 6)]))
            api.vkCmdBlitImage2(command_buffer, api.VkBlitImageInfo2(
                srcImage=source, srcImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                dstImage=linear, dstImageLayout=api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                regionCount=1, filter=api.VK_FILTER_LINEAR, pRegions=[
                    regions(0, 3, 0, 4)]))
            for image, readback in [(nearest, nearest_readback), (linear, linear_readback)]:
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        nearest_pixels = device.read(read_memory, size * size * 4)
        linear_pixels = device.read(linear_read_memory, size * size * 4)

        def block(pixels, lo, hi):
            return {pixels[(row * size + column) * 4:(row * size + column) * 4 + 4]
                    for row in range(lo, hi) for column in range(lo, hi)}

        # The nearest blit put a 4x4 block of the checkerboard at offset (2, 2); every pixel
        # of that block is one of the two source colours, and the rest of the image is red.
        assert block(nearest_pixels, 2, 6) == {black, white}
        assert {nearest_pixels[i * 4:i * 4 + 4] for i in range(size * size)
                if not (2 <= i // size < 6 and 2 <= i % size < 6)} == {red}
        # The linear blit scaled the same 3x3 region to 4x4: its inner pixels are blends of
        # neighbouring texels, so they hold a grey that neither source colour is.
        inner = {linear_pixels[(row * size + column) * 4:(row * size + column) * 4 + 4]
                 for row in range(1, 3) for column in range(1, 3)}
        assert inner - {black, white}
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


def single_attachment_render_pass(device, api, size):
    """A render pass of one colour attachment of ``size`` pixels."""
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
        subpassCount=1,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
            pColorAttachments=[reference],
        )],
    ))


def flat_pipeline(device, api, size, render_pass):
    """A graphics pipeline drawing a triangle whose positions come from binding 0."""
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
            stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
    [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [api.VkGraphicsPipelineCreateInfo(
        layout=layout, subpass=0,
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
        renderPass=render_pass,
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


def framebuffer_for(device, api, render_pass, view, size):
    return api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
        renderPass=render_pass, attachmentCount=1, pAttachments=[view], width=size, height=size, layers=1))


class TestCmdBindVertexBuffers2:
    def test_the_offset_of_each_binding_moves_the_vertices_the_draw_reads(self, device, api):
        """One vertex buffer holding two triangles; binding 0 of the pipeline reads them at
        offset 0 and then at offset 24, and the framebuffer shows a different half each time."""
        size = 8
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        render_pass = single_attachment_render_pass(device, api, size)
        pipeline, layout = flat_pipeline(device, api, size, render_pass)
        framebuffer = framebuffer_for(device, api, render_pass, view, size)
        lower_left = [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0]
        upper_right = [1.0, -1.0, 1.0, 1.0, -1.0, 1.0]
        corners = array.array('f', lower_left + upper_right)
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        try:
            def drawn(offsets):
                def record(command_buffer):
                    api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                        renderPass=render_pass, framebuffer=framebuffer,
                        renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(size, size)),
                        clearValueCount=1,
                        pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                            float32=(0.0, 0.0, 0.0, 0.0)))],
                    ), api.VK_SUBPASS_CONTENTS_INLINE)
                    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
                    api.vkCmdBindVertexBuffers2(
                        command_buffer, 0, 1, [vertices], offsets, None, None)
                    api.vkCmdPushConstants(
                        command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT,
                        0, 16, struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
                    api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
                    api.vkCmdEndRenderPass(command_buffer)
                    device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                                      api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                    device.copy_to_buffer(command_buffer, image, size, size, readback)

                device.run(record)
                pixels = device.read(memory, size * size * 4)
                return {index for index in range(size * size)
                        if pixels[index * 4:index * 4 + 4] == b'\xff\xff\xff\xff'}

            from_the_start = drawn([0])
            from_the_offset = drawn([24])
            # The two triangles cover disjoint halves of the framebuffer, and the offset chose
            # between them: had vkCmdBindVertexBuffers2 ignored pOffsets the two would match.
            assert from_the_start and from_the_offset
            assert not from_the_start & from_the_offset
            assert from_the_start | from_the_offset == set(range(size * size))
        finally:
            api.vkDestroyFramebuffer(device.handle, framebuffer)
            api.vkDestroyRenderPass(device.handle, render_pass)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)
