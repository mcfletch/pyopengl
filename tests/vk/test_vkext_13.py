"""The KHR and EXT aliases of the input-attachment-index, line-stipple,
push-descriptor-template and host-image-copy commands."""

import ctypes
import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def compute_setup(device, api):
    """The fill.comp pipeline over one push-descriptor set layout, and the layout
    itself.  fill.comp writes values[i] = i * scale + offset, where offset and
    scale are the push constants, into the storage buffer of set 0, binding 0."""
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(
            flags=api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_PUSH_DESCRIPTOR_BIT, pBindings=[
                api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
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


def push_template(device, api, set_layout, layout):
    """A descriptor update template for the one storage-buffer descriptor of set 0,
    binding 0; the data it consumes is one VkDescriptorBufferInfo."""
    return device.own(api.vkDestroyDescriptorUpdateTemplate, api.vkCreateDescriptorUpdateTemplate(
        device.handle, api.VkDescriptorUpdateTemplateCreateInfo(
            templateType=api.VK_DESCRIPTOR_UPDATE_TEMPLATE_TYPE_PUSH_DESCRIPTORS,
            descriptorSetLayout=set_layout,
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_COMPUTE,
            pipelineLayout=layout,
            descriptorUpdateEntryCount=1,
            pDescriptorUpdateEntries=[api.VkDescriptorUpdateTemplateEntry(
                dstBinding=0, dstArrayElement=0, descriptorCount=1,
                descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                offset=0, stride=ctypes.sizeof(api.VkDescriptorBufferInfo))],
        )))


def filled(offset, scale, count=64):
    """The bytes fill.comp leaves in a buffer of ``count`` dwords: value i * scale + offset."""
    return struct.pack('<%dI' % count, *[scale * index + offset for index in range(count)])


def two_buffers(device, api, fills):
    """One host-visible storage buffer per fill value, preloaded with it."""
    return [device.buffer(64 * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                          data=struct.pack('<64I', *([fill] * 64)))
            for fill in fills]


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


class TestCmdSetRenderingInputAttachmentIndicesKHR:
    @pytest.fixture
    def device(self, api):
        made = Device(api, extensions=('VK_KHR_dynamic_rendering_local_read',))
        yield made
        made.close()

    def test_the_command_carries_the_input_attachment_indices(self, device, api):
        """The command buffer gives the two attachments no input attachment index, and
        the pass still draws its two outputs. No shader reads an input attachment here,
        so this checks that the structure is passed and that drawing with it does not
        change the result."""
        size = 8
        images = [device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
            for _ in range(2)]
        readbacks = [device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
                     for _ in range(2)]
        corners = struct.pack('<6f', -1.0, -1.0, 3.0, -1.0, -1.0, 3.0)
        vertices, _ = device.buffer(len(corners), api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        unused = (ctypes.c_uint32 * 2)(api.VK_ATTACHMENT_UNUSED, api.VK_ATTACHMENT_UNUSED)
        index_info = api.VkRenderingInputAttachmentIndexInfo(
            colorAttachmentCount=2, pColorAttachmentInputIndices=unused)
        # The structure is not chained onto the pipeline here: the validation
        # layer of this machine does not know its VkStructureType, and the
        # command alone carries the indices the pass needs.
        pipeline, layout = dynamic_pipeline(
            device, api, size, api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST, outputs=2,
            fragment='pair.frag')

        def record(command_buffer):
            for image, _ in images:
                device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_GENERAL)
            api.vkCmdBeginRendering(command_buffer, rendering_info(
                device, api, size, [view for _, view in images],
                ((0.0, 0.0, 0.0, 1.0), (0.0, 0.0, 0.0, 1.0))))
            api.vkCmdSetRenderingInputAttachmentIndicesKHR(command_buffer, index_info)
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
        assert [device.read(memory, size * size * 4) for _, memory in readbacks] == [
            b'\xff\x00\x00\xff' * (size * size), b'\x00\x00\xff\xff' * (size * size)]
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdSetLineStippleKHR:
    @pytest.fixture(params=[
        ('stippledRectangularLines', 'VK_LINE_RASTERIZATION_MODE_RECTANGULAR'),
        ('stippledBresenhamLines', 'VK_LINE_RASTERIZATION_MODE_BRESENHAM'),
    ], ids=['rectangular', 'bresenham'])
    def device(self, request, api):
        # A Vulkan 1.4 device names the stipple feature in its Vulkan 1.4 structure; the
        # extension is enabled for the KHR command names.  The validation layer of this
        # machine predates the KHR promotion, so the harness leaves it out at 1.4.
        feature, mode = request.param
        try:
            made = Device(api, version=api.VK_API_VERSION_1_4,
                          extensions=('VK_KHR_line_rasterization',), vulkan14={feature: True})
        except api.VkErrorFeatureNotPresent:
            pytest.skip('no device offers %s' % feature)
        made.line_mode = getattr(api, mode)
        yield made
        made.close()

    def test_the_pattern_and_factor_choose_which_fragments_of_the_line_are_drawn(self, device, api):
        """A horizontal line across the framebuffer is drawn with a stipple that is
        always on, and with the low byte of the pattern set at a factor of 1 and of
        2, through vkCmdSetLineStippleKHR.  The stippled draws leave part of the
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
                api.vkCmdSetLineStippleKHR(command_buffer, factor, pattern)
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


class TestCmdPushDescriptorSetWithTemplate2KHR:
    @pytest.fixture
    def device(self, api):
        # The push-descriptor set layout the command needs is made with
        # VK_DESCRIPTOR_SET_LAYOUT_CREATE_PUSH_DESCRIPTOR_BIT, which the
        # validation layer only accepts with VK_KHR_push_descriptor enabled.
        made = Device(api, extensions=('VK_KHR_maintenance6', 'VK_KHR_push_descriptor'))
        yield made
        made.close()

    def test_the_structure_carries_the_same_descriptor(self, device, api):
        """Two dispatches push a descriptor set through one descriptor update
        template, with vkCmdPushDescriptorSetWithTemplate2KHR; the template, the
        layout, the set and the data travel in one VkPushDescriptorSetWithTemplateInfo.
        Each run's buffer holds the computed values of that run and the other keeps
        its own."""
        set_layout, layout, pipeline = compute_setup(device, api)
        template = push_template(device, api, set_layout, layout)
        buffers = two_buffers(device, api, (0x33333333, 0x44444444))

        def run(offset, scale, data):
            def record(command_buffer):
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
                api.vkCmdPushDescriptorSetWithTemplate2KHR(command_buffer, api.VkPushDescriptorSetWithTemplateInfo(
                    descriptorUpdateTemplate=template, layout=layout, set=0,
                    pData=ctypes.addressof(data)))
                api.vkCmdPushConstants(command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT,
                                        0, 8, struct.pack('II', offset, scale))
                api.vkCmdDispatch(command_buffer, 1, 1, 1)

            device.run(record)

        run(11, 5, api.VkDescriptorBufferInfo(buffer=buffers[1][0], offset=0,
                                               range=api.VK_WHOLE_SIZE))
        assert device.read(buffers[1][1], 64 * 4) == filled(11, 5)
        assert device.read(buffers[0][1], 64 * 4) == struct.pack('<64I', *([0x33333333] * 64))
        run(2, 9, api.VkDescriptorBufferInfo(buffer=buffers[0][0], offset=0,
                                              range=api.VK_WHOLE_SIZE))
        assert device.read(buffers[0][1], 64 * 4) == filled(2, 9)
        assert device.read(buffers[1][1], 64 * 4) == filled(11, 5)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

SIZE = 16
PIXELS = SIZE * SIZE * 4


@pytest.fixture
def host_device(api):
    # VK_EXT_host_image_copy is offered as a device extension by llvmpipe on
    # this machine; the Device skips where no device offers it.  The device is
    # Vulkan 1.4 because vkTransitionImageLayout, which brings the images to
    # the general layout, is a command of that version.
    made = Device(api, version=api.VK_API_VERSION_1_4, extensions=('VK_EXT_host_image_copy',))
    yield made
    made.close()


def pattern():
    return bytes(bytearray((index * 7) % 251 for index in range(PIXELS)))


def layers(api):
    return api.VkImageSubresourceLayers(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1)


def host_image(device, api):
    """A 16 x 16 RGBA image in the general layout, which the host and the queue can both copy."""
    usage = (api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
             | api.VK_IMAGE_USAGE_HOST_TRANSFER_BIT)
    try:
        api.vkGetPhysicalDeviceImageFormatProperties(
            device.physical, api.VK_FORMAT_R8G8B8A8_UNORM, api.VK_IMAGE_TYPE_2D,
            api.VK_IMAGE_TILING_OPTIMAL, usage, 0)
    except api.VkError:
        pytest.skip('the device cannot copy to and from RGBA8 images from the host')
    image, _ = device.image(SIZE, SIZE, usage)
    api.vkTransitionImageLayout(device.handle, 1, [api.VkHostImageLayoutTransitionInfo(
        image=image, oldLayout=api.VK_IMAGE_LAYOUT_UNDEFINED, newLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        subresourceRange=device.color_range())])
    return image


def host_write(api, device, image, data):
    block = ctypes.create_string_buffer(data, len(data))
    result = api.vkCopyMemoryToImageEXT(device.handle, api.VkCopyMemoryToImageInfo(
        dstImage=image, dstImageLayout=api.VK_IMAGE_LAYOUT_GENERAL, regionCount=1, pRegions=[
            api.VkMemoryToImageCopy(pHostPointer=ctypes.addressof(block), imageSubresource=layers(api),
                                    imageExtent=api.VkExtent3D(SIZE, SIZE, 1))]))
    assert result == api.VK_SUCCESS
    return result


def host_read(api, device, image):
    block = ctypes.create_string_buffer(PIXELS)
    result = api.vkCopyImageToMemoryEXT(device.handle, api.VkCopyImageToMemoryInfo(
        srcImage=image, srcImageLayout=api.VK_IMAGE_LAYOUT_GENERAL, regionCount=1, pRegions=[
            api.VkImageToMemoryCopy(pHostPointer=ctypes.addressof(block), imageSubresource=layers(api),
                                    imageExtent=api.VkExtent3D(SIZE, SIZE, 1))]))
    assert result == api.VK_SUCCESS
    return block.raw


def queue_read(api, device, image):
    """The pixels of a general-layout ``image``, copied out by the queue."""
    buffer, memory = device.buffer(PIXELS, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

    def record(command_buffer):
        device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL,
                          api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
        device.copy_to_buffer(command_buffer, image, SIZE, SIZE, buffer)

    device.run(record)
    return device.read(memory, PIXELS)


class TestCopyImageToImageEXT:
    def test_the_pixels_arrive_in_the_other_image(self, host_device, api):
        """A pattern written to one image is copied by the host to a second image, which the
        host then reads back."""
        first = host_image(host_device, api)
        second = host_image(host_device, api)
        host_write(api, host_device, first, pattern())
        result = api.vkCopyImageToImageEXT(host_device.handle, api.VkCopyImageToImageInfo(
            srcImage=first, srcImageLayout=api.VK_IMAGE_LAYOUT_GENERAL,
            dstImage=second, dstImageLayout=api.VK_IMAGE_LAYOUT_GENERAL, regionCount=1, pRegions=[
                api.VkImageCopy2(srcSubresource=layers(api), dstSubresource=layers(api),
                                 extent=api.VkExtent3D(SIZE, SIZE, 1))]))
        assert result == api.VK_SUCCESS
        assert host_read(api, host_device, second) == pattern()
        assert not host_device.messages, 'the validation layer reported:\n%s' % '\n'.join(host_device.messages)


class TestCopyImageToMemoryEXT:
    def test_the_host_reads_the_pixels_the_queue_wrote(self, host_device, api):
        """An image the queue filled from a buffer is copied by the host into memory of the
        caller's, and the bytes match."""
        image = host_image(host_device, api)
        source, _ = host_device.buffer(PIXELS, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=pattern())

        def record(command_buffer):
            api.vkCmdCopyBufferToImage(command_buffer, source, image, api.VK_IMAGE_LAYOUT_GENERAL, 1, [
                api.VkBufferImageCopy(imageSubresource=layers(api), imageExtent=api.VkExtent3D(SIZE, SIZE, 1))])

        host_device.run(record)
        assert host_read(api, host_device, image) == pattern()
        assert not host_device.messages, 'the validation layer reported:\n%s' % '\n'.join(host_device.messages)


class TestCopyMemoryToImageEXT:
    def test_the_queue_reads_the_pixels_the_host_wrote(self, host_device, api):
        """The host copies a pattern into an image, and a copy by the queue out of that
        image returns the same bytes."""
        image = host_image(host_device, api)
        host_write(api, host_device, image, pattern())
        assert queue_read(api, host_device, image) == pattern()
        assert not host_device.messages, 'the validation layer reported:\n%s' % '\n'.join(host_device.messages)
