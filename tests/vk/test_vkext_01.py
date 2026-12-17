"""The extension commands of the buffer device address, calibrated timestamp,
swapchain maintenance and memory requirements families."""

import ctypes
import time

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


class TestGetBufferDeviceAddressEXT:
    def test_the_extension_names_an_address_per_buffer_and_the_same_one_twice(self, api):
        """VK_EXT_buffer_device_address, with its own feature structure in place of the
        Vulkan 1.2 one (the two may not be enabled together): a buffer has an address, the
        same on a second query, and another buffer has another."""
        made = Device(api, extensions=('VK_EXT_buffer_device_address',),
                      vulkan12={'bufferDeviceAddress': False},
                      features=api.VkPhysicalDeviceBufferDeviceAddressFeaturesEXT(bufferDeviceAddress=True))
        try:
            usage = api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT | api.VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT
            buffer, _ = made.buffer(256, usage)
            other, _ = made.buffer(256, usage)
            address = api.vkGetBufferDeviceAddressEXT(made.handle, api.VkBufferDeviceAddressInfo(buffer=buffer))
            assert address != 0
            again = api.vkGetBufferDeviceAddressEXT(made.handle, api.VkBufferDeviceAddressInfo(buffer=buffer))
            assert again == address
            assert api.vkGetBufferDeviceAddressEXT(
                made.handle, api.VkBufferDeviceAddressInfo(buffer=other)) != address
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestGetBufferDeviceAddressKHR:
    def test_the_khr_alias_answers_the_address_the_core_command_answers(self, api):
        """VK_KHR_buffer_device_address: the same command under the KHR name; the address
        is the one the core command names, stable, and per buffer."""
        made = Device(api, extensions=('VK_KHR_buffer_device_address',))
        try:
            buffer, _ = made.buffer(256, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, device_address=True)
            other, _ = made.buffer(256, api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT, device_address=True)
            address = api.vkGetBufferDeviceAddressKHR(made.handle, api.VkBufferDeviceAddressInfo(buffer=buffer))
            assert address == made.address(buffer)
            assert address != 0
            again = api.vkGetBufferDeviceAddressKHR(made.handle, api.VkBufferDeviceAddressInfo(buffer=buffer))
            assert again == address
            assert api.vkGetBufferDeviceAddressKHR(
                made.handle, api.VkBufferDeviceAddressInfo(buffer=other)) != address
        finally:
            made.close()


class TestGetPhysicalDeviceCalibrateableTimeDomainsEXT:
    def test_the_list_names_the_domains_the_device_can_calibrate(self, api):
        """VK_EXT_calibrated_timestamps: the device lists its calibrateable time domains,
        the same list twice, and the list is not empty."""
        made = Device(api, extensions=('VK_EXT_calibrated_timestamps',))
        try:
            domains = api.vkGetPhysicalDeviceCalibrateableTimeDomainsEXT(made.physical)
            assert isinstance(domains, list)
            assert domains, 'no time domain is calibrateable'
            assert api.VK_TIME_DOMAIN_DEVICE_EXT in [int(d) for d in domains]
            again = api.vkGetPhysicalDeviceCalibrateableTimeDomainsEXT(made.physical)
            assert [int(d) for d in again] == [int(d) for d in domains]
        finally:
            made.close()


class TestGetCalibratedTimestampsEXT:
    def test_each_timestamp_comes_back_in_the_domain_it_was_asked_for(self, api):
        """Two infos, two timestamps, in the order of the infos: the one of the monotonic
        domain reads near the host's own monotonic clock, and neither domain runs backwards."""
        made = Device(api, extensions=('VK_EXT_calibrated_timestamps',))
        try:
            domains = [int(d) for d in api.vkGetPhysicalDeviceCalibrateableTimeDomainsEXT(made.physical)]
            infos = [api.VkCalibratedTimestampInfoKHR(timeDomain=api.VK_TIME_DOMAIN_DEVICE_EXT)]
            if api.VK_TIME_DOMAIN_CLOCK_MONOTONIC_EXT in domains:
                infos.append(api.VkCalibratedTimestampInfoKHR(
                    timeDomain=api.VK_TIME_DOMAIN_CLOCK_MONOTONIC_EXT))
            before = time.monotonic_ns()
            timestamps, deviation = api.vkGetCalibratedTimestampsEXT(made.handle, len(infos), infos)
            after = time.monotonic_ns()
            assert len(timestamps) == len(infos)
            assert isinstance(deviation, int) and deviation >= 0
            # The entry of the monotonic domain reads near the host clock that measures it.
            if len(infos) == 2:
                margin = 60 * 10 ** 9
                assert before - margin <= timestamps[1] <= after + margin
            later, _ = api.vkGetCalibratedTimestampsEXT(made.handle, len(infos), infos)
            assert len(later) == len(infos)
            # No domain's clock runs backwards.
            assert later[0] >= timestamps[0]
            if len(infos) == 2:
                assert later[1] >= timestamps[1]
        finally:
            made.close()


class TestReleaseSwapchainImagesEXT:
    def test_the_command_resolves_on_a_device_with_the_extension(self, api):
        """The command is looked up on the device that enabled VK_EXT_swapchain_maintenance1.
        It is not called: on the headless swapchain, the only one this suite can make, the Mesa
        drivers (llvmpipe and RADV) jump through a null pointer inside the call."""
        made = Device(api, instance_extensions=('VK_EXT_headless_surface', 'VK_KHR_surface',
                                                'VK_EXT_surface_maintenance1'),
                      extensions=('VK_KHR_swapchain', 'VK_EXT_swapchain_maintenance1'))
        try:
            assert api.vkReleaseSwapchainImagesEXT.available(made.handle)
        finally:
            made.close()


class TestGetBufferMemoryRequirements2KHR:
    def test_the_khr_command_answers_what_the_core_command_answers(self, api):
        """VK_KHR_get_memory_requirements2: the size, alignment and memory types the KHR
        command names are the ones the core command names, and they hold the buffer's bytes."""
        made = Device(api, extensions=('VK_KHR_get_memory_requirements2',))
        try:
            buffer = api.vkCreateBuffer(made.handle, api.VkBufferCreateInfo(
                size=4096, usage=api.VK_BUFFER_USAGE_TRANSFER_SRC_BIT))
            made.own(api.vkDestroyBuffer, buffer)
            core = api.vkGetBufferMemoryRequirements2(
                made.handle, api.VkBufferMemoryRequirementsInfo2(buffer=buffer))
            khr = api.vkGetBufferMemoryRequirements2KHR(
                made.handle, api.VkBufferMemoryRequirementsInfo2(buffer=buffer))
            assert khr.memoryRequirements.size == core.memoryRequirements.size
            assert khr.memoryRequirements.alignment == core.memoryRequirements.alignment
            assert khr.memoryRequirements.memoryTypeBits == core.memoryRequirements.memoryTypeBits
            # The requirements the KHR command names are enough to hold the buffer's bytes.
            memory = made.allocate(khr.memoryRequirements, api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT
                                  | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT)
            api.vkBindBufferMemory(made.handle, buffer, memory, 0)
            pattern = bytes(bytearray(range(256))) * 16
            made.write(memory, pattern)
            assert made.read(memory, len(pattern)) == pattern
        finally:
            made.close()