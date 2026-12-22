"""The ``OpenGL.vk`` and ``OpenGL.raw.vk`` modules, built from the shipped tables.

A friendly module calls :func:`define`, which writes into its namespace what
its core version or extension requires.  The ``OpenGL.raw.vk`` modules of the
same names have no files: :class:`RawModuleFinder` builds them on import.
"""

import importlib.abc
import importlib.machinery
import sys

from OpenGL._vk import structs, tables

__all__ = ['define', 'value_of', 'names', 'has_extension', 'RawModuleFinder', 'install']


def _constant(name, value):
    if isinstance(value, int):
        from OpenGL.raw.vk._types import VkConstant

        return VkConstant(name, value)
    return value


def value_of(name):
    """The constant, type or command called ``name``; KeyError where the registry declares none."""
    data = tables.data()
    if name in data['constants']:
        return _constant(name, data['constants'][name])
    if name in data['commands']:
        from OpenGL import _vk

        return _vk.command(name)
    scalar = data['scalars'].get(structs.resolve(name))
    if scalar is not None:
        return structs.ctype_for(scalar)
    found = structs.type_named(name)
    if found is None:
        raise KeyError(name)
    return found


def names(raw_name):
    """The names the module ``raw_name`` declares."""
    entry = tables.data()['modules'][raw_name]
    return list(entry[4]) + list(entry[5]) + list(entry[6])


def define(namespace, raw_name):
    """Write what ``raw_name`` declares into ``namespace``, and return the extension's name."""
    entry = tables.data()['modules'][raw_name]
    for name in names(raw_name):
        namespace[name] = value_of(name)
    declared = list(namespace.get('__all__', ()))
    namespace['__all__'] = declared + [name for name in names(raw_name) if name not in declared]
    namespace['_EXTENSION_NAME'] = entry[0]
    return entry[0]


def has_extension(name, kind, physical_device=None):
    """Whether the extension or core version ``name`` is available.

    An instance extension is asked of the loader.  A device extension is asked
    of ``physical_device``, which must be given.  A version is the loader's
    where no physical device is given, and the device's where one is.
    """
    from OpenGL import vk

    if kind == 'video':
        return True
    if kind == 'version':
        major, minor = (int(part) for part in name.rsplit('_', 2)[-2:])
        if physical_device is None:
            version = vk.instance_version()
        else:
            version = vk.vkGetPhysicalDeviceProperties(physical_device).apiVersion
        return (vk.api_version_major(version), vk.api_version_minor(version)) >= (major, minor)
    encoded = name.encode('ascii')
    if kind == 'instance':
        found = vk.vkEnumerateInstanceExtensionProperties(None)
    elif physical_device is None:
        raise TypeError('%s is a device extension: pass the physical device to ask' % (name,))
    else:
        found = vk.vkEnumerateDeviceExtensionProperties(physical_device, None)
    return any(properties.extensionName == encoded for properties in found)


class RawModuleFinder(importlib.abc.MetaPathFinder, importlib.abc.Loader):
    """Builds the ``OpenGL.raw.vk`` modules of the registry's versions and extensions."""

    def find_spec(self, name, path=None, target=None):
        if not name.startswith('OpenGL.raw.vk.') or name not in tables.data()['modules']:
            return None
        return importlib.machinery.ModuleSpec(name, self, origin='vk.dat')

    def create_module(self, spec):
        return None

    def exec_module(self, module):
        define(vars(module), module.__name__)


_installed = None


def install():
    """Add the finder for the ``OpenGL.raw.vk`` modules to :data:`sys.meta_path`, once."""
    global _installed
    if _installed is None:
        _installed = RawModuleFinder()
        sys.meta_path.insert(0, _installed)
    return _installed
