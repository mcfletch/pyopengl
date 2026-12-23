"""A Vulkan program as a user writes it, to be checked against the stubs.

``tests/vk/test_vk_stubs.py`` runs a type checker over this file and expects no
errors.  It is never run: ``assert_type`` states what the checker infers.
"""

from __future__ import annotations

import ctypes
from typing_extensions import assert_type

from OpenGL import vk
from OpenGL.raw.vk._types import VkBuffer, VkInstance, VkMemoryRequirements, VkPhysicalDevice, VkQueue
from OpenGL.vk.KHR.swapchain import vkCreateSwapchainKHR, vkInitSwapchainKHR

instance = vk.vkCreateInstance(
    vk.VkInstanceCreateInfo(
        pApplicationInfo=vk.VkApplicationInfo(apiVersion=vk.VK_API_VERSION_1_3, pApplicationName='program'),
        ppEnabledExtensionNames=['VK_KHR_surface'],
    )
)
assert_type(instance, VkInstance)

physical_devices = vk.vkEnumeratePhysicalDevices(instance)
assert_type(physical_devices, list[VkPhysicalDevice])
properties = vk.vkGetPhysicalDeviceProperties(physical_devices[0])
assert_type(properties.deviceName, bytes)
assert_type(properties.limits.maxImageDimension2D, int)

device = vk.vkCreateDevice(
    physical_devices[0],
    vk.VkDeviceCreateInfo(
        pQueueCreateInfos=[vk.VkDeviceQueueCreateInfo(queueFamilyIndex=0, pQueuePriorities=[1.0])]
    ),
)
usage = vk.VK_BUFFER_USAGE_TRANSFER_DST_BIT | vk.VK_BUFFER_USAGE_TRANSFER_SRC_BIT
buffer = vk.vkCreateBuffer(device, vk.VkBufferCreateInfo(size=4, usage=usage))
assert_type(buffer, VkBuffer)
requirements = vk.vkGetBufferMemoryRequirements(device, buffer)
assert_type(requirements, VkMemoryRequirements)
memory = vk.vkAllocateMemory(
    device, vk.VkMemoryAllocateInfo(allocationSize=requirements.size, memoryTypeIndex=0)
)
vk.vkBindBufferMemory(device, buffer, memory, 0)
vk.vkDestroyBuffer(device, buffer)
vk.vkDestroyBuffer(device, 0, None)

queue = vk.vkGetDeviceQueue(device, 0, 0)
assert_type(queue, VkQueue)
assert_type(vk.vkQueueSubmit(queue, 1, [vk.VkSubmitInfo()], vk.VK_NULL_HANDLE), int)
assert_type(vk.vkAcquireNextImageKHR(device, 0, 1, 0, 0), tuple[int, int])

try:
    vk.vkDeviceWaitIdle(device)
except vk.VkErrorDeviceLost as error:
    assert_type(error.result, int)

vk.chain(vk.VkPhysicalDeviceFeatures2(), vk.VkPhysicalDeviceVulkan12Features())
assert_type(vk.VK_SUCCESS, vk.VkConstant)
assert_type(vk.VK_KHR_SWAPCHAIN_EXTENSION_NAME, str)
counted = ctypes.c_uint32(3)
assert_type(vkInitSwapchainKHR(physical_devices[0]), bool)
assert vkCreateSwapchainKHR is vk.vkCreateSwapchainKHR
assert_type(vk.vkCreateBuffer.available(device), bool)
assert_type(vk.vkCreateBuffer.address(), int)
assert_type(vk.vkCreateBuffer.__name__, str)
vk.vkCmdPipelineBarrier(
    0, vk.VK_PIPELINE_STAGE_TRANSFER_BIT, vk.VK_PIPELINE_STAGE_TRANSFER_BIT, 0, 0, None, 0, None, 0, None
)
