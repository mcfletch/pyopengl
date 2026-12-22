"""Vulkan's types: handles, structures, unions, function pointers and constants.

Every type the registry declares is an attribute of this module, built on first
use.  ``VkBufferCreateInfo`` is a :class:`ctypes.Structure`, ``VkBuffer`` a
subclass of :class:`VkHandle`, ``PFN_vkDebugUtilsMessengerCallbackEXT`` a
:func:`ctypes.CFUNCTYPE` type.
"""

import ctypes

from OpenGL._vk import structs as _structs
from OpenGL._vk import tables as _tables

__all__ = [
    'VkHandle', 'VkConstant', 'make_version', 'make_api_version', 'api_version_variant',
    'api_version_major', 'api_version_minor', 'api_version_patch', 'VK_MAKE_VERSION',
    'VK_MAKE_API_VERSION', 'VK_VERSION_MAJOR', 'VK_VERSION_MINOR', 'VK_VERSION_PATCH',
    'VK_API_VERSION_VARIANT', 'VK_API_VERSION_MAJOR', 'VK_API_VERSION_MINOR',
    'VK_API_VERSION_PATCH',
]


class VkHandle(int):
    """A Vulkan handle: its value, typed by the kind of object it names.

    It is an ``int``, so it can be stored in a structure, compared with
    ``VK_NULL_HANDLE`` and passed to another library.  A command accepts a
    plain integer where it expects a handle, and refuses a handle of another
    type.
    """

    #: Whether commands can be dispatched on handles of this type.
    dispatchable = False

    def __repr__(self):
        return '%s(0x%x)' % (type(self).__name__, self)


class VkConstant(int):
    """An integer constant that prints as its name."""

    name = ''

    def __new__(cls, name, value):
        constant = super().__new__(cls, value)
        constant.name = name
        return constant

    def __repr__(self):
        return self.name

    def __getnewargs__(self):
        return (self.name, int(self))


def make_api_version(variant, major, minor, patch):
    """A packed version number, as ``VK_MAKE_API_VERSION``."""
    return variant << 29 | major << 22 | minor << 12 | patch


def make_version(major, minor, patch):
    """A packed version number with variant 0, as ``VK_MAKE_VERSION``."""
    return make_api_version(0, major, minor, patch)


def api_version_variant(version):
    """The variant of a packed version number."""
    return version >> 29


def api_version_major(version):
    """The major number of a packed version number."""
    return (version >> 22) & 0x7F


def api_version_minor(version):
    """The minor number of a packed version number."""
    return (version >> 12) & 0x3FF


def api_version_patch(version):
    """The patch number of a packed version number."""
    return version & 0xFFF


VK_MAKE_VERSION = make_version
VK_MAKE_API_VERSION = make_api_version
VK_VERSION_MAJOR = api_version_major
VK_VERSION_MINOR = api_version_minor
VK_VERSION_PATCH = api_version_patch
VK_API_VERSION_VARIANT = api_version_variant
VK_API_VERSION_MAJOR = api_version_major
VK_API_VERSION_MINOR = api_version_minor
VK_API_VERSION_PATCH = api_version_patch


def __getattr__(name):
    found = _structs.type_named(name)
    if found is None:
        raise AttributeError('module %r has no attribute %r' % (__name__, name))
    globals()[name] = found
    return found


def __dir__():
    tables = _tables.data()
    return sorted(set(globals()) | set(tables['structs']) | set(tables['handles'])
                  | set(tables['funcpointers']) | set(tables['aliases']))
