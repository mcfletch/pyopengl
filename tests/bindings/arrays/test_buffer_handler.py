#! /usr/bin/env python3
"""The address a ``bytearray`` or ``memoryview`` gives an entry point.

Both handlers for the buffer protocol are covered by whichever run selects
them: the accelerated one, and the Python one with
``PYOPENGL_USE_ACCELERATE=0``.

The accelerated handler's calls into CPython have preconditions that only an
interpreter built with assertions checks, so the ``debugbuild`` tox environment
runs these too: https://github.com/mcfletch/pyopengl/issues/105
"""

import ctypes

import pytest

from OpenGL.arrays.arraydatatype import ArrayDatatype


def address_of(exporter):
    """Where the bytes of a writable, contiguous buffer start"""
    return ctypes.addressof((ctypes.c_ubyte * len(exporter)).from_buffer(exporter))


def data_address(value):
    pointer = ArrayDatatype.voidDataPointer(value)
    return getattr(pointer, 'value', pointer)


@pytest.mark.parametrize('wrap', [lambda data: data, memoryview])
def test_the_data_pointer_is_the_callers_own_memory(wrap):
    data = bytearray(range(16))
    assert data_address(wrap(data)) == address_of(data)


def test_a_bytearray_is_viewed_in_place():
    """An output written through the array lands in the caller's bytearray"""
    data = bytearray(16)
    view = ArrayDatatype.asArray(data)
    view[0] = 7
    assert data[0] == 7
    assert ArrayDatatype.arrayByteCount(data) == 16


@pytest.mark.parametrize('step', [2, -1], ids=['stepped', 'reversed'])
def test_a_non_contiguous_view_has_no_data_pointer(step):
    """The GL reads and writes consecutive bytes from the address it is given.

    A stepped view's bytes are not consecutive, and a reversed view starts at
    the last byte of the buffer, so reading on from it leaves the buffer.
    """
    view = memoryview(bytearray(range(16)))[::step]
    with pytest.raises(BufferError):
        ArrayDatatype.voidDataPointer(view)
