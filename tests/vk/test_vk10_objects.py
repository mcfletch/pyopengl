"""The objects of Vulkan 1.0, each made, used and destroyed on a device."""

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


class TestEvents:
    def test_the_host_sets_and_resets_an_event(self, device, api):
        event = api.vkCreateEvent(device.handle, api.VkEventCreateInfo())
        try:
            assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_RESET
            api.vkSetEvent(device.handle, event)
            assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_SET
            api.vkResetEvent(device.handle, event)
            assert api.vkGetEventStatus(device.handle, event) == api.VK_EVENT_RESET
        finally:
            api.vkDestroyEvent(device.handle, event)
