"""The commands of VK_EXT_descriptor_buffer: descriptor buffers bound by address, and the
opaque descriptor data the device can hand out."""

from __future__ import annotations

import array
import struct

import pytest
from vkharness import Device

EXTENSION = 'VK_EXT_descriptor_buffer'

#: The push constants ``fill.comp`` reads: values[index] = index * scale + offset.
_CONSTANTS = struct.pack('II', 7, 3)


def resource_descriptor_usage(api):
    """The usage of a buffer that holds resource descriptors and is bound by address."""
    return api.VK_BUFFER_USAGE_RESOURCE_DESCRIPTOR_BUFFER_BIT_EXT | api.VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT


def descriptor_device(api, **features):
    """A device with VK_EXT_descriptor_buffer and the named descriptor buffer features."""
    return Device(
        api, extensions=(EXTENSION,),
        features=api.VkPhysicalDeviceDescriptorBufferFeaturesEXT(**{'descriptorBuffer': True, **features}))


def capture_device(api, extensions=(), extra=None):
    """A device with the descriptor buffer capture replay feature, or a skip where the device
    does not offer it."""
    replay = api.VkPhysicalDeviceDescriptorBufferFeaturesEXT(
        descriptorBuffer=True, descriptorBufferCaptureReplay=True)
    replay.pNext = extra
    try:
        return Device(api, extensions=(EXTENSION,) + tuple(extensions), features=replay,
                      vulkan12={'bufferDeviceAddressCaptureReplay': True})
    except api.VkErrorFeatureNotPresent:
        pytest.skip('the device does not offer descriptorBufferCaptureReplay')


def descriptor_buffer_properties(made: Device, api):
    """The VkPhysicalDeviceDescriptorBufferPropertiesEXT of the device, chained after the
    VkPhysicalDeviceProperties2 the query fills."""
    properties = api.VkPhysicalDeviceDescriptorBufferPropertiesEXT()
    holder = api.VkPhysicalDeviceProperties2(pNext=properties)
    api.vkGetPhysicalDeviceProperties2(made.physical, holder)
    return properties


def storage_pipeline(made: Device, api):
    """A compute pipeline whose set 0 binding 0 is a storage buffer, and the layout it uses.

    ``fill.comp`` writes ``values[index] = index * scale + offset`` for the first 256 words.
    """
    set_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        made.handle, api.VkDescriptorSetLayoutCreateInfo(
            flags=api.VK_DESCRIPTOR_SET_LAYOUT_CREATE_DESCRIPTOR_BUFFER_BIT_EXT, pBindings=[
                api.VkDescriptorSetLayoutBinding(
                    binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                    stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
    layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        made.handle, api.VkPipelineLayoutCreateInfo(
            pSetLayouts=[set_layout],
            pPushConstantRanges=[api.VkPushConstantRange(
                stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, size=8)])))
    [pipeline] = api.vkCreateComputePipelines(made.handle, 0, 1, [api.VkComputePipelineCreateInfo(
        flags=api.VK_PIPELINE_CREATE_DESCRIPTOR_BUFFER_BIT_EXT,
        stage=made.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
    made.own(api.vkDestroyPipeline, pipeline)
    return pipeline, layout


def storage_descriptor_size(made: Device, api):
    """The size in bytes of one storage buffer descriptor, as the device reports it."""
    return descriptor_buffer_properties(made, api).storageBufferDescriptorSize


def storage_descriptor(made: Device, api, address, size):
    """The bytes of the descriptor of the storage buffer at ``address``."""
    data = api.VkDescriptorDataEXT()
    data.pStorageBuffer = api.VkDescriptorAddressInfoEXT(address=address, range=size)
    return api.vkGetDescriptorEXT(made.handle, api.VkDescriptorGetInfoEXT(
        type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, data=data), storage_descriptor_size(made, api))


def descriptor_buffer_of(made: Device, api, address, size):
    """A buffer whose bytes at offset 0 are the descriptor of the storage buffer at ``address``."""
    buffer, memory = made.buffer(
        storage_descriptor_size(made, api), resource_descriptor_usage(api),
        data=storage_descriptor(made, api, address, size), device_address=True)
    return buffer


def capture_replay_buffer(made: Device, api, size, data=None):
    """A host-visible buffer made for capture replay, and its memory."""
    api = made.api
    handle = api.vkCreateBuffer(made.handle, api.VkBufferCreateInfo(
        flags=api.VK_BUFFER_CREATE_DESCRIPTOR_BUFFER_CAPTURE_REPLAY_BIT_EXT, size=size,
        usage=api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT))
    requirements = api.vkGetBufferMemoryRequirements(made.handle, handle)
    memory = made.allocate(
        requirements, api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT,
        device_address=True, memory_flags=api.VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_CAPTURE_REPLAY_BIT)
    made.own(api.vkDestroyBuffer, handle)
    api.vkBindBufferMemory(made.handle, handle, memory, 0)
    if data is not None:
        made.write(memory, data)
    return handle, memory


def run_through(made: Device, api, pipeline, layout, bindings, indices, offsets):
    """Bind the descriptor buffers ``bindings`` and dispatch through the descriptors at
    ``offsets`` of the descriptor buffers ``indices`` names."""
    def record(command_buffer):
        api.vkCmdBindDescriptorBuffersEXT(command_buffer, len(bindings), [
            api.VkDescriptorBufferBindingInfoEXT(address=made.address(buffer), usage=resource_descriptor_usage(api))
            for buffer in bindings])
        api.vkCmdSetDescriptorBufferOffsetsEXT(
            command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, layout, 0, len(indices), indices, offsets)
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_COMPUTE, pipeline)
        api.vkCmdPushConstants(
            command_buffer, layout, api.VK_SHADER_STAGE_COMPUTE_BIT, 0, 8, _CONSTANTS)
        api.vkCmdDispatch(command_buffer, 4, 1, 1)

    made.run(record)


class TestCmdBindDescriptorBuffersEXT:
    def test_the_dispatch_writes_through_the_descriptor_of_the_buffer_it_names(self, api):
        """Two descriptor buffers, each holding the descriptor of one storage buffer. A dispatch
        through the first writes the first buffer and leaves the second as it was; a dispatch
        through the second does the reverse. A device that binds two resource descriptor
        buffers at once has both bound and the index names one; a device that binds one
        (maxResourceDescriptorBufferBindings, whose required minimum is 1) has each bound in
        its turn."""
        made = descriptor_device(api)
        try:
            pipeline, layout = storage_pipeline(made, api)
            words = 256
            pattern = struct.pack('I' * words, *([0x11111111] * words))
            first, first_memory = made.buffer(
                words * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=pattern, device_address=True)
            second, second_memory = made.buffer(
                words * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=pattern, device_address=True)
            filled = struct.pack('I' * words, *[index * 3 + 7 for index in range(words)])
            first_descriptor = descriptor_buffer_of(made, api, made.address(first), words * 4)
            second_descriptor = descriptor_buffer_of(made, api, made.address(second), words * 4)

            both = descriptor_buffer_properties(made, api).maxResourceDescriptorBufferBindings >= 2

            def through(index):
                buffers = [first_descriptor, second_descriptor]
                bindings, chosen = (buffers, index) if both else ([buffers[index]], 0)
                run_through(made, api, pipeline, layout, bindings, [chosen], [0])

            through(0)
            assert made.read(first_memory, words * 4) == filled
            assert made.read(second_memory, words * 4) == pattern

            made.write(first_memory, pattern)
            through(1)
            assert made.read(first_memory, words * 4) == pattern
            assert made.read(second_memory, words * 4) == filled
        finally:
            made.close()


class TestGetDescriptorEXT:
    def test_the_bytes_it_writes_are_the_descriptor_of_the_address_and_the_type_it_is_given(
            self, api):
        """vkGetDescriptorEXT writes ``dataSize`` bytes describing one descriptor. The bytes
        name the address and the type they were given: two addresses give two different
        descriptors, and the same call twice gives the same bytes."""
        made = descriptor_device(api)
        try:
            size = storage_descriptor_size(made, api)
            first, _ = made.buffer(256, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, device_address=True)
            second, _ = made.buffer(256, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, device_address=True)

            def descriptor(address, extent):
                data = api.VkDescriptorDataEXT()
                data.pStorageBuffer = api.VkDescriptorAddressInfoEXT(address=address, range=extent)
                info = api.VkDescriptorGetInfoEXT(
                    type=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, data=data)
                return api.vkGetDescriptorEXT(made.handle, info, size)

            from_the_first = descriptor(made.address(first), 256)
            from_the_second = descriptor(made.address(second), 256)
            assert len(from_the_first) == size
            assert len(from_the_second) == size
            assert from_the_first != from_the_second
            assert descriptor(made.address(first), 256) == from_the_first
            # A different range is a different descriptor: the command reads the whole struct.
            assert descriptor(made.address(first), 64) != from_the_first
        finally:
            made.close()


class TestCmdSetDescriptorBufferOffsetsEXT:
    def test_the_offset_chooses_which_descriptor_of_the_buffer_the_dispatch_uses(self, api):
        """One descriptor buffer holding the descriptors of two storage buffers, one at each end.
        The offset names the one the dispatch writes through: offset 0 fills the first buffer and
        leaves the second as it was, offset ``stride`` does the reverse."""
        made = descriptor_device(api)
        try:
            pipeline, layout = storage_pipeline(made, api)
            words = 256
            stride = 64
            pattern = struct.pack('I' * words, *([0x11111111] * words))
            first, first_memory = made.buffer(
                words * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=pattern, device_address=True)
            second, second_memory = made.buffer(
                words * 4, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, data=pattern, device_address=True)
            filled = struct.pack('I' * words, *[index * 3 + 7 for index in range(words)])
            descriptors, memory = made.buffer(
                2 * stride, resource_descriptor_usage(api), data=bytes(2 * stride), device_address=True)
            made.write(memory, storage_descriptor(made, api, made.address(first), words * 4), 0)
            made.write(memory, storage_descriptor(made, api, made.address(second), words * 4), stride)

            run_through(made, api, pipeline, layout, [descriptors], [0], [0])
            assert made.read(first_memory, words * 4) == filled
            assert made.read(second_memory, words * 4) == pattern

            made.write(first_memory, pattern)
            run_through(made, api, pipeline, layout, [descriptors], [0], [stride])
            assert made.read(first_memory, words * 4) == pattern
            assert made.read(second_memory, words * 4) == filled
        finally:
            made.close()


def acceleration_structure(made: Device, api, create_flags=0):
    """A bottom level acceleration structure over one triangle, as large as the device asks for."""
    corners = array.array('f', [-1.0, -1.0, 0.0, 1.0, -1.0, 0.0, -1.0, 1.0, 0.0])
    vertices, _ = made.buffer(
        len(corners) * 4, api.VK_BUFFER_USAGE_ACCELERATION_STRUCTURE_BUILD_INPUT_READ_ONLY_BIT_KHR,
        data=corners, device_address=True)
    geometry = api.VkAccelerationStructureGeometryKHR(
        geometryType=api.VK_GEOMETRY_TYPE_TRIANGLES_KHR,
        geometry=api.VkAccelerationStructureGeometryDataKHR(
            triangles=api.VkAccelerationStructureGeometryTrianglesDataKHR(
                vertexFormat=api.VK_FORMAT_R32G32B32_SFLOAT,
                vertexData=api.VkDeviceOrHostAddressConstKHR(deviceAddress=made.address(vertices)),
                vertexStride=12, maxVertex=3, indexType=api.VK_INDEX_TYPE_NONE_KHR)),
        flags=api.VK_GEOMETRY_OPAQUE_BIT_KHR)
    sizes = api.vkGetAccelerationStructureBuildSizesKHR(
        made.handle, api.VK_ACCELERATION_STRUCTURE_BUILD_TYPE_DEVICE_KHR,
        api.VkAccelerationStructureBuildGeometryInfoKHR(
            type=api.VK_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL_KHR, pGeometries=[geometry]), [1])
    storage, _ = made.buffer(
        sizes.accelerationStructureSize,
        api.VK_BUFFER_USAGE_ACCELERATION_STRUCTURE_STORAGE_BIT_KHR, device_address=True)
    return made.own(api.vkDestroyAccelerationStructureKHR, api.vkCreateAccelerationStructureKHR(
        made.handle, api.VkAccelerationStructureCreateInfoKHR(
            createFlags=create_flags, buffer=storage, size=sizes.accelerationStructureSize,
            type=api.VK_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL_KHR)))


class TestGetAccelerationStructureOpaqueCaptureDescriptorDataEXT:
    def test_the_data_it_writes_describes_the_structure_it_is_given(self, api):
        """The command writes the capture descriptor data of one acceleration structure into the
        variable the caller names: two structures give two different blobs, the same structure
        gives the same blob twice, and where the device has data to give neither is the pattern
        the caller left in the memory."""
        made = capture_device(
            api, extensions=('VK_KHR_acceleration_structure', 'VK_KHR_deferred_host_operations'),
            extra=api.VkPhysicalDeviceAccelerationStructureFeaturesKHR(accelerationStructure=True))
        try:
            size = (descriptor_buffer_properties(made, api)
                    .accelerationStructureCaptureReplayDescriptorDataSize)
            # The size is a maximum with no required minimum: a device with nothing to
            # record reports 0 and writes nothing.
            extent = max(size, 1)
            flags = api.VK_ACCELERATION_STRUCTURE_CREATE_DESCRIPTOR_BUFFER_CAPTURE_REPLAY_BIT_EXT
            first = acceleration_structure(made, api, flags)
            second = acceleration_structure(made, api, flags)
            _, memory = made.buffer(extent, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT,
                                    data=bytes([0xAA]) * extent)

            def captured(structure):
                address = api.vkMapMemory(made.handle, memory, 0, extent, 0)
                try:
                    result = api.vkGetAccelerationStructureOpaqueCaptureDescriptorDataEXT(
                        made.handle,
                        api.VkAccelerationStructureCaptureDescriptorDataInfoEXT(
                            accelerationStructure=structure), address)
                finally:
                    api.vkUnmapMemory(made.handle, memory)
                assert result == api.VK_SUCCESS
                return made.read(memory, extent)

            from_the_first = captured(first)
            from_the_second = captured(second)
            assert captured(first) == from_the_first
            if size > 1:
                # A device that reports a single byte has no data that describes a structure
                # and leaves the byte as the caller left it.
                assert from_the_first != from_the_second
                assert from_the_first != bytes([0xAA]) * size
                assert from_the_second != bytes([0xAA]) * size
            if not size:
                assert from_the_first == from_the_second == bytes([0xAA])
        finally:
            made.close()


class TestGetBufferOpaqueCaptureDescriptorDataEXT:
    def test_the_data_it_writes_describes_the_buffer_it_is_given(self, api):
        """The command writes the capture descriptor data of a buffer into the memory the
        caller names: the same buffer gives the same blob twice, and it is not the pattern the
        caller left there.  The data is opaque, and two buffers may have the same."""
        made = capture_device(api)
        try:
            size = descriptor_buffer_properties(made, api).bufferCaptureReplayDescriptorDataSize
            # The size is a maximum with no required minimum: a device with nothing to
            # record reports 0 and writes nothing.
            extent = max(size, 1)
            first, _ = capture_replay_buffer(made, api, 256)
            second, _ = capture_replay_buffer(made, api, 256)
            _, memory = capture_replay_buffer(made, api, extent, data=bytes([0xAA]) * extent)

            def captured(buffer):
                address = api.vkMapMemory(made.handle, memory, 0, extent, 0)
                try:
                    result = api.vkGetBufferOpaqueCaptureDescriptorDataEXT(
                        made.handle, api.VkBufferCaptureDescriptorDataInfoEXT(buffer=buffer), address)
                finally:
                    api.vkUnmapMemory(made.handle, memory)
                assert result == api.VK_SUCCESS
                return made.read(memory, extent)

            from_the_first = captured(first)
            from_the_second = captured(second)
            assert captured(first) == from_the_first
            # The blob is not the pattern the memory was filled with: the command wrote to it.
            if size:
                assert from_the_first != bytes([0xAA]) * size
                assert from_the_second != bytes([0xAA]) * size
            else:
                assert from_the_first == from_the_second == bytes([0xAA])
        finally:
            made.close()