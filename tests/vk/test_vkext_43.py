"""The display queries of VK_KHR_display and VK_KHR_get_display_properties2, and the surface
counters of VK_EXT_display_surface_counter.

A container has no display, so the display lists are empty there and the loops over modes and
planes do not run; a machine with a display runs every command the lists lead to."""

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device

DISPLAY = ('VK_KHR_display', 'VK_KHR_surface')


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


class TestDisplayQueries:
    def test_the_core_and_the_2_forms_list_the_same_displays_and_planes(self, api):
        """The display and display plane queries of both extensions list the same number of
        entries, each display's modes are listed with a visible region and a refresh rate, and
        each plane names the displays it supports and the capabilities of its first mode."""
        made = Device(api, instance_extensions=DISPLAY + ('VK_KHR_get_display_properties2',
                                                          'VK_KHR_get_physical_device_properties2'))
        try:
            displays = api.vkGetPhysicalDeviceDisplayPropertiesKHR(made.physical)
            planes = api.vkGetPhysicalDeviceDisplayPlanePropertiesKHR(made.physical)
            displays2 = api.vkGetPhysicalDeviceDisplayProperties2KHR(made.physical)
            planes2 = api.vkGetPhysicalDeviceDisplayPlaneProperties2KHR(made.physical)
            assert len(displays2) == len(displays)
            assert len(planes2) == len(planes)
            for display, display2 in zip(displays, displays2):
                assert display2.displayProperties.display == display.display
                modes = api.vkGetDisplayModePropertiesKHR(made.physical, display.display)
                modes2 = api.vkGetDisplayModeProperties2KHR(made.physical, display.display)
                assert len(modes2) == len(modes)
                for mode in modes:
                    assert mode.parameters.visibleRegion.width > 0
                    assert mode.parameters.refreshRate > 0
            for index in range(len(planes)):
                supported = api.vkGetDisplayPlaneSupportedDisplaysKHR(made.physical, index)
                for display in supported:
                    modes = api.vkGetDisplayModePropertiesKHR(made.physical, display)
                    if modes:
                        capabilities = api.vkGetDisplayPlaneCapabilitiesKHR(made.physical, modes[0].displayMode, index)
                        capabilities2 = api.vkGetDisplayPlaneCapabilities2KHR(
                            made.physical, api.VkDisplayPlaneInfo2KHR(mode=modes[0].displayMode, planeIndex=index))
                        assert capabilities2.capabilities.supportedAlpha == capabilities.supportedAlpha
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()


class TestSurfaceCapabilities2EXT:
    def test_the_counters_form_answers_the_capabilities_of_the_core_query(self, api):
        """vkGetPhysicalDeviceSurfaceCapabilities2EXT answers the image counts and extents
        vkGetPhysicalDeviceSurfaceCapabilitiesKHR answers for a headless surface, and a
        counter mask of known bits."""
        made = Device(api, instance_extensions=('VK_EXT_headless_surface', 'VK_KHR_surface',
                                                'VK_EXT_display_surface_counter'))
        try:
            surface = api.vkCreateHeadlessSurfaceEXT(made.instance, api.VkHeadlessSurfaceCreateInfoEXT())
            try:
                core = api.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(made.physical, surface)
                counters = api.vkGetPhysicalDeviceSurfaceCapabilities2EXT(made.physical, surface)
                assert counters.minImageCount == core.minImageCount
                assert counters.maxImageCount == core.maxImageCount
                assert counters.currentExtent.width == core.currentExtent.width
                assert counters.supportedUsageFlags == core.supportedUsageFlags
                assert counters.supportedSurfaceCounters & ~api.VK_SURFACE_COUNTER_VBLANK_BIT_EXT == 0
            finally:
                api.vkDestroySurfaceKHR(made.instance, surface)
            assert not made.messages, 'the validation layer reported:\n%s' % '\n'.join(made.messages)
        finally:
            made.close()
