"""The implementation of the Vulkan commands: C or ctypes.

The choice follows :data:`OpenGL._configflags.DISPATCH`, as for OpenGL: the C
implementation ships in ``PyOpenGL_accelerate`` (``OpenGL_accelerate.vkdispatch``)
and ``PYOPENGL_DISPATCH=ctypes`` selects the ctypes one.  It is made at the
first command asked for, so the flags set after ``import OpenGL`` take effect.
"""

import ctypes
import threading

from _ctypes import CFuncPtr

from OpenGL import _configflags

__all__ = ['implementation', 'unavailable_reason', 'command', 'adopt', 'forget', 'registered', 'load']

_active = None
_reason = ''
_lock = threading.Lock()


def load(name):
    """The implementation module called ``name``, ``'c'`` or ``'ctypes'``, configured.

    ImportError where the C implementation is asked for and no matching
    extension is installed.  A test comparing the two loads both.
    """
    from OpenGL._vk import ctypes_impl, support

    if name == 'ctypes':
        return ctypes_impl
    if name != 'c':
        raise ValueError("the implementation is 'c' or 'ctypes', not %r" % (name,))
    from OpenGL.version import __version__
    from OpenGL_accelerate import vkdispatch

    if getattr(vkdispatch, '__pyopengl_version__', None) != __version__:
        raise ImportError(
            'PyOpenGL_accelerate was built for PyOpenGL %s and this is %s; install the matching pair'
            % (getattr(vkdispatch, '__pyopengl_version__', 'unknown'), __version__)
        )
    from OpenGL.raw.vk._types import VkHandle

    byref = type(ctypes.byref(ctypes.c_int()))
    vkdispatch.configure(
        support,
        VkHandle,
        (ctypes.c_void_p, ctypes.c_char_p, ctypes._Pointer, CFuncPtr, byref),
        (ctypes.Structure, ctypes.Union),
        ctypes.c_int.__mro__[-2],  # _ctypes._CData, the base of every ctypes object
        byref,
    )
    return vkdispatch


def _select():
    global _active, _reason
    with _lock:
        if _active is None:
            chosen = None
            if _configflags.DISPATCH != 'c':
                _reason = 'PYOPENGL_DISPATCH is %r' % (_configflags.DISPATCH,)
            elif not _configflags.USE_ACCELERATE:
                _reason = 'USE_ACCELERATE is off'
            else:
                try:
                    chosen = load('c')
                except ImportError as error:
                    _reason = str(error)
            _active = chosen or load('ctypes')
    return _active


def implementation():
    """``'c'`` or ``'ctypes'``: the implementation commands come from."""
    return 'ctypes' if (_active or _select()).__name__.endswith('ctypes_impl') else 'c'


def unavailable_reason():
    """Why the C implementation is not in use, or ``''`` where it is."""
    return '' if implementation() == 'c' else _reason


def command(name):
    """The command called ``name``; KeyError where the registry declares none."""
    return (_active or _select()).command(name)


def adopt(handle, kind, parent=0):
    """Register a handle made outside OpenGL.vk; see :func:`OpenGL.vk.adopt`."""
    (_active or _select()).adopt(int(handle), kind, int(parent))


def forget(handle):
    """Drop an instance or device and every handle dispatched through it."""
    (_active or _select()).forget(int(handle))


def registered(handle):
    """Whether commands can be dispatched on ``handle``."""
    return (_active or _select()).registered(int(handle))
