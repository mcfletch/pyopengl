"""The Vulkan loader library and its ``vkGetInstanceProcAddr``.

Every command is resolved through the loader, which is opened at the first call
that needs it, so ``import OpenGL.vk`` succeeds on a machine with no Vulkan.
``PYOPENGL_VULKAN_LIBRARY`` names a library to open in place of the platform's.
"""

import ctypes
import os
import sys

__all__ = ['library', 'get_instance_proc_address', 'available', 'candidates', 'LoaderUnavailable']

_library = None
_address = None


class LoaderUnavailable(ImportError):
    """No Vulkan loader library could be opened."""


def candidates():
    """The library names tried, in order."""
    named = os.environ.get('PYOPENGL_VULKAN_LIBRARY')
    if named:
        return (named,)
    if sys.platform == 'win32':
        return ('vulkan-1.dll',)
    if sys.platform == 'darwin':
        found = ['libvulkan.1.dylib', 'libvulkan.dylib', 'libMoltenVK.dylib']
        sdk = os.environ.get('VULKAN_SDK')
        if sdk:
            found = [os.path.join(sdk, 'lib', name) for name in found] + found
        found.append('/usr/local/lib/libvulkan.dylib')
        found.append('/opt/homebrew/lib/libvulkan.dylib')
        return tuple(found)
    return ('libvulkan.so.1', 'libvulkan.so')


def library():
    """The loader as a :class:`ctypes.CDLL`; :class:`LoaderUnavailable` where there is none."""
    global _library
    if _library is None:
        if sys.platform == 'win32':
            loader = ctypes.WinDLL
        else:
            loader = ctypes.CDLL
        failures = []
        for name in candidates():
            try:
                _library = loader(name)
                break
            except OSError as error:
                failures.append('%s: %s' % (name, error))
        else:
            raise LoaderUnavailable(
                'no Vulkan loader could be opened.  Install the Vulkan runtime '
                '(libvulkan1 on Debian and Ubuntu, the graphics driver on Windows, '
                'the Vulkan SDK or MoltenVK on macOS), or name a library in '
                'PYOPENGL_VULKAN_LIBRARY.  Tried: %s' % '; '.join(failures)
            )
    return _library


def get_instance_proc_address():
    """The address of the loader's ``vkGetInstanceProcAddr``."""
    global _address
    if _address is None:
        function = library().vkGetInstanceProcAddr
        _address = ctypes.cast(function, ctypes.c_void_p).value
    return _address


def available():
    """Whether a Vulkan loader can be opened."""
    try:
        get_instance_proc_address()
    except LoaderUnavailable:
        return False
    return True
