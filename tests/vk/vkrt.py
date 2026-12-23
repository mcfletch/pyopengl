"""Ray tracing building blocks shared by the ray tracing tests: acceleration structures over a
triangle, the ray tracing pipeline that traces it and its shader binding table."""

from __future__ import annotations

import array
import ctypes
import struct

from vkharness import Api, Device

#: The width and height of the image the ray tracing tests trace into.
SIZE = 64
EXTENSIONS = ('VK_KHR_acceleration_structure', 'VK_KHR_ray_tracing_pipeline', 'VK_KHR_deferred_host_operations')


def ray_tracing_device(api: Api, extensions=(), pipeline_features=None, validation=True, **structure_features):
    """A device with acceleration structures and ray tracing pipelines enabled.  ``extensions`` and
    ``pipeline_features`` (a dictionary of feature members) add to what they enable, and
    ``structure_features`` are further members of the acceleration structure feature structure.
    ``validation=False`` leaves the validation layer out."""
    features = api.VkPhysicalDeviceAccelerationStructureFeaturesKHR(
        accelerationStructure=True, **structure_features,
        pNext=api.VkPhysicalDeviceRayTracingPipelineFeaturesKHR(rayTracingPipeline=True, **(pipeline_features or {})))
    return Device(api, EXTENSIONS + tuple(extensions), features, validation=validation)


def aligned(value, alignment):
    return (value + alignment - 1) // alignment * alignment


def empty_structure(device: Device, kind, size):
    """An acceleration structure of ``kind`` and ``size`` bytes holding nothing, and the buffer
    that stores it."""
    api = device.api
    storage, _ = device.buffer(
        size, api.VK_BUFFER_USAGE_ACCELERATION_STRUCTURE_STORAGE_BIT_KHR, device_address=True)
    structure = device.own(api.vkDestroyAccelerationStructureKHR, api.vkCreateAccelerationStructureKHR(
        device.handle, api.VkAccelerationStructureCreateInfoKHR(buffer=storage, size=size, type=kind)))
    device.options.setdefault('structure_sizes', {})[structure] = size
    return structure, storage


def structure_size(device: Device, structure):
    """The size in bytes of a structure made by :func:`empty_structure` or :func:`build`."""
    return device.options['structure_sizes'][structure]


def build(device: Device, kind, geometry, count, flags=0):
    """An acceleration structure of ``kind`` over one geometry of ``count`` primitives; ``flags`` add
    to the build flags."""
    api = device.api
    info = api.VkAccelerationStructureBuildGeometryInfoKHR(
        type=kind,
        flags=api.VK_BUILD_ACCELERATION_STRUCTURE_PREFER_FAST_TRACE_BIT_KHR | flags,
        mode=api.VK_BUILD_ACCELERATION_STRUCTURE_MODE_BUILD_KHR,
        pGeometries=[geometry],
    )
    sizes = api.vkGetAccelerationStructureBuildSizesKHR(
        device.handle, api.VK_ACCELERATION_STRUCTURE_BUILD_TYPE_DEVICE_KHR, info, [count])
    structure, _ = empty_structure(device, kind, sizes.accelerationStructureSize)
    scratch, _ = device.buffer(
        sizes.buildScratchSize + 256, api.VK_BUFFER_USAGE_STORAGE_BUFFER_BIT, device_address=True)
    info.dstAccelerationStructure = structure
    info.scratchData = api.VkDeviceOrHostAddressKHR(deviceAddress=aligned(device.address(scratch), 256))
    ranges = api.VkAccelerationStructureBuildRangeInfoKHR(primitiveCount=count)

    def record(command_buffer):
        api.vkCmdBuildAccelerationStructuresKHR(command_buffer, 1, [info], [ranges])

    device.run(record)
    return structure


def scene(device: Device, flags=0):
    """A top level structure holding one triangle in the lower left of the view, built with the
    build ``flags`` given."""
    api = device.api
    inputs = api.VK_BUFFER_USAGE_ACCELERATION_STRUCTURE_BUILD_INPUT_READ_ONLY_BIT_KHR
    corners = array.array('f', [-1.0, -1.0, 0.0, 1.0, -1.0, 0.0, -1.0, 1.0, 0.0])
    vertices, _ = device.buffer(len(corners) * 4, inputs, data=corners, device_address=True)
    triangles = api.VkAccelerationStructureGeometryTrianglesDataKHR(
        vertexFormat=api.VK_FORMAT_R32G32B32_SFLOAT,
        vertexData=api.VkDeviceOrHostAddressConstKHR(deviceAddress=device.address(vertices)),
        vertexStride=12, maxVertex=2, indexType=api.VK_INDEX_TYPE_NONE_KHR)
    bottom = build(device, api.VK_ACCELERATION_STRUCTURE_TYPE_BOTTOM_LEVEL_KHR, api.VkAccelerationStructureGeometryKHR(
        geometryType=api.VK_GEOMETRY_TYPE_TRIANGLES_KHR,
        geometry=api.VkAccelerationStructureGeometryDataKHR(triangles=triangles),
        flags=api.VK_GEOMETRY_OPAQUE_BIT_KHR), 1)
    instance = api.VkAccelerationStructureInstanceKHR(
        transform=api.VkTransformMatrixKHR(matrix=((1.0, 0.0, 0.0, 0.0), (0.0, 1.0, 0.0, 0.0), (0.0, 0.0, 1.0, 0.0))),
        mask=0xFF,
        flags=api.VK_GEOMETRY_INSTANCE_TRIANGLE_FACING_CULL_DISABLE_BIT_KHR,
        accelerationStructureReference=api.vkGetAccelerationStructureDeviceAddressKHR(
            device.handle, api.VkAccelerationStructureDeviceAddressInfoKHR(accelerationStructure=bottom)))
    instances, _ = device.buffer(64, inputs, data=instance, device_address=True)
    return build(device, api.VK_ACCELERATION_STRUCTURE_TYPE_TOP_LEVEL_KHR, api.VkAccelerationStructureGeometryKHR(
        geometryType=api.VK_GEOMETRY_TYPE_INSTANCES_KHR,
        geometry=api.VkAccelerationStructureGeometryDataKHR(
            instances=api.VkAccelerationStructureGeometryInstancesDataKHR(
                data=api.VkDeviceOrHostAddressConstKHR(deviceAddress=device.address(instances)))),
        flags=api.VK_GEOMETRY_OPAQUE_BIT_KHR), 1, flags)


def ray_pipeline(device: Device, layout, flags=0, dynamic_states=(), replay=None, own=True):
    """The ray tracing pipeline of ``trace.rgen``, ``trace.rmiss`` and ``trace.rchit``, made with the
    pipeline create ``flags`` and the ``dynamic_states`` given.  ``replay`` is the capture replay handle
    of each group, concatenated, of the pipeline being replayed.  The device destroys the pipeline
    when it closes unless ``own`` is false."""
    api = device.api
    stages = [
        device.stage('trace.rgen', api.VK_SHADER_STAGE_RAYGEN_BIT_KHR),
        device.stage('trace.rmiss', api.VK_SHADER_STAGE_MISS_BIT_KHR),
        device.stage('trace.rchit', api.VK_SHADER_STAGE_CLOSEST_HIT_BIT_KHR),
    ]
    unused = api.VK_SHADER_UNUSED_KHR

    def group(kind, general=unused, hit=unused):
        return api.VkRayTracingShaderGroupCreateInfoKHR(
            type=kind, generalShader=general, closestHitShader=hit, anyHitShader=unused, intersectionShader=unused)

    groups = [
        group(api.VK_RAY_TRACING_SHADER_GROUP_TYPE_GENERAL_KHR, general=0),
        group(api.VK_RAY_TRACING_SHADER_GROUP_TYPE_GENERAL_KHR, general=1),
        group(api.VK_RAY_TRACING_SHADER_GROUP_TYPE_TRIANGLES_HIT_GROUP_KHR, hit=2),
    ]
    handles = None
    if replay is not None:
        handles = ctypes.create_string_buffer(bytes(replay), len(replay))
        size = len(replay) // len(groups)
        for index, entry in enumerate(groups):
            entry.pShaderGroupCaptureReplayHandle = ctypes.addressof(handles) + index * size
    dynamic = api.VkPipelineDynamicStateCreateInfo(pDynamicStates=list(dynamic_states)) if dynamic_states else None
    [pipeline] = api.vkCreateRayTracingPipelinesKHR(device.handle, 0, 0, 1, [api.VkRayTracingPipelineCreateInfoKHR(
        flags=flags, pStages=stages, pGroups=groups, maxPipelineRayRecursionDepth=1, pDynamicState=dynamic,
        layout=layout)])
    return device.own(api.vkDestroyPipeline, pipeline) if own else pipeline


def binding_table(device: Device, pipeline):
    """The three regions of a shader binding table with one group each."""
    api = device.api
    properties = api.VkPhysicalDeviceRayTracingPipelinePropertiesKHR()
    api.vkGetPhysicalDeviceProperties2(device.physical, api.VkPhysicalDeviceProperties2(pNext=properties))
    size = properties.shaderGroupHandleSize
    stride = aligned(aligned(size, properties.shaderGroupHandleAlignment), properties.shaderGroupBaseAlignment)
    handles = api.vkGetRayTracingShaderGroupHandlesKHR(device.handle, pipeline, 0, 3, 3 * size)
    assert len(handles) == 3 * size
    table = bytearray(3 * stride + properties.shaderGroupBaseAlignment)
    buffer, memory = device.buffer(
        len(table), api.VK_BUFFER_USAGE_SHADER_BINDING_TABLE_BIT_KHR, device_address=True)
    base = device.address(buffer)
    start = aligned(base, properties.shaderGroupBaseAlignment)
    for index in range(3):
        offset = start - base + index * stride
        table[offset:offset + size] = handles[index * size:(index + 1) * size]
    device.write(memory, table)
    return [
        api.VkStridedDeviceAddressRegionKHR(deviceAddress=start + index * stride, stride=stride, size=stride)
        for index in range(3)
    ]


def ray_layout(device: Device):
    """The descriptor set layout and pipeline layout of the ray tracing pipeline: the top level
    structure at binding 0 and the storage image at binding 1."""
    api = device.api
    stages = api.VK_SHADER_STAGE_RAYGEN_BIT_KHR
    set_layout = device.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
        device.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
            api.VkDescriptorSetLayoutBinding(
                binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_ACCELERATION_STRUCTURE_KHR,
                descriptorCount=1, stageFlags=stages),
            api.VkDescriptorSetLayoutBinding(
                binding=1, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_IMAGE, descriptorCount=1,
                stageFlags=stages),
        ])))
    layout = device.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
        device.handle, api.VkPipelineLayoutCreateInfo(pSetLayouts=[set_layout])))
    return set_layout, layout


def trace_pixels(device: Device, structure, pipeline_flags=0, dynamic_states=(), setup=None, indirect=False):
    """The RGBA8 pixels of the ray tracing pipeline run over ``structure``, a top level structure.
    The pipeline is made with ``pipeline_flags`` and ``dynamic_states``; ``setup(command_buffer,
    pipeline)`` records commands after the pipeline is bound; ``indirect`` has the dimensions
    read from a buffer by vkCmdTraceRaysIndirectKHR, or with 2 the tables as well by
    vkCmdTraceRaysIndirect2KHR."""
    api = device.api
    image, view = device.image(
        SIZE, SIZE, api.VK_IMAGE_USAGE_STORAGE_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT)
    readback, readback_memory = device.buffer(SIZE * SIZE * 4, api.VK_BUFFER_USAGE_TRANSFER_DST_BIT)
    set_layout, layout = ray_layout(device)
    pipeline = ray_pipeline(device, layout, pipeline_flags, dynamic_states)
    raygen, miss, hit = binding_table(device, pipeline)
    if indirect == 2:
        command, _ = device.buffer(
            ctypes.sizeof(api.VkTraceRaysIndirectCommand2KHR), api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT,
            data=api.VkTraceRaysIndirectCommand2KHR(
                raygenShaderRecordAddress=raygen.deviceAddress, raygenShaderRecordSize=raygen.size,
                missShaderBindingTableAddress=miss.deviceAddress, missShaderBindingTableSize=miss.size,
                missShaderBindingTableStride=miss.stride,
                hitShaderBindingTableAddress=hit.deviceAddress, hitShaderBindingTableSize=hit.size,
                hitShaderBindingTableStride=hit.stride, width=SIZE, height=SIZE, depth=1),
            device_address=True)
    elif indirect:
        command, _ = device.buffer(
            12, api.VK_BUFFER_USAGE_INDIRECT_BUFFER_BIT, data=struct.pack('<III', SIZE, SIZE, 1),
            device_address=True)
    pool = device.own(api.vkDestroyDescriptorPool, api.vkCreateDescriptorPool(
        device.handle, api.VkDescriptorPoolCreateInfo(maxSets=1, pPoolSizes=[
            api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_ACCELERATION_STRUCTURE_KHR, descriptorCount=1),
            api.VkDescriptorPoolSize(type=api.VK_DESCRIPTOR_TYPE_STORAGE_IMAGE, descriptorCount=1),
        ])))
    [descriptors] = api.vkAllocateDescriptorSets(device.handle, api.VkDescriptorSetAllocateInfo(
        descriptorPool=pool, pSetLayouts=[set_layout]))
    acceleration = api.VkWriteDescriptorSetAccelerationStructureKHR(pAccelerationStructures=[structure])
    api.vkUpdateDescriptorSets(device.handle, 2, [
        api.VkWriteDescriptorSet(
            pNext=acceleration, dstSet=descriptors, dstBinding=0, descriptorCount=1,
            descriptorType=api.VK_DESCRIPTOR_TYPE_ACCELERATION_STRUCTURE_KHR),
        api.VkWriteDescriptorSet(
            dstSet=descriptors, dstBinding=1, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_IMAGE,
            pImageInfo=[api.VkDescriptorImageInfo(imageView=view, imageLayout=api.VK_IMAGE_LAYOUT_GENERAL)]),
    ], 0, None)

    def record(command_buffer):
        device.transition(command_buffer, image, api.VK_IMAGE_LAYOUT_UNDEFINED, api.VK_IMAGE_LAYOUT_GENERAL)
        api.vkCmdBindPipeline(command_buffer, api.VK_PIPELINE_BIND_POINT_RAY_TRACING_KHR, pipeline)
        api.vkCmdBindDescriptorSets(
            command_buffer, api.VK_PIPELINE_BIND_POINT_RAY_TRACING_KHR, layout, 0, 1, [descriptors], 0, None)
        if setup:
            setup(command_buffer, pipeline)
        if indirect == 2:
            api.vkCmdTraceRaysIndirect2KHR(command_buffer, device.address(command))
        elif indirect:
            api.vkCmdTraceRaysIndirectKHR(
                command_buffer, raygen, miss, hit, api.VkStridedDeviceAddressRegionKHR(), device.address(command))
        else:
            api.vkCmdTraceRaysKHR(
                command_buffer, raygen, miss, hit, api.VkStridedDeviceAddressRegionKHR(), SIZE, SIZE, 1)
        device.transition(
            command_buffer, image, api.VK_IMAGE_LAYOUT_GENERAL, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL)
        device.copy_to_buffer(command_buffer, image, SIZE, SIZE, readback)

    device.run(record)
    return device.read(readback_memory, SIZE * SIZE * 4)
