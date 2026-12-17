"""The commands of VK_KHR_video_queue and VK_KHR_video_decode_queue, through an H.264 session.

``tests/data/vk/solid.h264`` is one 64x64 intra frame of the colour (192, 32, 32).  The tests
query what the device decodes, make a session, give it memory and parameters, decode the frame
on the video decode queue and read the decoded planes back through the graphics queue.  A
device without a video decode queue skips them.
"""

import ctypes
import os

import pytest
from vkharness import DATA, IMPLEMENTATIONS, Api, Device, require_device

EXTENSIONS = ('VK_KHR_video_queue', 'VK_KHR_video_decode_queue', 'VK_KHR_video_decode_h264')
SIZE = 64
SLICE_OFFSET = 0


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def stream():
    """The slice unit of ``solid.h264`` with its start code, and the bytes before it."""
    with open(os.path.join(DATA, 'solid.h264'), 'rb') as handle:
        data = handle.read()
    units = data.split(b'\x00\x00\x00\x01')[1:]
    return units


class Decoder:
    """A device with a video decode queue and the H.264 profile the stream is in."""

    def __init__(self, api):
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


@pytest.fixture
def decoder(api):
    try:
        made = Decoder(api)
    except api.VkErrorVideoProfileOperationNotSupportedKHR:
        pytest.skip('the device does not decode H.264')
    yield made
    made.close()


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


def output_usage(api):
    """The usage of the picture a decode writes and a transfer copies from."""
    return api.VK_IMAGE_USAGE_VIDEO_DECODE_DST_BIT_KHR | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT


def video_image(decoder, usage, shared=()):
    """An image of ``usage`` in the decode profile, bound to memory, and a view of it; shared
    by the queue families ``shared`` where there are any."""
    api, made = decoder.api, decoder.made
    format = picture_format(decoder, usage)
    listed = api.VkVideoProfileListInfoKHR(profileCount=1, pProfiles=[decoder.profile])
    families = (ctypes.c_uint32 * max(len(shared), 1))(*shared)
    image = api.vkCreateImage(made.handle, api.VkImageCreateInfo(
        pNext=listed, imageType=api.VK_IMAGE_TYPE_2D, format=format, extent=api.VkExtent3D(SIZE, SIZE, 1),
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


def to_layout(api, command_buffer, image, old, new, access=(0, 0)):
    """A barrier moving every plane of ``image`` from layout ``old`` to ``new``."""
    api.vkCmdPipelineBarrier(
        command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
        0, 0, None, 0, None, 1, [api.VkImageMemoryBarrier(
            oldLayout=old, newLayout=new, srcAccessMask=access[0], dstAccessMask=access[1],
            srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
            image=image, subresourceRange=api.VkImageSubresourceRange(
                aspectMask=api.VK_IMAGE_ASPECT_PLANE_0_BIT | api.VK_IMAGE_ASPECT_PLANE_1_BIT,
                levelCount=1, layerCount=1))])


def parameter_sets(api):
    """The sequence and picture parameter sets ``solid.h264`` carries."""
    sps = api.StdVideoH264SequenceParameterSet(
        flags=api.StdVideoH264SpsFlags(constraint_set0_flag=1, constraint_set1_flag=1,
                                       direct_8x8_inference_flag=1, frame_mbs_only_flag=1),
        profile_idc=api.STD_VIDEO_H264_PROFILE_IDC_BASELINE, level_idc=api.STD_VIDEO_H264_LEVEL_IDC_1_0,
        chroma_format_idc=api.STD_VIDEO_H264_CHROMA_FORMAT_IDC_420, seq_parameter_set_id=0,
        log2_max_frame_num_minus4=0, pic_order_cnt_type=api.STD_VIDEO_H264_POC_TYPE_2,
        max_num_ref_frames=0, pic_width_in_mbs_minus1=SIZE // 16 - 1, pic_height_in_map_units_minus1=SIZE // 16 - 1)
    pps = api.StdVideoH264PictureParameterSet(
        flags=api.StdVideoH264PpsFlags(deblocking_filter_control_present_flag=1),
        seq_parameter_set_id=0, pic_parameter_set_id=0, pic_init_qp_minus26=-3, chroma_qp_index_offset=-2,
        second_chroma_qp_index_offset=-2)
    return sps, pps


def parameters_of(decoder, session, sps, pps, capacity=1):
    """Session parameters holding ``sps`` and ``pps``, room for ``capacity`` of each."""
    api, made = decoder.api, decoder.made
    added = api.VkVideoDecodeH264SessionParametersAddInfoKHR(
        stdSPSCount=1, pStdSPSs=[sps], stdPPSCount=1, pStdPPSs=[pps])
    created = api.VkVideoDecodeH264SessionParametersCreateInfoKHR(
        maxStdSPSCount=capacity, maxStdPPSCount=capacity, pParametersAddInfo=added)
    return made.own(api.vkDestroyVideoSessionParametersKHR, api.vkCreateVideoSessionParametersKHR(
        made.handle, api.VkVideoSessionParametersCreateInfoKHR(pNext=created, videoSession=session)))


class TestVideoCapabilities:
    def test_the_device_names_the_limits_of_h264_decoding(self, decoder, api):
        """vkGetPhysicalDeviceVideoCapabilitiesKHR fills the structure it is given, and
        its chained decode and H.264 structures: coded extents that bracket the stream's, the
        reference slots, the alignments of the bitstream buffer, and an H.264 level."""
        capabilities = decoder.capabilities
        assert capabilities.minCodedExtent.width <= SIZE <= capabilities.maxCodedExtent.width
        assert capabilities.minCodedExtent.height <= SIZE <= capabilities.maxCodedExtent.height
        assert capabilities.maxDpbSlots >= 1
        assert capabilities.minBitstreamBufferOffsetAlignment >= 1
        assert capabilities.minBitstreamBufferSizeAlignment >= 1
        assert decoder.h264_capabilities.maxLevelIdc >= api.STD_VIDEO_H264_LEVEL_IDC_1_0

    def test_the_formats_it_lists_carry_the_usage_that_was_asked(self, decoder, api):
        """vkGetPhysicalDeviceVideoFormatPropertiesKHR lists formats for a decode usage of the
        profile, each with the usage, an image type and a tiling it supports; the decode output
        and the reference pictures are asked for apart."""
        listed = api.VkVideoProfileListInfoKHR(profileCount=1, pProfiles=[decoder.profile])
        for usage in (output_usage(api), api.VK_IMAGE_USAGE_VIDEO_DECODE_DPB_BIT_KHR):
            found = api.vkGetPhysicalDeviceVideoFormatPropertiesKHR(
                decoder.made.physical, api.VkPhysicalDeviceVideoFormatInfoKHR(pNext=listed, imageUsage=usage))
            assert found
            for each in found:
                assert each.format != api.VK_FORMAT_UNDEFINED
                assert each.imageUsageFlags & usage == usage


class TestVideoSession:
    def test_a_session_is_made_given_memory_and_destroyed(self, decoder, api):
        """vkCreateVideoSessionKHR makes a session; vkGetVideoSessionMemoryRequirementsKHR
        lists the memory it needs, each with its own bind index and a size; vkBindVideoSessionMemoryKHR
        binds one allocation to each; the session is destroyed with its memory."""
        session = session_of(decoder)
        assert isinstance(session, api.VkVideoSessionKHR)
        assert session != 0
        requirements = api.vkGetVideoSessionMemoryRequirementsKHR(decoder.made.handle, session)
        assert len({each.memoryBindIndex for each in requirements}) == len(requirements)
        assert all(each.memoryRequirements.size > 0 for each in requirements)
        assert not decoder.made.messages, 'the validation layer reported:\n%s' % '\n'.join(decoder.made.messages)

    def test_parameters_are_made_updated_and_destroyed(self, decoder, api):
        """vkCreateVideoSessionParametersKHR makes parameters holding a sequence and a
        picture parameter set; vkUpdateVideoSessionParametersKHR adds a second pair with the
        next update sequence count; both are destroyed before the session."""
        made = decoder.made
        session = session_of(decoder)
        sps, pps = parameter_sets(api)
        parameters = parameters_of(decoder, session, sps, pps, capacity=4)
        assert isinstance(parameters, api.VkVideoSessionParametersKHR)
        second_sps, second_pps = parameter_sets(api)
        second_sps.seq_parameter_set_id = 1
        second_pps.seq_parameter_set_id = 1
        second_pps.pic_parameter_set_id = 1
        added = api.VkVideoDecodeH264SessionParametersAddInfoKHR(
            stdSPSCount=1, pStdSPSs=[second_sps], stdPPSCount=1, pStdPPSs=[second_pps])
        api.vkUpdateVideoSessionParametersKHR(
            made.handle, parameters, api.VkVideoSessionParametersUpdateInfoKHR(pNext=added, updateSequenceCount=1))
        assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)


class TestVideoCoding:
    def test_a_frame_is_decoded_and_its_planes_hold_the_colour_of_the_stream(self, decoder, api):
        """vkCmdBeginVideoCodingKHR, vkCmdControlVideoCodingKHR (reset), vkCmdDecodeVideoKHR and
        vkCmdEndVideoCodingKHR run on the video decode queue; the luma plane the decode wrote is
        uniform and dark red's luma, the chroma planes uniform and red-heavy."""
        made = decoder.made
        session = session_of(decoder)
        sps, pps = parameter_sets(api)
        parameters = parameters_of(decoder, session, sps, pps)
        sps_unit, pps_unit, slice_unit = stream()
        data = b'\x00\x00\x00\x01' + slice_unit
        alignment = decoder.capabilities.minBitstreamBufferSizeAlignment
        padded = data + bytes(-len(data) % alignment)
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
        # The picture the decode writes, shared with the graphics queue that reads it back, and
        # the picture it is held in as a reference.
        output, output_view = video_image(decoder, output_usage(api), (made.family, decoder.family))
        held, held_view = video_image(decoder, api.VK_IMAGE_USAGE_VIDEO_DECODE_DPB_BIT_KHR)
        def resource(view):
            return api.VkVideoPictureResourceInfoKHR(
                codedOffset=api.VkOffset2D(0, 0), codedExtent=api.VkExtent2D(SIZE, SIZE), baseArrayLayer=0,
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
            pStdPictureInfo=std_picture, sliceCount=1, pSliceOffsets=(ctypes.c_uint32 * 1)(SLICE_OFFSET))
        decode = api.VkVideoDecodeInfoKHR(
            pNext=h264_picture, srcBuffer=bitstream, srcBufferOffset=0, srcBufferRange=len(padded),
            dstPictureResource=written, pSetupReferenceSlot=setup)

        def decoded(command_buffer):
            to_layout(api, command_buffer, output, api.VK_IMAGE_LAYOUT_UNDEFINED,
                      api.VK_IMAGE_LAYOUT_VIDEO_DECODE_DST_KHR)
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
        readback, readback_memory = made.buffer(SIZE * SIZE * 3 // 2, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def copied(command_buffer):
            to_layout(api, command_buffer, output, api.VK_IMAGE_LAYOUT_VIDEO_DECODE_DST_KHR,
                      api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL,
                      (api.VK_ACCESS_MEMORY_WRITE_BIT, api.VK_ACCESS_TRANSFER_READ_BIT))
            api.vkCmdCopyImageToBuffer(command_buffer, output, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, readback, 2, [
                api.VkBufferImageCopy(
                    bufferOffset=0, imageSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_PLANE_0_BIT, layerCount=1),
                    imageExtent=api.VkExtent3D(SIZE, SIZE, 1)),
                api.VkBufferImageCopy(
                    bufferOffset=SIZE * SIZE, imageSubresource=api.VkImageSubresourceLayers(
                        aspectMask=api.VK_IMAGE_ASPECT_PLANE_1_BIT, layerCount=1),
                    imageExtent=api.VkExtent3D(SIZE // 2, SIZE // 2, 1))])

        made.run(copied)
        pixels = made.read(readback_memory, SIZE * SIZE * 3 // 2)
        luma = set(pixels[:SIZE * SIZE])
        chroma = pixels[SIZE * SIZE:]
        blue_difference, red_difference = set(chroma[0::2]), set(chroma[1::2])
        assert len(luma) == 1 and 70 <= luma.pop() <= 100
        assert len(blue_difference) == 1 and blue_difference.pop() < 120
        assert len(red_difference) == 1 and red_difference.pop() > 170
        assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
