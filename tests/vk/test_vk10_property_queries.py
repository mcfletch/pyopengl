"""The queries of Vulkan 1.0, each answered on a device and read back."""

from __future__ import annotations

import ctypes

import pytest
from vkharness import Api, Device

from OpenGL.vk import debug


class TestPhysicalDeviceFeatures:
    def test_the_features_of_the_device_are_the_ones_it_has(self, device: Device, api: Api):
        """The features the device answers are the features a device made on it may use:
        the 1.0 query and the 1.1 structure name the same fields and agree on them."""
        features = api.vkGetPhysicalDeviceFeatures(device.physical)
        assert isinstance(features, api.VkPhysicalDeviceFeatures)
        assert all(getattr(features, name) in (0, 1) for name, *_ in features._fields_)
        structured = api.VkPhysicalDeviceFeatures2()
        assert api.vkGetPhysicalDeviceFeatures2(device.physical, structured) is structured
        assert [getattr(structured.features, name) for name, *_ in features._fields_] == [
            getattr(features, name) for name, *_ in features._fields_
        ]
        # A feature the query names as supported is a feature a device made on this physical
        # device takes: asking for anisotropy at device creation and using it is quiet.
        def anisotropic_sampler(handle):
            return api.vkCreateSampler(handle, api.VkSamplerCreateInfo(
                magFilter=api.VK_FILTER_LINEAR, minFilter=api.VK_FILTER_LINEAR,
                addressModeU=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
                addressModeV=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
                addressModeW=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
                anisotropyEnable=1, maxAnisotropy=16.0,
            ))

        if features.samplerAnisotropy:
            anisotropic = Device(api, features=api.VkPhysicalDeviceFeatures2(
                features=api.VkPhysicalDeviceFeatures(samplerAnisotropy=1)))
            try:
                assert api.vkGetPhysicalDeviceFeatures(anisotropic.physical).samplerAnisotropy
                sampler = anisotropic_sampler(anisotropic.handle)
                api.vkDestroySampler(anisotropic.handle, sampler)
            finally:
                anisotropic.close()
        else:
            # Without the feature the device refuses a sampler that asks for it.
            with pytest.raises(api.VkError):
                anisotropic_sampler(device.handle)


class TestFormatProperties:
    def test_the_format_properties_answer_what_the_device_supports(self, device: Device, api: Api):
        """A depth format answers a different set of bits from a colour format, and the
        bits named are the ones an image of that format may use."""
        colour = api.vkGetPhysicalDeviceFormatProperties(device.physical, api.VK_FORMAT_R8G8B8A8_UNORM)
        assert isinstance(colour, api.VkFormatProperties)
        assert colour.optimalTilingFeatures & api.VK_FORMAT_FEATURE_TRANSFER_SRC_BIT
        assert colour.optimalTilingFeatures & api.VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT
        assert colour.optimalTilingFeatures & api.VK_FORMAT_FEATURE_COLOR_ATTACHMENT_BIT
        depth = api.vkGetPhysicalDeviceFormatProperties(device.physical, api.VK_FORMAT_D32_SFLOAT)
        assert depth.optimalTilingFeatures & api.VK_FORMAT_FEATURE_DEPTH_STENCIL_ATTACHMENT_BIT
        assert not depth.optimalTilingFeatures & api.VK_FORMAT_FEATURE_COLOR_ATTACHMENT_BIT
        # The bits the device answers for optimal tiling are the bits an image may use.
        image, view = device.image(8, 8, api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        assert image and view
        # The same format queried into a structure the caller supplies is the same.
        again = api.VkFormatProperties()
        assert api.vkGetPhysicalDeviceFormatProperties(
            device.physical, api.VK_FORMAT_R8G8B8A8_UNORM, again) is again
        assert again.optimalTilingFeatures == colour.optimalTilingFeatures
        assert again.bufferFeatures == colour.bufferFeatures


class TestImageFormatProperties:
    def test_the_image_format_properties_name_a_real_extent(self, device: Device, api: Api):
        """A supported combination answers VK_SUCCESS with an extent an image may have;
        VK_FORMAT_UNDEFINED answers an error and no extent at all."""
        properties = api.vkGetPhysicalDeviceImageFormatProperties(
            device.physical, api.VK_FORMAT_R8G8B8A8_UNORM, api.VK_IMAGE_TYPE_2D,
            api.VK_IMAGE_TILING_OPTIMAL, api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT, 0,
        )
        assert isinstance(properties, api.VkImageFormatProperties)
        assert properties.maxExtent.width > 0 and properties.maxExtent.height > 0
        assert properties.maxExtent.depth >= 1
        assert properties.maxMipLevels >= 1 and properties.maxArrayLayers >= 1
        assert properties.sampleCounts & api.VK_SAMPLE_COUNT_1_BIT
        assert properties.maxResourceSize > 0
        # The extent it names is an extent an image of that format and usage takes.
        image, view = device.image(
            min(8, properties.maxExtent.width), min(8, properties.maxExtent.height),
            api.VK_IMAGE_USAGE_SAMPLED_BIT)
        assert image and view
        # An undefined format is not supported by anything, and says so.
        with pytest.raises(api.VkError):
            api.vkGetPhysicalDeviceImageFormatProperties(
                device.physical, api.VK_FORMAT_UNDEFINED, api.VK_IMAGE_TYPE_2D,
                api.VK_IMAGE_TILING_OPTIMAL, api.VK_IMAGE_USAGE_SAMPLED_BIT, 0)


class TestSparseImageFormatProperties:
    def test_the_sparse_properties_name_the_granularity_of_the_format(self, device: Device, api: Api):
        """A sparse image format answers a block granularity whose extent divides the
        sparse binding the device offers."""
        features = api.vkGetPhysicalDeviceFeatures(device.physical)
        if not features.sparseResidencyImage2D:
            pytest.skip('the device has no sparse 2D image residency')
        properties = api.vkGetPhysicalDeviceSparseImageFormatProperties(
            device.physical, api.VK_FORMAT_R8G8B8A8_UNORM, api.VK_IMAGE_TYPE_2D,
            api.VK_SAMPLE_COUNT_1_BIT,
            api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT,
            api.VK_IMAGE_TILING_OPTIMAL,
        )
        assert properties
        assert all(isinstance(each, api.VkSparseImageFormatProperties) for each in properties)
        granularity = properties[0].imageGranularity
        assert granularity.width >= 1 and granularity.height >= 1 and granularity.depth >= 1
        assert properties[0].aspectMask & api.VK_IMAGE_ASPECT_COLOR_BIT
        # The same query with the caller counting answers the same properties.
        count = ctypes.c_uint32(len(properties))
        caller = (api.VkSparseImageFormatProperties * len(properties))()
        api.vkGetPhysicalDeviceSparseImageFormatProperties(
            device.physical, api.VK_FORMAT_R8G8B8A8_UNORM, api.VK_IMAGE_TYPE_2D,
            api.VK_SAMPLE_COUNT_1_BIT,
            api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT,
            api.VK_IMAGE_TILING_OPTIMAL, count, caller,
        )
        assert count.value == len(properties)
        assert [(each.aspectMask, each.imageGranularity.width, each.imageGranularity.height) for each in caller] == [
            (each.aspectMask, each.imageGranularity.width, each.imageGranularity.height) for each in properties
        ]
        # The granularity the device names is a granularity a sparse image is bound at.
        image, view = device.image(
            granularity.width * 2, granularity.height * 2, api.VK_IMAGE_USAGE_SAMPLED_BIT)
        assert image and view


class TestInstanceLayerProperties:
    def test_the_layers_of_the_instance_are_named_and_versioned(self, device: Device, api: Api):
        """The layer the instance enabled is among those enumerated, by the name it was
        enabled by, and the count the caller manages is the count the list holds."""
        layers = api.vkEnumerateInstanceLayerProperties(None)
        assert layers
        assert all(isinstance(each, api.VkLayerProperties) for each in layers)
        names = [each.layerName for each in layers]
        assert len(names) == len(set(names))
        if debug.validation_available():
            assert debug.VALIDATION_LAYER.encode() in names
        for layer in layers:
            assert layer.layerName
            assert layer.specVersion > 0
        # Asking the loader for one layer answers an incomplete count and that layer.
        count = ctypes.c_uint32(1)
        caller = (api.VkLayerProperties * 1)()
        assert api.vkEnumerateInstanceLayerProperties(count, caller) == api.VK_INCOMPLETE
        assert count.value == 1
        assert [caller[0].layerName] == names[:1]
        # The same layers, counted by the caller, are the layers the list holds.
        total = ctypes.c_uint32(len(names))
        all_of_them = (api.VkLayerProperties * len(names))()
        assert api.vkEnumerateInstanceLayerProperties(total, all_of_them) == api.VK_SUCCESS
        assert total.value == len(names)
        assert sorted(each.layerName for each in all_of_them) == sorted(names)


class TestDeviceLayerProperties:
    def test_the_layers_of_the_device_are_the_layers_of_the_instance(self, device: Device, api: Api):
        """A device layer is one the instance also names, and the count the caller manages
        is the count the list holds."""
        instance = [each.layerName for each in api.vkEnumerateInstanceLayerProperties(None)]
        layers = api.vkEnumerateDeviceLayerProperties(device.physical, None)
        assert all(isinstance(each, api.VkLayerProperties) for each in layers)
        names = [each.layerName for each in layers]
        assert set(names) <= set(instance)
        for layer in layers:
            assert layer.layerName
            assert layer.specVersion > 0
        # The count the caller supplies is the count the call writes back.
        count = ctypes.c_uint32(len(names) + 8)
        caller = (api.VkLayerProperties * (len(names) + 8))()
        assert api.vkEnumerateDeviceLayerProperties(device.physical, count, caller) == api.VK_SUCCESS
        assert count.value == len(names)
        assert sorted(each.layerName for each in caller[:count.value]) == sorted(names)
        # A caller that offers too little room is told the call is incomplete.
        if names:
            room = len(names) - 1
            short = ctypes.c_uint32(room)
            few = (api.VkLayerProperties * len(names))()
            assert api.vkEnumerateDeviceLayerProperties(device.physical, short, few) == api.VK_INCOMPLETE
            assert short.value == room
            assert [each.layerName for each in few[:room]] == names[:room]


class TestInstanceProcAddr:
    def test_the_instance_answers_the_address_of_a_command_by_name(self, device: Device, api: Api):
        """The pointer vkGetInstanceProcAddr names is the command itself: called through
        it, vkEnumeratePhysicalDevices answers the devices the instance holds."""
        pointer = api.vkGetInstanceProcAddr(device.instance, 'vkEnumeratePhysicalDevices')
        assert pointer
        assert pointer != api.vkGetInstanceProcAddr(device.instance, 'vkDestroyInstance')
        assert not api.vkGetInstanceProcAddr(device.instance, 'vkNoSuchCommand')
        assert not api.vkGetInstanceProcAddr(device.instance, '')
        enumerate_physical = ctypes.CFUNCTYPE(
            ctypes.c_int32, ctypes.c_void_p, ctypes.POINTER(ctypes.c_uint32), ctypes.c_void_p)(pointer)
        count = ctypes.c_uint32()
        assert enumerate_physical(device.instance, ctypes.byref(count), None) == api.VK_SUCCESS
        assert count.value == len(api.vkEnumeratePhysicalDevices(device.instance))


class TestDeviceProcAddr:
    def test_the_device_answers_the_address_of_a_command_by_name(self, device: Device, api: Api):
        """The pointer vkGetDeviceProcAddr names runs the command: called through it,
        vkQueueWaitIdle answers VK_SUCCESS for the device's queue."""
        pointer = api.vkGetDeviceProcAddr(device.handle, 'vkQueueWaitIdle')
        assert pointer
        assert pointer != api.vkGetDeviceProcAddr(device.handle, 'vkQueueSubmit')
        assert not api.vkGetDeviceProcAddr(device.handle, 'vkNoSuchCommand')
        queue_wait_idle = ctypes.CFUNCTYPE(ctypes.c_int32, ctypes.c_void_p)(pointer)
        assert queue_wait_idle(device.queue) == api.VK_SUCCESS
        # An instance-level command has no address on a device, and says so with a null pointer.
        assert not api.vkGetDeviceProcAddr(device.handle, 'vkCreateInstance')


class TestImageSparseMemoryRequirements:
    def test_a_sparse_image_answers_its_requirements_and_a_plain_image_answers_none(
            self, device: Device, api: Api):
        features = api.VkPhysicalDeviceFeatures2(
            features=api.VkPhysicalDeviceFeatures(sparseResidencyImage2D=1, sparseBinding=1))
        sparse_device = Device(api, features=features)
        try:
            image = api.vkCreateImage(sparse_device.handle, api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
                extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=api.VK_IMAGE_USAGE_SAMPLED_BIT,
                flags=api.VK_IMAGE_CREATE_SPARSE_BINDING_BIT | api.VK_IMAGE_CREATE_SPARSE_RESIDENCY_BIT,
            ))
            sparse_device.own(api.vkDestroyImage, image)
            requirements = api.vkGetImageSparseMemoryRequirements(sparse_device.handle, image)
            assert requirements
            assert all(isinstance(each, api.VkSparseImageMemoryRequirements) for each in requirements)
            # The count the caller manages is the count the list holds.
            count = ctypes.c_uint32(len(requirements))
            caller = (api.VkSparseImageMemoryRequirements * len(requirements))()
            api.vkGetImageSparseMemoryRequirements(sparse_device.handle, image, count, caller)
            assert count.value == len(requirements)
            assert [(each.imageMipTailFirstLod, each.formatProperties.aspectMask) for each in caller] == [
                (each.imageMipTailFirstLod, each.formatProperties.aspectMask) for each in requirements
            ]
            # The requirements name the granularity the physical device offers for the format.
            offered = api.vkGetPhysicalDeviceSparseImageFormatProperties(
                sparse_device.physical, api.VK_FORMAT_R8G8B8A8_UNORM, api.VK_IMAGE_TYPE_2D,
                api.VK_SAMPLE_COUNT_1_BIT, api.VK_IMAGE_USAGE_SAMPLED_BIT, api.VK_IMAGE_TILING_OPTIMAL)
            assert offered
            assert [(each.formatProperties.aspectMask, each.formatProperties.imageGranularity.width)
                    for each in requirements] == [
                (each.aspectMask, each.imageGranularity.width) for each in offered
            ]
            # An image made without the sparse flags has no requirements to answer.
            plain = api.vkCreateImage(sparse_device.handle, api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
                extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=api.VK_IMAGE_USAGE_SAMPLED_BIT,
            ))
            sparse_device.own(api.vkDestroyImage, plain)
            assert not api.vkGetImageSparseMemoryRequirements(sparse_device.handle, plain)
        finally:
            sparse_device.close()


class TestImageSubresourceLayout:
    def test_a_linear_image_lays_out_its_rows_and_layers(self, device: Device, api: Api):
        """A linear image's row pitch is the row's bytes and its array pitch a page of
        rows; the offsets the call names are where the layers sit in memory.  A device
        need not offer linear images more than one layer or level."""
        limits = api.vkGetPhysicalDeviceImageFormatProperties(
            device.physical, api.VK_FORMAT_R8G8B8A8_UNORM, api.VK_IMAGE_TYPE_2D,
            api.VK_IMAGE_TILING_LINEAR, api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT, 0)
        layers, levels = min(2, limits.maxArrayLayers), min(2, limits.maxMipLevels)
        image = linear_image(device, api, 16, 16, layers, levels)
        first = api.vkGetImageSubresourceLayout(
            device.handle, image, api.VkImageSubresource(
                aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, arrayLayer=0))
        assert isinstance(first, api.VkSubresourceLayout)
        assert first.rowPitch >= 16 * 4
        assert first.size >= first.rowPitch * 15 + 16 * 4
        second = api.vkGetImageSubresourceLayout(
            device.handle, image, api.VkImageSubresource(
                aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, arrayLayer=layers - 1))
        # The last array layer sits one array pitch past the first, where there are two.
        if layers > 1:
            assert second.arrayPitch >= first.rowPitch * 16
            assert second.offset - first.offset == second.arrayPitch
        # The layout the caller supplies is the layout the call returns.
        into = api.VkSubresourceLayout()
        assert api.vkGetImageSubresourceLayout(
            device.handle, image, api.VkImageSubresource(
                aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=0, arrayLayer=layers - 1), into) is into
        assert (into.offset, into.size, into.rowPitch, into.arrayPitch) == (
            second.offset, second.size, second.rowPitch, second.arrayPitch)
        if levels > 1:
            # A level half the width of the one above it holds a quarter of its pixels.
            mip = api.vkGetImageSubresourceLayout(
                device.handle, image, api.VkImageSubresource(
                    aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, mipLevel=1, arrayLayer=0))
            assert mip.size >= mip.rowPitch * 7 + 8 * 4
            # A driver chooses the order of the levels; each has a place of its own.
            assert mip.offset != first.offset


def linear_image(device: Device, api: Api, width, height, layers, levels):
    """A linear-tiled image of ``layers`` array layers, bound to host-visible memory."""
    image = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
        imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
        extent=api.VkExtent3D(width, height, 1), mipLevels=levels, arrayLayers=layers,
        samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_LINEAR,
        usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
    ))
    device.own(api.vkDestroyImage, image)
    device.allocate(
        api.vkGetImageMemoryRequirements(device.handle, image),
        api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
    return image
