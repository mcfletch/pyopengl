# mypy: ignore-errors
# The names in this module arrive from the declaration tables at import
# time, so a checker reading this file sees calls to things it cannot
# find.  The typed surface is the .pyi stub beside the package.
"""Integer values looked up via glGetIntegerv( constant )"""

import ctypes
import importlib

#: The module each API's own ``glGetIntegerv`` is read from, so that an
#: OpenGL ES program asks its own library and never imports ``OpenGL.GL``.
GETTER_MODULES = {
    'GL': 'OpenGL.GL',
    'GLES1': 'OpenGL.GLES1',
    'GLES2': 'OpenGL.GLES2',
    'GLES3': 'OpenGL.GLES3',
}


def getter_for(api):
    """The ``glGetIntegerv`` of ``api``; desktop GL's for an API that has none."""
    return importlib.import_module(GETTER_MODULES.get(api, 'OpenGL.GL')).glGetIntegerv


class LookupInt(object):
    """A size that is the answer to ``glGetIntegerv(lookup)`` in ``api``."""

    def __init__(self, lookup, format=ctypes.c_int, calculation=None, api='GL'):
        self.lookup = lookup
        self.format = format
        self.calculation = calculation
        self.api = api

    def __int__(self):
        output = self.format()
        getter_for(self.api)(self.lookup, output)
        if self.calculation:
            return self.calculation(output.value)
        return output.value

    __long__ = __int__

    def __eq__(self, other):
        return int(self) == other

    def __cmp__(self, other):
        test = int(self)
        return (test > other) - (test < other)

    def __lt__(self, other):
        return int(self) < other

    def __gt__(self, other):
        return int(self) > other

    def __eq__(self, other):
        return int(self) == other

    def __str__(self):
        return str(int(self))

    __repr__ = __str__
