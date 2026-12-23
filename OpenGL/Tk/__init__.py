"""OpenGL in a Tkinter widget.

:class:`~OpenGL.Tk.widget.GLFrame` is an ordinary ``tkinter.Frame`` that owns a
GL context on its own native window.  It needs no Tcl extension: Tk hands out
the platform's window handle and the context is made against it through the
window system's own API.

    from OpenGL.GL import GL_COLOR_BUFFER_BIT, glClear, glClearColor
    from OpenGL.Tk import GLFrame
    import tkinter

    class Scene(GLFrame):
        def initgl(self):
            glClearColor(0.2, 0.3, 0.3, 1.0)
        def redraw(self):
            glClear(GL_COLOR_BUFFER_BIT)

    root = tkinter.Tk()
    Scene(root, width=640, height=480).pack(fill='both', expand=True)
    root.mainloop()

The requested context (profile, version, buffer sizes, multisampling) is
described by a :class:`~OpenGL.Tk.attributes.ContextAttributes`.  Pass it to the
widget as keywords or as a ready-made object.  The default is a core profile,
so a Tk application can use shaders and vertex array objects.

Three window systems are supported.  X11 uses GLX, Windows uses WGL, and macOS
(Aqua) uses an ``NSOpenGLContext`` on a view over the widget.
:mod:`OpenGL.Tk.togl` provides widgets built on the Togl Tcl extension, for
installations that have Togl.  See ``plans/TK-WIDGET.md``.

Importing this module opens no window, needs no display, loads no Tcl package
and does not import ``OpenGL.GL``, so an OpenGL ES or Vulkan program can use
its widgets.  The Togl names (``Togl``, ``Opengl``, ``RawOpengl`` and the
functions beside them) import :mod:`OpenGL.Tk.togl`, and with it ``OpenGL.GL``,
when one of them is first read; ``from OpenGL.Tk import *`` reads them all.

The module also re-exports the tkinter names, so ``from OpenGL.Tk import *``
gives ``Tk``, ``Frame`` and the rest.
"""

from tkinter import *
from tkinter import _default_root                     # type: ignore[attr-defined]

from OpenGL.Tk.attributes import PROFILES, ContextAttributes
from OpenGL.Tk.context import createContext, windowingSystem
from OpenGL.Tk.errors import TkContextError
from OpenGL.Tk.vulkan import VulkanFrame, surface_extensions
from OpenGL.Tk.widget import GLFrame, NativeFrame

import tkinter as _tkinter
from typing import TYPE_CHECKING as _TYPE_CHECKING

if _TYPE_CHECKING:
    from OpenGL.Tk.togl import (
        TOGL_NORMAL, TOGL_OVERLAY, Opengl, RawOpengl, Togl, glDistFromLine,
        glRotateScene, glTranslateScene, loadTogl,
    )

#: The names :mod:`OpenGL.Tk.togl` provides, which is imported when one is read.
_TOGL_NAMES = frozenset((
    'TOGL_NORMAL', 'TOGL_OVERLAY', 'Opengl', 'RawOpengl', 'Togl', 'glDistFromLine',
    'glRotateScene', 'glTranslateScene', 'loadTogl',
))


def __getattr__(name: str) -> object:
    """A Togl name, or the ``togl`` module itself, imported on first use"""
    if name != 'togl' and name not in _TOGL_NAMES:
        raise AttributeError('module %r has no attribute %r' % (__name__, name))
    import OpenGL.Tk.togl as module
    value = module if name == 'togl' else getattr(module, name)
    globals()[name] = value
    return value


def __dir__() -> 'list[str]':
    return sorted(set(globals()) | _TOGL_NAMES)

#: This module's own names plus tkinter's.  Scripts that use ``from OpenGL.Tk
#: import *`` call ``Tk()`` and ``Frame()`` without importing tkinter, so the
#: tkinter names must stay in this list.
__all__ = list(getattr(_tkinter, '__all__', ())) + [
    'ContextAttributes',
    'GLFrame',
    'NativeFrame',
    'Opengl',
    'PROFILES',
    'RawOpengl',
    'TOGL_NORMAL',
    'TOGL_OVERLAY',
    'TkContextError',
    'Togl',
    'VulkanFrame',
    'createContext',
    'glDistFromLine',
    'glRotateScene',
    'glTranslateScene',
    'loadTogl',
    'surface_extensions',
    'windowingSystem',
]
