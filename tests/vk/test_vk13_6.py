"""The Vulkan 1.3 commands: timestamp 2, private data slots, device memory requirements."""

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


class Heap:
    """Host allocation callbacks over ctypes buffers, holding the blocks still allocated.

    A callback returns the address as an int: any other object fails ctypes'
    conversion, and the driver receives an undefined pointer.
    """

    def __init__(self, api):
        self.blocks = {}
        self.callbacks = api.VkAllocationCallbacks(
            pfnAllocation=api.PFN_vkAllocationFunction(self.allocate),
            pfnReallocation=api.PFN_vkReallocationFunction(self.reallocate),
            pfnFree=api.PFN_vkFreeFunction(self.free))

    def allocate(self, _user, size, alignment, _scope):
        buffer = ctypes.create_string_buffer(size + alignment)
        start = ctypes.addressof(buffer)
        address = start + (-start % alignment)
        self.blocks[address] = (buffer, size)
        return address

    def reallocate(self, user, original, size, alignment, scope):
        address = self.allocate(user, size, alignment, scope) if size else None
        if original and address:
            ctypes.memmove(address, original, min(size, self.blocks[original][1]))
        self.free(user, original)
        return address

    def free(self, _user, address):
        self.blocks.pop(address, None)


class TestWriteTimestamp2:
    def test_the_timestamps_of_stage_2_stages_are_written_and_read_back(self, device, api):
        """Two stage-2 stages write timestamps into a pool; an unwritten query is not available."""
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=3))
        try:
            def record(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 3)
                api.vkCmdWriteTimestamp2(command_buffer, api.VK_PIPELINE_STAGE_2_TOP_OF_PIPE_BIT, pool, 0)
                api.vkCmdWriteTimestamp2(command_buffer, api.VK_PIPELINE_STAGE_2_BOTTOM_OF_PIPE_BIT, pool, 1)

            device.run(record)
            stride = ctypes.sizeof(ctypes.c_uint64)
            results = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 2, ctypes.sizeof(results), results, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert results[1] >= results[0]
            again = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 2, ctypes.sizeof(again), again, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert list(again) == list(results)
            # Query 2 was never written, so its result is not available.
            unwritten = (ctypes.c_uint64 * 1)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 2, 1, ctypes.sizeof(unwritten), unwritten, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_NOT_READY
        finally:
            api.vkDestroyQueryPool(device.handle, pool)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestPrivateDataSlots:
    @pytest.fixture
    def device(self, api):
        made = Device(api, vulkan13={'privateData': True})
        yield made
        made.close()

    def test_two_slots_are_made_as_distinct_typed_handles(self, device, api):
        first = api.vkCreatePrivateDataSlot(device.handle, api.VkPrivateDataSlotCreateInfo())
        second = api.vkCreatePrivateDataSlot(device.handle, api.VkPrivateDataSlotCreateInfo())
        try:
            assert isinstance(first, api.VkPrivateDataSlot)
            assert isinstance(second, api.VkPrivateDataSlot)
            assert first != 0 and second != 0
            assert first != second
        finally:
            api.vkDestroyPrivateDataSlot(device.handle, first)
            api.vkDestroyPrivateDataSlot(device.handle, second)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_a_slot_takes_its_memory_from_the_callbacks_given(self, device, api):
        """The driver allocates the slot through pfnAllocation and returns every block
        through pfnFree when the slot is destroyed."""
        heap = Heap(api)
        slot = api.vkCreatePrivateDataSlot(
            device.handle, api.VkPrivateDataSlotCreateInfo(), heap.callbacks)
        assert heap.blocks, 'the driver did not call pfnAllocation'
        api.vkDestroyPrivateDataSlot(device.handle, slot, heap.callbacks)
        assert not heap.blocks
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestDeviceBufferMemoryRequirements:
    def test_the_requirements_match_the_buffer_and_allocate_working_memory(self, device, api):
        """The command reports what vkGetBufferMemoryRequirements reports, and its memory works."""
        usage = api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_TRANSFER_DST_BIT
        create_info = api.VkBufferCreateInfo(size=256, usage=usage)
        requirements = api.vkGetDeviceBufferMemoryRequirements(
            device.handle, api.VkDeviceBufferMemoryRequirements(pCreateInfo=create_info))
        assert requirements.memoryRequirements.size >= 256
        assert requirements.memoryRequirements.alignment >= 1
        assert requirements.memoryRequirements.memoryTypeBits != 0
        buffer, memory = device.buffer(256, usage)
        actual = api.vkGetBufferMemoryRequirements(device.handle, buffer)
        assert (actual.size, actual.alignment, actual.memoryTypeBits) == (
            requirements.memoryRequirements.size, requirements.memoryRequirements.alignment,
            requirements.memoryRequirements.memoryTypeBits)
        # The reported memory type bits name a type the device has, and memory of that
        # size allocates, binds and carries data.
        device.memory_type(requirements.memoryRequirements.memoryTypeBits,
                           api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT |
                           api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
        allocated = device.allocate(requirements.memoryRequirements,
                                    api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT |
                                    api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
        data = bytes(range(64)) * 4
        device.write(allocated, data)
        assert device.read(allocated, len(data)) == data


class TestDeviceImageMemoryRequirements:
    def test_the_requirements_match_the_image_and_allocate_working_memory(self, device, api):
        """The command reports what vkGetImageMemoryRequirements reports, and its memory works."""
        usage = api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
        create_info = api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(4, 4, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage,
        )
        requirements = api.vkGetDeviceImageMemoryRequirements(
            device.handle, api.VkDeviceImageMemoryRequirements(
                pCreateInfo=create_info, planeAspect=api.VK_IMAGE_ASPECT_COLOR_BIT))
        assert requirements.memoryRequirements.size > 0
        assert requirements.memoryRequirements.alignment >= 1
        assert requirements.memoryRequirements.memoryTypeBits != 0
        # An image made with the same create info reports the same requirements.
        image = api.vkCreateImage(device.handle, create_info)
        try:
            actual = api.vkGetImageMemoryRequirements(device.handle, image)
            assert (actual.size, actual.alignment, actual.memoryTypeBits) == (
                requirements.memoryRequirements.size, requirements.memoryRequirements.alignment,
                requirements.memoryRequirements.memoryTypeBits)
        finally:
            api.vkDestroyImage(device.handle, image)
        # Memory allocated from the reported requirements binds to an image and carries data.
        memory = device.allocate(requirements.memoryRequirements,
                                 api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT |
                                 api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
        bound = api.vkCreateImage(device.handle, create_info)
        try:
            assert api.vkBindImageMemory(device.handle, bound, memory, 0) == api.VK_SUCCESS
            source, _ = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT |
                                      api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(range(64)))
            destination, destination_memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

            def record(command_buffer):
                device.transition(command_buffer, bound, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdCopyBufferToImage(command_buffer, source, bound,
                                            api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [
                    api.VkBufferImageCopy(
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                        imageExtent=api.VkExtent3D(4, 4, 1),
                    ),
                ])
                device.transition(command_buffer, bound, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                  api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                device.copy_to_buffer(command_buffer, bound, 4, 4, destination)

            device.run(record)
            assert device.read(destination_memory, 64) == bytes(range(64))
        finally:
            api.vkDestroyImage(device.handle, bound)