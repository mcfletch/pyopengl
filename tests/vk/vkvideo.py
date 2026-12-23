"""What the video tests share: an H.264 decode device, its session and parameters, the
images a decode writes and keeps, and a decode of one intra frame read back as bytes."""

from __future__ import annotations

import ctypes

import pytest
from vkharness import Api, Device

EXTENSIONS = ('VK_KHR_video_queue', 'VK_KHR_video_decode_queue', 'VK_KHR_video_decode_h264')
SIZE = 64


class Decoder:
    """A device with a video decode queue and the H.264 baseline profile."""

    def __init__(self, api: Api):
        self.api = api
        self.made = made = Device(api, extensions=EXTENSIONS, extra_queues=(api.VK_QUEUE_VIDEO_DECODE_BIT_KHR,))
        self.family = made.extra_families[0]
        self.h264 = api.VkVideoDecodeH264ProfileInfoKHR(
            stdProfileIdc=api.STD_VIDEO_H264_PROFILE_IDC_BASELINE,
            pictureLayout=api.VK_VIDEO_DECODE_H264_PICTURE_LAYOUT_PROGRESSIVE_KHR)
        self.profile = api.VkVideoProfileInfoKHR(
            pNext=self.h264, videoCodecOperation=api.VK_VIDEO_CODEC_OPERATION_DECODE_H264_BIT_KHR,
            chromaSubsampling=api.VK_VIDEO_CHROMA_SUBSAMPLING_420_BIT_KHR,
            lumaBitDepth=api.VK_VIDEO_COMPONENT_BIT_DEPTH_8_BIT_KHR,
            chromaBitDepth=api.VK_VIDEO_COMPONENT_BIT_DEPTH_8_BIT_KHR)
        self.decode_capabilities = api.VkVideoDecodeCapabilitiesKHR()
        self.h264_capabilities = api.VkVideoDecodeH264CapabilitiesKHR()
        self.decode_capabilities.pNext = self.h264_capabilities
        self.capabilities = api.VkVideoCapabilitiesKHR(pNext=self.decode_capabilities)
        result = api.vkGetPhysicalDeviceVideoCapabilitiesKHR(made.physical, self.profile, self.capabilities)
        assert result is self.capabilities

    def close(self):
        self.made.close()



def session_of(decoder, extent=SIZE, slots=2):
    """A session over ``decoder``'s profile, with its memory bound."""
    api, made = decoder.api, decoder.made
    format = picture_format(decoder, output_usage(api))
    reference_format = picture_format(decoder, api.VK_IMAGE_USAGE_VIDEO_DECODE_DPB_BIT_KHR)
    session = made.own(api.vkDestroyVideoSessionKHR, api.vkCreateVideoSessionKHR(
        made.handle, api.VkVideoSessionCreateInfoKHR(
            queueFamilyIndex=decoder.family, pVideoProfile=decoder.profile, pictureFormat=format,
            maxCodedExtent=api.VkExtent2D(extent, extent), referencePictureFormat=reference_format,
            maxDpbSlots=slots, maxActiveReferencePictures=1,
            pStdHeaderVersion=decoder.capabilities.stdHeaderVersion)))
    requirements = api.vkGetVideoSessionMemoryRequirementsKHR(made.handle, session)
    assert requirements
    binds = []
    for each in requirements:
        memory = made.allocate(each.memoryRequirements, 0)
        binds.append(api.VkBindVideoSessionMemoryInfoKHR(
            memoryBindIndex=each.memoryBindIndex, memory=memory, memoryOffset=0,
            memorySize=each.memoryRequirements.size))
    api.vkBindVideoSessionMemoryKHR(made.handle, session, len(binds), binds)
    return session


def picture_format(decoder, usage):
    """The format the device offers for images of ``usage`` in the decode profile."""
    api, made = decoder.api, decoder.made
    listed = api.VkVideoProfileListInfoKHR(profileCount=1, pProfiles=[decoder.profile])
    found = api.vkGetPhysicalDeviceVideoFormatPropertiesKHR(
        made.physical, api.VkPhysicalDeviceVideoFormatInfoKHR(pNext=listed, imageUsage=usage))
    if not found:
        pytest.skip('the device lists no format for these decode usages')
    return found[0].format


def output_usage(api: Api):
    """The usage of the picture a decode writes and a transfer copies from."""
    return api.VK_IMAGE_USAGE_VIDEO_DECODE_DST_BIT_KHR | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT


def video_image(decoder, usage, shared=(), size=SIZE):
    """An image of ``usage`` in the decode profile, bound to memory, and a view of it; shared
    by the queue families ``shared`` where there are any."""
    api, made = decoder.api, decoder.made
    format = picture_format(decoder, usage)
    listed = api.VkVideoProfileListInfoKHR(profileCount=1, pProfiles=[decoder.profile])
    families = (ctypes.c_uint32 * max(len(shared), 1))(*shared)
    image = api.vkCreateImage(made.handle, api.VkImageCreateInfo(
        pNext=listed, imageType=api.VK_IMAGE_TYPE_2D, format=format, extent=api.VkExtent3D(size, size, 1),
        mipLevels=1, arrayLayers=1, samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
        usage=usage,
        sharingMode=api.VK_SHARING_MODE_CONCURRENT if shared else api.VK_SHARING_MODE_EXCLUSIVE,
        queueFamilyIndexCount=len(shared), pQueueFamilyIndices=families if shared else None))
    memory = made.allocate(api.vkGetImageMemoryRequirements(made.handle, image),
                           api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
    made.own(api.vkDestroyImage, image)
    api.vkBindImageMemory(made.handle, image, memory, 0)
    view = made.own(api.vkDestroyImageView, api.vkCreateImageView(made.handle, api.VkImageViewCreateInfo(
        image=image, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=format, subresourceRange=made.color_range())))
    return image, view


def to_layout(api: Api, command_buffer, image, old, new, access=(0, 0)):
    """A barrier moving every plane of ``image`` from layout ``old`` to ``new``."""
    api.vkCmdPipelineBarrier(
        command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
        0, 0, None, 0, None, 1, [api.VkImageMemoryBarrier(
            oldLayout=old, newLayout=new, srcAccessMask=access[0], dstAccessMask=access[1],
            srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
            image=image, subresourceRange=api.VkImageSubresourceRange(
                aspectMask=api.VK_IMAGE_ASPECT_PLANE_0_BIT | api.VK_IMAGE_ASPECT_PLANE_1_BIT,
                levelCount=1, layerCount=1))])


def parameters_of(decoder, session, sps, pps, capacity=1):
    """Session parameters holding ``sps`` and ``pps``, room for ``capacity`` of each."""
    api, made = decoder.api, decoder.made
    added = api.VkVideoDecodeH264SessionParametersAddInfoKHR(
        stdSPSCount=1, pStdSPSs=[sps], stdPPSCount=1, pStdPPSs=[pps])
    created = api.VkVideoDecodeH264SessionParametersCreateInfoKHR(
        maxStdSPSCount=capacity, maxStdPPSCount=capacity, pParametersAddInfo=added)
    return made.own(api.vkDestroyVideoSessionParametersKHR, api.vkCreateVideoSessionParametersKHR(
        made.handle, api.VkVideoSessionParametersCreateInfoKHR(pNext=created, videoSession=session)))


def decode_frame(decoder, sps, pps, slice_unit, size=SIZE):
    """Decode the intra frame in ``slice_unit`` (a slice NAL unit without start code) with the
    parameter sets ``sps`` and ``pps`` on the video decode queue, and return the bytes of the
    luma plane followed by the interleaved chroma plane."""
    api, made = decoder.api, decoder.made
    session = session_of(decoder, extent=size)
    parameters = parameters_of(decoder, session, sps, pps)
    data = b'\x00\x00\x00\x01' + slice_unit
    padded = data + bytes(-len(data) % decoder.capabilities.minBitstreamBufferSizeAlignment)
    # A buffer a decode reads names the profile it is decoded in.
    listed_profile = api.VkVideoProfileListInfoKHR(profileCount=1, pProfiles=[decoder.profile])
    bitstream = api.vkCreateBuffer(made.handle, api.VkBufferCreateInfo(
        pNext=listed_profile, size=len(padded), usage=api.VK_BUFFER_USAGE_VIDEO_DECODE_SRC_BIT_KHR))
    bitstream_memory = made.allocate(
        api.vkGetBufferMemoryRequirements(made.handle, bitstream),
        api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
    made.own(api.vkDestroyBuffer, bitstream)
    api.vkBindBufferMemory(made.handle, bitstream, bitstream_memory, 0)
    made.write(bitstream_memory, padded)
    # The picture the decode writes is shared with the graphics queue that reads it back.  A
    # device that lacks DPB_AND_OUTPUT_DISTINCT holds its reference picture in that same image.
    shared = (made.family, decoder.family)
    reference_usage = api.VK_IMAGE_USAGE_VIDEO_DECODE_DPB_BIT_KHR
    distinct = decoder.decode_capabilities.flags & api.VK_VIDEO_DECODE_CAPABILITY_DPB_AND_OUTPUT_DISTINCT_BIT_KHR
    if distinct:
        output, output_view = video_image(decoder, output_usage(api), shared, size)
        held, held_view = video_image(decoder, reference_usage, size=size)
        output_layout = api.VK_IMAGE_LAYOUT_VIDEO_DECODE_DST_KHR
    else:
        output, output_view = held, held_view = video_image(
            decoder, output_usage(api) | reference_usage, shared, size)
        output_layout = api.VK_IMAGE_LAYOUT_VIDEO_DECODE_DPB_KHR

    def resource(view):
        return api.VkVideoPictureResourceInfoKHR(
            codedOffset=api.VkOffset2D(0, 0), codedExtent=api.VkExtent2D(size, size), baseArrayLayer=0,
            imageViewBinding=view)

    written, picture = resource(output_view), resource(held_view)
    reference = api.StdVideoDecodeH264ReferenceInfo(FrameNum=0)
    dpb = api.VkVideoDecodeH264DpbSlotInfoKHR(pStdReferenceInfo=reference)
    setup = api.VkVideoReferenceSlotInfoKHR(pNext=dpb, slotIndex=0, pPictureResource=picture)
    activating = api.VkVideoReferenceSlotInfoKHR(pNext=dpb, slotIndex=-1, pPictureResource=picture)
    std_picture = api.StdVideoDecodeH264PictureInfo(
        flags=api.StdVideoDecodeH264PictureInfoFlags(is_intra=1, IdrPicFlag=1, is_reference=1),
        seq_parameter_set_id=0, pic_parameter_set_id=0, frame_num=0, idr_pic_id=0)
    h264_picture = api.VkVideoDecodeH264PictureInfoKHR(
        pStdPictureInfo=std_picture, sliceCount=1, pSliceOffsets=(ctypes.c_uint32 * 1)(0))
    decode = api.VkVideoDecodeInfoKHR(
        pNext=h264_picture, srcBuffer=bitstream, srcBufferOffset=0, srcBufferRange=len(padded),
        dstPictureResource=written, pSetupReferenceSlot=setup)

    def decoded(command_buffer):
        to_layout(api, command_buffer, output, api.VK_IMAGE_LAYOUT_UNDEFINED, output_layout)
        if distinct:
            to_layout(api, command_buffer, held, api.VK_IMAGE_LAYOUT_UNDEFINED,
                      api.VK_IMAGE_LAYOUT_VIDEO_DECODE_DPB_KHR)
        api.vkCmdBeginVideoCodingKHR(command_buffer, api.VkVideoBeginCodingInfoKHR(
            videoSession=session, videoSessionParameters=parameters,
            referenceSlotCount=1, pReferenceSlots=[activating]))
        api.vkCmdControlVideoCodingKHR(command_buffer, api.VkVideoCodingControlInfoKHR(
            flags=api.VK_VIDEO_CODING_CONTROL_RESET_BIT_KHR))
        api.vkCmdDecodeVideoKHR(command_buffer, decode)
        api.vkCmdEndVideoCodingKHR(command_buffer, api.VkVideoEndCodingInfoKHR())

    made.run(decoded, family=decoder.family)
    readback, readback_memory = made.buffer(size * size * 3 // 2, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

    def copied(command_buffer):
        to_layout(api, command_buffer, output, output_layout,
                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                  (api.VK_ACCESS_MEMORY_WRITE_BIT, api.VK_ACCESS_TRANSFER_READ_BIT))
        api.vkCmdCopyImageToBuffer(command_buffer, output, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, readback, 2, [
            api.VkBufferImageCopy(
                bufferOffset=0, imageSubresource=api.VkImageSubresourceLayers(
                    aspectMask=api.VK_IMAGE_ASPECT_PLANE_0_BIT, layerCount=1),
                imageExtent=api.VkExtent3D(size, size, 1)),
            api.VkBufferImageCopy(
                bufferOffset=size * size, imageSubresource=api.VkImageSubresourceLayers(
                    aspectMask=api.VK_IMAGE_ASPECT_PLANE_1_BIT, layerCount=1),
                imageExtent=api.VkExtent3D(size // 2, size // 2, 1))])

    made.run(copied)
    return made.read(readback_memory, size * size * 3 // 2)
