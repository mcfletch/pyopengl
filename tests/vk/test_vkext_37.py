"""Ray tracing pipeline commands beyond the first trace: an indirect trace, the stack size of
a pipeline, the handles that replay a captured pipeline, and the statistics of a pipeline's
executables."""


import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device
from vkrt import ray_layout, ray_pipeline, ray_tracing_device, scene, trace_pixels


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = ray_tracing_device(api)
    yield made
    made.close()


def silent(made):
    assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)


class TestTraceRaysIndirectKHR:
    def test_the_dimensions_read_from_a_buffer_draw_what_the_direct_trace_draws(self, api):
        """vkCmdTraceRaysIndirectKHR takes the width, height and depth from a buffer in device
        memory, and the image is the one vkCmdTraceRaysKHR makes from the same numbers."""
        made = ray_tracing_device(api, pipeline_features={'rayTracingPipelineTraceRaysIndirect': True})
        try:
            structure = scene(made)
            direct = trace_pixels(made, structure)
            assert trace_pixels(made, structure, indirect=True) == direct
            assert any(direct[1::4]), 'the triangle drew nothing'
            silent(made)
        finally:
            made.close()


class TestRayTracingPipelineStackSize:
    def test_the_stack_size_set_from_the_groups_leaves_the_trace_unchanged(self, device, api):
        """vkGetRayTracingShaderGroupStackSizeKHR gives the stack each shader of the groups needs;
        vkCmdSetRayTracingPipelineStackSizeKHR sets the sum the specification asks for on a
        pipeline made with that state dynamic, and the trace draws what it draws without it."""
        structure = scene(device)
        expected = trace_pixels(device, structure)
        sizes = {}

        def setup(command_buffer, pipeline):
            general = api.VK_SHADER_GROUP_SHADER_GENERAL_KHR
            raygen = api.vkGetRayTracingShaderGroupStackSizeKHR(device.handle, pipeline, 0, general)
            miss = api.vkGetRayTracingShaderGroupStackSizeKHR(device.handle, pipeline, 1, general)
            closest = api.vkGetRayTracingShaderGroupStackSizeKHR(
                device.handle, pipeline, 2, api.VK_SHADER_GROUP_SHADER_CLOSEST_HIT_KHR)
            sizes.update(raygen=raygen, miss=miss, closest=closest)
            # One level of recursion: the raygen stack, then the larger of the closest hit and miss stacks.
            api.vkCmdSetRayTracingPipelineStackSizeKHR(command_buffer, raygen + max(miss, closest))

        pixels = trace_pixels(
            device, structure, dynamic_states=[api.VK_DYNAMIC_STATE_RAY_TRACING_PIPELINE_STACK_SIZE_KHR],
            setup=setup)
        assert pixels == expected
        assert all(isinstance(size, int) for size in sizes.values())
        silent(device)


class TestRayTracingCaptureReplayShaderGroupHandlesKHR:
    def test_a_pipeline_replayed_from_the_handles_has_the_groups_of_the_original(self, api):
        """A pipeline made for capture and replay hands out, through
        vkGetRayTracingCaptureReplayShaderGroupHandlesKHR, one replay handle per group, in the
        size the device properties give.  A second pipeline made from them with the replay flag
        has the shader group handles of the first."""
        try:
            made = ray_tracing_device(
                api, pipeline_features={'rayTracingPipelineShaderGroupHandleCaptureReplay': True})
        except api.VkErrorFeatureNotPresent:
            pytest.skip('the device cannot capture and replay shader group handles')
        try:
            _, layout = ray_layout(made)
            capture = api.VK_PIPELINE_CREATE_RAY_TRACING_SHADER_GROUP_HANDLE_CAPTURE_REPLAY_BIT_KHR
            original = ray_pipeline(made, layout, flags=capture, own=False)
            properties = api.VkPhysicalDeviceRayTracingPipelinePropertiesKHR()
            api.vkGetPhysicalDeviceProperties2(made.physical, api.VkPhysicalDeviceProperties2(pNext=properties))
            size = properties.shaderGroupHandleCaptureReplaySize
            captured = api.vkGetRayTracingCaptureReplayShaderGroupHandlesKHR(made.handle, original, 0, 3, 3 * size)
            assert len(captured) == 3 * size
            if size > 1:
                assert any(captured), 'no group captured anything'
            handle_size = properties.shaderGroupHandleSize
            handles = api.vkGetRayTracingShaderGroupHandlesKHR(made.handle, original, 0, 3, 3 * handle_size)
            # The replay takes the addresses of the original, so the original goes first.
            api.vkDestroyPipeline(made.handle, original)
            replayed = ray_pipeline(made, layout, flags=capture, replay=captured)
            assert api.vkGetRayTracingShaderGroupHandlesKHR(made.handle, replayed, 0, 3, 3 * handle_size) == handles
            silent(made)
        finally:
            made.close()


class TestTraceRaysIndirect2KHR:
    def test_the_binding_tables_and_dimensions_read_from_a_buffer_draw_what_the_direct_trace_draws(self, api):
        """vkCmdTraceRaysIndirect2KHR takes the binding tables as well as the dimensions from
        a buffer in device memory, and the image is the one vkCmdTraceRaysKHR makes.  It runs on
        a device that offers VK_KHR_ray_tracing_maintenance1 and its indirect trace feature."""
        maintenance = api.VkPhysicalDeviceRayTracingMaintenance1FeaturesKHR(
            rayTracingMaintenance1=True, rayTracingPipelineTraceRaysIndirect2=True)
        try:
            made = Device(api, ('VK_KHR_acceleration_structure', 'VK_KHR_ray_tracing_pipeline',
                                'VK_KHR_deferred_host_operations', 'VK_KHR_ray_tracing_maintenance1'),
                          api.VkPhysicalDeviceAccelerationStructureFeaturesKHR(
                              accelerationStructure=True,
                              pNext=api.VkPhysicalDeviceRayTracingPipelineFeaturesKHR(
                                  rayTracingPipeline=True, pNext=maintenance)))
        except api.VkErrorFeatureNotPresent:
            pytest.skip('the device has no vkCmdTraceRaysIndirect2KHR')
        try:
            structure = scene(made)
            direct = trace_pixels(made, structure)
            assert trace_pixels(made, structure, indirect=2) == direct
            assert any(direct[1::4]), 'the triangle drew nothing'
            silent(made)
        finally:
            made.close()


class TestPipelineExecutableStatisticsKHR:
    def test_a_compute_pipeline_made_for_statistics_reports_them(self, api):
        """A compute pipeline made with VK_PIPELINE_CREATE_CAPTURE_STATISTICS_BIT_KHR lists
        its executables through vkGetPipelineExecutablePropertiesKHR, and
        vkGetPipelineExecutableStatisticsKHR gives each of them statistics with names and values."""
        features = api.VkPhysicalDevicePipelineExecutablePropertiesFeaturesKHR(pipelineExecutableInfo=True)
        made = Device(api, extensions=('VK_KHR_pipeline_executable_properties',), features=features)
        try:
            set_layout = made.own(api.vkDestroyDescriptorSetLayout, api.vkCreateDescriptorSetLayout(
                made.handle, api.VkDescriptorSetLayoutCreateInfo(pBindings=[
                    api.VkDescriptorSetLayoutBinding(
                        binding=0, descriptorType=api.VK_DESCRIPTOR_TYPE_STORAGE_BUFFER, descriptorCount=1,
                        stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT)])))
            layout = made.own(api.vkDestroyPipelineLayout, api.vkCreatePipelineLayout(
                made.handle, api.VkPipelineLayoutCreateInfo(
                    pSetLayouts=[set_layout], pPushConstantRanges=[
                        api.VkPushConstantRange(stageFlags=api.VK_SHADER_STAGE_COMPUTE_BIT, offset=0, size=8)])))
            [pipeline] = api.vkCreateComputePipelines(made.handle, 0, 1, [api.VkComputePipelineCreateInfo(
                flags=api.VK_PIPELINE_CREATE_CAPTURE_STATISTICS_BIT_KHR,
                stage=made.stage('fill.comp', api.VK_SHADER_STAGE_COMPUTE_BIT), layout=layout)])
            made.own(api.vkDestroyPipeline, pipeline)
            executables = api.vkGetPipelineExecutablePropertiesKHR(made.handle, api.VkPipelineInfoKHR(pipeline=pipeline))
            assert executables
            for index, executable in enumerate(executables):
                assert executable.stages & api.VK_SHADER_STAGE_COMPUTE_BIT
                statistics = api.vkGetPipelineExecutableStatisticsKHR(
                    made.handle, api.VkPipelineExecutableInfoKHR(pipeline=pipeline, executableIndex=index))
                assert statistics
                assert all(bytes(entry.name).rstrip(b'\0') for entry in statistics)
            silent(made)
        finally:
            made.close()
