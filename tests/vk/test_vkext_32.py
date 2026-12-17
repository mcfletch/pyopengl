"""The commands of VK_KHR_cooperative_matrix and VK_KHR_deferred_host_operations: the matrix
shapes a device lists, and deferred operations that a ray tracing pipeline creation runs under."""

import pytest
from OpenGL import vk
from vkharness import IMPLEMENTATIONS, Api, Device, Heap, require_device
from vkrt import ray_layout, ray_tracing_device



@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    """A ray tracing device without the validation layer: with it, RADV faults in
    vkGetRayTracingShaderGroupHandlesKHR on a pipeline made under a deferred operation, and
    the same sequence runs without it."""
    made = ray_tracing_device(api, validation=False)
    yield made
    made.close()


def silent(made):
    assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)


def create_with(made, api, operation, callbacks=None):
    """The pipelines vkCreateRayTracingPipelinesKHR makes of ``trace.rgen``, ``trace.rmiss`` and
    ``trace.rchit`` under the deferred ``operation`` (null for none), through ``callbacks``."""
    _, layout = ray_layout(made)
    stages = [made.stage('trace.rgen', api.VK_SHADER_STAGE_RAYGEN_BIT_KHR),
              made.stage('trace.rmiss', api.VK_SHADER_STAGE_MISS_BIT_KHR),
              made.stage('trace.rchit', api.VK_SHADER_STAGE_CLOSEST_HIT_BIT_KHR)]
    unused = api.VK_SHADER_UNUSED_KHR

    def group(kind, general=unused, hit=unused):
        return api.VkRayTracingShaderGroupCreateInfoKHR(
            type=kind, generalShader=general, closestHitShader=hit, anyHitShader=unused, intersectionShader=unused)

    groups = [group(api.VK_RAY_TRACING_SHADER_GROUP_TYPE_GENERAL_KHR, general=0),
              group(api.VK_RAY_TRACING_SHADER_GROUP_TYPE_GENERAL_KHR, general=1),
              group(api.VK_RAY_TRACING_SHADER_GROUP_TYPE_TRIANGLES_HIT_GROUP_KHR, hit=2)]
    return api.vkCreateRayTracingPipelinesKHR(made.handle, operation, 0, 1, [api.VkRayTracingPipelineCreateInfoKHR(
        pStages=stages, pGroups=groups, maxPipelineRayRecursionDepth=1, layout=layout)], callbacks)


class TestGetPhysicalDeviceCooperativeMatrixPropertiesKHR:
    def test_each_listed_shape_has_sizes_and_types_and_a_scope(self, api):
        """The device lists the matrix shapes it multiplies: every size is positive, each of
        the four types and the scope is a named value, and asking again lists the same shapes."""
        made = Device(api, extensions=('VK_KHR_cooperative_matrix',))
        try:
            shapes = api.vkGetPhysicalDeviceCooperativeMatrixPropertiesKHR(made.physical)
            assert shapes
            components = {int(getattr(vk, name)) for name in dir(vk) if name.startswith('VK_COMPONENT_TYPE_')}
            scopes = {int(getattr(vk, name)) for name in dir(vk) if name.startswith('VK_SCOPE_')}
            for shape in shapes:
                assert isinstance(shape, api.VkCooperativeMatrixPropertiesKHR)
                assert shape.MSize > 0 and shape.NSize > 0 and shape.KSize > 0
                for kind in (shape.AType, shape.BType, shape.CType, shape.ResultType):
                    assert kind in components
                assert shape.scope in scopes
            again = api.vkGetPhysicalDeviceCooperativeMatrixPropertiesKHR(made.physical)
            assert [(each.MSize, each.NSize, each.KSize, int(each.AType), int(each.scope)) for each in again] == [
                (each.MSize, each.NSize, each.KSize, int(each.AType), int(each.scope)) for each in shapes]
            silent(made)
        finally:
            made.close()


class TestDeferredOperationKHR:
    def test_a_pipeline_made_under_a_deferred_operation_has_its_groups_once_the_operation_is_joined(self, device, api):
        """vkCreateDeferredOperationKHR makes an operation that vkCreateRayTracingPipelinesKHR
        runs a pipeline creation under.  vkGetDeferredOperationMaxConcurrencyKHR says how many
        threads can join it, vkDeferredOperationJoinKHR joins until it answers VK_SUCCESS,
        vkGetDeferredOperationResultKHR answers the result of the creation, and the pipeline
        then hands out the handles of its three groups."""
        operation = api.vkCreateDeferredOperationKHR(device.handle)
        try:
            assert isinstance(operation, api.VkDeferredOperationKHR)
            assert operation != 0
            [pipeline] = create_with(device, api, operation)
            device.own(api.vkDestroyPipeline, pipeline)
            assert api.vkGetDeferredOperationMaxConcurrencyKHR(device.handle, operation) >= 0
            for _ in range(1000):
                joined = api.vkDeferredOperationJoinKHR(device.handle, operation)
                if joined != api.VK_THREAD_IDLE_KHR:
                    break
            assert joined == api.VK_SUCCESS
            assert api.vkGetDeferredOperationResultKHR(device.handle, operation) == api.VK_SUCCESS
            size = api.VkPhysicalDeviceRayTracingPipelinePropertiesKHR()
            api.vkGetPhysicalDeviceProperties2(device.physical, api.VkPhysicalDeviceProperties2(pNext=size))
            handles = api.vkGetRayTracingShaderGroupHandlesKHR(
                device.handle, pipeline, 0, 3, 3 * size.shaderGroupHandleSize)
            assert len(handles) == 3 * size.shaderGroupHandleSize
            assert any(handles)
        finally:
            api.vkDestroyDeferredOperationKHR(device.handle, operation)
        silent(device)

    def test_two_operations_are_distinct_and_each_runs_its_own_pipeline(self, device, api):
        """Two operations made on one device are distinct handles; a pipeline is made under each,
        and each joins to VK_SUCCESS on its own."""
        first = api.vkCreateDeferredOperationKHR(device.handle)
        second = api.vkCreateDeferredOperationKHR(device.handle)
        try:
            assert first != second
            for operation in (first, second):
                [pipeline] = create_with(device, api, operation)
                device.own(api.vkDestroyPipeline, pipeline)
                assert api.vkDeferredOperationJoinKHR(device.handle, operation) in (
                    api.VK_SUCCESS, api.VK_THREAD_IDLE_KHR, api.VK_THREAD_DONE_KHR)
                assert api.vkGetDeferredOperationResultKHR(device.handle, operation) == api.VK_SUCCESS
        finally:
            api.vkDestroyDeferredOperationKHR(device.handle, first)
            api.vkDestroyDeferredOperationKHR(device.handle, second)
        silent(device)

    def test_an_operation_made_and_destroyed_through_callbacks_gives_back_what_it_took(self, device, api):
        """An operation made through allocation callbacks takes memory from them for as long as it
        lives, and destroying it through the same callbacks returns every block."""
        heap = Heap(api)
        operation = api.vkCreateDeferredOperationKHR(device.handle, heap.callbacks)
        assert heap.allocated, 'the driver did not call pfnAllocation'
        assert api.vkGetDeferredOperationResultKHR(device.handle, operation) in (api.VK_SUCCESS, api.VK_NOT_READY)
        api.vkDestroyDeferredOperationKHR(device.handle, operation, heap.callbacks)
        assert not heap.blocks, '%d blocks were never returned' % len(heap.blocks)
        silent(device)

