"""What the OpenGL.vk tests share: the implementations to run, a device, and its objects.

A device test runs once under each implementation present, in one process, by
taking its commands from :class:`Api`.  Where the Khronos validation layer is
installed the instance enables it, and a test fails on any error it reports.
Tests are skipped where there is no Vulkan loader or no device.
"""

from __future__ import annotations

import ctypes
import os
import struct
from collections.abc import Callable, Sequence
from typing import TYPE_CHECKING, Any, TypeVar

import pytest

from OpenGL import _vk, vk
from OpenGL._vk import tables
from OpenGL.vk import debug

__all__ = ['IMPLEMENTATIONS', 'Api', 'Device', 'feature_device', 'filled', 'generated_commands_device',
           'require_device', 'shader', 'silent', 'timeline_semaphore']

#: Where ``vk_coverage.py`` reads the commands a run called; unset, nothing is recorded.
CALL_LOG = os.environ.get('VK_CALL_LOG')

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'vk')


def _implementations() -> tuple[str, ...]:
    found = ['ctypes']
    try:
        _vk.load('c')
    except ImportError:
        if os.environ.get('PYOPENGL_DISPATCH', '').strip().lower() == 'c':
            raise
    else:
        found.insert(0, 'c')
    return tuple(found)


IMPLEMENTATIONS = _implementations()

_Handle = TypeVar('_Handle')


if TYPE_CHECKING:
    from OpenGL._vk.namespace import Namespace as _Namespace
else:

    class _Namespace:
        """Where a type checker finds the names of ``OpenGL.vk``; at run time ``__getattr__`` does."""


class Api(_Namespace):
    """``OpenGL.vk`` with the commands of one implementation."""

    def __init__(self, name: str) -> None:
        self.implementation_name = name
        self.module = _vk.load(name)
        self._commands = tables.data()['commands']

    def __getattr__(self, name: str) -> Any:
        if name in self._commands:
            command = self.module.command(name)
            return _recorded(name, command, CALL_LOG) if CALL_LOG else command
        return getattr(vk, name)


class _recorded:
    """``command``, writing its name to :data:`CALL_LOG` each time it returns."""

    def __init__(self, name: str, command: Any, log: str) -> None:
        self._name, self._command, self._log = name, command, log

    def __call__(self, *args: Any, **named: Any) -> Any:
        result = self._command(*args, **named)
        with open(self._log, 'a') as handle:
            handle.write(self._name + '\n')
        return result

    def __getattr__(self, attribute: str) -> Any:
        return getattr(self._command, attribute)


def require_device() -> None:
    """Skip the test where no Vulkan device can be had."""
    if not vk.loader_available():
        pytest.skip('no Vulkan loader')
    try:
        instance = vk.vkCreateInstance(vk.VkInstanceCreateInfo())
    except vk.VkError as error:
        pytest.skip('no Vulkan driver: %s' % (error,))
    try:
        if not vk.vkEnumeratePhysicalDevices(instance):
            pytest.skip('no Vulkan device')
    finally:
        vk.vkDestroyInstance(instance)


def feature_device(api: Api, **features: bool) -> Device:
    """A Vulkan 1.4 device with the named Vulkan 1.4 features, or a skip where no device has them."""
    try:
        return Device(api, version=api.VK_API_VERSION_1_4, vulkan14=features)
    except api.VkErrorFeatureNotPresent:
        pytest.skip('no device offers %s' % ', '.join(sorted(features)))


def generated_commands_device(
    api: Api, extensions: Sequence[str] = (), features: Sequence[Any] = ()
) -> Device:
    """A Vulkan 1.4 device with VK_EXT_device_generated_commands, its feature and maintenance5.

    ``extensions`` names more device extensions and ``features`` more feature structures,
    chained after the generated commands feature; a skip where no device offers them.
    """
    structures = [api.VkPhysicalDeviceDeviceGeneratedCommandsFeaturesEXT(deviceGeneratedCommands=True),
                  *features]
    try:
        return Device(api, extensions=('VK_EXT_device_generated_commands', *extensions),
                      version=api.VK_API_VERSION_1_4, vulkan14={'maintenance5': True},
                      features=api.chain(*structures))
    except api.VkErrorFeatureNotPresent:
        pytest.skip('no device offers deviceGeneratedCommands')


class Heap:
    """Host allocation callbacks over ctypes buffers, holding the blocks still allocated.

    ``callbacks`` is the ``VkAllocationCallbacks`` to pass to a command, ``allocated`` counts the
    allocations the driver asked for and ``blocks`` holds those not yet freed.  A callback returns
    the address as an int: any other object fails ctypes' conversion, and the driver receives an
    undefined pointer.
    """

    def __init__(self, api: Api) -> None:
        self.blocks: dict[int, tuple[Any, int]] = {}
        self.allocated = 0
        self.callbacks = api.VkAllocationCallbacks(
            pfnAllocation=api.PFN_vkAllocationFunction(self.allocate),
            pfnReallocation=api.PFN_vkReallocationFunction(self.reallocate),
            pfnFree=api.PFN_vkFreeFunction(self.free))

    def allocate(self, _user: int, size: int, alignment: int, _scope: int) -> int:
        buffer = ctypes.create_string_buffer(size + alignment)
        start = ctypes.addressof(buffer)
        address = start + (-start % alignment)
        self.blocks[address] = (buffer, size)
        self.allocated += 1
        return address

    def reallocate(self, user: int, original: int, size: int, alignment: int, scope: int) -> int | None:
        address = self.allocate(user, size, alignment, scope) if size else None
        if original and address:
            ctypes.memmove(address, original, min(size, self.blocks[original][1]))
        self.free(user, original)
        return address

    def free(self, _user: int, address: int) -> None:
        self.blocks.pop(address, None)


def validation_layer_serves(api: Api, version: int) -> bool:
    """Whether the validation layer can be enabled for a device of API ``version``.

    A layer older than the version passes the commands it does not know to the
    driver with its own stand-ins for the non-dispatchable handles, which crashes
    the driver.  Such a layer is left out for a device of a newer version.
    """
    wanted = debug.VALIDATION_LAYER.encode('ascii')
    for layer in api.vkEnumerateInstanceLayerProperties():
        if layer.layerName == wanted:
            return api.api_version_minor(layer.specVersion) >= api.api_version_minor(version)
    return False


def shader(name: str) -> bytes:
    """The SPIR-V of ``tests/data/vk/<name>.spv``."""
    with open(os.path.join(DATA, name + '.spv'), 'rb') as handle:
        return handle.read()


def filled(offset: int, scale: int, count: int = 64) -> bytes:
    """The bytes ``fill.comp`` leaves in a buffer of ``count`` dwords: at index ``i`` the
    value ``i * scale + offset``, which is what the shader writes from its push constants."""
    return struct.pack('<%dI' % count, *[scale * index + offset for index in range(count)])


def timeline_semaphore(api: Api, device: Device, initial: int) -> int:
    """A timeline semaphore with an initial counter value of ``initial``."""
    return api.vkCreateSemaphore(device.handle, api.VkSemaphoreCreateInfo(
        pNext=api.VkSemaphoreTypeCreateInfo(
            semaphoreType=api.VK_SEMAPHORE_TYPE_TIMELINE, initialValue=initial)))


def silent(made: Device, unknown: Sequence[str] = ()) -> None:
    """Assert that the validation layer said nothing about ``made``, apart from the
    messages whose text ``unknown`` names: a layer older than an extension reports its
    structures and flags as unknown, and checks the rest.  The messages it did report
    are cleared, so that a later check of the same device sees only what follows."""
    messages = [text for text in made.messages if not any(known in text for known in unknown)]
    assert not messages, 'the validation layer reported:\n%s' % '\n'.join(messages)
    made.messages.clear()


def serves_headless_surface(api: Api, physical: Any) -> bool:
    """Whether the driver of ``physical`` makes headless surfaces.

    The loader lists VK_EXT_headless_surface where any installed driver has it.  NVIDIA's does not,
    and segfaults in every query of such a surface.
    """
    driver = api.VkPhysicalDeviceDriverProperties()
    api.vkGetPhysicalDeviceProperties2(physical, api.VkPhysicalDeviceProperties2(pNext=driver))
    return int(driver.driverID) != api.VK_DRIVER_ID_NVIDIA_PROPRIETARY


class Device:
    """An instance, a device with one graphics and compute queue, and the objects made on it.

    The validation layer is enabled where it is at least as new as ``version``.
    :meth:`close` destroys them in the reverse order of their making, then the
    device and the instance, and raises where the validation layer reported an
    error.
    ``extra_queues`` is a list of queue flag masks; the device gets a queue of the first family
    with each (``extra_families``), and ``run(record, family)`` submits to it.
    ``extensions`` are device extensions and ``instance_extensions`` instance extensions, both
    required: the test is skipped where they are not offered.
    ``vulkan12``, ``vulkan13`` and ``vulkan14`` name more features of those
    versions to enable, and ``features`` is chained after them.  ``version`` is
    the API version asked for, 1.3 unless given; ``vulkan14`` needs 1.4.  ``validation=False`` leaves
    the validation layer out: a layer older than an extension passes the handles of its commands to
    the driver as the fake values it made, and the driver faults on them.
    """

    def __init__(self, api: Api, extensions: Sequence[str] = (), features: Any = None,
                 vulkan12: dict[str, bool] | None = None, vulkan13: dict[str, bool] | None = None,
                 version: int | None = None, vulkan14: dict[str, bool] | None = None,
                 instance_extensions: Sequence[str] = (), extra_queues: Sequence[int] = (),
                 validation: bool = True) -> None:
        self.api = api
        self.owned: list[tuple[Callable[..., Any], Any]] = []
        #: What a fixture records for the tests that use it, by name.
        self.options: dict[str, Any] = {}
        offered = [e.extensionName.decode() for e in api.vkEnumerateInstanceExtensionProperties(None)]
        missing = [name for name in instance_extensions if name not in offered]
        if missing:
            pytest.skip('the instance does not offer %s' % ', '.join(missing))
        instance_extensions = list(instance_extensions)
        self.headless = 'VK_EXT_headless_surface' in instance_extensions
        if 'VK_EXT_debug_utils' in offered and 'VK_EXT_debug_utils' not in instance_extensions:
            instance_extensions.append('VK_EXT_debug_utils')
        self.version = version = version or api.VK_API_VERSION_1_3
        layers = [debug.VALIDATION_LAYER] if validation and validation_layer_serves(api, version) else []
        # A loader of 1.1 or later takes a newer apiVersion; the device must offer it.
        if api.instance_version() < api.VK_API_VERSION_1_3:
            pytest.skip('the loader provides Vulkan %s' % api.version_string(api.instance_version()))
        self.instance = api.vkCreateInstance(api.VkInstanceCreateInfo(
            pApplicationInfo=api.VkApplicationInfo(
                pApplicationName='PyOpenGL tests', apiVersion=version
            ),
            ppEnabledLayerNames=layers,
            ppEnabledExtensionNames=instance_extensions,
        ))
        self.messages: list[str] = []
        self.messenger: int | None = None
        if 'VK_EXT_debug_utils' in instance_extensions:
            info = api.VkDebugUtilsMessengerCreateInfoEXT(
                messageSeverity=api.VK_DEBUG_UTILS_MESSAGE_SEVERITY_ERROR_BIT_EXT,
                messageType=api.VK_DEBUG_UTILS_MESSAGE_TYPE_VALIDATION_BIT_EXT,
                pfnUserCallback=self._message,
            )
            self.messenger_info = info
            self.messenger = api.vkCreateDebugUtilsMessengerEXT(self.instance, info)
        try:
            self._create_device(extensions, features, vulkan12 or {}, vulkan13 or {}, version, vulkan14 or {},
                                extra_queues)
        except BaseException:
            self._destroy_instance()
            raise

    def _message(self, severity: int, types: int, data: int, _user: int) -> int:
        record = vk.VkDebugUtilsMessengerCallbackDataEXT.from_address(data)
        message = record.pMessage.decode('utf-8', 'replace')
        # A validation layer older than a 1.4 device reports the structures of
        # 1.4 as unknown; what it does know it still checks.
        if not (self.version >= vk.VK_API_VERSION_1_4 and 'unknown VkStructureType' in message):
            self.messages.append(message)
        return 0

    def _create_device(self, extensions: Sequence[str], features: Any, wanted12: dict[str, bool],
                       wanted13: dict[str, bool], version: int, wanted14: dict[str, bool],
                       extra_queues: Sequence[int] = ()) -> None:
        api = self.api
        candidates = api.vkEnumeratePhysicalDevices(self.instance)
        if self.headless:
            candidates = [each for each in candidates if serves_headless_surface(api, each)]
        for physical in candidates:
            offered = {e.extensionName.decode() for e in api.vkEnumerateDeviceExtensionProperties(physical, None)}
            properties = api.vkGetPhysicalDeviceProperties(physical)
            if set(extensions) <= offered and properties.apiVersion >= version:
                break
        else:
            pytest.skip('no Vulkan %s device offering %s'
                        % (api.version_string(version), ', '.join(extensions) or 'what is needed'))
        self.physical = physical
        self.properties = properties
        self.memory = api.vkGetPhysicalDeviceMemoryProperties(physical)
        wanted = api.VK_QUEUE_GRAPHICS_BIT | api.VK_QUEUE_COMPUTE_BIT
        families = api.vkGetPhysicalDeviceQueueFamilyProperties(physical)
        self.family = next(i for i, f in enumerate(families) if f.queueFlags & wanted == wanted)
        #: The queue family of each mask of ``extra_queues``, in the order they were given.
        self.extra_families: list[int] = []
        for mask in extra_queues:
            found = next((i for i, f in enumerate(families) if f.queueFlags & mask == mask), None)
            if found is None:
                pytest.skip('the device has no queue family with the flags 0x%x' % mask)
            self.extra_families.append(found)
        wanted_families = list(dict.fromkeys([self.family, *self.extra_families]))
        vulkan13 = api.VkPhysicalDeviceVulkan13Features(
            **{'dynamicRendering': True, 'synchronization2': True, **wanted13})
        vulkan12 = api.VkPhysicalDeviceVulkan12Features(
            pNext=vulkan13, **{'bufferDeviceAddress': True, **wanted12})
        last: Any = vulkan13
        if version >= api.VK_API_VERSION_1_4:
            vulkan13.pNext = last = api.VkPhysicalDeviceVulkan14Features(**wanted14)
        if features is not None:
            last.pNext = features
        self.handle = api.vkCreateDevice(physical, api.VkDeviceCreateInfo(
            pNext=vulkan12,
            pQueueCreateInfos=[api.VkDeviceQueueCreateInfo(queueFamilyIndex=each, pQueuePriorities=[1.0])
                               for each in wanted_families],
            ppEnabledExtensionNames=list(extensions),
        ))
        #: Each queue family used, by index: its queue and a command pool of it.
        self.queues: dict[int, tuple[int, int]] = {}
        for each in wanted_families:
            pool = self.own(
                api.vkDestroyCommandPool,
                api.vkCreateCommandPool(self.handle, api.VkCommandPoolCreateInfo(
                    queueFamilyIndex=each, flags=api.VK_COMMAND_POOL_CREATE_RESET_COMMAND_BUFFER_BIT,
                )),
            )
            self.queues[each] = (api.vkGetDeviceQueue(self.handle, each, 0), pool)
        self.queue, self.pool = self.queues[self.family]

    def own(self, destroy: Callable[..., Any], handle: _Handle) -> _Handle:
        """Destroy ``handle`` with ``destroy(device, handle)`` at close."""
        self.owned.append((destroy, handle))
        return handle

    def memory_type(self, bits: int, flags: int) -> int:
        for index in range(self.memory.memoryTypeCount):
            if bits & (1 << index) and self.memory.memoryTypes[index].propertyFlags & flags == flags:
                return index
        raise AssertionError('no memory type with flags 0x%x among 0x%x' % (flags, bits))

    def allocate(self, requirements: Any, flags: int, device_address: bool = False,
                 memory_flags: int = 0, chain: Any = None) -> int:
        """Memory of the type ``flags`` names; ``device_address`` makes it addressable,
        ``memory_flags`` adds more VkMemoryAllocateFlags and ``chain`` is a structure, such as an
        export or import description, chained to the allocate info."""
        api = self.api
        info = api.VkMemoryAllocateInfo(
            allocationSize=requirements.size,
            memoryTypeIndex=self.memory_type(requirements.memoryTypeBits, flags),
        )
        if device_address:
            memory_flags |= api.VK_MEMORY_ALLOCATE_DEVICE_ADDRESS_BIT
        if memory_flags:
            info.pNext = api.VkMemoryAllocateFlagsInfo(flags=memory_flags, pNext=chain)
        elif chain is not None:
            info.pNext = chain
        return self.own(api.vkFreeMemory, api.vkAllocateMemory(self.handle, info))

    def buffer(self, size: int, usage: int, data: Any = None, device_address: bool = False,
               usage2: int = 0) -> tuple[int, int]:
        """A host-visible, coherent buffer and its memory; ``data`` is written into it.  ``usage2``
        names usage bits of ``VkBufferUsageFlags2`` that ``usage`` cannot hold (it needs maintenance5)."""
        api = self.api
        if device_address:
            usage |= api.VK_BUFFER_USAGE_SHADER_DEVICE_ADDRESS_BIT
        info = api.VkBufferCreateInfo(size=size, usage=usage)
        if usage2:
            # The flags2 structure replaces the usage of the create info, so it repeats it.
            info.pNext = api.VkBufferUsageFlags2CreateInfo(usage=usage | usage2)
        handle = api.vkCreateBuffer(self.handle, info)
        requirements = api.vkGetBufferMemoryRequirements(self.handle, handle)
        flags = api.VK_MEMORY_PROPERTY_HOST_VISIBLE_BIT | api.VK_MEMORY_PROPERTY_HOST_COHERENT_BIT
        memory = self.allocate(requirements, flags, device_address)
        # Owned after the memory, so that it is destroyed before the memory is freed.
        self.own(api.vkDestroyBuffer, handle)
        api.vkBindBufferMemory(self.handle, handle, memory, 0)
        if data is not None:
            self.write(memory, data)
        return handle, memory

    def write(self, memory: int, data: Any, offset: int = 0) -> None:
        data = bytes(memoryview(data).cast('B'))
        address = self.api.vkMapMemory(self.handle, memory, offset, len(data), 0)
        self.api.memory_view(address, len(data))[:] = data
        self.api.vkUnmapMemory(self.handle, memory)

    def read(self, memory: int, size: int, offset: int = 0) -> bytes:
        address = self.api.vkMapMemory(self.handle, memory, offset, size, 0)
        data = bytes(self.api.memory_view(address, size))
        self.api.vkUnmapMemory(self.handle, memory)
        return data

    def address(self, buffer: int) -> int:
        return self.api.vkGetBufferDeviceAddress(self.handle, self.api.VkBufferDeviceAddressInfo(buffer=buffer))

    def image(self, width: int, height: int, usage: int, format: int | None = None) -> tuple[int, int]:
        """A device-local 2D image and a view of it."""
        api = self.api
        format = format or api.VK_FORMAT_R8G8B8A8_UNORM
        handle = api.vkCreateImage(self.handle, api.VkImageCreateInfo(
            imageType=api.VK_IMAGE_TYPE_2D, format=format,
            extent=api.VkExtent3D(width, height, 1), mipLevels=1, arrayLayers=1,
            samples=api.VK_SAMPLE_COUNT_1_BIT, tiling=api.VK_IMAGE_TILING_OPTIMAL, usage=usage,
        ))
        requirements = api.vkGetImageMemoryRequirements(self.handle, handle)
        memory = self.allocate(requirements, api.VK_MEMORY_PROPERTY_DEVICE_LOCAL_BIT)
        self.own(api.vkDestroyImage, handle)
        api.vkBindImageMemory(self.handle, handle, memory, 0)
        view = self.own(api.vkDestroyImageView, api.vkCreateImageView(self.handle, api.VkImageViewCreateInfo(
            image=handle, viewType=api.VK_IMAGE_VIEW_TYPE_2D, format=format,
            subresourceRange=self.color_range(),
        )))
        return handle, view

    def color_range(self) -> Any:
        return self.api.VkImageSubresourceRange(
            aspectMask=self.api.VK_IMAGE_ASPECT_COLOR_BIT, levelCount=1, layerCount=1
        )

    def transition(self, command_buffer: int, image: int, old: int, new: int) -> None:
        """Move ``image`` from layout ``old`` to ``new``, with every earlier write visible."""
        api = self.api
        barrier = api.VkImageMemoryBarrier(
            srcAccessMask=api.VK_ACCESS_MEMORY_WRITE_BIT,
            dstAccessMask=api.VK_ACCESS_MEMORY_READ_BIT | api.VK_ACCESS_MEMORY_WRITE_BIT,
            oldLayout=old, newLayout=new,
            srcQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED, dstQueueFamilyIndex=api.VK_QUEUE_FAMILY_IGNORED,
            image=image, subresourceRange=self.color_range(),
        )
        api.vkCmdPipelineBarrier(
            command_buffer, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT, api.VK_PIPELINE_STAGE_ALL_COMMANDS_BIT,
            0, 0, None, 0, None, 1, [barrier],
        )

    def copy_to_buffer(self, command_buffer: int, image: int, width: int, height: int, buffer: int) -> None:
        api = self.api
        region = api.VkBufferImageCopy(
            imageSubresource=api.VkImageSubresourceLayers(aspectMask=api.VK_IMAGE_ASPECT_COLOR_BIT, layerCount=1),
            imageExtent=api.VkExtent3D(width, height, 1),
        )
        api.vkCmdCopyImageToBuffer(
            command_buffer, image, api.VK_IMAGE_LAYOUT_TRANSFER_SRC_OPTIMAL, buffer, 1, [region]
        )

    def run(self, record: Callable[[int], None], family: int | None = None) -> None:
        """Record with ``record(command_buffer)``, submit to the queue of ``family`` (the
        graphics and compute family unless given), and wait for the queue to finish."""
        api = self.api
        queue, pool = self.queues[self.family if family is None else family]
        [command_buffer] = api.vkAllocateCommandBuffers(self.handle, api.VkCommandBufferAllocateInfo(
            commandPool=pool, level=api.VK_COMMAND_BUFFER_LEVEL_PRIMARY, commandBufferCount=1,
        ))
        api.vkBeginCommandBuffer(command_buffer, api.VkCommandBufferBeginInfo(
            flags=api.VK_COMMAND_BUFFER_USAGE_ONE_TIME_SUBMIT_BIT
        ))
        record(command_buffer)
        api.vkEndCommandBuffer(command_buffer)
        fence = api.vkCreateFence(self.handle, api.VkFenceCreateInfo())
        api.vkQueueSubmit(queue, 1, [api.VkSubmitInfo(pCommandBuffers=[command_buffer])], fence)
        assert api.vkWaitForFences(self.handle, 1, [fence], True, 10 ** 10) == api.VK_SUCCESS
        api.vkDestroyFence(self.handle, fence)
        api.vkFreeCommandBuffers(self.handle, pool, 1, [command_buffer])

    def module(self, name: str, generator: int | None = None) -> int:
        """The shader module of ``name``; ``generator`` replaces the generator number of the
        SPIR-V header, which changes the module's bytes and nothing it computes."""
        api = self.api
        code = shader(name)
        if generator is not None:
            code = code[:8] + generator.to_bytes(4, 'little') + code[12:]
        return self.own(api.vkDestroyShaderModule, api.vkCreateShaderModule(
            self.handle, api.VkShaderModuleCreateInfo(pCode=code)
        ))

    def stage(self, name: str, bit: int, generator: int | None = None) -> Any:
        return self.api.VkPipelineShaderStageCreateInfo(
            stage=bit, module=self.module(name, generator), pName='main')

    def _destroy_instance(self) -> None:
        if self.messenger is not None:
            self.api.vkDestroyDebugUtilsMessengerEXT(self.instance, self.messenger)
        self.api.vkDestroyInstance(self.instance)

    def close(self) -> None:
        api = self.api
        api.vkDeviceWaitIdle(self.handle)
        while self.owned:
            destroy, handle = self.owned.pop()
            destroy(self.handle, handle)
        api.vkDestroyDevice(self.handle)
        self._destroy_instance()
        assert not self.messages, 'the validation layer reported:\n%s' % '\n'.join(self.messages)
