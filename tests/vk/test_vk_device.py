"""Real work on a Vulkan device, under each implementation of the commands."""

from __future__ import annotations

import array
import ctypes
import struct
import threading

import pytest
from vkharness import Device

from OpenGL import error, vk


class TestEnumeration:
    def test_physical_devices_are_typed_handles(self, device, api):
        found = api.vkEnumeratePhysicalDevices(device.instance)
        assert found
        assert all(isinstance(each, api.VkPhysicalDevice) for each in found)

    def test_properties_are_returned_as_a_structure(self, device, api):
        properties = api.vkGetPhysicalDeviceProperties(device.physical)
        assert isinstance(properties, api.VkPhysicalDeviceProperties)
        assert properties.deviceName
        assert api.api_version_major(properties.apiVersion) == 1

    def test_extension_properties_enumerate_twice(self, device, api):
        names = [e.extensionName for e in api.vkEnumerateDeviceExtensionProperties(device.physical, None)]
        assert len(names) == len(set(names)) > 10

    def test_a_caller_managed_enumeration_answers_the_result(self, device, api):
        """Passing the count and the array makes the single C call."""
        count = ctypes.c_uint32(1)
        found = (api.VkExtensionProperties * 1)()
        result = api.vkEnumerateDeviceExtensionProperties(device.physical, None, count, found)
        assert result == api.VK_INCOMPLETE
        assert count.value == 1 and found[0].extensionName

    def test_asking_only_for_the_count(self, device, api):
        count = ctypes.c_uint32()
        assert api.vkEnumerateDeviceExtensionProperties(device.physical, None, ctypes.byref(count)) == api.VK_SUCCESS
        assert count.value > 10

    def test_an_output_structure_with_a_chain_is_filled(self, device, api):
        identity = api.VkPhysicalDeviceIDProperties()
        properties = api.VkPhysicalDeviceProperties2(pNext=identity)
        returned = api.vkGetPhysicalDeviceProperties2(device.physical, properties)
        assert returned is properties
        assert any(identity.deviceUUID)

    def test_a_byte_enumeration_is_bytes(self, device, api):
        cache = device.own(api.vkDestroyPipelineCache, api.vkCreatePipelineCache(
            device.handle, api.VkPipelineCacheCreateInfo()))
        data = api.vkGetPipelineCacheData(device.handle, cache)
        assert isinstance(data, bytes) and len(data) >= 16

    def test_physical_device_groups_can_be_dispatched_on(self, device, api):
        groups = api.vkEnumeratePhysicalDeviceGroups(device.instance)
        physical = groups[0].physicalDevices[0]
        assert api.vkGetPhysicalDeviceProperties(physical).deviceName


class TestMemory:
    def test_fill_update_and_copy(self, device, api):
        usage = api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_TRANSFER_DST_BIT
        source, _ = device.buffer(64, usage)
        target, memory = device.buffer(64, usage, data=bytes(64))

        def record(command_buffer):
            api.vkCmdFillBuffer(command_buffer, source, 0, api.VK_WHOLE_SIZE, 0x01020304)
            api.vkCmdUpdateBuffer(command_buffer, source, 8, 8, b'PyOpenGL')
            barrier = api.VkMemoryBarrier(
                srcAccessMask=api.VK_ACCESS_TRANSFER_WRITE_BIT, dstAccessMask=api.VK_ACCESS_TRANSFER_READ_BIT)
            api.vkCmdPipelineBarrier(
                command_buffer, api.VK_PIPELINE_STAGE_TRANSFER_BIT, api.VK_PIPELINE_STAGE_TRANSFER_BIT,
                0, 1, [barrier], 0, None, 0, None)
            api.vkCmdCopyBuffer(command_buffer, source, target, 1, [api.VkBufferCopy(size=32)])

        device.run(record)
        assert device.read(memory, 32) == b'\x04\x03\x02\x01' * 2 + b'PyOpenGL' + b'\x04\x03\x02\x01' * 4

    def test_map_memory_answers_a_writable_view(self, device, api):
        _, memory = device.buffer(16, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
        address = api.vkMapMemory(device.handle, memory, 0, 16, 0)
        api.memory_view(address, 16)[:4] = b'abcd'
        api.vkUnmapMemory(device.handle, memory)
        assert device.read(memory, 4) == b'abcd'

    def test_a_status_is_returned_not_raised(self, device, api):
        fence = device.own(api.vkDestroyFence, api.vkCreateFence(device.handle, api.VkFenceCreateInfo()))
        assert api.vkGetFenceStatus(device.handle, fence) == api.VK_NOT_READY
        assert api.vkWaitForFences(device.handle, 1, [fence], True, 1) == api.VK_TIMEOUT


class TestCompute:
    COUNT = 256

    def test_a_shader_fills_a_storage_buffer(self, device, api):
        buffer, memory = device.buffer(self.COUNT * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT)
        bindings = [api.VkDescriptorSetLayoutBinding(
            binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
            stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)]
        set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
            device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=bindings)))
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(
                pSetLayouts=[set_layout],
                pPushConstantRanges=[api.VkPushConstantRange(
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
        [pipeline] = api.vkCreateComputePipelines(device.handle, 0, 1, [api.VkComputePipelineCreateInfo(
            stage=device.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
        device.own(api.vkDestroyPipeline, pipeline)
        pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
            device.handle, api.VkDescriptorPoolCreateInfo(
                maxSets=1, pPoolSizes=[api.VkDescriptorPoolSize(
                    type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1)])))
        [descriptors] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
            descriptorPool=pool, pSetLayouts=[set_layout]))
        assert isinstance(descriptors, api.VkDescriptorSet)
        write = api.VkWriteDescriptorSet(
            dstSet=descriptors, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER,
            pBufferInfo=[api.VkDescriptorBufferInfo(buffer=buffer, range=api.VK_WHOLE_SIZE)])
        assert write.descriptorCount == 1
        api.vkUpdateDescriptorSets(device.handle, 1, [write], 0, None)

        def record(command_buffer):
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
            api.vkCmdBindDescriptorSets(
                command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, 1, [descriptors], 0, None)
            api.vkCmdPushConstants(
                command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8, struct.pack('II', 7, 3))
            api.vkCmdDispatch(command_buffer, self.COUNT // 64, 1, 1)

        device.run(record)
        values = array.array('I', device.read(memory, self.COUNT * 4))
        assert list(values) == [index * 3 + 7 for index in range(self.COUNT)]


class TestGraphics:
    SIZE = 64

    def test_dynamic_rendering_draws_a_triangle(self, device, api):
        size = self.SIZE
        image, view = device.image(
            size, size, api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
        readback, readback_memory = device.buffer(size * size * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
        corners = array.array('f', [-1.0, -1.0, 1.0, -1.0, -1.0, 1.0])
        vertices, _ = device.buffer(len(corners) * 4, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT, data=corners)
        layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
            device.handle, api.VkPipelineLayoutCreateInfo(pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_FRAGMENT_BIT, size=16)])))
        rendering = api.VkPipelineRenderingCreateInfo(pColorAttachmentFormats=[api.VK_FORMAT_R8G8B8A8_UNORM])
        info = api.VkGraphicsPipelineCreateInfo(
            pNext=rendering,
            pStages=[
                device.stage('flat.vert', api.VK_SHADER_STAGE_VERTEX_BIT),
                device.stage('flat.frag', api.VK_SHADER_STAGE_FRAGMENT_BIT),
            ],
            pVertexInputState=api.VkPipelineVertexInputStateCreateInfo(
                pVertexBindingDescriptions=[api.VkVertexInputBindingDescription(
                    stride=8, inputRate=api.VK_VERTEX_INPUT_RATE_VERTEX)],
                pVertexAttributeDescriptions=[api.VkVertexInputAttributeDescription(
                    format=api.VK_FORMAT_R32G32_SFLOAT)]),
            pInputAssemblyState=api.VkPipelineInputAssemblyStateCreateInfo(
                topology=api.VK_PRIMITIVE_TOPOLOGY_TRIANGLE_LIST),
            pViewportState=api.VkPipelineViewportStateCreateInfo(viewportCount=1, scissorCount=1),
            pRasterizationState=api.VkPipelineRasterizationStateCreateInfo(lineWidth=1.0),
            pMultisampleState=api.VkPipelineMultisampleStateCreateInfo(
                rasterizationSamples=api.VK_SAMPLE_COUNT_1_BIT),
            pColorBlendState=api.VkPipelineColorBlendStateCreateInfo(
                pAttachments=[api.VkPipelineColorBlendAttachmentState(colorWriteMask=0xF)]),
            pDynamicState=api.VkPipelineDynamicStateCreateInfo(
                pDynamicStates=[api.VK_DYNAMIC_STATE_VIEWPORT, api.VK_DYNAMIC_STATE_SCISSOR]),
            layout=layout,
        )
        [pipeline] = api.vkCreateGraphicsPipelines(device.handle, 0, 1, [info])
        device.own(api.vkDestroyPipeline, pipeline)
        area = api.VkRect2D(extent=api.VkExtent2D(size, size))

        def record(command_buffer):
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED, api.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL)
            api.vkCmdBeginRendering(command_buffer, api.VkRenderingInfo(
                renderArea=area, layerCount=1,
                pColorAttachments=[api.VkRenderingAttachmentInfo(
                    imageView=view, imageLayout=api.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,
                    loadOp=api.VK_ATTACHMENT_LOAD_OP_CLEAR, storeOp=api.VK_ATTACHMENT_STORE_OP_STORE,
                    clearValue=api.VkClearValue(color=api.VkClearColorValue(float32=(0.0, 0.0, 1.0, 1.0))),
                )]))
            api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_GRAPHICS, pipeline)
            api.vkCmdSetViewport(command_buffer, 0, 1, [api.VkViewport(0.0, 0.0, size, size, 0.0, 1.0)])
            api.vkCmdSetScissor(command_buffer, 0, 1, area)
            api.vkCmdBindVertexBuffers(command_buffer, 0, 1, [vertices], [0])
            api.vkCmdPushConstants(
                command_buffer, layout, api.VK_SHADER_STAGE_FRAGMENT_BIT, 0, 16,
                array.array('f', [1.0, 0.0, 0.0, 1.0]))
            api.vkCmdDraw(command_buffer, 3, 1, 0, 0)
            api.vkCmdEndRendering(command_buffer)
            device.transition(
                command_buffer, image, api.VK_IMAGE_LAYOUT_COLOR_ATTACHMENT_OPTIMAL,
                api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
            device.copy_to_buffer(command_buffer, image, size, size, readback)

        device.run(record)
        pixels = device.read(readback_memory, size * size * 4)

        def pixel(x, y):
            return tuple(pixels[(y * size + x) * 4:(y * size + x) * 4 + 4])

        assert pixel(2, 2) == (255, 0, 0, 255)
        assert pixel(size - 3, size - 3) == (0, 0, 255, 255)


class TestWhatACallDoesNotRepeat:
    def test_a_command_makes_its_function_object_once_for_a_device(self, device, api):
        if api.implementation_name != 'ctypes':
            pytest.skip('the C implementation keeps its own')
        from OpenGL._vk import ctypes_impl
        command = api.module.command('vkCmdSetLineWidth')
        ctypes_impl._handles[int(device.handle)].callables.pop(command, None)  # noqa: SLF001 the table, to start the command's function object afresh
        made = []
        real = command._function_type  # noqa: SLF001 the prototype, to count what is made from it

        def counted(address):
            made.append(address)
            return real()(address)

        command._function_type = lambda: counted  # noqa: SLF001 counted in place of the prototype
        try:
            device.run(lambda commands: [api.vkCmdSetLineWidth(commands, 1.0) for _ in range(5)])
        finally:
            del command._function_type
        assert len(made) == 1

    def test_numbers_are_taken_as_the_type_the_command_declares(self, device, api):
        calls = []

        def record(commands):
            api.vkCmdSetLineWidth(commands, 1)
            api.vkCmdSetLineWidth(commands, 1.0)
            api.vkCmdSetStencilReference(commands, api.VK_STENCIL_FACE_FRONT_BIT, True)
            api.vkCmdSetStencilReference(commands, api.VK_STENCIL_FACE_FRONT_BIT, 255)
            calls.append(True)

        device.run(record)
        assert calls

    def test_a_flag_or_a_float_where_an_integer_is_declared_is_judged_as_before(self, device, api):
        with pytest.raises((TypeError, OverflowError)):
            device.run(lambda commands: api.vkCmdSetStencilReference(commands, 1, 2.5))
        with pytest.raises(OverflowError):
            device.run(lambda commands: api.vkCmdSetStencilReference(commands, 1, 1 << 33))


class TestRefusals:
    def test_a_failed_command_raises_its_class(self, device, api):
        with pytest.raises(vk.VkError) as caught:
            api.vkCreateDevice(device.physical, api.VkDeviceCreateInfo(
                ppEnabledExtensionNames=['VK_NOT_an_extension'],
                pQueueCreateInfos=[api.VkDeviceQueueCreateInfo(pQueuePriorities=[1.0])]))
        assert type(caught.value).__name__ == 'VkErrorExtensionNotPresent'
        assert caught.value.result == api.VK_ERROR_EXTENSION_NOT_PRESENT
        assert caught.value.command == 'vkCreateDevice'
        # The validation layer reports the bad name too, which this test asks for.
        del device.messages[:]

    def test_a_required_structure_may_not_be_none(self, device, api):
        with pytest.raises(ValueError, match='pCreateInfo may not be None'):
            api.vkCreateSampler(device.handle, None)

    def test_a_structure_of_another_type_is_refused(self, device, api):
        with pytest.raises(TypeError, match='VkSamplerCreateInfo'):
            api.vkCreateSampler(device.handle, api.VkFenceCreateInfo())

    def test_a_short_array_is_refused(self, device, api):
        buffer, _ = device.buffer(16, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT)

        def record(command_buffer):
            with pytest.raises(ValueError, match='pOffsets holds 1 element and the call asks for 2'):
                api.vkCmdBindVertexBuffers(command_buffer, 0, 2, [buffer, buffer], [0])

        device.run(record)

    def test_a_single_handle_is_not_an_array_of_handles(self, device, api):
        fence = device.own(api.vkDestroyFence, api.vkCreateFence(device.handle, api.VkFenceCreateInfo()))
        with pytest.raises(TypeError, match='pFences takes an array or memory, not a single VkFence'):
            api.vkResetFences(device.handle, 1, fence)

    def test_a_structure_field_refuses_a_single_handle(self, device, api):
        fence = device.own(api.vkDestroyFence, api.vkCreateFence(device.handle, api.VkFenceCreateInfo()))
        with pytest.raises(TypeError, match='takes an array or memory, not a single VkFence'):
            api.VkSubmitInfo(pSignalSemaphores=fence)

    def test_a_handle_is_not_memory_for_an_output(self, device, api):
        info = api.VkDeviceQueueInfo2(queueFamilyIndex=device.family, queueIndex=0)
        with pytest.raises(TypeError, match='pQueue takes an array or memory, not a single VkQueue'):
            api.vkGetDeviceQueue2(device.handle, info, api.VkQueue())

    @pytest.mark.parametrize('null', [ctypes.c_void_p(), 0], ids=['c_void_p', 'int'])
    def test_a_null_pointer_is_no_place_for_an_output(self, device, api, null):
        info = api.VkDeviceQueueInfo2(queueFamilyIndex=device.family, queueIndex=0)
        with pytest.raises(ValueError, match='pQueue is a null pointer'):
            api.vkGetDeviceQueue2(device.handle, info, null)

    def test_an_output_is_written_to_the_address_given(self, device, api):
        info = api.VkDeviceQueueInfo2(queueFamilyIndex=device.family, queueIndex=0)
        for holder, place in ((ctypes.c_void_p(), ctypes.byref), (ctypes.c_void_p(), ctypes.addressof)):
            api.vkGetDeviceQueue2(device.handle, info, place(holder))
            assert api.VkQueue(holder.value) == device.queue

    def test_short_bytes_are_refused(self, device, api):
        buffer, _ = device.buffer(16, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)

        def record(command_buffer):
            with pytest.raises(ValueError, match='pData holds 4 bytes and the call asks for 8'):
                api.vkCmdUpdateBuffer(command_buffer, buffer, 0, 8, b'four')

        device.run(record)

    def test_a_handle_of_another_type_is_refused(self, device, api):
        _, memory = device.buffer(16, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
        with pytest.raises(TypeError, match='needs a VkBuffer, not a VkDeviceMemory'):
            api.vkGetBufferMemoryRequirements(device.handle, memory)

    def test_a_handle_from_elsewhere_is_refused(self, device, api):
        with pytest.raises(ValueError, match='adopt'):
            api.vkQueueWaitIdle(0x1234)

    def test_a_number_out_of_range_is_refused(self, device, api):
        with pytest.raises(OverflowError, match='queueIndex'):
            api.vkGetDeviceQueue(device.handle, 0, -1)

    def test_a_command_of_an_extension_not_enabled(self, device, api):
        region = api.VkStridedDeviceAddressRegionKHR()

        def record(command_buffer):
            with pytest.raises(error.NullFunctionError, match='VK_KHR_ray_tracing_pipeline'):
                api.vkCmdTraceRaysKHR(command_buffer, region, region, region, region, 1, 1, 1)

        device.run(record)
        assert not api.vkCmdTraceRaysKHR.available(device.handle)
        assert api.vkCmdDraw.available(device.handle)

    def test_arity(self, device, api):
        with pytest.raises(TypeError, match='vkGetDeviceQueue expects 3 to 4 arguments, got 2'):
            api.vkGetDeviceQueue(device.handle, 0)
        with pytest.raises(TypeError, match='nonsense'):
            api.vkDeviceWaitIdle(device.handle, nonsense=1)


class TestCalling:
    def test_arguments_by_name(self, device, api):
        queue = api.vkGetDeviceQueue(device=device.handle, queueIndex=0, queueFamilyIndex=device.family)
        assert queue == device.queue

    def test_an_output_the_caller_gives_is_filled_and_returned(self, device, api):
        buffer, _ = device.buffer(100, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT)
        requirements = api.VkMemoryRequirements()
        assert api.vkGetBufferMemoryRequirements(device.handle, buffer, requirements) is requirements
        assert requirements.size >= 100

    def test_destroying_the_null_handle_does_nothing(self, api):
        assert api.vkDestroyInstance(0) is None
        assert api.vkDestroyDevice(None) is None

    def test_a_numpy_array_of_offsets(self, device, api):
        np = pytest.importorskip('numpy')
        buffer, _ = device.buffer(64, api.VK_BUFFER_USAGE_VERTEX_BUFFER_BIT)
        handles = np.array([buffer, buffer], dtype=np.uint64)

        def record(command_buffer):
            api.vkCmdBindVertexBuffers(command_buffer, 0, 2, handles, np.array([0, 16], dtype=np.uint64))
            # Another element width is converted value by value.
            api.vkCmdBindVertexBuffers(command_buffer, 0, 2, handles, np.array([0, 16], dtype=np.int32))

        device.run(record)

    def test_command_buffers_recorded_on_threads(self, device, api):
        buffers = [device.buffer(64, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT) for _ in range(4)]
        failures = []

        def work(index):
            try:
                pool = api.vkCreateCommandPool(device.handle, api.VkCommandPoolCreateInfo(
                    queueFamilyIndex=device.family))
                [command_buffer] = api.vkAllocateCommandBuffers(device.handle, api.VkCommandBufferAllocateInfo(
                    commandPool=pool, commandBufferCount=1))
                for _ in range(20):
                    api.vkResetCommandPool(device.handle, pool, 0)
                    api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo())
                    for offset in range(0, 64, 4):
                        api.vkCmdFillBuffer(command_buffer, buffers[index][0], offset, 4, index)
                    api.vkEndCommandBuffer(command_buffer)
                api.vkDestroyCommandPool(device.handle, pool)
            except BaseException as caught:  # reported on the main thread
                failures.append(caught)

        threads = [threading.Thread(target=work, args=(index,)) for index in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        assert not failures

    def test_two_devices_dispatch_apart(self, device, api):
        other = Device(api)
        try:
            assert other.handle != device.handle
            api.vkQueueWaitIdle(device.queue)
            api.vkQueueWaitIdle(other.queue)
        finally:
            other.close()
        api.vkQueueWaitIdle(device.queue)

    def test_a_forgotten_handle_can_be_adopted(self, device, api):
        queue = int(device.queue)
        module = api.module
        module.adopt(queue, 'child', int(device.handle))
        assert module.registered(queue)
        api.vkQueueWaitIdle(queue)
