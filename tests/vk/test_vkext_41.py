"""The commands of VK_KHR_video_queue and VK_KHR_video_decode_queue, through an H.264 session.

``tests/data/vk/solid.h264`` is one 64x64 intra frame of the colour (192, 32, 32).  The tests
query what the device decodes, make a session, give it memory and parameters, decode the frame
on the video decode queue and read the decoded planes back through the graphics queue.  A
device without a video decode queue skips them.
"""

import os

import pytest
from vkharness import DATA, IMPLEMENTATIONS, Api, require_device
from vkvideo import SIZE, Decoder, decode_frame, output_usage, parameters_of, picture_format, session_of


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


@pytest.fixture
def decoder(api):
    try:
        made = Decoder(api)
    except api.VkErrorVideoProfileOperationNotSupportedKHR:
        pytest.skip('the device does not decode H.264')
    yield made
    made.close()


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
        sps, pps = parameter_sets(api)
        _sps_unit, _pps_unit, slice_unit = stream()
        pixels = decode_frame(decoder, sps, pps, slice_unit)
        luma = set(pixels[:SIZE * SIZE])
        chroma = pixels[SIZE * SIZE:]
        blue_difference, red_difference = set(chroma[0::2]), set(chroma[1::2])
        assert len(luma) == 1 and 70 <= luma.pop() <= 100
        assert len(blue_difference) == 1 and blue_difference.pop() < 120
        assert len(red_difference) == 1 and red_difference.pop() > 170
        assert not decoder.made.messages, 'the validation layer reported:\n%s' % '\n'.join(decoder.made.messages)
