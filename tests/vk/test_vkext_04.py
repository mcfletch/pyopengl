"""The KHR aliases of the external-capability and memory-requirements queries,
called through the instance and device extensions that name them.  Each test
cross-checks the KHR command against the core command it aliases, so a call
that passed the wrong structure, or read back the wrong fields, fails on a
value rather than on a handle."""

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


class TestGetPhysicalDeviceExternalFencePropertiesKHR:
    def test_the_khr_command_answers_what_the_core_command_answers(self, api):
        """VK_KHR_external_fence_capabilities: each fence handle type the device is asked
        about answers with the same three numbers through the KHR name and through the core
        name: the features of that handle type are bits of the specification's fence
        features, the compatible handle types name the one asked about where anything is
        offered, and the structure the call writes for the caller holds the same numbers."""
        made = Device(api, instance_extensions=('VK_KHR_external_fence_capabilities',))
        try:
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
            for handle_type in handle_types:
                info = api.VkPhysicalDeviceExternalFenceInfo(handleType=handle_type)
                khr = api.vkGetPhysicalDeviceExternalFencePropertiesKHR(
                    made.physical, info)
                assert isinstance(khr, api.VkExternalFenceProperties)
                core = api.vkGetPhysicalDeviceExternalFenceProperties(
                    made.physical, info)
                assert (khr.exportFromImportedHandleTypes, khr.compatibleHandleTypes,
                        khr.externalFenceFeatures) == (
                    core.exportFromImportedHandleTypes, core.compatibleHandleTypes,
                    core.externalFenceFeatures)
                written = api.VkExternalFenceProperties()
                api.vkGetPhysicalDeviceExternalFencePropertiesKHR(made.physical, info, written)
                assert (written.exportFromImportedHandleTypes, written.compatibleHandleTypes,
                        written.externalFenceFeatures) == (
                    khr.exportFromImportedHandleTypes, khr.compatibleHandleTypes,
                    khr.externalFenceFeatures)
                assert khr.externalFenceFeatures & ~known_features == 0
                assert khr.exportFromImportedHandleTypes & ~known_types == 0
                assert khr.compatibleHandleTypes & ~known_types == 0
                # Where the device can export or import this handle type, it names it as
                # compatible with itself.
                if khr.externalFenceFeatures or khr.compatibleHandleTypes:
                    assert khr.compatibleHandleTypes & handle_type
        finally:
            made.close()


class TestGetPhysicalDeviceExternalBufferPropertiesKHR:
    def test_the_khr_command_answers_what_the_core_command_answers(self, api):
        """VK_KHR_external_memory_capabilities: each handle type the device is asked about
        answers with the same numbers through the KHR name and through the core name: the
        external memory features are bits the specification names, the handle type sets are
        bits of the specification's handle types, and the structure the call writes for the
        caller holds the same numbers."""
        made = Device(api, instance_extensions=('VK_KHR_external_memory_capabilities',))
        try:
            handle_types = [
                api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_FD_BIT,
                api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_DMA_BUF_BIT_EXT,
                api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_HOST_ALLOCATION_BIT_EXT,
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
            for handle_type in handle_types:
                info = api.VkPhysicalDeviceExternalBufferInfo(
                    flags=0, usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, handleType=handle_type)
                khr = api.vkGetPhysicalDeviceExternalBufferPropertiesKHR(
                    made.physical, info)
                assert isinstance(khr, api.VkExternalBufferProperties)
                core = api.vkGetPhysicalDeviceExternalBufferProperties(
                    made.physical, info)
                properties = khr.externalMemoryProperties
                assert (properties.externalMemoryFeatures,
                        properties.exportFromImportedHandleTypes,
                        properties.compatibleHandleTypes) == (
                    core.externalMemoryProperties.externalMemoryFeatures,
                    core.externalMemoryProperties.exportFromImportedHandleTypes,
                    core.externalMemoryProperties.compatibleHandleTypes)
                written = api.VkExternalBufferProperties()
                api.vkGetPhysicalDeviceExternalBufferPropertiesKHR(made.physical, info, written)
                assert (written.externalMemoryProperties.externalMemoryFeatures,
                        written.externalMemoryProperties.exportFromImportedHandleTypes,
                        written.externalMemoryProperties.compatibleHandleTypes) == (
                    properties.externalMemoryFeatures,
                    properties.exportFromImportedHandleTypes,
                    properties.compatibleHandleTypes)
                assert properties.externalMemoryFeatures & ~known_features == 0
                assert properties.exportFromImportedHandleTypes & ~known_types == 0
                assert properties.compatibleHandleTypes & ~known_types == 0
                # Where the device can export or import this handle type, it names it as
                # compatible with itself.
                if properties.externalMemoryFeatures or properties.compatibleHandleTypes:
                    assert properties.compatibleHandleTypes & handle_type
        finally:
            made.close()


class TestGetPhysicalDeviceExternalSemaphorePropertiesKHR:
    def test_the_khr_command_answers_what_the_core_command_answers(self, api):
        """VK_KHR_external_semaphore_capabilities: each semaphore handle type the device is
        asked about answers with the same three numbers through the KHR name and through the
        core name: the semaphore features are bits the specification names, the handle type
        sets are bits of the specification's handle types, and the structure the call writes
        for the caller holds the same numbers."""
        made = Device(api, instance_extensions=('VK_KHR_external_semaphore_capabilities',))
        try:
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
            for handle_type in handle_types:
                info = api.VkPhysicalDeviceExternalSemaphoreInfo(handleType=handle_type)
                khr = api.vkGetPhysicalDeviceExternalSemaphorePropertiesKHR(
                    made.physical, info)
                assert isinstance(khr, api.VkExternalSemaphoreProperties)
                core = api.vkGetPhysicalDeviceExternalSemaphoreProperties(
                    made.physical, info)
                assert (khr.exportFromImportedHandleTypes, khr.compatibleHandleTypes,
                        khr.externalSemaphoreFeatures) == (
                    core.exportFromImportedHandleTypes, core.compatibleHandleTypes,
                    core.externalSemaphoreFeatures)
                written = api.VkExternalSemaphoreProperties()
                api.vkGetPhysicalDeviceExternalSemaphorePropertiesKHR(made.physical, info, written)
                assert (written.exportFromImportedHandleTypes, written.compatibleHandleTypes,
                        written.externalSemaphoreFeatures) == (
                    khr.exportFromImportedHandleTypes, khr.compatibleHandleTypes,
                    khr.externalSemaphoreFeatures)
                assert khr.externalSemaphoreFeatures & ~known_features == 0
                assert khr.exportFromImportedHandleTypes & ~known_types == 0
                assert khr.compatibleHandleTypes & ~known_types == 0
                # Where the device can export or import this handle type, it names it as
                # compatible with itself.
                if khr.externalSemaphoreFeatures or khr.compatibleHandleTypes:
                    assert khr.compatibleHandleTypes & handle_type
        finally:
            made.close()


class TestGetImageMemoryRequirements2KHR:
    def test_the_khr_command_answers_the_requirements_that_can_host_the_image(self, api):
        """VK_KHR_get_memory_requirements2: the requirements the KHR command names for an
        image are the requirements the core command names: they agree with the 1.0 command,
        they name only memory types the device has, and memory taken with them holds an
        image whose bytes come back out again."""
        made = Device(api, extensions=('VK_KHR_get_memory_requirements2',))
        try:
            usage = api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            image = made.own(api.vkDestroyImage, made.api.vkCreateImage(made.handle, made.api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
                extent=api.VkExtent3D(64, 64, 1), mipLevels=1, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage,
            )))
            returned = api.vkGetImageMemoryRequirements2KHR(
                made.handle, api.VkImageMemoryRequirementsInfo2(image=image))
            assert isinstance(returned, api.VkMemoryRequirements2)
            requirements = returned.memoryRequirements
            assert requirements.size > 0
            assert requirements.alignment and not (requirements.alignment & (requirements.alignment - 1))

            # The same call, given storage for its answer, writes the same bytes there.
            written = api.VkMemoryRequirements2()
            api.vkGetImageMemoryRequirements2KHR(
                made.handle, api.VkImageMemoryRequirementsInfo2(image=image), written)
            assert (written.memoryRequirements.size, written.memoryRequirements.alignment,
                    written.memoryRequirements.memoryTypeBits) == (
                requirements.size, requirements.alignment, requirements.memoryTypeBits)

            # The core command answers the same three numbers for the same image.
            core = api.vkGetImageMemoryRequirements2(
                made.handle, api.VkImageMemoryRequirementsInfo2(image=image))
            assert (core.memoryRequirements.size, core.memoryRequirements.alignment,
                    core.memoryRequirements.memoryTypeBits) == (
                requirements.size, requirements.alignment, requirements.memoryTypeBits)

            # The 1.0 command answers the same three numbers too.
            plain = api.vkGetImageMemoryRequirements(made.handle, image)
            assert (plain.size, plain.alignment, plain.memoryTypeBits) == (
                requirements.size, requirements.alignment, requirements.memoryTypeBits)

            # A bit is set only where the device has that memory type.
            memory_properties = api.vkGetPhysicalDeviceMemoryProperties(made.physical)
            assert requirements.memoryTypeBits & ~(
                (1 << memory_properties.memoryTypeCount) - 1) == 0
            assert requirements.memoryTypeBits != 0

            # Memory taken with those requirements binds an image that reads back its bytes.
            other = api.vkCreateImage(made.handle, api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
                extent=api.VkExtent3D(64, 64, 1), mipLevels=1, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=usage,
            ))
            made.own(api.vkDestroyImage, other)
            memory = made.allocate(requirements, api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
            api.vkBindImageMemory(made.handle, other, memory, 0)

            pattern = bytes(range(256)) * 64
            source, source_memory = made.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                                               data=pattern)
            destination, destination_memory = made.buffer(
                len(pattern), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

            def record(command_buffer):
                made.transition(command_buffer, other, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdCopyBufferToImage(command_buffer, source, other,
                                            api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [
                                                api.VkBufferImageCopy(
                                                    imageSubresource=api.VkImageSubresourceLayers(
                                                        aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                                                    imageExtent=api.VkExtent3D(64, 64, 1))])
                made.transition(command_buffer, other, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                made.copy_to_buffer(command_buffer, other, 64, 64, destination)

            made.run(record)
            assert made.read(destination_memory, len(pattern)) == pattern
        finally:
            made.close()


class TestGetImageSparseMemoryRequirements2KHR:
    def test_the_khr_command_answers_the_requirements_the_physical_device_offers(self, api):
        """VK_KHR_get_memory_requirements2: the sparse requirements the KHR command answers
        for a sparse image are the ones of that image: the count it reports is the count of
        the list it returns, the array it writes holds the same numbers, each answer names
        the granularity the physical device offers for the image's format, type and usage,
        and an image made without the sparse flags answers none."""
        made = Device(api, extensions=('VK_KHR_get_memory_requirements2',),
                      features=api.VkPhysicalDeviceFeatures2(features=api.VkPhysicalDeviceFeatures(
                          sparseResidencyImage2D=1, sparseBinding=1)))
        try:
            offered_format = api.VK_FORMAT_R8G8B8A8_UNORM
            image = made.api.vkCreateImage(made.handle, made.api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=offered_format,
                extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=api.VK_IMAGE_USAGE_SAMPLED_BIT,
                flags=api.VK_IMAGE_CREATE_SPARSE_BINDING_BIT | api.VK_IMAGE_CREATE_SPARSE_RESIDENCY_BIT,
            ))
            made.own(made.api.vkDestroyImage, image)
            requirements = api.vkGetImageSparseMemoryRequirements2KHR(
                made.handle, made.api.VkImageSparseMemoryRequirementsInfo2(image=image))
            assert requirements
            assert all(isinstance(each, api.VkSparseImageMemoryRequirements2) for each in requirements)

            # The count the caller manages is the count of what the call returns, and the
            # array the caller provides holds the same answers.
            count = ctypes.c_uint32(len(requirements))
            caller = (api.VkSparseImageMemoryRequirements2 * len(requirements))()
            for each in caller:
                each.sType = api.VK_STRUCTURE_TYPE_SPARSE_IMAGE_MEMORY_REQUIREMENTS_2
            api.vkGetImageSparseMemoryRequirements2KHR(
                made.handle, api.VkImageSparseMemoryRequirementsInfo2(image=image), count, caller)
            assert count.value == len(requirements)
            assert [(each.memoryRequirements.imageMipTailFirstLod, each.memoryRequirements.imageMipTailSize,
                     each.memoryRequirements.formatProperties.aspectMask) for each in caller] == [
                (each.memoryRequirements.imageMipTailFirstLod, each.memoryRequirements.imageMipTailSize,
                 each.memoryRequirements.formatProperties.aspectMask) for each in requirements
            ]

            # The core command answers the same numbers for the same image.
            core = api.vkGetImageSparseMemoryRequirements2(
                made.handle, made.api.VkImageSparseMemoryRequirementsInfo2(image=image))
            assert [(each.memoryRequirements.imageMipTailFirstLod, each.memoryRequirements.imageMipTailSize,
                     each.memoryRequirements.formatProperties.aspectMask) for each in core] == [
                (each.memoryRequirements.imageMipTailFirstLod, each.memoryRequirements.imageMipTailSize,
                 each.memoryRequirements.formatProperties.aspectMask) for each in requirements
            ]

            # The answers name the granularity the physical device offers for this image.
            offered = api.vkGetPhysicalDeviceSparseImageFormatProperties(
                made.physical, offered_format, api.VK_IMAGE_TYPE_2D, api.VK_SAMPLE_COUNT_1_BIT,
                api.VK_IMAGE_USAGE_SAMPLED_BIT, api.VK_IMAGE_TILING_OPTIMAL)
            assert offered
            assert [(each.memoryRequirements.formatProperties.aspectMask,
                     each.memoryRequirements.formatProperties.imageGranularity.width)
                    for each in requirements] == [
                (each.aspectMask, each.imageGranularity.width)
                for each in offered
            ]

            # An image made without the sparse flags has no sparse requirements to answer.
            plain = made.api.vkCreateImage(made.handle, made.api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=offered_format,
                extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=api.VK_IMAGE_USAGE_SAMPLED_BIT,
            ))
            made.own(made.api.vkDestroyImage, plain)
            assert not api.vkGetImageSparseMemoryRequirements2KHR(
                made.handle, api.VkImageSparseMemoryRequirementsInfo2(image=plain))
        finally:
            made.close()


class TestGetPhysicalDeviceFormatProperties2KHR:
    def test_the_khr_command_reports_the_same_features_as_the_core_query(self, api):
        """VK_KHR_get_physical_device_properties2: the format properties the KHR command
        reports for a colour format are the ones the core query reports and the ones the 1.0
        query reports: the optimal tiling features name sampling, transfer and colour
        attachment use, and the structure the call writes for the caller holds the same
        numbers."""
        made = Device(api, instance_extensions=('VK_KHR_get_physical_device_properties2',))
        try:
            format = api.VK_FORMAT_R8G8B8A8_UNORM
            expected = api.vkGetPhysicalDeviceFormatProperties(made.physical, format)
            khr = api.vkGetPhysicalDeviceFormatProperties2KHR(made.physical, format)
            assert isinstance(khr, api.VkFormatProperties2)
            given = api.VkFormatProperties2()
            # Given a structure, the command fills it and answers that same structure.
            assert api.vkGetPhysicalDeviceFormatProperties2KHR(made.physical, format, given) is given
            assert khr.formatProperties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT
            assert khr.formatProperties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_TRANSFER_SRC_BIT
            assert khr.formatProperties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_TRANSFER_DST_BIT
            assert khr.formatProperties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_COLOR_ATTACHMENT_BIT
            assert khr.formatProperties.optimalTilingFeatures == expected.optimalTilingFeatures
            assert khr.formatProperties.linearTilingFeatures == expected.linearTilingFeatures
            assert khr.formatProperties.bufferFeatures == expected.bufferFeatures
            assert khr.formatProperties.optimalTilingFeatures == given.formatProperties.optimalTilingFeatures
            assert khr.formatProperties.linearTilingFeatures == given.formatProperties.linearTilingFeatures
            assert khr.formatProperties.bufferFeatures == given.formatProperties.bufferFeatures
            # The core 2 query answers the same numbers for the same format.
            core = api.vkGetPhysicalDeviceFormatProperties2(made.physical, format)
            assert core.formatProperties.optimalTilingFeatures == khr.formatProperties.optimalTilingFeatures
            assert core.formatProperties.linearTilingFeatures == khr.formatProperties.linearTilingFeatures
            assert core.formatProperties.bufferFeatures == khr.formatProperties.bufferFeatures
        finally:
            made.close()