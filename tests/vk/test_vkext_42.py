"""The commands of VK_KHR_video_encode_queue, through an H.264 baseline session.

The tests query the quality levels, make a session and parameters, read back the sequence and
picture parameter sets the driver writes for them, encode one intra frame of a solid colour on
the video encode queue and decode the bytes it produced on the video decode queue.  A device
without a video encode queue skips them.
"""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device
from vkvideo import Decoder, decode_frame

EXTENSIONS = ('VK_KHR_video_queue', 'VK_KHR_video_encode_queue', 'VK_KHR_video_encode_h264')
#: The encode input picture is a multiple of the macroblock size the device asks for.
SIZE = 128
#: The Y, Cb and Cr samples of the frame: a dark red.
YCBCR = (85, 104, 198)


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


class Encoder:
    """A device with a video encode queue and the H.264 baseline encode profile."""

    def __init__(self, api):
        self.api = api
        self.made = made = Device(api, extensions=EXTENSIONS, vulkan12={'hostQueryReset': True},
                                  extra_queues=(api.VK_QUEUE_VIDEO_ENCODE_BIT_KHR,))
        self.family = made.extra_families[0]
        self.h264 = api.VkVideoEncodeH264ProfileInfoKHR(stdProfileIdc=api.STD_VIDEO_H264_PROFILE_IDC_BASELINE)
        self.usage = api.VkVideoEncodeUsageInfoKHR(
            pNext=self.h264, tuningMode=api.VK_VIDEO_ENCODE_TUNING_MODE_DEFAULT_KHR)
        self.profile = api.VkVideoProfileInfoKHR(
            pNext=self.usage, videoCodecOperation=api.VK_VIDEO_CODEC_OPERATION_ENCODE_H264_BIT_KHR,
            chromaSubsampling=api.VK_VIDEO_CHROMA_SUBSAMPLING_420_BIT_KHR,
            lumaBitDepth=api.VK_VIDEO_COMPONENT_BIT_DEPTH_8_BIT_KHR,
            chromaBitDepth=api.VK_VIDEO_COMPONENT_BIT_DEPTH_8_BIT_KHR)
        self.h264_capabilities = api.VkVideoEncodeH264CapabilitiesKHR()
        self.encode_capabilities = api.VkVideoEncodeCapabilitiesKHR(pNext=self.h264_capabilities)
        self.capabilities = api.VkVideoCapabilitiesKHR(pNext=self.encode_capabilities)
        api.vkGetPhysicalDeviceVideoCapabilitiesKHR(made.physical, self.profile, self.capabilities)

    def close(self):
        self.made.close()


@pytest.fixture
def encoder(api):
    try:
        made = Encoder(api)
    except api.VkErrorVideoProfileOperationNotSupportedKHR:
        pytest.skip('the device does not encode H.264')
    yield made
    made.close()


def format_for(encoder, usage):
    """The format the device offers for images of ``usage`` in the encode profile."""
    api = encoder.api
    listed = api.VkVideoProfileListInfoKHR(profileCount=1, pProfiles=[encoder.profile])
    found = api.vkGetPhysicalDeviceVideoFormatPropertiesKHR(
        encoder.made.physical, api.VkPhysicalDeviceVideoFormatInfoKHR(pNext=listed, imageUsage=usage))
    if not found:
        pytest.skip('the device lists no format for these encode usages')
    return found[0].format


def source_usage(api):
    return api.VK_IMAGE_USAGE_VIDEO_ENCODE_SRC_BIT_KHR | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT


def sequence_parameter_set(api):
    """A baseline sequence parameter set for pictures of ``SIZE`` pixels."""
    return api.StdVideoH264SequenceParameterSet(
        flags=api.StdVideoH264SpsFlags(constraint_set0_flag=1, constraint_set1_flag=1,
                                       direct_8x8_inference_flag=1, frame_mbs_only_flag=1),
        profile_idc=api.STD_VIDEO_H264_PROFILE_IDC_BASELINE, level_idc=api.STD_VIDEO_H264_LEVEL_IDC_2_0,
        chroma_format_idc=api.STD_VIDEO_H264_CHROMA_FORMAT_IDC_420, seq_parameter_set_id=0,
        log2_max_frame_num_minus4=0, pic_order_cnt_type=api.STD_VIDEO_H264_POC_TYPE_2,
        max_num_ref_frames=1, pic_width_in_mbs_minus1=SIZE // 16 - 1,
        pic_height_in_map_units_minus1=SIZE // 16 - 1)


def picture_parameter_set(api):
    return api.StdVideoH264PictureParameterSet(
        flags=api.StdVideoH264PpsFlags(deblocking_filter_control_present_flag=1),
        seq_parameter_set_id=0, pic_parameter_set_id=0)


def encode_session(encoder):
    """A session over ``encoder``'s profile with its memory bound, and its parameters."""
    api, made = encoder.api, encoder.made
    format = format_for(encoder, source_usage(api))
    reference_format = format_for(encoder, api.VK_IMAGE_USAGE_VIDEO_ENCODE_DPB_BIT_KHR)
    session = made.own(api.vkDestroyVideoSessionKHR, api.vkCreateVideoSessionKHR(
        made.handle, api.VkVideoSessionCreateInfoKHR(
            queueFamilyIndex=encoder.family, pVideoProfile=encoder.profile, pictureFormat=format,
            maxCodedExtent=api.VkExtent2D(SIZE, SIZE), referencePictureFormat=reference_format,
            maxDpbSlots=2, maxActiveReferencePictures=1,
            pStdHeaderVersion=encoder.capabilities.stdHeaderVersion)))
    binds = []
    for each in api.vkGetVideoSessionMemoryRequirementsKHR(made.handle, session):
        binds.append(api.VkBindVideoSessionMemoryInfoKHR(
            memoryBindIndex=each.memoryBindIndex, memory=made.allocate(each.memoryRequirements, 0),
            memoryOffset=0, memorySize=each.memoryRequirements.size))
    api.vkBindVideoSessionMemoryKHR(made.handle, session, len(binds), binds)
    sps, pps = sequence_parameter_set(api), picture_parameter_set(api)
    added = api.VkVideoEncodeH264SessionParametersAddInfoKHR(
        stdSPSCount=1, pStdSPSs=[sps], stdPPSCount=1, pStdPPSs=[pps])
    created = api.VkVideoEncodeH264SessionParametersCreateInfoKHR(
        maxStdSPSCount=1, maxStdPPSCount=1, pParametersAddInfo=added)
    quality = api.VkVideoEncodeQualityLevelInfoKHR(pNext=created, qualityLevel=0)
    parameters = made.own(api.vkDestroyVideoSessionParametersKHR, api.vkCreateVideoSessionParametersKHR(
        made.handle, api.VkVideoSessionParametersCreateInfoKHR(pNext=quality, videoSession=session)))
    return session, parameters, (sps, pps)


class TestQualityLevelProperties:
    def test_every_quality_level_the_device_counts_has_properties(self, encoder, api):
        """vkGetPhysicalDeviceVideoEncodeQualityLevelPropertiesKHR answers for each of the
        quality levels the capabilities count, filling the H.264 structure chained to it with
        a rate control mode and a preferred maximum number of reference pictures."""
        count = encoder.encode_capabilities.maxQualityLevels
        assert count >= 1
        for level in range(count):
            h264 = api.VkVideoEncodeH264QualityLevelPropertiesKHR()
            properties = api.VkVideoEncodeQualityLevelPropertiesKHR(pNext=h264)
            info = api.VkPhysicalDeviceVideoEncodeQualityLevelInfoKHR(
                pVideoProfile=encoder.profile, qualityLevel=level)
            returned = api.vkGetPhysicalDeviceVideoEncodeQualityLevelPropertiesKHR(
                encoder.made.physical, info, properties)
            assert returned is properties
            assert properties.preferredRateControlMode in (
                api.VK_VIDEO_ENCODE_RATE_CONTROL_MODE_DEFAULT_KHR,
                api.VK_VIDEO_ENCODE_RATE_CONTROL_MODE_DISABLED_BIT_KHR,
                api.VK_VIDEO_ENCODE_RATE_CONTROL_MODE_CBR_BIT_KHR,
                api.VK_VIDEO_ENCODE_RATE_CONTROL_MODE_VBR_BIT_KHR)


class TestEncodedSessionParameters:
    def test_the_driver_writes_the_parameter_sets_in_the_form_a_stream_carries_them(self, encoder, api):
        """vkGetEncodedVideoSessionParametersKHR returns the bytes of the sequence and picture
        parameter sets of the session parameters: a sequence parameter set unit and a picture
        parameter set unit, each behind a start code, and the call that asks only for the size
        the same call twice gives the same bytes."""
        made = encoder.made
        _session, parameters, _sets = encode_session(encoder)
        h264 = api.VkVideoEncodeH264SessionParametersGetInfoKHR(
            writeStdSPS=api.VK_TRUE, writeStdPPS=api.VK_TRUE, stdSPSId=0, stdPPSId=0)
        info = api.VkVideoEncodeSessionParametersGetInfoKHR(pNext=h264, videoSessionParameters=parameters)
        feedback_h264 = api.VkVideoEncodeH264SessionParametersFeedbackInfoKHR()
        wanted = api.VkVideoEncodeSessionParametersFeedbackInfoKHR(pNext=feedback_h264)
        feedback, data = api.vkGetEncodedVideoSessionParametersKHR(made.handle, info, wanted)
        assert feedback is wanted
        assert len(data) > 0
        data = bytes(data)
        units = [unit for unit in data.replace(b'\x00\x00\x00\x01', b'\x00\x00\x01').split(b'\x00\x00\x01') if unit]
        assert [unit[0] & 31 for unit in units] == [7, 8]
        assert feedback_h264.hasStdSPSOverrides in (0, 1)
        _, again = api.vkGetEncodedVideoSessionParametersKHR(made.handle, info)
        assert bytes(again) == bytes(data)
        assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)


def encode_image(encoder, usage, shared=()):
    """An image of ``usage`` in the encode profile, bound to memory, and a view of it."""
    api, made = encoder.api, encoder.made
    format = format_for(encoder, usage)
    listed = api.VkVideoProfileListInfoKHR(profileCount=1, pProfiles=[encoder.profile])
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


def layout_barrier(api, command_buffer, image, old, new, access=(0, 0)):
    """A barrier moving every plane of ``image`` from layout ``old`` to ``new``."""
    api.vkCmdPipelineBarrier(
        command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
        0, 0, None, 0, None, 1, [api.VkImageMemoryBarrier(
            oldLayout=old, newLayout=new, srcAccessMask=access[0], dstAccessMask=access[1],
            srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
            image=image, subresourceRange=api.VkImageSubresourceRange(
                aspectMask=api.VK_IMAGE_ASPECT_PLANE_0_BIT | api.VK_IMAGE_ASPECT_PLANE_1_BIT,
                levelCount=1, layerCount=1))])


def solid_source(encoder):
    """An encode source image of ``YCBCR`` over the whole picture, ready for the encode queue."""
    api, made = encoder.api, encoder.made
    image, view = encode_image(encoder, source_usage(api), (made.family, encoder.family))
    planes = bytes([YCBCR[0]]) * (SIZE * SIZE) + bytes([YCBCR[1], YCBCR[2]]) * (SIZE * SIZE // 4)
    staging, _ = made.buffer(len(planes), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=planes)

    def upload(command_buffer):
        layout_barrier(api, command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED,
                       api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
        api.vkCmdCopyBufferToImage(command_buffer, staging, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 2, [
            api.VkBufferImageCopy(
                bufferOffset=0, imageSubresource=api.VkImageSubresourceLayers(
                    aspectMask=api.VK_IMAGE_ASPECT_PLANE_0_BIT, layerCount=1),
                imageExtent=api.VkExtent3D(SIZE, SIZE, 1)),
            api.VkBufferImageCopy(
                bufferOffset=SIZE * SIZE, imageSubresource=api.VkImageSubresourceLayers(
                    aspectMask=api.VK_IMAGE_ASPECT_PLANE_1_BIT, layerCount=1),
                imageExtent=api.VkExtent3D(SIZE // 2, SIZE // 2, 1))])
        layout_barrier(api, command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                       api.VK_IMAGE_LAYOUT_VIDEO_ENCODE_SRC_KHR,
                       (api.VK_ACCESS_TRANSFER_WRITE_BIT, api.VK_ACCESS_MEMORY_READ_BIT))

    made.run(upload)
    return image, view


class TestEncodeVideo:
    def test_a_solid_frame_is_encoded_and_decodes_to_the_colour_it_was_given(self, encoder, api):
        """vkCmdControlVideoCodingKHR sets the quality level and disables rate control, and
        vkCmdEncodeVideoKHR encodes an intra frame of a solid colour into a buffer, the
        offset and size of what it wrote coming back through a video encode feedback query.
        The slice unit is an IDR slice, and the video decode queue, given the parameter sets
        the encoder was given, decodes it to planes of that colour."""
        made = encoder.made
        session, parameters, (sps, pps) = encode_session(encoder)
        source, source_view = solid_source(encoder)
        held, held_view = encode_image(encoder, api.VK_IMAGE_USAGE_VIDEO_ENCODE_DPB_BIT_KHR)
        listed = api.VkVideoProfileListInfoKHR(profileCount=1, pProfiles=[encoder.profile])
        size = 1 << 16
        bitstream = api.vkCreateBuffer(made.handle, api.VkBufferCreateInfo(
            pNext=listed, size=size, usage=api.VK_BUFFER_USAGE_VIDEO_ENCODE_DST_BIT_KHR))
        bitstream_memory = made.allocate(
            api.vkGetBufferMemoryRequirements(made.handle, bitstream),
            api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
        made.own(api.vkDestroyBuffer, bitstream)
        api.vkBindBufferMemory(made.handle, bitstream, bitstream_memory, 0)
        feedback_flags = (api.VK_VIDEO_ENCODE_FEEDBACK_BITSTREAM_BUFFER_OFFSET_BIT_KHR
                          | api.VK_VIDEO_ENCODE_FEEDBACK_BITSTREAM_BYTES_WRITTEN_BIT_KHR)
        feedback = api.VkQueryPoolVideoEncodeFeedbackCreateInfoKHR(pNext=encoder.profile,
                                                                   encodeFeedbackFlags=feedback_flags)
        pool = made.own(api.vkDestroyQueryPool, api.vkCreateQueryPool(made.handle, api.VkQueryPoolCreateInfo(
            pNext=feedback, queryType=api.VK_QUERY_TYPE_VIDEO_ENCODE_FEEDBACK_KHR, queryCount=1)))
        api.vkResetQueryPool(made.handle, pool, 0, 1)

        def resource(view):
            return api.VkVideoPictureResourceInfoKHR(
                codedOffset=api.VkOffset2D(0, 0), codedExtent=api.VkExtent2D(SIZE, SIZE), baseArrayLayer=0,
                imageViewBinding=view)

        reference = api.StdVideoEncodeH264ReferenceInfo(
            primary_pic_type=api.STD_VIDEO_H264_PICTURE_TYPE_IDR, FrameNum=0, PicOrderCnt=0)
        dpb = api.VkVideoEncodeH264DpbSlotInfoKHR(pStdReferenceInfo=reference)
        setup = api.VkVideoReferenceSlotInfoKHR(pNext=dpb, slotIndex=0, pPictureResource=resource(held_view))
        activating = api.VkVideoReferenceSlotInfoKHR(pNext=dpb, slotIndex=-1, pPictureResource=resource(held_view))
        lists = api.StdVideoEncodeH264ReferenceListsInfo()
        for index in range(len(lists.RefPicList0)):
            lists.RefPicList0[index] = lists.RefPicList1[index] = api.STD_VIDEO_H264_NO_REFERENCE_PICTURE
        picture = api.StdVideoEncodeH264PictureInfo(
            flags=api.StdVideoEncodeH264PictureInfoFlags(IdrPicFlag=1, is_reference=1),
            seq_parameter_set_id=0, pic_parameter_set_id=0, idr_pic_id=0,
            primary_pic_type=api.STD_VIDEO_H264_PICTURE_TYPE_IDR, frame_num=0, PicOrderCnt=0, pRefLists=lists)
        header = api.StdVideoEncodeH264SliceHeader(slice_type=api.STD_VIDEO_H264_SLICE_TYPE_I)
        slice_info = api.VkVideoEncodeH264NaluSliceInfoKHR(constantQp=26, pStdSliceHeader=header)
        h264_picture = api.VkVideoEncodeH264PictureInfoKHR(
            naluSliceEntryCount=1, pNaluSliceEntries=[slice_info], pStdPictureInfo=picture)
        encode = api.VkVideoEncodeInfoKHR(
            pNext=h264_picture, dstBuffer=bitstream, dstBufferOffset=0, dstBufferRange=size,
            srcPictureResource=resource(source_view), pSetupReferenceSlot=setup)
        quality = api.VkVideoEncodeQualityLevelInfoKHR(qualityLevel=0)
        rate = api.VkVideoEncodeRateControlInfoKHR(
            pNext=quality, rateControlMode=api.VK_VIDEO_ENCODE_RATE_CONTROL_MODE_DISABLED_BIT_KHR)

        def encoded(command_buffer):
            layout_barrier(api, command_buffer, held, api.VK_IMAGE_LAYOUT_UNDEFINED,
                           api.VK_IMAGE_LAYOUT_VIDEO_ENCODE_DPB_KHR)
            api.vkCmdBeginVideoCodingKHR(command_buffer, api.VkVideoBeginCodingInfoKHR(
                videoSession=session, videoSessionParameters=parameters,
                referenceSlotCount=1, pReferenceSlots=[activating]))
            api.vkCmdControlVideoCodingKHR(command_buffer, api.VkVideoCodingControlInfoKHR(
                pNext=rate, flags=(api.VK_VIDEO_CODING_CONTROL_RESET_BIT_KHR
                                   | api.VK_VIDEO_CODING_CONTROL_ENCODE_RATE_CONTROL_BIT_KHR
                                   | api.VK_VIDEO_CODING_CONTROL_ENCODE_QUALITY_LEVEL_BIT_KHR)))
            api.vkCmdBeginQuery(command_buffer, pool, 0, 0)
            api.vkCmdEncodeVideoKHR(command_buffer, encode)
            api.vkCmdEndQuery(command_buffer, pool, 0)
            api.vkCmdEndVideoCodingKHR(command_buffer, api.VkVideoEndCodingInfoKHR())

        made.run(encoded, family=encoder.family)
        results = (ctypes.c_uint64 * 3)()
        assert api.vkGetQueryPoolResults(
            made.handle, pool, 0, 1, ctypes.sizeof(results), results, ctypes.sizeof(results),
            api.VK_QUERY_RESULT_64_BIT | api.VK_QUERY_RESULT_WAIT_BIT
            | api.VK_QUERY_RESULT_WITH_STATUS_BIT_KHR) == api.VK_SUCCESS
        offset, written, status = results
        assert status == api.VK_QUERY_RESULT_STATUS_COMPLETE_KHR
        assert 0 < written <= size
        data = made.read(bitstream_memory, offset + written)[offset:]
        assert data[:3] == b'\x00\x00\x01' or data[:4] == b'\x00\x00\x00\x01'
        units = [unit for unit in data.replace(b'\x00\x00\x00\x01', b'\x00\x00\x01').split(b'\x00\x00\x01') if unit]
        slice_units = [unit for unit in units if unit[0] & 31 == 5]
        assert len(slice_units) == 1
        # The decode queue reads the slice with the parameter sets the encoder was given.
        try:
            decoder = Decoder(api)
        except api.VkErrorVideoProfileOperationNotSupportedKHR:
            pytest.skip('the device does not decode H.264')
        try:
            pixels = decode_frame(decoder, sps, pps, slice_units[0].rstrip(b'\x00'), SIZE)
        finally:
            decoder.close()
        luma, chroma = pixels[:SIZE * SIZE], pixels[SIZE * SIZE:]
        assert all(abs(value - YCBCR[0]) <= 3 for value in luma)
        assert all(abs(value - YCBCR[1]) <= 3 for value in chroma[0::2])
        assert all(abs(value - YCBCR[2]) <= 3 for value in chroma[1::2])
        assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
