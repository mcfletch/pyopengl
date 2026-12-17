"""The extension aliases of the private-data, maintenance4 and synchronization2 commands,
each read back from what it does."""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def maintenance4(api):
    """A device with the maintenance4 extension enabled."""
    made = Device(api, extensions=('VK_KHR_maintenance4',))
    yield made
    made.close()


@pytest.fixture
def sync2(api):
    """A device with the synchronization2 extension enabled."""
    made = Device(api, extensions=('VK_KHR_synchronization2',))
    yield made
    made.close()


@pytest.fixture
def private(api):
    """A device with the private-data extension and its feature enabled."""
    made = Device(api, extensions=('VK_EXT_private_data',), vulkan13={'privateData': True})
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


class TestCmdWriteTimestamp2KHR:
    def test_the_timestamps_of_stage_2_stages_are_written_and_read_back(self, sync2, api):
        """Two stage-2 stages write timestamps into a pool; an unwritten query is not available."""
        pool = api.vkCreateQueryPool(sync2.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=3))
        try:
            def record(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 3)
                api.vkCmdWriteTimestamp2KHR(command_buffer, api.VK_PIPELINE_STAGE_2_TOP_OF_PIPE_BIT, pool, 0)
                api.vkCmdWriteTimestamp2KHR(command_buffer, api.VK_PIPELINE_STAGE_2_BOTTOM_OF_PIPE_BIT, pool, 1)

            sync2.run(record)
            stride = ctypes.sizeof(ctypes.c_uint64)
            results = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                sync2.handle, pool, 0, 2, ctypes.sizeof(results), results, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert results[1] >= results[0]
            again = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                sync2.handle, pool, 0, 2, ctypes.sizeof(again), again, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert list(again) == list(results)
            # Query 2 was never written, so its result is not available.
            unwritten = (ctypes.c_uint64 * 1)()
            assert api.vkGetQueryPoolResults(
                sync2.handle, pool, 2, 1, ctypes.sizeof(unwritten), unwritten, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_NOT_READY
        finally:
            api.vkDestroyQueryPool(sync2.handle, pool)
        assert not sync2.messages, 'the validation layer reported:\n%s' % '\n'.join(sync2.messages)


class TestGetDeviceBufferMemoryRequirementsKHR:
    def test_the_requirements_match_the_buffer_and_allocate_working_memory(self, maintenance4, api):
        """The command reports what vkGetBufferMemoryRequirements reports, and its memory works."""
        usage = api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_TRANSFER_DST_BIT
        create_info = api.VkBufferCreateInfo(size=256, usage=usage)
        requirements = api.vkGetDeviceBufferMemoryRequirementsKHR(
            maintenance4.handle, api.VkDeviceBufferMemoryRequirements(pCreateInfo=create_info))
        assert requirements.memoryRequirements.size >= 256
        assert requirements.memoryRequirements.alignment >= 1
        assert requirements.memoryRequirements.memoryTypeBits != 0
        buffer, memory = maintenance4.buffer(256, usage)
        actual = api.vkGetBufferMemoryRequirements(maintenance4.handle, buffer)
        assert (actual.size, actual.alignment, actual.memoryTypeBits) == (
            requirements.memoryRequirements.size, requirements.memoryRequirements.alignment,
            requirements.memoryRequirements.memoryTypeBits)
        # The reported memory type bits name a type the device has, and memory of that
        # size allocates, binds and carries data.
        allocated = maintenance4.allocate(requirements.memoryRequirements,
                                          api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT |
                                          api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
        data = bytes(range(64)) * 4
        maintenance4.write(allocated, data)
        assert maintenance4.read(allocated, len(data)) == data


class TestGetDeviceImageMemoryRequirementsKHR:
    def test_the_requirements_match_the_image_and_allocate_working_memory(self, maintenance4, api):
        """The command reports what vkGetImageMemoryRequirements reports, and its memory works."""
        usage = api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
        create_info = api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
            extent=api.VkExtent3D(4, 4, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage,
        )
        requirements = api.vkGetDeviceImageMemoryRequirementsKHR(
            maintenance4.handle, api.VkDeviceImageMemoryRequirements(
                pCreateInfo=create_info, planeAspect=api.VK_IMAGE_ASPECT_COLOR_BIT))
        assert requirements.memoryRequirements.size > 0
        assert requirements.memoryRequirements.alignment >= 1
        assert requirements.memoryRequirements.memoryTypeBits != 0
        # An image made with the same create info reports the same requirements.
        image = api.vkCreateImage(maintenance4.handle, create_info)
        try:
            actual = api.vkGetImageMemoryRequirements(maintenance4.handle, image)
            assert (actual.size, actual.alignment, actual.memoryTypeBits) == (
                requirements.memoryRequirements.size, requirements.memoryRequirements.alignment,
                requirements.memoryRequirements.memoryTypeBits)
        finally:
            api.vkDestroyImage(maintenance4.handle, image)
        # Memory allocated from the reported requirements binds to an image and carries data.
        memory = maintenance4.allocate(requirements.memoryRequirements,
                                       api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT |
                                       api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
        bound = api.vkCreateImage(maintenance4.handle, create_info)
        try:
            assert api.vkBindImageMemory(maintenance4.handle, bound, memory, 0) == api.VK_SUCCESS
            source, _ = maintenance4.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT |
                                           api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(range(64)))
            destination, destination_memory = maintenance4.buffer(
                64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

            def record(command_buffer):
                maintenance4.transition(command_buffer, bound, api.VK_IMAGE_LAYOUT_UNDEFINED,
                                        api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL)
                api.vkCmdCopyBufferToImage(command_buffer, source, bound,
                                            api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL, 1, [
                    api.VkBufferImageCopy(
                        imageSubresource=api.VkImageSubresourceLayers(
                            aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
                        imageExtent=api.VkExtent3D(4, 4, 1),
                    ),
                ])
                maintenance4.transition(command_buffer, bound, api.VK_IMAGE_LAYOUT_TRANSFER_DST_OPTIMAL,
                                        api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
                maintenance4.copy_to_buffer(command_buffer, bound, 4, 4, destination)

            maintenance4.run(record)
            assert maintenance4.read(destination_memory, 64) == bytes(range(64))
        finally:
            api.vkDestroyImage(maintenance4.handle, bound)


class TestDestroyPrivateDataSlotEXT:
    def test_destroying_the_slots_returns_every_block_to_the_callbacks(self, private, api):
        """Two slots made through the host callbacks are distinct typed handles, and destroying
        them with the EXT alias returns every block the driver took through pfnFree."""
        heap = Heap(api)
        first = api.vkCreatePrivateDataSlot(
            private.handle, api.VkPrivateDataSlotCreateInfo(), heap.callbacks)
        second = api.vkCreatePrivateDataSlot(
            private.handle, api.VkPrivateDataSlotCreateInfo(), heap.callbacks)
        try:
            assert isinstance(first, api.VkPrivateDataSlot)
            assert isinstance(second, api.VkPrivateDataSlot)
            assert first != 0 and second != 0
            assert first != second
            assert heap.blocks, 'the driver did not call pfnAllocation'
        finally:
            api.vkDestroyPrivateDataSlotEXT(private.handle, first, heap.callbacks)
            api.vkDestroyPrivateDataSlotEXT(private.handle, second, heap.callbacks)
        assert not heap.blocks
        assert not private.messages, 'the validation layer reported:\n%s' % '\n'.join(private.messages)


class TestSetPrivateDataEXT:
    def test_setting_private_data_puts_the_value_on_the_object_it_names(self, private, api):
        """vkSetPrivateDataEXT answers VK_SUCCESS and the value it sets is the value the
        object holds, whatever the object type, and the last set wins."""
        slot = api.vkCreatePrivateDataSlot(private.handle, api.VkPrivateDataSlotCreateInfo())
        try:
            buffer, memory = private.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
            semaphore = api.vkCreateSemaphore(private.handle, api.VkSemaphoreCreateInfo())
            event = api.vkCreateEvent(private.handle, api.VkEventCreateInfo())
            query_pool = api.vkCreateQueryPool(private.handle, api.VkQueryPoolCreateInfo(
                queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=1))

            values = [
                (api.VK_OBJECT_TYPE_BUFFER, buffer, 0x0123456789ABCDEF),
                (api.VK_OBJECT_TYPE_SEMAPHORE, semaphore, 0xFEDCBA9876543210),
                (api.VK_OBJECT_TYPE_EVENT, event, 42),
                (api.VK_OBJECT_TYPE_QUERY_POOL, query_pool, 2 ** 63 + 7),
            ]
            for object_type, handle, value in values:
                assert api.vkSetPrivateDataEXT(
                    private.handle, object_type, handle, slot, value) == api.VK_SUCCESS
                assert api.vkGetPrivateDataEXT(private.handle, object_type, handle, slot) == value

            # Setting the same object again replaces the value.
            assert api.vkSetPrivateDataEXT(
                private.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot, 7) == api.VK_SUCCESS
            assert api.vkGetPrivateDataEXT(
                private.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot) == 7
        finally:
            api.vkDestroyQueryPool(private.handle, query_pool)
            api.vkDestroyEvent(private.handle, event)
            api.vkDestroySemaphore(private.handle, semaphore)
            api.vkDestroyPrivateDataSlot(private.handle, slot)
        assert not private.messages, 'the validation layer reported:\n%s' % '\n'.join(private.messages)


class TestGetPrivateDataEXT:
    def test_getting_private_data_reads_what_was_set_by_either_call_form(self, private, api):
        """The value a slot holds on one object is not the value it holds on another,
        and the value comes back whole: 64 bits, through the returned number and
        through the buffer the caller provides."""
        slot = api.vkCreatePrivateDataSlot(private.handle, api.VkPrivateDataSlotCreateInfo())
        try:
            buffer, memory = private.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
            semaphore = api.vkCreateSemaphore(private.handle, api.VkSemaphoreCreateInfo())
            value = 0x8001_0000_0000_00FF
            assert api.vkSetPrivateDataEXT(
                private.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot, value) == api.VK_SUCCESS
            assert api.vkSetPrivateDataEXT(
                private.handle, api.VK_OBJECT_TYPE_SEMAPHORE, semaphore, slot, value + 1) == api.VK_SUCCESS

            # The returned number is the value that was set, on each object.
            assert api.vkGetPrivateDataEXT(
                private.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot) == value
            assert api.vkGetPrivateDataEXT(
                private.handle, api.VK_OBJECT_TYPE_SEMAPHORE, semaphore, slot) == value + 1

            # The buffer the caller provides receives the same value.
            written = ctypes.c_uint64(0)
            api.vkGetPrivateDataEXT(
                private.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot, written)
            assert written.value == value

            # A second slot on the same buffer starts empty of the first slot's value:
            # the slots do not share data.
            other = api.vkCreatePrivateDataSlotEXT(private.handle, api.VkPrivateDataSlotCreateInfo())
            try:
                assert api.vkSetPrivateDataEXT(
                    private.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, other, value ^ 0xFFFF) == api.VK_SUCCESS
                assert api.vkGetPrivateDataEXT(
                    private.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, other) == value ^ 0xFFFF
                assert api.vkGetPrivateDataEXT(
                    private.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot) == value
            finally:
                api.vkDestroyPrivateDataSlotEXT(private.handle, other)
            api.vkDestroySemaphore(private.handle, semaphore)
        finally:
            api.vkDestroyPrivateDataSlot(private.handle, slot)
        assert not private.messages, 'the validation layer reported:\n%s' % '\n'.join(private.messages)