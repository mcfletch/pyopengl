"""The device commands of VK_KHR_acceleration_structure that copy a structure and ask about it:
vkCmdCopyAccelerationStructureKHR, vkCmdCopyAccelerationStructureToMemoryKHR,
vkCmdCopyMemoryToAccelerationStructureKHR, vkCmdWriteAccelerationStructuresPropertiesKHR and
vkGetDeviceAccelerationStructureCompatibilityKHR."""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, require_device
from vkrt import aligned, empty_structure, ray_tracing_device, scene, structure_size, trace_pixels


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = ray_tracing_device(api)
    yield made
    made.close()


def structure_properties(device, structures, query_type):
    """The ``query_type`` property of each of ``structures``, written by
    vkCmdWriteAccelerationStructuresPropertiesKHR into a query pool and read back."""
    api = device.api
    count = len(structures)
    pool = device.own(api.vkDestroyQueryPool, api.vkCreateQueryPool(device.handle, api.VkQueryPoolCreateInfo(
        queryType=query_type, queryCount=count)))

    def record(command_buffer):
        api.vkCmdResetQueryPool(command_buffer, pool, 0, count)
        api.vkCmdWriteAccelerationStructuresPropertiesKHR(command_buffer, count, structures, query_type, pool, 0)

    device.run(record)
    results = (ctypes.c_uint64 * count)()
    assert api.vkGetQueryPoolResults(
        device.handle, pool, 0, count, ctypes.sizeof(results), results, ctypes.sizeof(ctypes.c_uint64),
        api.VK_QUERY_RESULT_64_BIT | api.VK_QUERY_RESULT_WAIT_BIT) == api.VK_SUCCESS
    return list(results)


class TestAccelerationStructureCopies:
    def test_the_properties_of_a_structure_are_written_to_a_query_pool(self, device, api):
        """vkCmdWriteAccelerationStructuresPropertiesKHR writes the size a structure compacts
        to and the size of its serialization, each into a query pool of the matching type."""
        original = scene(device, api.VK_BUILD_ACCELERATION_STRUCTURE_ALLOW_COMPACTION_BIT_KHR)
        [compacted] = structure_properties(
            device, [original], api.VK_QUERY_TYPE_ACCELERATION_STRUCTURE_COMPACTED_SIZE_KHR)
        [serialized] = structure_properties(
            device, [original], api.VK_QUERY_TYPE_ACCELERATION_STRUCTURE_SERIALIZATION_SIZE_KHR)
        assert 0 < compacted <= structure_size(device, original)
        assert serialized >= 2 * api.VK_UUID_SIZE
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_a_compacted_copy_traces_as_the_original_does(self, device, api):
        """vkCmdCopyAccelerationStructureKHR in compact mode copies a structure into the
        size vkCmdWriteAccelerationStructuresPropertiesKHR gave, and the ray tracing pipeline
        draws the copy as it draws the original; the clone mode copies it into storage of
        the full size with the same result."""
        original = scene(device, api.VK_BUILD_ACCELERATION_STRUCTURE_ALLOW_COMPACTION_BIT_KHR)
        [compacted] = structure_properties(
            device, [original], api.VK_QUERY_TYPE_ACCELERATION_STRUCTURE_COMPACTED_SIZE_KHR)
        taken = structure_size(device, original)
        expected = trace_pixels(device, original)
        top = api.VK_ACCELERATION_STRUCTURE_TYPE_TOP_LEVEL_KHR
        for mode, size in ((api.VK_COPY_ACCELERATION_STRUCTURE_MODE_COMPACT_KHR, compacted),
                           (api.VK_COPY_ACCELERATION_STRUCTURE_MODE_CLONE_KHR, taken)):
            copy, _ = empty_structure(device, top, size)
            info = api.VkCopyAccelerationStructureInfoKHR(src=original, dst=copy, mode=mode)
            device.run(lambda command_buffer, info=info: api.vkCmdCopyAccelerationStructureKHR(command_buffer, info))
            assert trace_pixels(device, copy) == expected
        assert any(pixel for pixel in expected)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_a_serialized_structure_is_read_back_into_a_structure_that_traces_alike(self, device, api):
        """vkCmdCopyAccelerationStructureToMemoryKHR writes the serialized form of a structure
        into a buffer, its first bytes name the driver and version that wrote it,
        vkGetDeviceAccelerationStructureCompatibilityKHR says a device of this driver can read it, and
        vkCmdCopyMemoryToAccelerationStructureKHR in deserialize mode makes a structure of
        it that the ray tracing pipeline draws as it draws the original."""
        original = scene(device, api.VK_BUILD_ACCELERATION_STRUCTURE_ALLOW_COMPACTION_BIT_KHR)
        taken = structure_size(device, original)
        [serialized] = structure_properties(
            device, [original], api.VK_QUERY_TYPE_ACCELERATION_STRUCTURE_SERIALIZATION_SIZE_KHR)
        storage, memory = device.buffer(
            aligned(serialized, 256), api.VK_BUFFER_USAGE_TRANSFER_DST_BIT | api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT
            | api.VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT, data=bytes(aligned(serialized, 256)),
            device_address=True)
        address = device.address(storage)
        to_memory = api.VkCopyAccelerationStructureToMemoryInfoKHR(
            src=original, dst=api.VkDeviceOrHostAddressKHR(deviceAddress=address),
            mode=api.VK_COPY_ACCELERATION_STRUCTURE_MODE_SERIALIZE_KHR)
        device.run(lambda command_buffer: api.vkCmdCopyAccelerationStructureToMemoryKHR(command_buffer, to_memory))
        data = device.read(memory, serialized)
        version = (ctypes.c_uint8 * (2 * api.VK_UUID_SIZE)).from_buffer_copy(data[:2 * api.VK_UUID_SIZE])
        assert any(data[2 * api.VK_UUID_SIZE:]), 'the serialized structure is empty'
        assert api.vkGetDeviceAccelerationStructureCompatibilityKHR(
            device.handle, api.VkAccelerationStructureVersionInfoKHR(
                pVersionData=ctypes.addressof(version))) == api.VK_ACCELERATION_STRUCTURE_COMPATIBILITY_COMPATIBLE_KHR
        copy, _ = empty_structure(device, api.VK_ACCELERATION_STRUCTURE_TYPE_TOP_LEVEL_KHR, taken)
        from_memory = api.VkCopyMemoryToAccelerationStructureInfoKHR(
            src=api.VkDeviceOrHostAddressConstKHR(deviceAddress=address), dst=copy,
            mode=api.VK_COPY_ACCELERATION_STRUCTURE_MODE_DESERIALIZE_KHR)
        device.run(lambda command_buffer: api.vkCmdCopyMemoryToAccelerationStructureKHR(command_buffer, from_memory))
        assert trace_pixels(device, copy) == trace_pixels(device, original)
        assert not device.messages, 'the validation layer reported:\n%s' % '\n'.join(device.messages)

    def test_a_version_of_another_driver_is_incompatible(self, device, api):
        """vkGetDeviceAccelerationStructureCompatibilityKHR says the serialization of another
        driver, here a version header of 0xff bytes, is incompatible."""
        version = (ctypes.c_uint8 * (2 * api.VK_UUID_SIZE))(*([0xFF] * (2 * api.VK_UUID_SIZE)))
        assert api.vkGetDeviceAccelerationStructureCompatibilityKHR(
            device.handle, api.VkAccelerationStructureVersionInfoKHR(
                pVersionData=ctypes.addressof(version))) == api.VK_ACCELERATION_STRUCTURE_COMPATIBILITY_INCOMPATIBLE_KHR
