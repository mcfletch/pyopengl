"""The KHR aliases of the external-capability and memory-requirements queries,
called through the instance and device extensions that name them.  Each test
cross-checks the KHR command against the core command it aliases, so a call
that passed the wrong structure, or read back the wrong fields, fails on a
value rather than on a handle."""

from __future__ import annotations

import ctypes
from typing import Any, Callable, NamedTuple

import pytest
from vkharness import Api, Device


class _Query(NamedTuple):
    """One external-capability query: the instance extension that carries its KHR name,
    the handle types the device is asked about, the bits an answer may name, and the
    calls that answer one handle type.

    ``ask`` and ``core`` answer a structure of their own and ``filled`` is the KHR
    command given the structure the caller made; each takes the physical device and the
    handle type.  ``numbers`` reads the three numbers an answer names: the features of
    the handle type, the handle types it can export from and import, and the handle
    types it is compatible with.
    """

    extension: str
    structure: type
    handle_types: list[int]
    known_features: int
    known_types: int
    ask: Callable[[int, int], Any]
    core: Callable[[int, int], Any]
    filled: Callable[[int, int], Any]
    numbers: Callable[[Any], tuple[int, int, int]]


def _queries(api: Api) -> dict[str, _Query]:
    """The three external-capability queries, by the name of the capability they ask
    about: the fence, the buffer and the semaphore ones."""
    return {
        'fence': _Query(
            extension='VK_KHR_external_fence_capabilities',
            structure=api.VkExternalFenceProperties,
            handle_types=[api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_FD_BIT,
                         api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_WIN32_BIT,
                         api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT,
                         api.VK_EXTERNAL_FENCE_HANDLE_TYPE_SYNC_FD_BIT],
            known_features=(api.VK_EXTERNAL_FENCE_FEATURE_EXPORTABLE_BIT
                           | api.VK_EXTERNAL_FENCE_FEATURE_IMPORTABLE_BIT),
            known_types=(api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_FD_BIT
                         | api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_WIN32_BIT
                         | api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT
                         | api.VK_EXTERNAL_FENCE_HANDLE_TYPE_SYNC_FD_BIT),
            ask=lambda physical, handle_type: api.vkGetPhysicalDeviceExternalFencePropertiesKHR(
                physical, api.VkPhysicalDeviceExternalFenceInfo(handleType=handle_type)),
            core=lambda physical, handle_type: api.vkGetPhysicalDeviceExternalFenceProperties(
                physical, api.VkPhysicalDeviceExternalFenceInfo(handleType=handle_type)),
            filled=lambda physical, handle_type: _asked(
                api.VkExternalFenceProperties, api.vkGetPhysicalDeviceExternalFencePropertiesKHR,
                physical, api.VkPhysicalDeviceExternalFenceInfo(handleType=handle_type)),
            numbers=lambda answer: (answer.externalFenceFeatures,
                                    answer.exportFromImportedHandleTypes,
                                    answer.compatibleHandleTypes),
        ),
        'buffer': _Query(
            extension='VK_KHR_external_memory_capabilities',
            structure=api.VkExternalBufferProperties,
            handle_types=[api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_FD_BIT,
                         api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_DMA_BUF_BIT_EXT,
                         api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_HOST_ALLOCATION_BIT_EXT],
            known_features=(api.VK_EXTERNAL_MEMORY_FEATURE_DEDICATED_ONLY_BIT
                           | api.VK_EXTERNAL_MEMORY_FEATURE_EXPORTABLE_BIT
                           | api.VK_EXTERNAL_MEMORY_FEATURE_IMPORTABLE_BIT),
            known_types=(api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_FD_BIT
                        | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_WIN32_BIT
                        | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT
                        | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_D3D11_TEXTURE_BIT
                        | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_D3D12_HEAP_BIT
                        | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_D3D12_RESOURCE_BIT
                        | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_DMA_BUF_BIT_EXT
                        | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_HOST_ALLOCATION_BIT_EXT
                        | api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_ZIRCON_VMO_BIT_FUCHSIA),
            ask=lambda physical, handle_type: api.vkGetPhysicalDeviceExternalBufferPropertiesKHR(
                physical, api.VkPhysicalDeviceExternalBufferInfo(
                    flags=0, usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, handleType=handle_type)),
            core=lambda physical, handle_type: api.vkGetPhysicalDeviceExternalBufferProperties(
                physical, api.VkPhysicalDeviceExternalBufferInfo(
                    flags=0, usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, handleType=handle_type)),
            filled=lambda physical, handle_type: _asked(
                api.VkExternalBufferProperties, api.vkGetPhysicalDeviceExternalBufferPropertiesKHR,
                physical, api.VkPhysicalDeviceExternalBufferInfo(
                    flags=0, usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, handleType=handle_type)),
            numbers=lambda answer: (answer.externalMemoryProperties.externalMemoryFeatures,
                                    answer.externalMemoryProperties.exportFromImportedHandleTypes,
                                    answer.externalMemoryProperties.compatibleHandleTypes),
        ),
        'semaphore': _Query(
            extension='VK_KHR_external_semaphore_capabilities',
            structure=api.VkExternalSemaphoreProperties,
            handle_types=[api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_FD_BIT,
                         api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_WIN32_BIT,
                         api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT,
                         api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_SYNC_FD_BIT],
            known_features=(api.VK_EXTERNAL_SEMAPHORE_FEATURE_EXPORTABLE_BIT
                           | api.VK_EXTERNAL_SEMAPHORE_FEATURE_IMPORTABLE_BIT),
            known_types=(api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_FD_BIT
                        | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_WIN32_BIT
                        | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_WIN32_KMT_BIT
                        | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_SYNC_FD_BIT
                        | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_DRM_SYNCOBJ_BIT_EXT
                        | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_D3D11_FENCE_BIT
                        | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_D3D12_FENCE_BIT
                        | api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_ZIRCON_EVENT_BIT_FUCHSIA),
            ask=lambda physical, handle_type: api.vkGetPhysicalDeviceExternalSemaphorePropertiesKHR(
                physical, api.VkPhysicalDeviceExternalSemaphoreInfo(handleType=handle_type)),
            core=lambda physical, handle_type: api.vkGetPhysicalDeviceExternalSemaphoreProperties(
                physical, api.VkPhysicalDeviceExternalSemaphoreInfo(handleType=handle_type)),
            filled=lambda physical, handle_type: _asked(
                api.VkExternalSemaphoreProperties, api.vkGetPhysicalDeviceExternalSemaphorePropertiesKHR,
                physical, api.VkPhysicalDeviceExternalSemaphoreInfo(handleType=handle_type)),
            numbers=lambda answer: (answer.externalSemaphoreFeatures,
                                    answer.exportFromImportedHandleTypes,
                                    answer.compatibleHandleTypes),
        ),
    }


def _asked(structure: Callable[[], Any], command: Callable[..., Any], *args: Any) -> Any:
    """The structure ``structure`` makes, which ``command(*args, structure)`` fills."""
    written = structure()
    command(*args, written)
    return written


@pytest.mark.parametrize('capability', ['fence', 'buffer', 'semaphore'])
def test_the_khr_command_answers_what_the_core_command_answers(api: Api, capability: str) -> None:
    """Each handle type the device is asked about answers with the same three numbers
    through the KHR name, the core name and the structure the caller made: the features
    of that handle type are bits the specification names, the handle-type sets are bits
    of the specification's handle types, and where the device can export or import the
    handle type it names it as compatible with itself."""
    query = _queries(api)[capability]
    made = Device(api, instance_extensions=(query.extension,))
    try:
        for handle_type in query.handle_types:
            answered_structure = query.ask(made.physical, handle_type)
            assert isinstance(answered_structure, query.structure)
            answered = query.numbers(answered_structure)
            assert query.numbers(query.core(made.physical, handle_type)) == answered
            assert query.numbers(query.filled(made.physical, handle_type)) == answered
            features, export_from_imported, compatible = answered
            assert features & ~query.known_features == 0
            assert export_from_imported & ~query.known_types == 0
            assert compatible & ~query.known_types == 0
            # Where the device can export or import this handle type, it names it as
            # compatible with itself.
            if features or compatible:
                assert compatible & handle_type
    finally:
        made.close()


class TestGetImageMemoryRequirements2KHR:
    def test_the_khr_command_answers_the_requirements_that_can_host_the_image(self, api: Api) -> None:
        """VK_KHR_get_memory_requirements2: the requirements the KHR command names for an
        image are the requirements the core command names: they agree with the 1.0 command,
        they name only memory types the device has, and memory taken with them holds an
        image whose bytes come back out again."""
        made = Device(api, extensions=('VK_KHR_get_memory_requirements2',))
        try:
            usage = api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT

            def image(flags: int = 0) -> int:
                return made.own(api.vkDestroyImage, api.vkCreateImage(made.handle, api.VkImageCreateInfo(
                    imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
                    extent=api.VkExtent3D(64, 64, 1), mipLevels=1, arrayLayers=1,
                    samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                    usage=usage, flags=flags,
                )))

            queried = image()
            answered = api.vkGetImageMemoryRequirements2KHR(
                made.handle, api.VkImageMemoryRequirementsInfo2(image=queried))
            assert isinstance(answered, api.VkMemoryRequirements2)
            memory_requirements = answered.memoryRequirements
            assert memory_requirements.size > 0
            assert memory_requirements.alignment and not (
                memory_requirements.alignment & (memory_requirements.alignment - 1))

            # The same call, given storage for its answer, writes the same bytes there.
            written = api.VkMemoryRequirements2()
            api.vkGetImageMemoryRequirements2KHR(
                made.handle, api.VkImageMemoryRequirementsInfo2(image=queried), written)
            assert (written.memoryRequirements.size, written.memoryRequirements.alignment,
                    written.memoryRequirements.memoryTypeBits) == (
                memory_requirements.size, memory_requirements.alignment, memory_requirements.memoryTypeBits)

            # The core command answers the same three numbers for the same image.
            core = api.vkGetImageMemoryRequirements2(
                made.handle, api.VkImageMemoryRequirementsInfo2(image=queried))
            assert (core.memoryRequirements.size, core.memoryRequirements.alignment,
                    core.memoryRequirements.memoryTypeBits) == (
                memory_requirements.size, memory_requirements.alignment, memory_requirements.memoryTypeBits)

            # The 1.0 command answers the same three numbers too.
            plain = api.vkGetImageMemoryRequirements(made.handle, queried)
            assert (plain.size, plain.alignment, plain.memoryTypeBits) == (
                memory_requirements.size, memory_requirements.alignment, memory_requirements.memoryTypeBits)

            # A bit is set only where the device has that memory type.
            memory_properties = api.vkGetPhysicalDeviceMemoryProperties(made.physical)
            assert memory_requirements.memoryTypeBits & ~((1 << memory_properties.memoryTypeCount) - 1) == 0
            assert memory_requirements.memoryTypeBits != 0

            # Memory taken with those requirements binds an image that reads back its bytes.
            other = image()
            memory = made.allocate(memory_requirements, api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
            api.vkBindImageMemory(made.handle, other, memory, 0)

            pattern = bytes(range(256)) * 64
            source, source_memory = made.buffer(len(pattern), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
                                               data=pattern)
            destination, destination_memory = made.buffer(
                len(pattern), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

            def record(command_buffer: int) -> None:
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
    def test_the_khr_command_answers_the_requirements_the_physical_device_offers(self, api: Api) -> None:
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

            def image(flags: int = 0) -> int:
                return made.own(api.vkDestroyImage, api.vkCreateImage(made.handle, api.VkImageCreateInfo(
                    imageType=api.VK_IMAGE_TYPE_2D, format=offered_format,
                    extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
                    samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                    usage=api.VK_IMAGE_USAGE_SAMPLED_BIT, flags=flags,
                )))

            image_handle = image(api.VK_IMAGE_CREATE_SPARSE_BINDING_BIT | api.VK_IMAGE_CREATE_SPARSE_RESIDENCY_BIT)
            requirements = api.vkGetImageSparseMemoryRequirements2KHR(
                made.handle, made.api.VkImageSparseMemoryRequirementsInfo2(image=image_handle))
            assert requirements
            assert all(isinstance(each, api.VkSparseImageMemoryRequirements2) for each in requirements)

            # The count the caller manages is the count of what the call returns, and the
            # array the caller provides holds the same answers.
            count = ctypes.c_uint32(len(requirements))
            caller = (api.VkSparseImageMemoryRequirements2 * len(requirements))()
            for each in caller:
                each.sType = api.VK_STRUCTURE_TYPE_SPARSE_IMAGE_MEMORY_REQUIREMENTS_2
            api.vkGetImageSparseMemoryRequirements2KHR(
                made.handle, api.VkImageSparseMemoryRequirementsInfo2(image=image_handle), count, caller)
            assert count.value == len(requirements)
            assert [(each.memoryRequirements.imageMipTailFirstLod, each.memoryRequirements.imageMipTailSize,
                     each.memoryRequirements.formatProperties.aspectMask) for each in caller] == [
                (each.memoryRequirements.imageMipTailFirstLod, each.memoryRequirements.imageMipTailSize,
                 each.memoryRequirements.formatProperties.aspectMask) for each in requirements
            ]

            # The core command answers the same numbers for the same image.
            core = api.vkGetImageSparseMemoryRequirements2(
                made.handle, made.api.VkImageSparseMemoryRequirementsInfo2(image=image_handle))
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
            assert not api.vkGetImageSparseMemoryRequirements2KHR(
                made.handle, api.VkImageSparseMemoryRequirementsInfo2(image=image()))
        finally:
            made.close()


class TestGetPhysicalDeviceFormatProperties2KHR:
    def test_the_khr_command_reports_the_same_features_as_the_core_query(self, api: Api) -> None:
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