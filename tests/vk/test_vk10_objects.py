"""The objects of Vulkan 1.0, each made, used and destroyed on a device."""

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


class TestSemaphores:
    def test_a_semaphore_is_made_as_a_typed_handle(self, device, api):
        semaphore = api.vkCreateSemaphore(device.handle, api.VkSemaphoreCreateInfo())
        try:
            assert isinstance(semaphore, api.VkSemaphore)
            assert semaphore != 0
        finally:
            api.vkDestroySemaphore(device.handle, semaphore)

    def test_destroying_a_semaphore_that_ordered_the_queue(self, device, api):
        """Two submissions joined by one semaphore complete, and destroying it is quiet."""
        semaphore = api.vkCreateSemaphore(device.handle, api.VkSemaphoreCreateInfo())
        command_buffers = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_PRIMARY, commandBufferCount=2,
        ))
        for command_buffer in command_buffers:
            api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo(
                flags=api.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT
            ))
            api.vkEndCommandBuffer(command_buffer)
        signals = api.VkSubmitInfo(
            pCommandBuffers=[command_buffers[0]], pSignalSemaphores=[semaphore], signalSemaphoreCount=1,
        )
        waits = api.VkSubmitInfo(
            pCommandBuffers=[command_buffers[1]], pWaitSemaphores=[semaphore], waitSemaphoreCount=1,
            pWaitDstStageMask=[api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT],
        )
        fence = api.vkCreateFence(device.handle, api.VkFenceCreateInfo())
        try:
            assert api.vkQueueSubmit(device.queue, 2, [signals, waits], fence) == api.VK_SUCCESS
            assert api.vkWaitForFences(device.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
        finally:
            api.vkDestroyFence(device.handle, fence)
            api.vkFreeCommandBuffers(device.handle, device.pool, 2, command_buffers)
            api.vkDestroySemaphore(device.handle, semaphore)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestFences:
    def test_resetting_signalled_fences_makes_them_unsignalled(self, device, api):
        """A fence made with VK_FENCE_CREATE_SIGNALED_BIT answers VK_SUCCESS until reset."""
        fences = [api.vkCreateFence(device.handle, api.VkFenceCreateInfo(
            flags=api.VK_FENCE_CREATE_SIGNALED_BIT,
        )) for _ in range(2)]
        try:
            assert all(api.vkGetFenceStatus(device.handle, fence) == api.VK_SUCCESS for fence in fences)
            assert api.vkResetFences(device.handle, len(fences), fences) == api.VK_SUCCESS
            assert api.vkWaitForFences(device.handle, 1, fences[:1], True, 1) == api.VK_TIMEOUT
            assert all(api.vkGetFenceStatus(device.handle, fence) == api.VK_NOT_READY for fence in fences)
            assert api.vkWaitForFences(device.handle, len(fences), fences, True, 1) == api.VK_TIMEOUT
        finally:
            for fence in fences:
                api.vkDestroyFence(device.handle, fence)


class TestSamplers:
    def test_a_sampler_is_made_as_a_typed_handle(self, device, api):
        sampler = api.vkCreateSampler(device.handle, sampler_info(api))
        try:
            assert isinstance(sampler, api.VkSampler)
            assert sampler != 0
        finally:
            api.vkDestroySampler(device.handle, sampler)

    def test_destroying_a_sampler_bound_in_a_descriptor_set(self, device, api):
        """A sampler written into a descriptor set is destroyed with the validation layer quiet."""
        sampler = api.vkCreateSampler(device.handle, sampler_info(api))
        layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                api.VkDescriptorSetLayoutBinding(binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_SAMPLER,
                                                descriptorCount=1, stageFlags=api.VK_SHADER_STAGE_ALL),
            ])))
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(
                maxSets=1, pPoolSizes=[api.VkDescriptorPoolSize(
                    type=api.VK_DESCRIPTOR_TYPE_SAMPLER, descriptorCount=1)],
            )))
        [descriptor_set] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[layout]))
        try:
            api.vkUpdateDescriptorSets(device.handle, 1, [api.VkWriteDescriptorSet(
                dstSet=descriptor_set, dstBinding=0, descriptorCount=1,
                descriptorType=api.VK_DESCRIPTOR_TYPE_SAMPLER,
                pImageInfo=[api.VkDescriptorImageInfo(
                    sampler=sampler, imageLayout=api.VK_IMAGE_LAYOUT_GENERAL)],
            )], 0, None)
        finally:
            api.vkDestroySampler(device.handle, sampler)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


def sampler_info(api):
    """A sampler that samples linearly, clamps at every edge and compares always."""
    return api.VkSamplerCreateInfo(
        magFilter=api.VK_FILTER_LINEAR, minFilter=api.VK_FILTER_LINEAR,
        mipmapMode=api.VK_SAMPLER_MIPMAP_MODE_NEAREST,
        addressModeU=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        addressModeV=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        addressModeW=api.VK_SAMPLER_ADDRESS_MODE_CLAMP_TO_EDGE,
        mipLodBias=0.0, anisotropyEnable=0, maxAnisotropy=1.0,
        compareEnable=0, compareOp=api.VK_COMPARE_OP_ALWAYS,
        minLod=0.0, maxLod=1.0, borderColor=api.VK_BORDER_COLOR_INT_OPAQUE_BLACK,
        unnormalizedCoordinates=0,
    )


class TestBufferViews:
    def test_a_buffer_view_is_made_as_a_typed_handle(self, device, api):
        buffer, _ = device.buffer(16, api.VK_BUFFER_USAGE_UNIFORM_TEXEL_BUFFER_BIT)
        view = api.vkCreateBufferView(device.handle, api.VkBufferViewCreateInfo(
            buffer=buffer, format=api.VK_FORMAT_R32_SFLOAT, offset=0, range=16,
        ))
        try:
            assert isinstance(view, api.VkBufferView)
            assert view != 0
        finally:
            api.vkDestroyBufferView(device.handle, view)

    def test_destroying_the_views_of_one_buffer(self, device, api):
        """Two views of the same bytes, each over its own range and format."""
        buffer, memory = device.buffer(
            16, api.VK_BUFFER_USAGE_UNIFORM_TEXEL_BUFFER_BIT | api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT,
            data=bytes(16),
        )
        views = [api.vkCreateBufferView(device.handle, api.VkBufferViewCreateInfo(
            buffer=buffer, format=format, offset=offset, range=length,
        )) for format, offset, length in [
            (api.VK_FORMAT_R32G32B32A32_SFLOAT, 0, 16),
            (api.VK_FORMAT_R32_SFLOAT, 4, 12),
        ]]
        try:
            assert all(isinstance(view, api.VkBufferView) and view != 0 for view in views)
            assert views[0] != views[1]
        finally:
            for view in views:
                api.vkDestroyBufferView(device.handle, view)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestQueryPools:
    def test_a_query_pool_is_made_as_a_typed_handle(self, device, api):
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=1))
        try:
            assert isinstance(pool, api.VkQueryPool)
            assert pool != 0
        finally:
            api.vkDestroyQueryPool(device.handle, pool)

    def test_destroying_a_pool_the_queue_wrote_timestamps_into(self, device, api):
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=2))
        try:
            def record(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 2)
                api.vkCmdWriteTimestamp(command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, 0)
                api.vkCmdWriteTimestamp(command_buffer, api.VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT, pool, 1)

            device.run(record)
        finally:
            api.vkDestroyQueryPool(device.handle, pool)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_the_results_of_a_pool_are_read_back(self, device, api):
        """The two timestamps of one command buffer come back, and read the same twice."""
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=2))
        try:
            def record(command_buffer):
                api.vkCmdResetQueryPool(command_buffer, pool, 0, 2)
                api.vkCmdWriteTimestamp(command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, 0)
                api.vkCmdWriteTimestamp(command_buffer, api.VK_PIPELINE_STAGE_BOTTOM_OF_PIPE_BIT, pool, 1)

            device.run(record)
            results = (ctypes.c_uint64 * 2)()
            stride = ctypes.sizeof(ctypes.c_uint64)
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 2, ctypes.sizeof(results), results, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert results[1] >= results[0]
            again = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 2, ctypes.sizeof(again), again, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert list(again) == list(results)
        finally:
            api.vkDestroyQueryPool(device.handle, pool)


class TestEvents:
    def test_the_host_sets_and_resets_an_event(self, device, api):
        event = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
        try:
            assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_RESET
            api.vkSetEvent(device.handle, event)
            assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_SET
            api.vkResetEvent(device.handle, event)
            assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_RESET
        finally:
            api.vkDestroyEvent(device.handle, event)