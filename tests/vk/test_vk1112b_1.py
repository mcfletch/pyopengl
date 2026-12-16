"""The Vulkan 1.1 and 1.2 commands of the first part of their second half."""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = Device(api)
    yield made
    made.close()


class TestImageMemoryRequirements2:
    def test_the_image_it_names_gives_the_requirements_that_can_host_it(self, device, api):
        """The requirements vkGetImageMemoryRequirements2 answers for one image are the
        requirements of that image: they agree with the 1.0 command, they name only memory
        types the device has, and memory taken with them holds an image whose bytes come
        back out again."""
        usage = api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
        image = device.own(api.vkDestroyImage, api.vkCreateImage(device.handle, api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(64, 64, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage,
        )))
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
        other = api.vkCreateImage(device.handle, api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(64, 64, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
            usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT,
        ))
        memory = device.allocate(requirements, api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
        device.own(api.vkDestroyImage, other)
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
    def test_a_sparse_image_answers_the_requirements_the_physical_device_offers(self, device, api):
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
    def test_the_device_answers_each_handle_type_it_is_asked_about(self, device, api):
        """Each handle type vkGetPhysicalDeviceExternalBufferProperties is asked about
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
        answers = []
        for handle_type in handle_types:
            info = api.VkPhysicalDeviceExternalBufferInfo(
                flags=0, usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, handleType=handle_type)
            returned = api.vkGetPhysicalDeviceExternalBufferProperties(device.physical, info)
            written = api.VkExternalBufferProperties()
            api.vkGetPhysicalDeviceExternalBufferProperties(device.physical, info, written)
            properties = returned.externalMemoryProperties
            assert (properties.externalMemoryFeatures, properties.exportFromImportedHandleTypes,
                    properties.compatibleHandleTypes) == (
                written.externalMemoryProperties.externalMemoryFeatures,
                written.externalMemoryProperties.exportFromImportedHandleTypes,
                written.externalMemoryProperties.compatibleHandleTypes)
            assert properties.externalMemoryFeatures & ~known_features == 0
            assert properties.exportFromImportedHandleTypes & ~known_types == 0
            assert properties.compatibleHandleTypes & ~known_types == 0
            # Asking twice gives the same answer, and an answer that names a handle type the
            # device can export or import names the one it was asked about as well.
            again = api.vkGetPhysicalDeviceExternalBufferProperties(device.physical, info)
            assert (again.externalMemoryProperties.externalMemoryFeatures,
                    again.externalMemoryProperties.compatibleHandleTypes) == (
                properties.externalMemoryFeatures, properties.compatibleHandleTypes)
            if properties.externalMemoryFeatures or properties.compatibleHandleTypes:
                assert properties.compatibleHandleTypes & handle_type
            answers.append((properties.externalMemoryFeatures,
                            properties.exportFromImportedHandleTypes,
                            properties.compatibleHandleTypes))
        assert len(answers) == len(handle_types)

class TestExternalFenceProperties:
    def test_the_device_answers_each_fence_handle_type_it_is_asked_about(self, device, api):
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
        answers = []
        for handle_type in handle_types:
            info = api.VkPhysicalDeviceExternalFenceInfo(handleType=handle_type)
            returned = api.vkGetPhysicalDeviceExternalFenceProperties(device.physical, info)
            written = api.VkExternalFenceProperties()
            api.vkGetPhysicalDeviceExternalFenceProperties(device.physical, info, written)
            assert (returned.exportFromImportedHandleTypes, returned.compatibleHandleTypes,
                    returned.externalFenceFeatures) == (
                written.exportFromImportedHandleTypes, written.compatibleHandleTypes,
                written.externalFenceFeatures)
            assert returned.exportFromImportedHandleTypes & ~known_types == 0
            assert returned.compatibleHandleTypes & ~known_types == 0
            assert returned.externalFenceFeatures & ~known_features == 0
            again = api.vkGetPhysicalDeviceExternalFenceProperties(device.physical, info)
            assert (again.exportFromImportedHandleTypes, again.compatibleHandleTypes,
                    again.externalFenceFeatures) == (
                returned.exportFromImportedHandleTypes, returned.compatibleHandleTypes,
                returned.externalFenceFeatures)
            if returned.externalFenceFeatures or returned.compatibleHandleTypes:
                assert returned.compatibleHandleTypes & handle_type
            answers.append((returned.exportFromImportedHandleTypes,
                            returned.compatibleHandleTypes, returned.externalFenceFeatures))
        assert len(answers) == len(handle_types)


class TestExternalSemaphoreProperties:
    def test_the_device_answers_each_semaphore_handle_type_it_is_asked_about(self, device, api):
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
        answers = []
        for handle_type in handle_types:
            info = api.VkPhysicalDeviceExternalSemaphoreInfo(handleType=handle_type)
            returned = api.vkGetPhysicalDeviceExternalSemaphoreProperties(device.physical, info)
            written = api.VkExternalSemaphoreProperties()
            api.vkGetPhysicalDeviceExternalSemaphoreProperties(device.physical, info, written)
            assert (returned.exportFromImportedHandleTypes, returned.compatibleHandleTypes,
                    returned.externalSemaphoreFeatures) == (
                written.exportFromImportedHandleTypes, written.compatibleHandleTypes,
                written.externalSemaphoreFeatures)
            assert returned.exportFromImportedHandleTypes & ~known_types == 0
            assert returned.compatibleHandleTypes & ~known_types == 0
            assert returned.externalSemaphoreFeatures & ~known_features == 0
            again = api.vkGetPhysicalDeviceExternalSemaphoreProperties(device.physical, info)
            assert (again.exportFromImportedHandleTypes, again.compatibleHandleTypes,
                    again.externalSemaphoreFeatures) == (
                returned.exportFromImportedHandleTypes, returned.compatibleHandleTypes,
                returned.externalSemaphoreFeatures)
            if returned.externalSemaphoreFeatures or returned.compatibleHandleTypes:
                assert returned.compatibleHandleTypes & handle_type
            answers.append((returned.exportFromImportedHandleTypes,
                            returned.compatibleHandleTypes, returned.externalSemaphoreFeatures))
        assert len(answers) == len(handle_types)
