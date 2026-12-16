"""The physical-device property queries of Vulkan 1.1/1.2, read back through PyOpenGL.

Each test cross-checks a 2 variant against its 1.0 predecessor or against a
caller-made struct, so a struct PyOpenGL passed as zeros, or filled with the
wrong fields, fails on a value rather than on a handle.
"""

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


def test_format_properties_2_reports_the_same_features_as_format_properties(device, api):
    """The 2 query fills the same three feature sets the 1.0 query reports."""
    format = api.VK_FORMAT_R8G8B8A8_UNORM
    expected = api.vkGetPhysicalDeviceFormatProperties(device.physical, format)
    given = api.VkFormatProperties2()
    returned = api.vkGetPhysicalDeviceFormatProperties2(device.physical, format)
    filled = api.vkGetPhysicalDeviceFormatProperties2(device.physical, format, given)
    assert returned.formatProperties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_SAMPLED_IMAGE_BIT
    assert returned.formatProperties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_TRANSFER_SRC_BIT
    assert returned.formatProperties.optimalTilingFeatures & api.VK_FORMAT_FEATURE_TRANSFER_DST_BIT
    assert returned.formatProperties.optimalTilingFeatures == expected.optimalTilingFeatures
    assert returned.formatProperties.linearTilingFeatures == expected.linearTilingFeatures
    assert returned.formatProperties.bufferFeatures == expected.bufferFeatures
    assert filled.formatProperties.optimalTilingFeatures == returned.formatProperties.optimalTilingFeatures
    assert given.formatProperties.optimalTilingFeatures == returned.formatProperties.optimalTilingFeatures
    assert given.formatProperties.bufferFeatures == returned.formatProperties.bufferFeatures


def test_image_format_properties_2_reports_the_limits_of_a_query(device, api):
    """A colour format queried as it is used reports real extents, mips and sizes."""
    def query(tiling):
        info = api.VkPhysicalDeviceImageFormatInfo2(
            format=api.VK_FORMAT_R8G8B8A8_UNORM, type=api.VK_IMAGE_TYPE_2D, tiling=tiling,
            usage=api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT | api.VK_IMAGE_USAGE_TRANSFER_DST_BIT
            | api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_COLOR_ATTACHMENT_BIT,
        )
        given = api.VkImageFormatProperties2()
        returned = api.vkGetPhysicalDeviceImageFormatProperties2(device.physical, info)
        filled = api.vkGetPhysicalDeviceImageFormatProperties2(device.physical, info, given)
        assert returned.imageFormatProperties.maxExtent.width > 0
        assert returned.imageFormatProperties.maxExtent.height > 0
        assert returned.imageFormatProperties.maxExtent.depth == 1
        assert returned.imageFormatProperties.maxMipLevels >= 1
        assert returned.imageFormatProperties.sampleCounts & api.VK_SAMPLE_COUNT_1_BIT
        assert returned.imageFormatProperties.maxResourceSize > 0
        assert filled.imageFormatProperties.maxExtent.width == returned.imageFormatProperties.maxExtent.width
        assert given.imageFormatProperties.maxResourceSize == returned.imageFormatProperties.maxResourceSize

    query(api.VK_IMAGE_TILING_OPTIMAL)
    query(api.VK_IMAGE_TILING_LINEAR)


def test_memory_properties_2_agrees_with_memory_properties(device, api):
    """The 2 query reports the same type and heap counts and flags as the 1.0 query."""
    one = api.vkGetPhysicalDeviceMemoryProperties(device.physical)
    given = api.VkPhysicalDeviceMemoryProperties2()
    two = api.vkGetPhysicalDeviceMemoryProperties2(device.physical)
    filled = api.vkGetPhysicalDeviceMemoryProperties2(device.physical, given)
    assert two.memoryProperties.memoryTypeCount == one.memoryTypeCount
    assert two.memoryProperties.memoryHeapCount == one.memoryHeapCount
    assert one.memoryTypeCount > 0
    assert one.memoryHeapCount > 0
    assert all(two.memoryProperties.memoryTypes[i].propertyFlags == one.memoryTypes[i].propertyFlags
               and two.memoryProperties.memoryTypes[i].heapIndex == one.memoryTypes[i].heapIndex
               for i in range(one.memoryTypeCount))
    assert all(two.memoryProperties.memoryHeaps[i].size > 0 for i in range(one.memoryHeapCount))
    assert filled.memoryProperties.memoryTypeCount == two.memoryProperties.memoryTypeCount
    assert given.memoryProperties.memoryHeapCount == two.memoryProperties.memoryHeapCount


def test_queue_family_properties_2_agrees_with_queue_family_properties(device, api):
    """One entry per family, carrying the flags the device creation relied on."""
    one = api.vkGetPhysicalDeviceQueueFamilyProperties(device.physical)
    two = api.vkGetPhysicalDeviceQueueFamilyProperties2(device.physical)
    assert len(two) == len(one)
    assert len(two) >= 1
    for a, b in zip(one, two):
        assert b.queueFamilyProperties.queueFlags == a.queueFlags
        assert b.queueFamilyProperties.queueCount == a.queueCount
        assert b.queueFamilyProperties.timestampValidBits == a.timestampValidBits
        assert b.queueFamilyProperties.minImageTransferGranularity.width == a.minImageTransferGranularity.width
    family = two[device.family].queueFamilyProperties
    assert family.queueFlags & api.VK_QUEUE_GRAPHICS_BIT
    assert family.queueFlags & api.VK_QUEUE_COMPUTE_BIT
    assert family.queueCount >= 1


def test_sparse_image_format_properties_2_reports_color_aspects(device, api):
    """A colour format queried for sparse sampling reports the colour aspect and a granularity."""
    info = api.VkPhysicalDeviceSparseImageFormatInfo2(
        format=api.VK_FORMAT_R8G8B8A8_UNORM, type=api.VK_IMAGE_TYPE_2D,
        samples=api.VK_SAMPLE_COUNT_1_BIT,
        usage=api.VK_IMAGE_USAGE_SAMPLED_BIT | api.VK_IMAGE_USAGE_TRANSFER_SRC_BIT,
        tiling=api.VK_IMAGE_TILING_OPTIMAL,
    )
    props = api.vkGetPhysicalDeviceSparseImageFormatProperties2(device.physical, info)
    if not props:
        pytest.skip('the device offers no sparse image format for this combination')
    assert all(p.properties.aspectMask & api.VK_IMAGE_ASPECT_COLOR_BIT for p in props)
    assert all(p.properties.imageGranularity.width > 0 for p in props)
    assert all(p.properties.imageGranularity.height > 0 for p in props)
    assert all(p.properties.imageGranularity.depth > 0 for p in props)