"""Commands of the core and of VK_KHR_surface the other files leave out: the present modes and
queue support of a headless surface, events waited for inside a command buffer, and the
commitment of lazily allocated memory."""

import struct

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


class TestSurfaceQueries:
    def test_a_headless_surface_is_presentable_from_the_queue_and_names_present_modes(self, api):
        """vkGetPhysicalDeviceSurfaceSupportKHR answers for the family the device queue
        comes from, and vkGetPhysicalDeviceSurfacePresentModesKHR lists FIFO, the one mode
        every presentable surface offers, with no mode twice."""
        made = Device(api, instance_extensions=('VK_EXT_headless_surface', 'VK_KHR_surface'),
                      extensions=('VK_KHR_swapchain',))
        try:
            surface = api.vkCreateHeadlessSurfaceEXT(made.instance, api.VkHeadlessSurfaceCreateInfoEXT())
            try:
                supported = api.vkGetPhysicalDeviceSurfaceSupportKHR(made.physical, made.family, surface)
                assert supported == api.VK_TRUE
                modes = [int(mode) for mode in api.vkGetPhysicalDeviceSurfacePresentModesKHR(made.physical, surface)]
                assert api.VK_PRESENT_MODE_FIFO_KHR in modes
                assert len(modes) == len(set(modes))
            finally:
                api.vkDestroySurfaceKHR(made.instance, surface)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestCmdWaitEvents:
    def test_a_copy_waits_for_the_fill_that_set_the_event(self, api):
        """A fill of one buffer sets an event; vkCmdWaitEvents waits for it with a barrier
        from transfer writes to transfer reads, and the copy that follows moves the filled
        bytes to a second buffer.  The event is set on the host afterwards."""
        made = Device(api)
        try:
            source, _ = made.buffer(256, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
            target, memory = made.buffer(256, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(256))
            event = made.own(api.vkDestroyEvent, api.vkCreateEvent(made.handle, api.VkEventCreateInfo()))
            assert api.vkGetEventStatus(made.handle, event) == api.VK_EVENT_RESET
            transfer = api.VK_PIPELINE_STAGE_TRANSFER_BIT

            def record(command_buffer):
                api.vkCmdFillBuffer(command_buffer, source, 0, 256, 0x01020304)
                api.vkCmdSetEvent(command_buffer, event, transfer)
                api.vkCmdWaitEvents(
                    command_buffer, 1, [event], transfer, transfer, 1,
                    [api.VkMemoryBarrier(srcAccessMask=api.VK_ACCESS_TRANSFER_WRITE_BIT,
                                         dstAccessMask=api.VK_ACCESS_TRANSFER_READ_BIT)],
                    0, None, 0, None)
                api.vkCmdCopyBuffer(command_buffer, source, target, 1, [api.VkBufferCopy(size=256)])

            made.run(record)
            assert made.read(memory, 256) == struct.pack('<I', 0x01020304) * 64
            assert api.vkGetEventStatus(made.handle, event) == api.VK_EVENT_SET
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestGetDeviceMemoryCommitment:
    def test_lazily_allocated_memory_commits_no_more_than_it_was_allocated(self, api):
        """The commitment of memory of a lazily allocated type is a number of bytes no larger
        than the allocation."""
        made = Device(api)
        try:
            lazy = [index for index in range(made.memory.memoryTypeCount)
                    if made.memory.memoryTypes[index].propertyFlags & api.VK_MEMORY_PROPERTY_LAZILY_ALLOCATED_BIT]
            if not lazy:
                pytest.skip('the device has no lazily allocated memory type')
            memory = made.own(api.vkFreeMemory, api.vkAllocateMemory(made.handle, api.VkMemoryAllocateInfo(
                allocationSize=65536, memoryTypeIndex=lazy[0])))
            committed = api.vkGetDeviceMemoryCommitment(made.handle, memory)
            assert 0 <= committed <= 65536
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()
