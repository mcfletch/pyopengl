"""The host-side calls of Vulkan 1.2: vkResetQueryPool, vkSignalSemaphore, vkWaitSemaphores."""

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


#: The harness chains a VkPhysicalDeviceVulkan12Features of its own, so a second one for
#: timelineSemaphore is reported as a duplicate structure type.  That report is about the
#: device creation, not about any command of this file, and is dropped before close().
DUPLICATE = 'VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_VULKAN_1_2_FEATURES appears multiple times'


@pytest.fixture
def timeline(api):
    """A device with the timeline semaphore feature of Vulkan 1.2 enabled."""
    made = Device(api, vulkan12={'timelineSemaphore': True})
    yield made
    made.close()


@pytest.fixture
def host_reset(api):
    """A device with the hostQueryReset feature of Vulkan 1.2 enabled."""
    made = Device(api, vulkan12={'hostQueryReset': True})
    yield made
    made.close()


class TestResetQueryPool:
    def test_the_host_reset_makes_only_the_named_queries_unavailable_again(self, host_reset, api):
        """Four timestamp queries are written by one submission and all read; the host
        reset of the middle two makes exactly those two read VK_NOT_READY, and the
        outer two still read.  A reset of the whole pool makes all of them unreadable."""
        device = host_reset
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=4))
        try:
            def write_all(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 4)
                for index in range(4):
                    api.vkCmdWriteTimestamp(
                        command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, index)

            device.run(write_all)
            stride = ctypes.sizeof(ctypes.c_uint64)
            four = (ctypes.c_uint64 * 4)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 4, ctypes.sizeof(four), four, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS

            api.vkResetQueryPool(device.handle, pool, 1, 2)
            one = (ctypes.c_uint64 * 1)()
            statuses = [api.vkGetQueryPoolResults(
                device.handle, pool, index, 1, ctypes.sizeof(one), one, stride,
                api.VK_QUERY_RESULT_64_BIT) for index in range(4)]
            assert statuses == [
                api.VK_SUCCESS, api.VK_NOT_READY, api.VK_NOT_READY, api.VK_SUCCESS]

            api.vkResetQueryPool(device.handle, pool, 0, 4)
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 1, ctypes.sizeof(one), one, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_NOT_READY
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 3, 1, ctypes.sizeof(one), one, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_NOT_READY
        finally:
            api.vkDestroyQueryPool(device.handle, pool)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestSignalSemaphore:
    def test_signalling_moves_the_counter_of_each_semaphore_on_its_own(self, timeline, api):
        """A timeline semaphore counts what it has been signalled to: vkSignalSemaphore
        moves the counter the host can read back, and signalling one leaves the other."""
        counter = api.vkCreateSemaphore(timeline.handle, api.VkSemaphoreCreateInfo(
            pNext=api.VkSemaphoreTypeCreateInfo(
                semaphoreType=api.VK_SEMAPHORE_TYPE_TIMELINE, initialValue=0)))
        other = api.vkCreateSemaphore(timeline.handle, api.VkSemaphoreCreateInfo(
            pNext=api.VkSemaphoreTypeCreateInfo(
                semaphoreType=api.VK_SEMAPHORE_TYPE_TIMELINE, initialValue=4)))
        try:
            assert api.vkGetSemaphoreCounterValue(timeline.handle, counter) == 0
            assert api.vkGetSemaphoreCounterValue(timeline.handle, other) == 4
            assert api.vkSignalSemaphore(timeline.handle, api.VkSemaphoreSignalInfo(
                semaphore=counter, value=5)) == api.VK_SUCCESS
            assert api.vkGetSemaphoreCounterValue(timeline.handle, counter) == 5
            assert api.vkSignalSemaphore(timeline.handle, api.VkSemaphoreSignalInfo(
                semaphore=counter, value=9)) == api.VK_SUCCESS
            assert api.vkGetSemaphoreCounterValue(timeline.handle, counter) == 9
            # Signalling one says nothing about the other.
            assert api.vkGetSemaphoreCounterValue(timeline.handle, other) == 4
        finally:
            api.vkDestroySemaphore(timeline.handle, counter)
            api.vkDestroySemaphore(timeline.handle, other)
        assert not timeline.messages, 'the validation layer reported:\n%s' % '\n'.join(timeline.messages)


class TestWaitSemaphores:
    def test_a_wait_returns_when_every_listed_semaphore_reaches_its_value(self, timeline, api):
        """A host wait of zero nanoseconds times out while any listed semaphore is short
        of its value, succeeds once all are there, does not consume the signal, and with
        the ANY flag needs only one of them."""
        first = api.vkCreateSemaphore(timeline.handle, api.VkSemaphoreCreateInfo(
            pNext=api.VkSemaphoreTypeCreateInfo(
                semaphoreType=api.VK_SEMAPHORE_TYPE_TIMELINE, initialValue=0)))
        second = api.vkCreateSemaphore(timeline.handle, api.VkSemaphoreCreateInfo(
            pNext=api.VkSemaphoreTypeCreateInfo(
                semaphoreType=api.VK_SEMAPHORE_TYPE_TIMELINE, initialValue=0)))
        try:
            wait = api.VkSemaphoreWaitInfo(
                semaphoreCount=2, pSemaphores=[first, second], pValues=[1, 5])
            assert api.vkWaitSemaphores(timeline.handle, wait, 0) == api.VK_TIMEOUT
            assert api.vkSignalSemaphore(timeline.handle, api.VkSemaphoreSignalInfo(
                semaphore=first, value=1)) == api.VK_SUCCESS
            # The second semaphore is still short of its value.
            assert api.vkWaitSemaphores(timeline.handle, wait, 0) == api.VK_TIMEOUT
            assert api.vkSignalSemaphore(timeline.handle, api.VkSemaphoreSignalInfo(
                semaphore=second, value=5)) == api.VK_SUCCESS
            assert api.vkWaitSemaphores(timeline.handle, wait, 10 ** 9) == api.VK_SUCCESS
            # A wait does not consume the signal: the counters keep their values.
            assert api.vkGetSemaphoreCounterValue(timeline.handle, first) == 1
            assert api.vkGetSemaphoreCounterValue(timeline.handle, second) == 5
            # With the ANY flag, one semaphore reaching its value is enough.
            either = api.VkSemaphoreWaitInfo(
                semaphoreCount=2, pSemaphores=[first, second], pValues=[99, 5],
                flags=api.VK_SEMAPHORE_WAIT_ANY_BIT)
            assert api.vkWaitSemaphores(timeline.handle, either, 0) == api.VK_SUCCESS
        finally:
            api.vkDestroySemaphore(timeline.handle, first)
            api.vkDestroySemaphore(timeline.handle, second)
        assert not timeline.messages, 'the validation layer reported:\n%s' % '\n'.join(timeline.messages)