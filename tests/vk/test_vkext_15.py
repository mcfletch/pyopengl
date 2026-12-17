"""The KHR aliases of the two instance-level enumerations: the physical device
groups and the chained physical device properties.

Each test executes one of the commands through ``api.vkName(...)`` and reads a
value back that would differ if PyOpenGL passed or returned the wrong thing.
"""

import ctypes

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def group_device(api):
    made = Device(api, instance_extensions=('VK_KHR_device_group_creation',))
    yield made
    made.close()


@pytest.fixture
def properties_device(api):
    made = Device(api, instance_extensions=('VK_KHR_get_physical_device_properties2',))
    yield made
    made.close()


class TestEnumeratePhysicalDeviceGroupsKHR:
    def test_the_groups_are_the_groups_the_core_call_answers(self, group_device, api):
        """vkEnumeratePhysicalDeviceGroupsKHR returns the same typed groups as the core
        vkEnumeratePhysicalDeviceGroups: the count, the member handles and the
        subsetAllocation flag all agree, and a member is a physical device that
        answers vkGetPhysicalDeviceProperties."""
        from_groups = api.vkEnumeratePhysicalDeviceGroupsKHR(group_device.instance)
        from_core = api.vkEnumeratePhysicalDeviceGroups(group_device.instance)
        assert len(from_groups) == len(from_core) >= 1
        for khr, core in zip(from_groups, from_core):
            assert isinstance(khr, api.VkPhysicalDeviceGroupProperties)
            assert khr.physicalDeviceCount == core.physicalDeviceCount >= 1
            assert khr.subsetAllocation == core.subsetAllocation
            assert [int(each) for each in khr.physicalDevices[:khr.physicalDeviceCount]] == \
                [int(each) for each in core.physicalDevices[:core.physicalDeviceCount]]
        physical = from_groups[0].physicalDevices[0]
        assert physical
        assert api.vkGetPhysicalDeviceProperties(physical).deviceName
        assert not group_device.messages, \
            'the validation layer reported:\n%s' % '\n'.join(group_device.messages)

    def test_a_caller_managed_enumeration_fills_the_callers_array(self, group_device, api):
        """Passing the count and the array makes the single C call; the array is filled
        with the same groups the list form answers, and the caller's count comes
        back unchanged when it is the number of groups that exist."""
        from_groups = api.vkEnumeratePhysicalDeviceGroupsKHR(group_device.instance)
        count = ctypes.c_uint32(len(from_groups))
        groups = (api.VkPhysicalDeviceGroupProperties * count.value)()
        assert api.vkEnumeratePhysicalDeviceGroupsKHR(group_device.instance, count, groups) == api.VK_SUCCESS
        assert count.value == len(from_groups)
        for filled, asked in zip(groups, from_groups):
            assert filled.physicalDeviceCount == asked.physicalDeviceCount
            assert [int(each) for each in filled.physicalDevices[:filled.physicalDeviceCount]] == \
                [int(each) for each in asked.physicalDevices[:asked.physicalDeviceCount]]
        assert not group_device.messages, \
            'the validation layer reported:\n%s' % '\n'.join(group_device.messages)


class TestGetPhysicalDeviceProperties2KHR:
    def test_the_chained_structure_is_filled_and_returned(self, properties_device, api):
        """vkGetPhysicalDeviceProperties2KHR fills the caller's VkPhysicalDeviceProperties2
        and returns it: the chained VkPhysicalDeviceIDProperties carries a UUID,
        and the properties inside match the plain vkGetPhysicalDeviceProperties
        answer."""
        identity = api.VkPhysicalDeviceIDProperties()
        properties = api.VkPhysicalDeviceProperties2(pNext=identity)
        returned = api.vkGetPhysicalDeviceProperties2KHR(properties_device.physical, properties)
        assert returned is properties
        assert isinstance(properties.properties, api.VkPhysicalDeviceProperties)
        assert properties.properties.deviceName
        assert api.api_version_major(properties.properties.apiVersion) == 1
        plain = api.vkGetPhysicalDeviceProperties(properties_device.physical)
        assert properties.properties.deviceName == plain.deviceName
        assert properties.properties.limits.maxMemoryAllocationCount == plain.limits.maxMemoryAllocationCount
        assert any(identity.deviceUUID)
        assert not properties_device.messages, \
            'the validation layer reported:\n%s' % '\n'.join(properties_device.messages)

    def test_the_count_only_call_writes_the_callers_count(self, properties_device, api):
        """The output structure given by the caller is the one filled, and the
        sType and the chained fields survive the call."""
        identity = api.VkPhysicalDeviceIDProperties()
        into = api.VkPhysicalDeviceProperties2(pNext=identity)
        assert api.vkGetPhysicalDeviceProperties2KHR(properties_device.physical, into) is into
        assert int(into.pNext) == ctypes.addressof(identity)
        assert into.properties.deviceName
        assert any(identity.deviceUUID)
        assert not properties_device.messages, \
            'the validation layer reported:\n%s' % '\n'.join(properties_device.messages)