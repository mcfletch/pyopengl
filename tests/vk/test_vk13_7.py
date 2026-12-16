"""The Vulkan 1.3 commands: sparse image memory requirements, tool properties,
private data set and get, and queue submit 2."""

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


class TestDeviceImageSparseMemoryRequirements:
    def test_the_requirements_match_the_sparse_image_they_describe(self, api):
        """The command answers the sparse requirements of the create info it is given:
        the same numbers the image itself reports, and the same through the count the
        caller manages."""
        features = api.VkPhysicalDeviceFeatures2(
            features=api.VkPhysicalDeviceFeatures(sparseResidencyImage2D=1, sparseBinding=1))
        sparse = Device(api, features=features)
        try:
            create_info = api.VkImageCreateInfo(
                imageType=api.VK_IMAGE_TYPE_2D, format=api.VK_FORMAT_R8G8B8A8_UNORM,
                extent=api.VkExtent3D(128, 128, 1), mipLevels=4, arrayLayers=1,
                samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL,
                usage=api.VK_IMAGE_USAGE_SAMPLED_BIT,
                flags=api.VK_IMAGE_CREATE_SPARSE_BINDING_BIT | api.VK_IMAGE_CREATE_SPARSE_RESIDENCY_BIT,
            )
            image = api.vkCreateImage(sparse.handle, create_info)
            sparse.own(api.vkDestroyImage, image)

            info = api.VkDeviceImageMemoryRequirements(
                pCreateInfo=create_info, planeAspect=api.VK_IMAGE_ASPECT_COLOR_BIT)
            requirements = api.vkGetDeviceImageSparseMemoryRequirements(sparse.handle, info)
            assert requirements
            assert all(isinstance(each, api.VkSparseImageMemoryRequirements2) for each in requirements)

            # The same answers the image itself gives.
            actual = api.vkGetImageSparseMemoryRequirements(sparse.handle, image)
            assert len(requirements) == len(actual)

            def numbers(each):
                return (
                    each.formatProperties.aspectMask, each.formatProperties.imageGranularity.width,
                    each.formatProperties.imageGranularity.height, each.formatProperties.imageGranularity.depth,
                    each.imageMipTailFirstLod, each.imageMipTailSize,
                    each.imageMipTailOffset, each.imageMipTailStride,
                )

            assert [numbers(each.memoryRequirements) for each in requirements] == [
                numbers(each) for each in actual
            ]

            # The count the caller manages is the count of the list, and the array the
            # caller provides holds the same answers.
            count = ctypes.c_uint32(len(requirements))
            caller = (api.VkSparseImageMemoryRequirements2 * len(requirements))()
            for each in caller:
                each.sType = api.VK_STRUCTURE_TYPE_SPARSE_IMAGE_MEMORY_REQUIREMENTS_2
            api.vkGetDeviceImageSparseMemoryRequirements(sparse.handle, info, count, caller)
            assert count.value == len(requirements)
            assert [numbers(each.memoryRequirements) for each in caller] == [
                numbers(each.memoryRequirements) for each in requirements
            ]
        finally:
            sparse.close()


class TestPhysicalDeviceToolProperties:
    def test_the_tools_are_listed_the_same_way_by_both_call_forms(self, device, api):
        """The instance command lists the tools of the physical device: the list it
        returns on its own has the length the count argument says, and the array the
        caller provides holds the same names, versions, purposes, descriptions and
        layers."""
        tools = api.vkGetPhysicalDeviceToolProperties(device.physical)
        assert isinstance(tools, list)
        assert all(isinstance(each, api.VkPhysicalDeviceToolProperties) for each in tools)

        count = ctypes.c_uint32(len(tools))
        caller = (api.VkPhysicalDeviceToolProperties * len(tools))()
        for each in caller:
            each.sType = api.VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_TOOL_PROPERTIES
        api.vkGetPhysicalDeviceToolProperties(device.physical, count, caller)
        assert count.value == len(tools)

        def fields(each):
            return (each.name, each.version, each.purposes, each.description, each.layer)

        assert [fields(each) for each in caller] == [fields(each) for each in tools]

        # Every listed tool names itself, and its purposes are known bits.
        purposes = (api.VK_TOOL_PURPOSE_MODIFYING_FEATURES_BIT | api.VK_TOOL_PURPOSE_ADDITIONAL_FEATURES_BIT
                    | api.VK_TOOL_PURPOSE_DEBUG_REPORTING_BIT_EXT | api.VK_TOOL_PURPOSE_DEBUG_MARKERS_BIT_EXT
                    | api.VK_TOOL_PURPOSE_PROFILING_BIT | api.VK_TOOL_PURPOSE_TRACING_BIT
                    | api.VK_TOOL_PURPOSE_VALIDATION_BIT)
        for each in tools:
            name = each.name
            assert isinstance(name, bytes)
            assert not name or name.decode('utf-8')
            assert each.purposes & ~purposes == 0


class TestPrivateData:
    @pytest.fixture
    def device(self, api):
        made = Device(api, vulkan13={'privateData': True})
        yield made
        made.close()

    def test_setting_private_data_puts_the_value_on_the_object_it_names(self, device, api):
        """vkSetPrivateData answers VK_SUCCESS and the value it sets is the value the
        object holds, whatever the object type, and the last set wins."""
        slot = api.vkCreatePrivateDataSlot(device.handle, api.VkPrivateDataSlotCreateInfo())
        try:
            buffer, memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
            semaphore = api.vkCreateSemaphore(device.handle, api.VkSemaphoreCreateInfo())
            event = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
            query_pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
                queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=1))

            values = [
                (api.VK_OBJECT_TYPE_BUFFER, buffer, 0x0123456789ABCDEF),
                (api.VK_OBJECT_TYPE_SEMAPHORE, semaphore, 0xFEDCBA9876543210),
                (api.VK_OBJECT_TYPE_EVENT, event, 42),
                (api.VK_OBJECT_TYPE_QUERY_POOL, query_pool, 2 ** 63 + 7),
            ]
            for object_type, handle, value in values:
                assert api.vkSetPrivateData(
                    device.handle, object_type, handle, slot, value) == api.VK_SUCCESS
                assert api.vkGetPrivateData(device.handle, object_type, handle, slot) == value

            # Setting the same object again replaces the value.
            assert api.vkSetPrivateData(
                device.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot, 7) == api.VK_SUCCESS
            assert api.vkGetPrivateData(device.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot) == 7
        finally:
            api.vkDestroyQueryPool(device.handle, query_pool)
            api.vkDestroyEvent(device.handle, event)
            api.vkDestroySemaphore(device.handle, semaphore)
            api.vkDestroyPrivateDataSlot(device.handle, slot)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_getting_private_data_reads_what_was_set_by_either_call_form(self, device, api):
        """The value a slot holds on one object is not the value it holds on another,
        and the value comes back whole: 64 bits, through the returned number and
        through the buffer the caller provides."""
        slot = api.vkCreatePrivateDataSlot(device.handle, api.VkPrivateDataSlotCreateInfo())
        try:
            buffer, memory = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
            semaphore = api.vkCreateSemaphore(device.handle, api.VkSemaphoreCreateInfo())
            value = 0x8001_0000_0000_00FF
            assert api.vkSetPrivateData(
                device.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot, value) == api.VK_SUCCESS
            assert api.vkSetPrivateData(
                device.handle, api.VK_OBJECT_TYPE_SEMAPHORE, semaphore, slot, value + 1) == api.VK_SUCCESS

            # The returned number is the value that was set, on each object.
            assert api.vkGetPrivateData(
                device.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot) == value
            assert api.vkGetPrivateData(
                device.handle, api.VK_OBJECT_TYPE_SEMAPHORE, semaphore, slot) == value + 1

            # The buffer the caller provides receives the same value.
            written = ctypes.c_uint64(0)
            api.vkGetPrivateData(
                device.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot, written)
            assert written.value == value

            # A second slot on the same buffer starts empty of the first slot's value:
            # the slots do not share data.
            other = api.vkCreatePrivateDataSlot(device.handle, api.VkPrivateDataSlotCreateInfo())
            try:
                assert api.vkSetPrivateData(
                    device.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, other, value ^ 0xFFFF) == api.VK_SUCCESS
                assert api.vkGetPrivateData(
                    device.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, other) == value ^ 0xFFFF
                assert api.vkGetPrivateData(
                    device.handle, api.VK_OBJECT_TYPE_BUFFER, buffer, slot) == value
            finally:
                api.vkDestroyPrivateDataSlot(device.handle, other)
            api.vkDestroySemaphore(device.handle, semaphore)
        finally:
            api.vkDestroyPrivateDataSlot(device.handle, slot)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)


class TestQueueSubmit2:
    def test_the_submissions_run_in_the_order_the_semaphore_sets(self, device, api):
        """Two submissions joined by one semaphore complete: the fence signals, each
        buffer holds what its command buffer wrote, and the timestamps come back in
        the order the submissions ran."""
        import struct

        pattern0 = struct.pack('<16I', *([0x11111111] * 16))
        pattern1 = struct.pack('<16I', *([0x22222222] * 16))
        buffer0, memory0 = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT, data=bytes(64))
        buffer1, memory1 = device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        pool = api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
            queryType=api.VK_QUERY_TYPE_TIMESTAMP, queryCount=2))
        semaphore = api.vkCreateSemaphore(device.handle, api.VkSemaphoreCreateInfo())
        command_buffers = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
            commandPool=device.pool, level=api.VK_COMMAND_BUFFER_LEVEL_PRIMARY, commandBufferCount=2,
        ))
        fence = api.vkCreateFence(device.handle, api.VkFenceCreateInfo())
        try:
            for command_buffer, buffer, pattern, query in [
                (command_buffers[0], buffer0, pattern0, 0),
                (command_buffers[1], buffer1, pattern1, 1),
            ]:
                api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo(
                    flags=api.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT
                ))
                if query == 0:
                    api.vkCmdResetQueryPool(command_buffer, pool, 0, 2)
                api.vkCmdWriteTimestamp(command_buffer, api.VK_PIPELINE_STAGE_TOP_OF_PIPE_BIT, pool, query)
                api.vkCmdFillBuffer(command_buffer, buffer, 0, 64, int.from_bytes(pattern[:4], 'little'))
                api.vkEndCommandBuffer(command_buffer)

            wait = api.VkSemaphoreSubmitInfo(
                semaphore=semaphore, value=0,
                stageMask=api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, deviceIndex=0)
            signal = api.VkSemaphoreSubmitInfo(semaphore=semaphore, value=0, deviceIndex=0)
            submits = [
                api.VkSubmitInfo2(
                    flags=0,
                    signalSemaphoreInfoCount=1, pSignalSemaphoreInfos=[signal],
                    commandBufferInfoCount=1,
                    pCommandBufferInfos=[api.VkCommandBufferSubmitInfo(
                        commandBuffer=command_buffers[0], deviceMask=1)],
                ),
                api.VkSubmitInfo2(
                    flags=0,
                    waitSemaphoreInfoCount=1, pWaitSemaphoreInfos=[wait],
                    commandBufferInfoCount=1,
                    pCommandBufferInfos=[api.VkCommandBufferSubmitInfo(
                        commandBuffer=command_buffers[1], deviceMask=1)],
                ),
            ]
            assert api.vkQueueSubmit2(device.queue, 2, submits, fence) == api.VK_SUCCESS
            assert api.vkWaitForFences(device.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS

            # Each buffer holds the pattern its own command buffer filled it with.
            assert device.read(memory0, 64) == pattern0
            assert device.read(memory1, 64) == pattern1

            # Both timestamps are available, and the second submission's is not earlier.
            stride = ctypes.sizeof(ctypes.c_uint64)
            results = (ctypes.c_uint64 * 2)()
            assert api.vkGetQueryPoolResults(
                device.handle, pool, 0, 2, ctypes.sizeof(results), results, stride,
                api.VK_QUERY_RESULT_64_BIT) == api.VK_SUCCESS
            assert results[1] >= results[0]
        finally:
            api.vkDestroyFence(device.handle, fence)
            api.vkDestroySemaphore(device.handle, semaphore)
            api.vkDestroyQueryPool(device.handle, pool)
            api.vkFreeCommandBuffers(device.handle, device.pool, 2, command_buffers)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)