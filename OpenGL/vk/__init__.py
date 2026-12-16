"""Vulkan.

Every command, structure, handle and constant of the Khronos registry is an
attribute of this module, under its C name::

    from OpenGL import vk

    instance = vk.vkCreateInstance(vk.VkInstanceCreateInfo(
        pApplicationInfo=vk.VkApplicationInfo(apiVersion=vk.VK_API_VERSION_1_3),
    ))
    for device in vk.vkEnumeratePhysicalDevices(instance):
        print(vk.vkGetPhysicalDeviceProperties(device).deviceName)

The core versions and each extension also have modules of their own, as
``OpenGL.GL`` does: ``OpenGL.vk.VERSION.VK_1_3``, ``OpenGL.vk.KHR.swapchain``,
``OpenGL.vk.KHR.ray_tracing_pipeline``.  ``from OpenGL.vk import *`` imports the
core versions.

Commands take the arguments of their C declarations.  Trailing outputs may be
left out and are returned: ``vkCreateBuffer(device, info)`` returns a
``VkBuffer``, ``vkEnumeratePhysicalDevices(instance)`` a list.  A ``VkResult``
error raises :class:`VkError` or its subclass for the code.

Commands are implemented in C where ``PyOpenGL_accelerate`` is installed and in
ctypes elsewhere; ``PYOPENGL_DISPATCH=ctypes`` selects the latter.
"""

from OpenGL._vk import modules as _modules
from OpenGL._vk import tables as _tables
from OpenGL.raw.vk import _errors
from OpenGL.raw.vk._errors import VkError, error_class, result_name
from OpenGL.raw.vk._types import (
    VK_API_VERSION_MAJOR,
    VK_API_VERSION_MINOR,
    VK_API_VERSION_PATCH,
    VK_API_VERSION_VARIANT,
    VK_MAKE_API_VERSION,
    VK_MAKE_VERSION,
    VK_VERSION_MAJOR,
    VK_VERSION_MINOR,
    VK_VERSION_PATCH,
    VkConstant,
    VkHandle,
    api_version_major,
    api_version_minor,
    api_version_patch,
    api_version_variant,
    make_api_version,
    make_version,
)
from OpenGL.vk.helpers import (
    adopt,
    chain,
    forget,
    implementation,
    instance_version,
    loader_available,
    map_memory,
    memory_view,
    version_string,
)

_HELPERS = (
    'VkError', 'VkHandle', 'VkConstant', 'error_class', 'result_name', 'adopt', 'chain', 'forget',
    'implementation', 'instance_version', 'loader_available', 'map_memory', 'memory_view',
    'version_string', 'make_version', 'make_api_version', 'api_version_variant', 'api_version_major',
    'api_version_minor', 'api_version_patch', 'VK_MAKE_VERSION', 'VK_MAKE_API_VERSION',
    'VK_VERSION_MAJOR', 'VK_VERSION_MINOR', 'VK_VERSION_PATCH', 'VK_API_VERSION_VARIANT',
    'VK_API_VERSION_MAJOR', 'VK_API_VERSION_MINOR', 'VK_API_VERSION_PATCH',
)


def _core_names():
    """What ``from OpenGL.vk import *`` imports: the helpers and the core versions."""
    found = list(_HELPERS)
    data = _tables.data()
    for module in data['versions']:
        found.extend(_modules.names(module))
    return sorted(set(found))


def __getattr__(name):
    if name == '__all__':
        value = _core_names()
    elif name.startswith('VkError'):
        value = getattr(_errors, name)
    elif name.startswith('__'):
        raise AttributeError(name)
    else:
        try:
            value = _modules.value_of(name)
        except KeyError:
            raise AttributeError('module %r has no attribute %r' % (__name__, name)) from None
    globals()[name] = value
    return value


def __dir__():
    data = _tables.data()
    return sorted(
        set(globals()) | set(_HELPERS) | set(data['constants']) | set(data['commands'])
        | set(data['structs']) | set(data['handles']) | set(data['funcpointers']) | set(data['scalars'])
    )
