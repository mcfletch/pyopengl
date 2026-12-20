#! /usr/bin/env python3
"""Every ctypes scalar type is an output argument PyOpenGL accepts.

``glGetQueryObjectui64v(query, GL_QUERY_RESULT, ctypes.c_uint64())`` passes a
single ctypes value for the driver to fill.  The array-handler registry finds
the handler for such a value by the dotted name of its class, so a scalar class
whose name is not registered raises ``TypeError`` ("No array-type handler").
``ctypes.c_uint64`` is ``ctypes.c_ulonglong`` on Windows and ``ctypes.c_ulong``
on Linux, so the names have to cover both spellings of every width.
"""
import ctypes

import pytest

from OpenGL import plugins
from OpenGL.arrays import ArrayDatatype

#: The ctypes scalar classes by name, which is how the registry keys them. The
#: names rather than the classes, since ``c_int64`` is a different class on each
#: platform and the registry has to hold the name each platform gives it.
SCALAR_NAMES = (
    'c_byte', 'c_ubyte', 'c_short', 'c_ushort', 'c_int', 'c_uint',
    'c_long', 'c_ulong', 'c_longlong', 'c_ulonglong', 'c_float', 'c_double',
)


def stand_in(name):
    """A class that has the module and name of ``ctypes.<name>``."""
    return type(name, (), {'__module__': 'ctypes'})


@pytest.mark.parametrize('name', SCALAR_NAMES)
def test_a_ctypes_scalar_name_has_a_handler_registered(name):
    assert plugins.FormatHandler.match(stand_in(name)) is not None, name


@pytest.mark.parametrize('name', SCALAR_NAMES)
def test_a_ctypes_scalar_of_this_platform_is_accepted_as_an_argument(name):
    value = getattr(ctypes, name)()
    assert ArrayDatatype.asArray(value) is not None
