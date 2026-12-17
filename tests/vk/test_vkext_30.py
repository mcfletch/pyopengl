"""VK_KHR_calibrated_timestamps, and the host commands of VK_KHR_acceleration_structure that
no driver in this container supports."""

import time

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device
from vkrt import ray_tracing_device

#: The slack, in nanoseconds, the monotonic timestamp is allowed beyond the host clock readings around it.
MARGIN = 5 * 10 ** 6


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


class TestCalibratedTimestampsKHR:
    def test_the_list_names_the_domains_the_device_can_calibrate(self, api):
        """vkGetPhysicalDeviceCalibrateableTimeDomainsKHR lists the device domain, the same
        list twice."""
        made = Device(api, extensions=('VK_KHR_calibrated_timestamps',))
        try:
            domains = api.vkGetPhysicalDeviceCalibrateableTimeDomainsKHR(made.physical)
            assert api.VK_TIME_DOMAIN_DEVICE_KHR in [int(d) for d in domains]
            again = api.vkGetPhysicalDeviceCalibrateableTimeDomainsKHR(made.physical)
            assert [int(d) for d in again] == [int(d) for d in domains]
        finally:
            made.close()

    def test_each_timestamp_comes_back_in_the_domain_it_was_asked_for(self, api):
        """vkGetCalibratedTimestampsKHR answers one timestamp per info, in order: the one of
        the monotonic domain falls between the host clock read before and after the call, and
        neither domain runs backwards."""
        made = Device(api, extensions=('VK_KHR_calibrated_timestamps',))
        try:
            domains = [int(d) for d in api.vkGetPhysicalDeviceCalibrateableTimeDomainsKHR(made.physical)]
            if api.VK_TIME_DOMAIN_CLOCK_MONOTONIC_KHR not in domains:
                pytest.skip('the device does not calibrate the monotonic clock')
            infos = [api.VkCalibratedTimestampInfoKHR(timeDomain=domain)
                     for domain in (api.VK_TIME_DOMAIN_DEVICE_KHR, api.VK_TIME_DOMAIN_CLOCK_MONOTONIC_KHR)]
            before = time.monotonic_ns()
            timestamps, deviation = api.vkGetCalibratedTimestampsKHR(made.handle, 2, infos)
            after = time.monotonic_ns()
            assert len(timestamps) == 2
            assert before - MARGIN - deviation <= timestamps[1] <= after + MARGIN + deviation
            later, _ = api.vkGetCalibratedTimestampsKHR(made.handle, 2, infos)
            assert later[0] >= timestamps[0]
            assert later[1] >= timestamps[1]
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestAccelerationStructureHostCommands:
    def test_the_commands_the_drivers_here_cannot_run_resolve(self, api):
        """The commands that work on the host (vkBuildAccelerationStructuresKHR,
        vkCopyAccelerationStructureKHR, vkCopyAccelerationStructureToMemoryKHR,
        vkCopyMemoryToAccelerationStructureKHR, vkWriteAccelerationStructuresPropertiesKHR) resolve
        on a device that enabled the extension, and so does vkCmdBuildAccelerationStructuresIndirectKHR.
        They are not called: the drivers of this suite report accelerationStructureHostCommands and
        accelerationStructureIndirectBuild as false, and a call without the feature is invalid."""
        made = ray_tracing_device(api)
        try:
            for name in ('vkBuildAccelerationStructuresKHR', 'vkCopyAccelerationStructureKHR',
                         'vkCopyAccelerationStructureToMemoryKHR', 'vkCopyMemoryToAccelerationStructureKHR',
                         'vkWriteAccelerationStructuresPropertiesKHR',
                         'vkCmdBuildAccelerationStructuresIndirectKHR'):
                assert getattr(api, name).available(made.handle), name
        finally:
            made.close()
