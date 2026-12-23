"""The memory commands of Vulkan 1.0: mapped ranges, commitment and sparse binding."""

import ctypes

import pytest
from vkharness import Api, Device


@pytest.fixture
def atom(device: Device):
    """The non-coherent atom size of the device, in bytes: the size the mapped range
    commands move at, which the tests work in multiples of."""
    return device.properties.limits.nonCoherentAtomSize


class TestMappedMemoryRanges:
    def test_flushing_a_mapped_range_keeps_what_the_host_wrote(self, device: Device, api: Api, atom):
        """vkFlushMappedMemoryRanges answers VK_SUCCESS for every range it is given, and the bytes stay put."""
        _, memory = device.buffer(2 * atom, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
        _, other_memory = device.buffer(2 * atom, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
        data = bytes(range(2 * atom))
        other_data = bytes(2 * atom)
        address = api.vkMapMemory(device.handle, memory, 0, 2 * atom, 0)
        other_address = api.vkMapMemory(device.handle, other_memory, 0, 2 * atom, 0)
        try:
            api.memory_view(address, 2 * atom)[:] = data
            api.memory_view(other_address, 2 * atom)[:] = other_data
            # One range over one memory, then two ranges over two memories: the count names each.
            assert api.vkFlushMappedMemoryRanges(device.handle, 1, [api.VkMappedMemoryRange(
                memory=memory, offset=atom, size=atom)]) == api.VK_SUCCESS
            assert api.vkFlushMappedMemoryRanges(device.handle, 2, [
                api.VkMappedMemoryRange(memory=memory, offset=0, size=atom),
                api.VkMappedMemoryRange(memory=other_memory, offset=atom, size=atom),
            ]) == api.VK_SUCCESS
        finally:
            api.vkUnmapMemory(device.handle, memory)
            api.vkUnmapMemory(device.handle, other_memory)
        assert device.read(memory, 2 * atom) == data
        assert device.read(other_memory, 2 * atom) == other_data

    def test_invalidating_a_mapped_range_reads_what_the_queue_wrote(self, device: Device, api: Api, atom):
        """A queue copies a pattern into a host-visible memory; invalidating the range lets the host read it."""
        source, source_memory = device.buffer(2 * atom, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
        pattern = bytes(range(2 * atom))
        device.write(source_memory, pattern)
        buffer, memory = device.buffer(2 * atom, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            api.vkCmdCopyBuffer(command_buffer, source, buffer, 1, [api.VkBufferCopy(size=2 * atom)])

        device.run(record)
        address = api.vkMapMemory(device.handle, memory, 0, 2 * atom, 0)
        try:
            # The whole memory by VK_WHOLE_SIZE, then one atom-aligned range of it.
            assert api.vkInvalidateMappedMemoryRanges(device.handle, 1, [api.VkMappedMemoryRange(
                memory=memory, offset=0, size=api.VK_WHOLE_SIZE)]) == api.VK_SUCCESS
            assert api.vkInvalidateMappedMemoryRanges(device.handle, 1, [api.VkMappedMemoryRange(
                memory=memory, offset=atom, size=atom)]) == api.VK_SUCCESS
            assert bytes(api.memory_view(address, 2 * atom)) == pattern
        finally:
            api.vkUnmapMemory(device.handle, memory)
        assert device.read(memory, 2 * atom) == pattern


class TestDeviceMemoryCommitment:
    def test_the_commitment_of_a_lazily_allocated_memory(self, device: Device, api: Api):
        """vkGetDeviceMemoryCommitment answers the bytes a lazy memory type has committed,
        through a pointer the caller supplies and through the value the command returns."""
        lazy = api.VK_MEMORY_PROPERTY_LAZILY_ALLOCATED_BIT
        if not any(t.propertyFlags & lazy for t in device.memory.memoryTypes):
            pytest.skip('the device offers no lazily allocated memory type')
        buffer, _ = device.buffer(4096, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
        memory = device.allocate(api.vkGetBufferMemoryRequirements(device.handle, buffer), lazy)
        committed = (ctypes.c_uint64 * 1)()
        api.vkGetDeviceMemoryCommitment(device.handle, memory, committed)
        value = api.vkGetDeviceMemoryCommitment(device.handle, memory)
        assert committed[0] == value
        # The same memory answers the same way twice.
        again = (ctypes.c_uint64 * 1)()
        api.vkGetDeviceMemoryCommitment(device.handle, memory, again)
        assert list(again) == list(committed)


class TestQueueBindSparse:
    def test_binding_a_sparse_buffer_puts_its_bytes_where_the_bind_said(self, device: Device, api: Api):
        """A queue binds memory into a sparse buffer; bytes put in that memory through another
        buffer bound to it are the bytes the sparse buffer reads back."""
        families = api.vkGetPhysicalDeviceQueueFamilyProperties(device.physical)
        if not (api.vkGetPhysicalDeviceFeatures(device.physical).sparseBinding
                and families[device.family].queueFlags & api.VK_QUEUE_SPARSE_BINDING_BIT):
            pytest.skip('the device does not support sparse binding')
        sparse = Device(api, features=api.VkPhysicalDeviceFeatures2(
            features=api.VkPhysicalDeviceFeatures(sparseBinding=1)))
        try:
            buffer = api.vkCreateBuffer(sparse.handle, api.VkBufferCreateInfo(
                size=4096, flags=api.VK_BUFFER_CREATE_SPARSE_BINDING_BIT,
                usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT))
            sparse.own(api.vkDestroyBuffer, buffer)
            requirements = api.vkGetBufferMemoryRequirements2(
                sparse.handle, api.VkBufferMemoryRequirementsInfo2(buffer=buffer))
            # A sparse buffer need not take host memory, so the bytes arrive through ``alias``.
            memory = sparse.allocate(requirements.memoryRequirements,
                                     api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
            alias = api.vkCreateBuffer(sparse.handle, api.VkBufferCreateInfo(
                size=4096, usage=api.VK_BUFFER_USAGE_TRANSFER_DST_BIT))
            sparse.own(api.vkDestroyBuffer, alias)
            api.vkBindBufferMemory(sparse.handle, alias, memory, 0)
            pattern = bytes(range(256)) * 16
            source, _ = sparse.buffer(4096, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=pattern)
            sparse.run(lambda command_buffer: api.vkCmdCopyBuffer(
                command_buffer, source, alias, 1, [api.VkBufferCopy(size=4096)]))
            fence = api.vkCreateFence(sparse.handle, api.VkFenceCreateInfo())
            try:
                assert api.vkQueueBindSparse(sparse.queue, 1, [api.VkBindSparseInfo(
                    bufferBindCount=1, pBufferBinds=[api.VkSparseBufferMemoryBindInfo(
                        buffer=buffer, bindCount=1, pBinds=[api.VkSparseMemoryBind(
                            resourceOffset=0, size=requirements.memoryRequirements.size,
                            memory=memory, memoryOffset=0)])])],
                    fence) == api.VK_SUCCESS
                assert api.vkWaitForFences(sparse.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
            finally:
                api.vkDestroyFence(sparse.handle, fence)
            destination, destination_memory = sparse.buffer(4096, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

            def record(command_buffer):
                api.vkCmdCopyBuffer(command_buffer, buffer, destination, 1, [api.VkBufferCopy(size=4096)])

            sparse.run(record)
            assert sparse.read(destination_memory, 4096) == pattern
        finally:
            sparse.close()
