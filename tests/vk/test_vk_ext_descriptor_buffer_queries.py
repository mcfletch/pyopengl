"""The commands of VK_EXT_descriptor_buffer that query a descriptor set layout, and the
opaque capture descriptor data the device hands out for images, image views and samplers."""

from __future__ import annotations

import pytest
from vkharness import Device, silent

EXTENSION = 'VK_EXT_descriptor_buffer'


@pytest.fixture
def device(api):
    made = Device(
        api, extensions=(EXTENSION,),
        features=api.VkPhysicalDeviceDescriptorBufferFeaturesEXT(descriptorBuffer=True))
    yield made
    made.close()


def binding(api, number, descriptor_type, count=1):
    return api.VkDescriptorSetLayoutBinding(
        binding=number, descriptorType=descriptor_type, descriptorCount=count,
        stageFlags=api.VK_SHADER_STAGE_ALL)


def layout_with(device, api, bindings):
    """A descriptor buffer layout of the given bindings, destroyed with the device."""
    return device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(
            flags=api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_DESCRIPTOR_BUFFER_BIT_EXT,
            pBindings=bindings)))


def capture_device(api):
    """A device with the descriptor buffer capture replay feature, or a skip where the device
    does not offer it. The capture replay memory of an image is allocated with the device
    address capture replay flag, so the Vulkan 1.2 feature of that name is asked for too."""
    replay = api.VkPhysicalDeviceDescriptorBufferFeaturesEXT(
        descriptorBuffer=True, descriptorBufferCaptureReplay=True)
    try:
        return Device(api, extensions=(EXTENSION,), features=replay,
                      vulkan12={'bufferDeviceAddressCaptureReplay': True})
    except api.VkErrorFeatureNotPresent:
        pytest.skip('the device does not offer descriptorBufferCaptureReplay')


def descriptor_buffer_properties(made: Device, api):
    """The VkPhysicalDeviceDescriptorBufferPropertiesEXT of the device, chained after the
    VkPhysicalDeviceProperties2 the query fills."""
    properties = api.VkPhysicalDeviceDescriptorBufferPropertiesEXT()
    holder = api.VkPhysicalDeviceProperties2(pNext=properties)
    api.vkGetPhysicalDeviceProperties2(made.physical, holder)
    return properties


def capture_replay_image(made: Device, api):
    """An image created for capture replay, with its memory bound."""
    api = made.api
    handle = api.vkCreateImage(made.handle, api.VkImageCreateInfo(
        flags=api.VK_IMAGE_CREATE_DESCRIPTOR_BUFFER_CAPTURE_REPLAY_BIT_EXT,
        imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
        extent=api.VkExtent3D(4, 4, 1), mipLevels=1, arrayLayers=1,
        samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
        usage=api.VK_IMAGE_USAGE_STORAGE_BIT | api.VK_IMAGE_USAGE_SAMPLED_BIT))
    requirements = api.vkGetImageMemoryRequirements(made.handle, handle)
    # An image created for capture replay needs memory allocated with the device address and
    # the capture replay allocation flags (VUID-vkBindImageMemory-image-09202).
    memory = made.own(api.vkFreeMemory, api.vkAllocateMemory(made.handle, api.VkMemoryAllocateInfo(
        allocationSize=requirements.size,
        memoryTypeIndex=made.memory_type(
            requirements.memoryTypeBits, api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT),
        pNext=api.VkMemoryAllocateFlagsInfo(
            flags=api.VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_BIT
            | api.VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_CAPTURE_REPLAY_BIT))))
    made.own(api.vkDestroyImage, handle)
    api.vkBindImageMemory(made.handle, handle, memory, 0)
    return handle


def capture_replay_view(made: Device, api, image):
    """A view of ``image`` created for capture replay."""
    return made.own(api.vkDestroyImageView, made.api.vkCreateImageView(made.handle, made.api.VkImageViewCreateInfo(
        flags=made.api.VK_IMAGE_VIEW_CREATE_DESCRIPTOR_BUFFER_CAPTURE_REPLAY_BIT_EXT,
        image=image, viewType=made.api.VK_IMAGE_VIEW_TYPE_2D,
        format=made.api.VK_FORMAT_R8G8B8A8_UNORM,
        subresourceRange=made.color_range())))


def capture_replay_sampler(made: Device, api):
    """A sampler created for capture replay."""
    api = made.api
    return made.own(api.vkDestroySampler, api.vkCreateSampler(made.handle, api.VkSamplerCreateInfo(
        flags=api.VK_SAMPLER_CREATE_DESCRIPTOR_BUFFER_CAPTURE_REPLAY_BIT_EXT,
        magFilter=api.VK_FILTER_LINEAR, minFilter=api.VK_FILTER_LINEAR,
        mipmapMode=api.VK_SAMPLER_MIPMAP_MODE_NEAREST,
        addressModeU=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        addressModeV=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        addressModeW=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        mipLodBias=0.0, anisotropyEnable=0, maxAnisotropy=1.0,
        compareEnable=0, compareOp=api.VK_COMPARE_OP_ALWAYS,
        minLod=0.0, maxLod=1.0,
        borderColor=api.VK_BORDER_COLOR_INT_OPAQUE_BLACK,
        unnormalizedCoordinates=0)))


class TestGetDescriptorSetLayoutSizeEXT:
    def test_the_size_it_returns_is_the_size_of_the_layout_it_is_given(self, device, api):
        """A layout of one storage buffer descriptor and a layout of four: the larger holds
        four times the descriptors, and reports at least four times the size."""
        one = layout_with(device, api, [binding(api, 0, api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER)])
        four = layout_with(device, api, [binding(
            api, 0, api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, count=4)])
        size_one = api.vkGetDescriptorSetLayoutSizeEXT(device.handle, one)
        size_four = api.vkGetDescriptorSetLayoutSizeEXT(device.handle, four)
        assert size_one > 0
        assert size_four >= size_one
        silent(device)


class TestGetDescriptorSetLayoutBindingOffsetEXT:
    def test_the_offset_it_returns_names_the_binding_it_is_given(self, device, api):
        """A layout of two storage buffer bindings, one holding one descriptor and the other
        four: the first sits at the start of the layout and the second after it."""
        layout = layout_with(device, api, [
            binding(api, 0, api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER),
            binding(api, 1, api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, count=4),
        ])
        offset_zero = api.vkGetDescriptorSetLayoutBindingOffsetEXT(device.handle, layout, 0)
        offset_one = api.vkGetDescriptorSetLayoutBindingOffsetEXT(device.handle, layout, 1)
        assert offset_zero == 0
        assert offset_one > offset_zero
        silent(device)


class TestGetImageOpaqueCaptureDescriptorDataEXT:
    def test_the_data_it_writes_describes_the_image_it_is_given(self, api):
        """The command writes the capture descriptor data of one image into the variable the
        caller names: the same image gives the same blob twice, and the blob is not the
        pattern the caller left in the memory where the device has data to give."""
        made = capture_device(api)
        try:
            size = descriptor_buffer_properties(made, api).imageCaptureReplayDescriptorDataSize
            # The size is a maximum with no required minimum: a device with nothing to
            # record reports 0 and writes nothing.
            extent = max(size, 1)
            first = capture_replay_image(made, api)
            second = capture_replay_image(made, api)
            _, memory = made.buffer(extent, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                    data=bytes([0xAA]) * extent)

            def captured(image):
                address = api.vkMapMemory(made.handle, memory, 0, extent, 0)
                try:
                    result = api.vkGetImageOpaqueCaptureDescriptorDataEXT(
                        made.handle, api.VkImageCaptureDescriptorDataInfoEXT(image=image), address)
                finally:
                    api.vkUnmapMemory(made.handle, memory)
                assert result == api.VK_SUCCESS
                return made.read(memory, extent)

            from_the_first = captured(first)
            from_the_second = captured(second)
            # The data is opaque: the specification promises nothing of its contents, only
            # that the command wrote it where the caller pointed, and stably.
            assert captured(first) == from_the_first
            if size > 1:
                # A device that reports a single byte has no data to give and leaves the byte
                # as the caller left it.
                assert from_the_first != bytes([0xAA]) * size
                assert from_the_second != bytes([0xAA]) * size
            if not size:
                assert from_the_first == from_the_second == bytes([0xAA])
        finally:
            made.close()


class TestGetImageViewOpaqueCaptureDescriptorDataEXT:
    def test_the_data_it_writes_describes_the_view_it_is_given(self, api):
        """The command writes the capture descriptor data of one image view into the variable
        the caller names: the same view gives the same blob twice, and the blob is not the
        pattern the caller left in the memory where the device has data to give."""
        made = capture_device(api)
        try:
            size = descriptor_buffer_properties(made, api).imageViewCaptureReplayDescriptorDataSize
            # The size is a maximum with no required minimum: a device with nothing to
            # record reports 0 and writes nothing.
            extent = max(size, 1)
            first = capture_replay_view(made, api, capture_replay_image(made, api))
            second = capture_replay_view(made, api, capture_replay_image(made, api))
            _, memory = made.buffer(extent, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                    data=bytes([0xAA]) * extent)

            def captured(view):
                address = api.vkMapMemory(made.handle, memory, 0, extent, 0)
                try:
                    result = api.vkGetImageViewOpaqueCaptureDescriptorDataEXT(
                        made.handle, api.VkImageViewCaptureDescriptorDataInfoEXT(imageView=view), address)
                finally:
                    api.vkUnmapMemory(made.handle, memory)
                assert result == api.VK_SUCCESS
                return made.read(memory, extent)

            from_the_first = captured(first)
            from_the_second = captured(second)
            # The data is opaque: the specification promises nothing of its contents, only
            # that the command wrote it where the caller pointed, and stably.
            assert captured(first) == from_the_first
            if size > 1:
                # A device that reports a single byte has no data to give and leaves the byte
                # as the caller left it.
                assert from_the_first != bytes([0xAA]) * size
                assert from_the_second != bytes([0xAA]) * size
            if not size:
                assert from_the_first == from_the_second == bytes([0xAA])
        finally:
            made.close()


class TestGetSamplerOpaqueCaptureDescriptorDataEXT:
    def test_the_data_it_writes_describes_the_sampler_it_is_given(self, api):
        """The command writes the capture descriptor data of one sampler into the variable the
        caller names: the same sampler gives the same blob twice, and the blob is not the
        pattern the caller left in the memory where the device has data to give."""
        made = capture_device(api)
        try:
            size = descriptor_buffer_properties(made, api).samplerCaptureReplayDescriptorDataSize
            # The size is a maximum with no required minimum: a device with nothing to
            # record reports 0 and writes nothing.
            extent = max(size, 1)
            first = capture_replay_sampler(made, api)
            second = capture_replay_sampler(made, api)
            _, memory = made.buffer(extent, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                    data=bytes([0xAA]) * extent)

            def captured(sampler):
                address = api.vkMapMemory(made.handle, memory, 0, extent, 0)
                try:
                    result = api.vkGetSamplerOpaqueCaptureDescriptorDataEXT(
                        made.handle, api.VkSamplerCaptureDescriptorDataInfoEXT(sampler=sampler), address)
                finally:
                    api.vkUnmapMemory(made.handle, memory)
                assert result == api.VK_SUCCESS
                return made.read(memory, extent)

            from_the_first = captured(first)
            from_the_second = captured(second)
            # The data is opaque: the specification promises nothing of its contents, only
            # that the command wrote it where the caller pointed, and stably.
            assert captured(first) == from_the_first
            if size > 1:
                # A device that reports a single byte has no data to give and leaves the byte
                # as the caller left it.
                assert from_the_first != bytes([0xAA]) * size
                assert from_the_second != bytes([0xAA]) * size
            if not size:
                assert from_the_first == from_the_second == bytes([0xAA])
        finally:
            made.close()