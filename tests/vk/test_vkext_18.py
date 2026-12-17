"""The VK_EXT_debug_utils label commands: two on a command buffer, three on a queue.

The labels themselves are only seen by a profiler, so each test asserts what the
command makes observable: the queue or command buffer still completes work whose
effect is read back from memory, the command returns nothing, and the validation
layer says nothing about the call sequence.
"""

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


def pattern(size=64):
    """Deterministic bytes copied through a labelled region."""
    return bytes(range(size))


class TestCmdEndDebugUtilsLabelEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api)
        yield made
        made.close()

    def test_the_region_ends_where_the_command_says_and_the_copy_after_it_still_lands(self, device, api):
        """A label region is opened with vkCmdBeginDebugUtilsLabelEXT and closed with
        the command under test; the buffer copy recorded after the end reaches its
        destination, and the validation layer reports nothing."""
        data = pattern()
        src, _ = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=data)
        dst, dst_memory = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        label = api.VkDebugUtilsLabelEXT(pLabelName=b'command region', color=(1.0, 0.0, 0.0, 1.0))

        def record(command_buffer):
            api.vkCmdBeginDebugUtilsLabelEXT(command_buffer, label)
            assert api.vkCmdEndDebugUtilsLabelEXT(command_buffer) is None
            api.vkCmdCopyBuffer(
                command_buffer, src, dst, 1,
                [api.VkBufferCopy(srcOffset=0, dstOffset=0, size=len(data))])

        device.run(record)
        assert device.read(dst_memory, len(data)) == data
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestCmdInsertDebugUtilsLabelEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api)
        yield made
        made.close()

    def test_the_inserted_label_lands_in_the_open_region_and_the_copy_still_lands(self, device, api):
        """A second label is inserted into the region the first one opened; the buffer
        copy recorded after the region is closed reaches its destination, and the
        validation layer reports nothing."""
        data = pattern()
        src, _ = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=data)
        dst, dst_memory = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        labels = [api.VkDebugUtilsLabelEXT(pLabelName=b'outer', color=(0.0, 1.0, 0.0, 1.0)),
                  api.VkDebugUtilsLabelEXT(pLabelName=b'inserted', color=(0.0, 0.0, 1.0, 1.0))]

        def record(command_buffer):
            api.vkCmdBeginDebugUtilsLabelEXT(command_buffer, labels[0])
            assert api.vkCmdInsertDebugUtilsLabelEXT(command_buffer, labels[1]) is None
            api.vkCmdEndDebugUtilsLabelEXT(command_buffer)
            api.vkCmdCopyBuffer(
                command_buffer, src, dst, 1,
                [api.VkBufferCopy(srcOffset=0, dstOffset=0, size=len(data))])

        device.run(record)
        assert device.read(dst_memory, len(data)) == data
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestQueueBeginDebugUtilsLabelEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api, instance_extensions=('VK_EXT_debug_utils',))
        yield made
        made.close()

    def test_the_queue_completes_the_work_recorded_inside_a_labelled_region(self, device, api):
        """A label region is opened on the queue, the work is submitted inside it and
        the region closed: the copy the work makes reaches its destination."""
        data = pattern()
        src, _ = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=data)
        dst, dst_memory = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        label = api.VkDebugUtilsLabelEXT(pLabelName=b'queue region', color=(1.0, 1.0, 0.0, 1.0))

        def record(command_buffer):
            api.vkCmdCopyBuffer(
                command_buffer, src, dst, 1,
                [api.VkBufferCopy(srcOffset=0, dstOffset=0, size=len(data))])

        assert api.vkQueueBeginDebugUtilsLabelEXT(device.queue, label) is None
        try:
            device.run(record)
        finally:
            assert api.vkQueueEndDebugUtilsLabelEXT(device.queue) is None
        assert device.read(dst_memory, len(data)) == data
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestQueueEndDebugUtilsLabelEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api, instance_extensions=('VK_EXT_debug_utils',))
        yield made
        made.close()

    def test_the_queue_is_still_usable_after_the_region_is_closed(self, device, api):
        """A region is opened and closed on the queue; the work submitted after the
        end reaches its destination, and the validation layer reports nothing."""
        data = pattern()
        src, _ = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=data)
        dst, dst_memory = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        label = api.VkDebugUtilsLabelEXT(pLabelName=b'closed region', color=(0.0, 1.0, 1.0, 1.0))

        def record(command_buffer):
            api.vkCmdCopyBuffer(
                command_buffer, src, dst, 1,
                [api.VkBufferCopy(srcOffset=0, dstOffset=0, size=len(data))])

        assert api.vkQueueBeginDebugUtilsLabelEXT(device.queue, label) is None
        assert api.vkQueueEndDebugUtilsLabelEXT(device.queue) is None
        device.run(record)
        assert device.read(dst_memory, len(data)) == data
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestQueueInsertDebugUtilsLabelEXT:
    @pytest.fixture
    def device(self, api):
        made = Device(api, instance_extensions=('VK_EXT_debug_utils',))
        yield made
        made.close()

    def test_the_inserted_label_lands_in_the_open_region_and_the_queue_still_completes(self, device, api):
        """A second label is inserted into the region the first one opened on the
        queue; the work submitted after the region is closed reaches its destination,
        and the validation layer reports nothing."""
        data = pattern()
        src, _ = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=data)
        dst, dst_memory = device.buffer(len(data), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        labels = [api.VkDebugUtilsLabelEXT(pLabelName=b'queue outer', color=(1.0, 0.0, 1.0, 1.0)),
                  api.VkDebugUtilsLabelEXT(pLabelName=b'queue inserted', color=(0.5, 0.5, 0.5, 1.0))]

        def record(command_buffer):
            api.vkCmdCopyBuffer(
                command_buffer, src, dst, 1,
                [api.VkBufferCopy(srcOffset=0, dstOffset=0, size=len(data))])

        assert api.vkQueueBeginDebugUtilsLabelEXT(device.queue, labels[0]) is None
        try:
            assert api.vkQueueInsertDebugUtilsLabelEXT(device.queue, labels[1]) is None
            device.run(record)
        finally:
            assert api.vkQueueEndDebugUtilsLabelEXT(device.queue) is None
        assert device.read(dst_memory, len(data)) == data
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)