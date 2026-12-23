"""The objects the Vulkan tests draw and compute with, made on a device.

Each function takes the ``Device`` of :mod:`vkharness` and makes its object on it:
a render pass, a framebuffer, a pipeline layout, a graphics or a compute pipeline,
a depth-stencil image, the vertices of a triangle, the pixels read back from a
drawn image.  Where a function makes an object the device can destroy, ``owned``
says whether :meth:`vkharness.Device.own` registers it, so that ``close()``
destroys it, or ``False`` leaves the test to destroy it itself.  ``colour_layers``
and ``copy_usage`` take the ``api`` and name the subresource and the usage bits
the copy commands are given.  :class:`Scene` collects the objects that draw into
one square image: the render pass, the pipeline, the framebuffer, the vertices and
the buffer the image is copied back into.
"""

from __future__ import annotations

import array
import struct
from typing import Any

from vkharness import Api, Device

__all__ = ['CORNERS', 'INDICES', 'TRIANGLE_VERTICES', 'Scene', 'colour_layers', 'colour_pixels',
           'compute_setup', 'copy_usage', 'depth_stencil_image', 'draw_triangle', 'drawn_pixels',
           'flat_pipeline', 'framebuffer_for', 'pipeline_layout', 'single_attachment_render_pass',
           'triangle']

#: The vertices the drawing tests bind, two floats each: (-1, -1), (1, -1), (-1, 1) and (1, 1),
#: the four corners of a square image.
CORNERS = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0, 1.0, 1.0])

#: The indices of the two triangles of a square image: the lower left one is 0, 1 and 2,
#: the upper right one 1, 3 and 2.
INDICES = array.array('I', [0, 1, 2, 1, 3, 2])

#: The three vertices that cover the lower left half of a viewport: (-1, -1), (1, -1) and
#: (-1, 1), two floats each.
TRIANGLE_VERTICES = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])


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


#: The SPIR-V generator number of a shader compiled into a DISPATCH_BASE pipeline.
DISPATCH_BASE_GENERATOR = 0x42415345


def compute_setup(device: Device, set_count=1, push=False, flags=0):
    """The compute pipeline of fill.comp, the pipeline layout it is made with, and the
    set layout of that layout: fill.comp writes ``values[i] = i * scale + offset``, from
    its push constants, into the storage buffer of set 0, binding 0.  ``set_count`` copies
    of the set layout go into the layout, one per descriptor set the test binds,
    ``push`` makes each of them a push descriptor set, and ``flags`` are the
    VkPipelineCreateFlags of the pipeline."""
    api = device.api
    layout_flags = api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_PUSH_DESCRIPTOR_BIT if push else 0
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(flags=layout_flags, pBindings=[
            api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
                                            descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(
            pSetLayouts=[set_layout] * set_count,
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
        flags=flags,
        # NVIDIA's shader cache answers a DISPATCH_BASE pipeline with the compile of one made
        # without the flag from the same bytes (tests/README.md), so the two differ.
        stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT,
                           DISPATCH_BASE_GENERATOR if flags & api.VK_PIPELINE_CREATE_DISPATCH_BASE else None),
        layout=layout)])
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
    """A vertex buffer holding :data:`TRIANGLE_VERTICES`."""
    api = device.api
    return device.buffer(len(TRIANGLE_VERTICES) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT,
                         data=TRIANGLE_VERTICES)[0]


def draw_triangle(api: Api, command_buffer: int, pipeline: int, layout: int, vertices: int, colour) -> None:
    """Bind ``pipeline`` and ``vertices`` and draw one triangle of three vertices, in the
    four floats of ``colour`` pushed to the fragment stage."""
    api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
    api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
    api.vkCmdPushConstants(
        command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16, struct.pack('4f', *colour))
    api.vkCmdDraw(command_buffer, 3, 1, 0, 0)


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


class Scene:
    """A square image to draw into, and the objects that draw into it: a render pass,
    a graphics pipeline drawing ``corners``, a framebuffer over the image, a buffer the
    image is copied back into, and, where ``indices`` gives them, an index buffer.

    ``size`` is the side of the image in pixels, ``usage`` the usage bits of the image
    (a colour attachment the copy commands read back from by default), and
    ``render_pass`` a pass the test made itself, one subpass over one colour attachment.
    """

    def __init__(self, device: Device, api: Api, size: int = 8, corners: Any = CORNERS,
                 indices: Any = None, render_pass: Any = None, usage: int | None = None) -> None:
        self.api = api
        self.device = device
        self.size = size
        image, view = device.image(
            size, size, usage if usage is not None else (api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT
                                                         | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT))
        self.image, self.view = image, view
        self.readback, self.memory = device.buffer(
            size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        self.render_pass = (single_attachment_render_pass(device) if render_pass is None
                            else device.own(api.vkDestroyRenderPass, render_pass))
        self.pipeline, self.layout = flat_pipeline(device, size, self.render_pass)
        self.framebuffer = framebuffer_for(device, self.render_pass, [view], size)
        self.vertices = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)[0]
        self.index_buffer = None
        if indices is not None:
            self.index_buffer = device.buffer(
                len(indices) * 4, api.VK_BUFFER_USAGE_INDEX_BUFFER_BIT, data=indices)[0]

    def pixels(self, colour: bytes) -> set[int]:
        """The positions of the readback buffer that hold ``colour``, four bytes each."""
        return colour_pixels(self.device, self.memory, self.size, colour)

    def record(self, contents=None, before=None, after=None, subpass_contents=None, bind=True,
               clear=(0.0, 0.0, 0.0, 0.0), render_pass=None, framebuffer=None) -> None:
        """Submit a command buffer that opens a render pass over the image, binds the
        pipeline and the vertices, runs ``contents(command_buffer)`` inside the pass,
        and copies the image into the readback buffer.  ``before`` and ``after``, each
        a function of the command buffer, are recorded around the render pass.  A pass
        that runs secondary command buffers binds nothing itself: ``bind`` is false and
        ``contents`` binds the states it draws with.  ``clear`` is the colour the pass
        clears the attachment to, and the pass takes no clear values when it is None."""
        api = self.api
        render_pass = self.render_pass if render_pass is None else render_pass
        framebuffer = self.framebuffer if framebuffer is None else framebuffer

        def run(command_buffer):
            if before is not None:
                before(command_buffer)
            api.vkCmdBeginRenderPass(command_buffer, api.VkRenderPassBeginInfo(
                renderPass=render_pass, framebuffer=framebuffer,
                renderArea=api.VkRect2D(offset=api.VkOffset2D(0, 0), extent=api.VkExtent2D(self.size, self.size)),
                clearValueCount=1 if clear is not None else 0,
                pClearValues=[api.VkClearValue(color=api.VkClearColorValue(
                    float32=clear))] if clear is not None else None,
            ), api.VK_SUBPASS_CONTENTS_INLINE if subpass_contents is None else subpass_contents)
            if bind:
                api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, self.pipeline)
                api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [self.vertices], [0])
                api.vkCmdPushConstants(
                    command_buffer, self.layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                    struct.pack('ffff', 1.0, 1.0, 1.0, 1.0))
            if contents is not None:
                contents(command_buffer)
            api.vkCmdEndRenderPass(command_buffer)
            if after is not None:
                after(command_buffer)
            self.device.transition(
                command_buffer, self.image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            self.device.copy_to_buffer(command_buffer, self.image, self.size, self.size, self.readback)

        self.device.run(run)
