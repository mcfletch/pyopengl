"""The Vulkan 1.1 and 1.2 commands of the first part of their second half."""

from __future__ import annotations

import ctypes

from vkharness import Api, Device


def check_handle_type_answers(ask, make_answer, handle_types, known_features, known_types):
    """Every handle type in ``handle_types`` answers with the same three numbers however often
    it is asked: ``ask(handle_type, into)`` gives the export-from-imported handle types, the
    compatible handle types and the feature bits of the answer for ``handle_type``, written into
    ``into`` when it is given.  Each answer names only the bits ``known_types`` and
    ``known_features`` allow, a structure the caller made holds what the call returns, and an
    answer naming a capability names the handle type it was asked about."""
    for handle_type in handle_types:
        numbers = ask(handle_type)
        assert ask(handle_type, make_answer()) == numbers
        assert ask(handle_type) == numbers
        assert numbers[0] & ~known_types == 0
        assert numbers[1] & ~known_types == 0
        assert numbers[2] & ~known_features == 0
        if numbers[2] or numbers[1]:
            assert numbers[1] & handle_type


class TestImageMemoryRequirements2:
    def test_the_image_it_names_gives_the_requirements_that_can_host_it(self, device: Device, api: Api):
        """The requirements vkGetImageMemoryRequirements2 answers for one image are the
        requirements of that image: they agree with the 1.0 command, they name only memory
        types the device has, and memory taken with them holds an image whose bytes come
        back out again."""
        usage = api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT

        def make_image():
            return device.own(api.vkDestroyImage, api.vkCreateImage(device.handle, api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
                extent=api.VkExtent3D(64, 64, 1), mipLevels=1, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage,
            )))

        image = make_image()
        returned = api.vkGetImageMemoryRequirements2(
            device.handle, api.VkImageMemoryRequirementsInfo2(image=image))
        assert isinstance(returned, api.VkMemoryRequirements2)
        requirements = returned.memoryRequirements
        assert requirements.size > 0
        assert requirements.alignment and not (requirements.alignment & (requirements.alignment - 1))

        # The same call, given storage for its answer, writes the same bytes there.
        written = api.VkMemoryRequirements2()
        api.vkGetImageMemoryRequirements2(
            device.handle, api.VkImageMemoryRequirementsInfo2(image=image), written)
        assert (written.memoryRequirements.size, written.memoryRequirements.alignment,
                written.memoryRequirements.memoryTypeBits) == (
            requirements.size, requirements.alignment, requirements.memoryTypeBits)

        # The 1.0 command answers the same three numbers for the same image.
        plain = api.vkGetImageMemoryRequirements(device.handle, image)
        assert (plain.size, plain.alignment, plain.memoryTypeBits) == (
            requirements.size, requirements.alignment, requirements.memoryTypeBits)

        # A bit is set only where the device has that memory type.
        memory_properties = api.vkGetPhysicalDeviceMemoryProperties(device.physical)
        assert requirements.memoryTypeBits & ~(
            (1 << memory_properties.memoryTypeCount) - 1) == 0
        assert requirements.memoryTypeBits != 0

        # Memory taken with those requirements binds an image that reads back its bytes.
        other = make_image()
        memory = device.allocate(requirements, api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
        api.vkBindImageMemory(device.handle, other, memory, 0)

        pattern = bytes(range(256)) * 64
        source, source_memory = device.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                                              data=pattern)
        destination, destination_memory = device.buffer(
            len(pattern), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            device.transition(command_buffer, other, api.VK_IMAGE_LAYOUT_UNDEFINED,
                              api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
            api.vkCmdCopyBufferToImage(command_buffer, source, other,
                                        api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [
                                            api.VkBufferImageCopy(
                                                imageSubresource=api.VkImageSubresourceLayers(
                                                    aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                                                imageExtent=api.VkExtent3D(64, 64, 1))])
            device.transition(command_buffer, other, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                              api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, other, 64, 64, destination)

        device.run(record)
        assert device.read(destination_memory, len(pattern)) == pattern


class TestImageSparseMemoryRequirements2:
    def test_a_sparse_image_answers_the_requirements_the_physical_device_offers(self, device: Device, api: Api):
        """The sparse requirements vkGetImageSparseMemoryRequirements2 answers for an image
        are the ones of that image: the count it reports is the count of the list it returns,
        the array it writes holds the same numbers, and each answer names the granularity
        the physical device offers for the image's format, type and usage.  An image made
        without the sparse flags answers none."""
        features = api.VkPhysicalDeviceFeatures2(
            features=api.VkPhysicalDeviceFeatures(sparseResidencyImage2D=1, sparseBinding=1))
        sparse = Device(api, features=features)
        try:
            offered_format = api.VK_FORMAT_R8G8B8A8_UNORM
            image = api.vkCreateImage(sparse.handle, api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=offered_format,
                extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=api.VK_IMAGE_USAGE_SAMPLED_BIT,
                flags=api.VK_IMAGE_CREATE_SPARSE_BINDING_BIT | api.VK_IMAGE_CREATE_SPARSE_RESIDENCY_BIT,
            ))
            sparse.own(api.vkDestroyImage, image)
            requirements = api.vkGetImageSparseMemoryRequirements2(
                sparse.handle, api.VkImageSparseMemoryRequirementsInfo2(image=image))
            assert requirements
            assert all(isinstance(each, api.VkSparseImageMemoryRequirements2) for each in requirements)

            # The count the caller manages is the count of what the call returns, and the
            # array the caller provides holds the same answers.
            count = ctypes.c_uint32(len(requirements))
            caller = (api.VkSparseImageMemoryRequirements2 * len(requirements))()
            for each in caller:
                each.sType = api.VK_STRUCTURE_TYPE_SPARSE_IMAGE_MEMORY_REQUIREMENTS_2
            api.vkGetImageSparseMemoryRequirements2(
                sparse.handle, api.VkImageSparseMemoryRequirementsInfo2(image=image), count, caller)
            assert count.value == len(requirements)
            assert [(each.memoryRequirements.imageMipTailFirstLod, each.memoryRequirements.imageMipTailSize,
                     each.memoryRequirements.formatProperties.aspectMask) for each in caller] == [
                (each.memoryRequirements.imageMipTailFirstLod, each.memoryRequirements.imageMipTailSize,
                 each.memoryRequirements.formatProperties.aspectMask) for each in requirements
            ]

            # The answers name the granularity the physical device offers for this image.
            offered = api.vkGetPhysicalDeviceSparseImageFormatProperties(
                sparse.physical, offered_format, api.VK_IMAGE_TYPE_2D, api.VK_SAMPLE_COUNT_1_BIT,
                api.VK_IMAGE_USAGE_SAMPLED_BIT, api.VK_IMAGE_TILING_OPTIMAL)
            assert offered
            assert [(each.memoryRequirements.formatProperties.aspectMask,
                     each.memoryRequirements.formatProperties.imageGranularity.width)
                    for each in requirements] == [
                (each.aspectMask, each.imageGranularity.width)
                for each in offered
            ]

            # An image made without the sparse flags has no sparse requirements to answer.
            plain = api.vkCreateImage(sparse.handle, api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=offered_format,
                extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=api.VK_IMAGE_USAGE_SAMPLED_BIT,
            ))
            sparse.own(api.vkDestroyImage, plain)
            assert not api.vkGetImageSparseMemoryRequirements2(
                sparse.handle, api.VkImageSparseMemoryRequirementsInfo2(image=plain))
        finally:
            sparse.close()


class TestExternalBufferProperties:
    def test_the_device_answers_each_buffer_handle_type_it_is_asked_about(self, device: Device, api: Api):
        """Each buffer handle type vkGetPhysicalDeviceExternalBufferProperties is asked about
        answers with the properties of that handle type: nothing outside the bits the
        specification names for external memory, the same numbers in the structure the call
        returns and the one it writes for the caller, and the same numbers however often it
        is asked.  The validation layer, which checks the handle type the call was given,
        is quiet: a call that passed anything else would be reported there."""
        handle_types = [
            api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_FD_BIT,
            api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_DMA_BUF_BIT_EXT,
            api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_HOST_ALLOCATION_BIT_EXT,
            api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_ZIRCON_VMO_BIT_FUCHSIA,
        ]
        known_features = (api.VK_EXTERNAL_MEMORY_FEATURE_DEDICATED_ONLY_BIT
                          | api.VK_EXTERNAL_MEMORY_FEATURE_EXPORTABLE_BIT
                          | api.VK_EXTERNAL_MEMORY_FEATURE_IMPORTABLE_BIT)
        known_types = (api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_FD_BIT
                       | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_WIN32_BIT
                       | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT
                       | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_D3D11_TEXTURE_BIT
                       | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_D3D12_HEAP_BIT
                       | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_D3D12_RESOURCE_BIT
                       | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_DMA_BUF_BIT_EXT
                       | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_HOST_ALLOCATION_BIT_EXT
                       | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_ZIRCON_VMO_BIT_FUCHSIA)

        def ask(handle_type, into=None):
            info = api.VkPhysicalDeviceExternalBufferInfo(
                flags=0, usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, handleType=handle_type)
            properties = api.vkGetPhysicalDeviceExternalBufferProperties(
                device.physical, info, into).externalMemoryProperties
            return (properties.exportFromImportedHandleTypes, properties.compatibleHandleTypes,
                    properties.externalMemoryFeatures)

        check_handle_type_answers(ask, api.VkExternalBufferProperties, handle_types,
                                  known_features, known_types)


class TestExternalFenceProperties:
    def test_the_device_answers_each_fence_handle_type_it_is_asked_about(self, device: Device, api: Api):
        """Each fence handle type vkGetPhysicalDeviceExternalFenceProperties is asked about
        answers with the properties of that handle type: only the bits the specification
        names for external fences, the same three numbers in the structure the call returns
        and the one it writes for the caller, and the same numbers however often it is
        asked.  The validation layer, which checks the handle type the call was given, is
        quiet: a call that passed anything else would be reported there."""
        handle_types = [
            api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_FD_BIT,
            api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_WIN32_BIT,
            api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT,
            api.VK_EXTERNAL_FENCE_HANDLE_TYPE_SYNC_FD_BIT,
        ]
        known_features = (api.VK_EXTERNAL_FENCE_FEATURE_EXPORTABLE_BIT
                          | api.VK_EXTERNAL_FENCE_FEATURE_IMPORTABLE_BIT)
        known_types = (api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_FD_BIT
                       | api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_WIN32_BIT
                       | api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT
                       | api.VK_EXTERNAL_FENCE_HANDLE_TYPE_SYNC_FD_BIT)

        def ask(handle_type, into=None):
            info = api.VkPhysicalDeviceExternalFenceInfo(handleType=handle_type)
            properties = api.vkGetPhysicalDeviceExternalFenceProperties(device.physical, info, into)
            return (properties.exportFromImportedHandleTypes, properties.compatibleHandleTypes,
                    properties.externalFenceFeatures)

        check_handle_type_answers(ask, api.VkExternalFenceProperties, handle_types,
                                  known_features, known_types)


class TestExternalSemaphoreProperties:
    def test_the_device_answers_each_semaphore_handle_type_it_is_asked_about(self, device: Device, api: Api):
        """Each semaphore handle type vkGetPhysicalDeviceExternalSemaphoreProperties is asked
        about answers with the properties of that handle type: only the bits the
        specification names for external semaphores, the same three numbers in the structure
        the call returns and the one it writes for the caller, and the same numbers however
        often it is asked.  The validation layer, which checks the handle type the call was
        given, is quiet: a call that passed anything else would be reported there."""
        handle_types = [
            api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_FD_BIT,
            api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_WIN32_BIT,
            api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT,
            api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_SYNC_FD_BIT,
        ]
        known_features = (api.VK_EXTERNAL_SEMAPHORE_FEATURE_EXPORTABLE_BIT
                          | api.VK_EXTERNAL_SEMAPHORE_FEATURE_IMPORTABLE_BIT)
        known_types = (api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_FD_BIT
                       | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_WIN32_BIT
                       | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT
                       | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_SYNC_FD_BIT
                       | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_DRM_SYNCOBJ_BIT_EXT
                       | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_D3D11_FENCE_BIT
                       | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_D3D12_FENCE_BIT
                       | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_ZIRCON_EVENT_BIT_FUCHSIA)

        def ask(handle_type, into=None):
            info = api.VkPhysicalDeviceExternalSemaphoreInfo(handleType=handle_type)
            properties = api.vkGetPhysicalDeviceExternalSemaphoreProperties(device.physical, info, into)
            return (properties.exportFromImportedHandleTypes, properties.compatibleHandleTypes,
                    properties.externalSemaphoreFeatures)

        check_handle_type_answers(ask, api.VkExternalSemaphoreProperties, handle_types,
                                  known_features, known_types)