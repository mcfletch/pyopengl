"""Conveniences over the Vulkan commands, all exported by :mod:`OpenGL.vk`."""

import ctypes

from OpenGL import _vk
from OpenGL._vk import loader
from OpenGL.raw.vk import _types

__all__ = [
    'adopt', 'forget', 'implementation', 'loader_available', 'instance_version',
    'version_string', 'chain', 'memory_view', 'map_memory',
]


def adopt(handle, kind, parent=None):
    """Register a dispatchable handle another library made, so commands can be called on it.

    ``kind`` is ``'instance'``, ``'device'`` (with ``parent`` the physical
    device it was made from) or ``'child'`` (a queue, command buffer or physical
    device, with ``parent`` the instance or device it belongs to).
    """
    _vk.adopt(handle, kind, parent or 0)


def forget(handle):
    """Drop an adopted instance or device, and every handle dispatched through it."""
    _vk.forget(handle)


def implementation():
    """``'c'`` or ``'ctypes'``: the implementation of the commands in use."""
    return _vk.implementation()


def loader_available():
    """Whether a Vulkan loader can be opened on this machine."""
    return loader.available()


def instance_version():
    """The instance version the loader supports, as a packed version number."""
    command = _vk.command('vkEnumerateInstanceVersion')
    if not command.available():
        return _types.make_version(1, 0, 0)
    return command()


def version_string(version):
    """``'1.3.275'`` for a packed version number."""
    return '%d.%d.%d' % (
        _types.api_version_major(version),
        _types.api_version_minor(version),
        _types.api_version_patch(version),
    )


def chain(*structures):
    """Link the structures' ``pNext`` members in the order given, and return the first."""
    for current, following in zip(structures, structures[1:]):
        current.pNext = following
    return structures[0]


def memory_view(address, size):
    """A writable ``memoryview`` of ``size`` bytes at ``address``.

    The view is valid while the memory is mapped, which the caller keeps track of.
    """
    return memoryview((ctypes.c_char * size).from_address(address)).cast('B')


def map_memory(device, memory, offset, size, flags=0):
    """``vkMapMemory`` returning a writable ``memoryview`` of the mapped range.

    ``size`` is the number of bytes, not ``VK_WHOLE_SIZE``.  The view is valid
    until ``vkUnmapMemory``.
    """
    return memory_view(_vk.command('vkMapMemory')(device, memory, offset, size, flags), size)
