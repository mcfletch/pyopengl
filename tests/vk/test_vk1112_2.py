"""The Vulkan 1.1 and 1.2 commands of the second part of their numbering."""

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


class TestGetDeviceGroupPeerMemoryFeatures:
    def test_every_heap_answers_with_the_features_the_device_supports(self, device, api):
        """Each memory heap of the device answers with a set of peer memory features drawn from
        the flags the specification names, and the answer reaches the caller both as a return
        value and through the value it passes."""
        properties = api.vkGetPhysicalDeviceMemoryProperties(device.physical)
        known = (api.VK_PEER_MEMORY_FEATURE_COPY_SRC_BIT | api.VK_PEER_MEMORY_FEATURE_COPY_DST_BIT
                 | api.VK_PEER_MEMORY_FEATURE_GENERIC_SRC_BIT | api.VK_PEER_MEMORY_FEATURE_GENERIC_DST_BIT)
        answers = []
        for heap in range(properties.memoryHeapCount):
            returned = api.vkGetDeviceGroupPeerMemoryFeatures(device.handle, heap, 0, 0)
            written = ctypes.c_uint(0xDEAD)
            api.vkGetDeviceGroupPeerMemoryFeatures(device.handle, heap, 0, 0, written)
            assert written.value == returned
            assert returned & ~known == 0
            answers.append(returned)
        assert len(answers) == properties.memoryHeapCount


class TestGetDeviceQueue2:
    def test_the_queue_the_call_names_runs_a_command_buffer(self, device, api):
        """The queue vkGetDeviceQueue2 names by family index and queue index is a queue the
        device submits through: the bytes copied with it are the bytes read back from the
        destination, and the handle it returns is the one it writes into a queue it is given."""
        families = api.vkGetPhysicalDeviceQueueFamilyProperties(device.physical)
        index = 0
        if families[device.family].queueCount > 1:
            index = 1
        made = api.vkGetDeviceQueue2(device.handle, api.VkDeviceQueueInfo2(
            queueFamilyIndex=device.family, queueIndex=index))
        assert made != 0
        written = ctypes.c_void_p()
        api.vkGetDeviceQueue2(device.handle, api.VkDeviceQueueInfo2(
            queueFamilyIndex=device.family, queueIndex=index), ctypes.byref(written))
        assert api.VkQueue(written.value) == made

        source, source_memory = device.buffer(
            64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, data=bytes(range(64)))
        destination, destination_memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            api.vkCmdCopyBuffer(command_buffer, source, destination, 1, [api.VkBufferCopy(size=64)])

        [command_buffer] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_PRIMARY, commandBufferCount=1))
        api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo(
            flags=api.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT))
        record(command_buffer)
        api.vkEndCommandBuffer(command_buffer)
        fence = api.vkCreateFence(device.handle, api.VkFenceCreateInfo())
        try:
            assert api.vkQueueSubmit(made, 1, [api.VkSubmitInfo(
                pCommandBuffers=[command_buffer])], fence) == api.VK_SUCCESS
            assert api.vkWaitForFences(device.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
            assert device.read(destination_memory, 64) == bytes(range(64))
        finally:
            api.vkDestroyFence(device.handle, fence)
            api.vkFreeCommandBuffers(device.handle, device.pool, 1, [command_buffer])