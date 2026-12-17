"""The objects the Vulkan tests draw and compute with, made on a device.

Each function takes the ``Device`` of :mod:`vkharness` and makes its object on it:
a render pass, a framebuffer, a pipeline layout, a graphics or a compute pipeline,
a depth-stencil image, the vertices of a triangle, the pixels read back from a
drawn image.  Where a function makes an object the device can destroy, ``owned``
says whether :meth:`vkharness.Device.own` registers it, so that ``close()``
destroys it, or ``False`` leaves the test to destroy it itself.  ``colour_layers``
and ``copy_usage`` take the ``api`` and name the subresource and the usage bits
the copy commands are given.
"""

import array

from vkharness import Api, Device

__all__ = ['colour_layers', 'colour_pixels', 'compute_setup', 'copy_usage', 'depth_stencil_image',
           'drawn_pixels', 'flat_pipeline', 'framebuffer_for', 'pipeline_layout',
           'single_attachment_render_pass', 'triangle']


def colour_layers(api: Api):
    """The subresource of the one colour layer of a 2D image: level 0, layer 0."""
    return api.VkImageSubresourceLayers(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT,
                                        mipLevel=0, baseArrayLayer=0, layerCount=1)


def copy_usage(api: Api):
    """The usage bits of an image the copy commands read and write: transfer source,
    transfer destination and sampled."""
    return (api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT)


def colour_pixels(device: Device, memory, size, colour):
    """The positions of the first ``size * size`` pixels of ``memory``, four bytes each,
    that hold ``colour``."""
    pixels = device.read(memory, size * size * 4)
    return {index for index in range(size * size) if pixels[index * 4:index * 4 + 4] == colour}


def drawn_pixels(device: Device, memory, size):
    """The positions of the first ``size * size`` pixels of ``memory`` that are opaque
    white, the colour the fragment shader of flat.frag writes."""
    return colour_pixels(device, memory, size, b'\xff\xff\xff\xff')


def compute_setup(device: Device, set_count=1, push=False):
    """The compute pipeline of fill.comp, the pipeline layout it is made with, and the
    set layout of that layout: fill.comp writes ``values[i] = i * scale + offset``, from
    its push constants, into the storage buffer of set 0, binding 0.  ``set_count`` copies
    of the set layout go into the layout, one per descriptor set the test binds, and
    ``push`` makes each of them a push descriptor set."""
    api = device.api
    flags = api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_PUSH_DESCRIPTOR_BIT if push else 0
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(flags=flags, pBindings=[
            api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                                            descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(
            pSetLayouts=[set_layout] * set_count,
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
        stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
    device.own(api.vkDestroyPipeline, pipeline)
    return set_layout, layout, pipeline


def pipeline_layout(device: Device, stages=None, size=16):
    """A pipeline layout with one push constant range of ``size`` bytes for the stages
    ``stages`` names, the fragment stage by default; ``size`` of zero leaves the layout
    with no push constant range."""
    api = device.api
    return device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT if stages is None else stages, size=size)]
            if size else None)))


def triangle(device: Device):
    """A vertex buffer holding the three vertices that cover the lower left half of a
    viewport: (-1, -1), (1, -1) and (-1, 1), two floats each."""
    api = device.api
    corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
    return device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)[0]


def flat_pipeline(device: Device, size, render_pass, subpass=0, samples=None, multisample_chain=None, dynamic=()):
    """The graphics pipeline of flat.vert and flat.frag over ``render_pass``, and the
    pipeline layout it is made with: a 16 byte push constant range for the fragment
    stage.  It draws the vertices of binding 0, two floats each, into a ``size`` square
    viewport and scissor.  ``subpass`` names the subpass it draws into, ``samples`` and
    ``multisample_chain`` its multisample state, and ``dynamic`` the states left to the
    command buffer."""
    api = device.api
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
            pNext=multisample_chain,
            rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT if samples is None else samples),
        pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(
            pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
        pDynamicState=api.VkPipelineDynamicStateCreateInfo(pDynamicStates=list(dynamic)) if dynamic else None,
        renderPass=render_pass,
    )])
    device.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


def single_attachment_render_pass(device: Device, samples=None, subpasses=1, load_op=None, initial=None, owned=True):
    """A render pass of ``subpasses`` identical subpasses over one R8G8B8A8 colour
    attachment: it loads with ``load_op`` (clearing by default) from the layout
    ``initial`` (undefined by default), and stores in the general layout.
    ``samples`` is a VkSampleCountFlagBits, one sample by default."""
    api = device.api
    reference = api.VkAttachmentReference(attachment=0, layout=api.VK_IMAGE_LAYOUT_GENERAL)
    made = api.vkCreateRenderPass(device.handle, api.VkRenderPassCreateInfo(
        attachmentCount=1,
        pAttachments=[api.VkAttachmentDescription(
            format=api.VK_FORMAT_R8G8B8A8_UNORM,
            samples=api.VK_SAMPLE_COUNT_1_BIT if samples is None else samples,
            loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR if load_op is None else load_op,
            storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
            stencilLoadOp=api.VK_ATTACHMENT_LOAD_OP_DONT_CARE,
            stencilStoreOp=api.VK_ATTACHMENT_STORE_OP_DONT_CARE,
            initialLayout=api.VK_IMAGE_LAYOUT_UNDEFINED if initial is None else initial,
            finalLayout=api.VK_IMAGE_LAYOUT_GENERAL,
        )],
        subpassCount=subpasses,
        pSubpasses=[api.VkSubpassDescription(
            pipelineBindPoint=api.VK_PIPELINE_BIND_POINT_GRAPHICS, colorAttachmentCount=1,
            pColorAttachments=[reference],
        )] * subpasses,
    ))
    if owned:
        device.own(api.vkDestroyRenderPass, made)
    return made


def framebuffer_for(device: Device, render_pass, views, size, owned=True):
    """A framebuffer of ``size`` square pixels, with one attachment per view in
    ``views`` over ``render_pass``."""
    api = device.api
    framebuffer = api.vkCreateFramebuffer(device.handle, api.VkFramebufferCreateInfo(
        renderPass=render_pass, attachmentCount=len(views), pAttachments=list(views),
        width=size, height=size, layers=1))
    if owned:
        device.own(api.vkDestroyFramebuffer, framebuffer)
    return framebuffer


def depth_stencil_image(device: Device, api: Api, size, format=None, usage=None, aspect=None, view=True):
    """A device-local depth-stencil image of ``usage`` bound to device-local memory and, where
    ``view`` is set, a view of its ``aspects``; the image alone otherwise."""
    api = device.api
    format = api.VK_FORMAT_D32_SFLOAT_S8_UINT if format is None else format
    usage = (api.VK_IMAGE_USAGE_DEPTH_STENCIL_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT
             if usage is None else usage)
    aspect = api.VK_IMAGE_ASPECT_DEPTH_BIT | api.VK_IMAGE_ASPECT_STENCIL_BIT if aspect is None else aspect
    image = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=format, extent=api.VkExtent3D(size, size, 1),
        mipLevels=1, arrayLayers=1, samples=api.VK_SAMPLE_COUNT_1_BIT,
        tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage))
    memory = device.allocate(api.vkGetImageMemoryRequirements(device.handle, image),
                             api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
    device.own(api.vkDestroyImage, image)
    api.vkBindImageMemory(device.handle, image, memory, 0)
    made = None
    if view:
        made = device.own(api.vkDestroyImageView, api.vkCreateImageView(device.handle, api.VkImageViewCreateInfo(
            image=image, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=format,
            subresourceRange=api.VkImageSubresourceRange(
                aspectMask=aspect, levelCount=1, layerCount=1))))
    return image, made
