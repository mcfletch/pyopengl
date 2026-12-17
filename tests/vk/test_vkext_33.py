"""File descriptor sharing of VK_KHR_external_fence_fd, VK_KHR_external_semaphore_fd and
VK_KHR_external_memory_fd: a payload exported as a descriptor and imported again in another object."""

import os

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

TIMEOUT = 10 ** 10


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def silent(made):
    assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)


def closing(descriptor):
    """Close ``descriptor`` where it is a descriptor the test owns (-1 names none)."""
    if descriptor >= 0:
        os.close(descriptor)


class TestFenceFdKHR:
    def test_a_fence_signalled_through_one_object_is_seen_through_the_one_it_was_imported_into(self, api):
        """vkGetFenceFdKHR exports the payload of an exportable fence as an opaque descriptor and
        vkImportFenceFdKHR makes a second fence of it: a submit that signals the first leaves
        the second signalled."""
        opaque = api.VK_EXTERNAL_FENCE_HANDLE_TYPE_OPAQUE_FD_BIT
        made = Device(api, extensions=('VK_KHR_external_fence_fd',))
        try:
            features = api.vkGetPhysicalDeviceExternalFenceProperties(
                made.physical, api.VkPhysicalDeviceExternalFenceInfo(handleType=opaque)).externalFenceFeatures
            wanted = api.VK_EXTERNAL_FENCE_FEATURE_EXPORTABLE_BIT | api.VK_EXTERNAL_FENCE_FEATURE_IMPORTABLE_BIT
            if features & wanted != wanted:
                pytest.skip('the device neither exports nor imports opaque fence descriptors')
            exported = made.own(api.vkDestroyFence, api.vkCreateFence(made.handle, api.VkFenceCreateInfo(
                pNext=api.VkExportFenceCreateInfo(handleTypes=opaque))))
            imported = made.own(api.vkDestroyFence, api.vkCreateFence(made.handle, api.VkFenceCreateInfo()))
            descriptor = api.vkGetFenceFdKHR(made.handle, api.VkFenceGetFdInfoKHR(fence=exported, handleType=opaque))
            assert isinstance(descriptor, int)
            assert descriptor >= 0
            # The import takes the descriptor over, so it is not closed here.
            api.vkImportFenceFdKHR(made.handle, api.VkImportFenceFdInfoKHR(
                fence=imported, handleType=opaque, fd=descriptor))
            assert api.vkGetFenceStatus(made.handle, imported) == api.VK_NOT_READY
            api.vkQueueSubmit(made.queue, 1, [api.VkSubmitInfo()], exported)
            assert api.vkWaitForFences(made.handle, 1, [imported], True, TIMEOUT) == api.VK_SUCCESS
            assert api.vkGetFenceStatus(made.handle, imported) == api.VK_SUCCESS
            silent(made)
        finally:
            made.close()


class TestSemaphoreFdKHR:
    def test_a_semaphore_signalled_through_one_object_releases_a_wait_on_the_one_it_was_imported_into(self, api):
        """vkGetSemaphoreFdKHR exports the payload of an exportable binary semaphore as an
        opaque descriptor and vkImportSemaphoreFdKHR makes a second semaphore of it: a submit
        that signals the first releases a submit that waits on the second."""
        opaque = api.VK_EXTERNAL_SEMAPHORE_HANDLE_TYPE_OPAQUE_FD_BIT
        made = Device(api, extensions=('VK_KHR_external_semaphore_fd',))
        try:
            features = api.vkGetPhysicalDeviceExternalSemaphoreProperties(
                made.physical, api.VkPhysicalDeviceExternalSemaphoreInfo(handleType=opaque)
            ).externalSemaphoreFeatures
            wanted = api.VK_EXTERNAL_SEMAPHORE_FEATURE_EXPORTABLE_BIT | api.VK_EXTERNAL_SEMAPHORE_FEATURE_IMPORTABLE_BIT
            if features & wanted != wanted:
                pytest.skip('the device neither exports nor imports opaque semaphore descriptors')
            exported = made.own(api.vkDestroySemaphore, api.vkCreateSemaphore(
                made.handle, api.VkSemaphoreCreateInfo(pNext=api.VkExportSemaphoreCreateInfo(handleTypes=opaque))))
            imported = made.own(api.vkDestroySemaphore, api.vkCreateSemaphore(made.handle, api.VkSemaphoreCreateInfo()))
            descriptor = api.vkGetSemaphoreFdKHR(
                made.handle, api.VkSemaphoreGetFdInfoKHR(semaphore=exported, handleType=opaque))
            assert isinstance(descriptor, int)
            assert descriptor >= 0
            api.vkImportSemaphoreFdKHR(made.handle, api.VkImportSemaphoreFdInfoKHR(
                semaphore=imported, handleType=opaque, fd=descriptor))
            fence = made.own(api.vkDestroyFence, api.vkCreateFence(made.handle, api.VkFenceCreateInfo()))
            api.vkQueueSubmit(made.queue, 1, [api.VkSubmitInfo(pSignalSemaphores=[exported])], 0)
            api.vkQueueSubmit(made.queue, 1, [api.VkSubmitInfo(
                pWaitSemaphores=[imported], pWaitDstStageMask=[api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT])], fence)
            assert api.vkWaitForFences(made.handle, 1, [fence], True, TIMEOUT) == api.VK_SUCCESS
            silent(made)
        finally:
            made.close()


class TestMemoryFdKHR:
    def buffer_memory(self, made, api, handle_type, chain):
        """A host-visible buffer of 64 bytes bound to memory allocated with ``chain``."""
        buffer = api.vkCreateBuffer(made.handle, api.VkBufferCreateInfo(
            pNext=api.VkExternalMemoryBufferCreateInfo(handleTypes=handle_type), size=64,
            usage=api.VK_BUFFER_USAGE_TRANSFER_DST_BIT))
        requirements = api.vkGetBufferMemoryRequirements(made.handle, buffer)
        memory = made.allocate(requirements, api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT
                               | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT, chain=chain)
        made.own(api.vkDestroyBuffer, buffer)
        api.vkBindBufferMemory(made.handle, buffer, memory, 0)
        return buffer, memory

    def test_memory_imported_from_a_descriptor_holds_what_the_exporter_wrote(self, api):
        """vkGetMemoryFdKHR exports memory allocated for export as an opaque descriptor, and
        memory allocated by importing that descriptor holds the bytes written through the first."""
        opaque = api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_OPAQUE_FD_BIT
        made = Device(api, extensions=('VK_KHR_external_memory_fd',))
        try:
            features = api.vkGetPhysicalDeviceExternalBufferProperties(
                made.physical, api.VkPhysicalDeviceExternalBufferInfo(
                    usage=api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, handleType=opaque)
            ).externalMemoryProperties.externalMemoryFeatures
            wanted = api.VK_EXTERNAL_MEMORY_FEATURE_EXPORTABLE_BIT | api.VK_EXTERNAL_MEMORY_FEATURE_IMPORTABLE_BIT
            if features & wanted != wanted:
                pytest.skip('the device neither exports nor imports opaque memory descriptors')
            _, exported = self.buffer_memory(
                made, api, opaque, api.VkExportMemoryAllocateInfo(handleTypes=opaque))
            descriptor = api.vkGetMemoryFdKHR(made.handle, api.VkMemoryGetFdInfoKHR(memory=exported, handleType=opaque))
            assert isinstance(descriptor, int)
            assert descriptor >= 0
            made.write(exported, bytes(range(64)))
            _, imported = self.buffer_memory(
                made, api, opaque, api.VkImportMemoryFdInfoKHR(handleType=opaque, fd=descriptor))
            assert made.read(imported, 64) == bytes(range(64))
            silent(made)
        finally:
            made.close()

    def test_a_dma_buf_descriptor_names_the_memory_types_it_can_be_imported_as(self, api):
        """vkGetMemoryFdPropertiesKHR of a dma-buf descriptor exported from memory answers
        the memory types an import of it can use."""
        dma_buf = api.VK_EXTERNAL_MEMORY_HANDLE_TYPE_DMA_BUF_BIT_EXT
        made = Device(api, extensions=('VK_KHR_external_memory_fd', 'VK_EXT_external_memory_dma_buf'))
        try:
            features = api.vkGetPhysicalDeviceExternalBufferProperties(
                made.physical, api.VkPhysicalDeviceExternalBufferInfo(
                    usage=api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, handleType=dma_buf)
            ).externalMemoryProperties.externalMemoryFeatures
            if not features & api.VK_EXTERNAL_MEMORY_FEATURE_EXPORTABLE_BIT:
                pytest.skip('the device does not export dma-buf descriptors')
            _, exported = self.buffer_memory(
                made, api, dma_buf, api.VkExportMemoryAllocateInfo(handleTypes=dma_buf))
            descriptor = api.vkGetMemoryFdKHR(
                made.handle, api.VkMemoryGetFdInfoKHR(memory=exported, handleType=dma_buf))
            try:
                found = api.vkGetMemoryFdPropertiesKHR(made.handle, dma_buf, descriptor)
                assert isinstance(found, api.VkMemoryFdPropertiesKHR)
                assert found.memoryTypeBits
            finally:
                closing(descriptor)
            silent(made)
        finally:
            made.close()
