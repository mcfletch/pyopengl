#! /usr/bin/env python3
"""What the entry points accept where an array is wanted.

The rule the C dispatch layer is held to is that its fast path may accelerate
but never reject: an argument the ctypes layer would have converted is
converted, and an argument it would have refused is refused with the same kind
of exception.  These cases run under whichever implementation is selected, so
the same file asserts the contract for both.
"""

import array
import ctypes
import struct
import sys
import unittest

import pytest

from arraycompat import HAVE_NUMPY, as_bytes, np, object_names, one
from gltestcase import GLTestCase
import OpenGL
from OpenGL import acceleratesupport, arrays, error, _configflags
from OpenGL.GL import *
from typing import ClassVar

#: ``ARRAY_SIZE_CHECKING`` is what makes a wrongly sized array an exception
#: rather than a short read the driver performs.  A run that has switched it
#: off has asked for the unchecked call, so the cases below are asserting a
#: refusal that is not this configuration's to make.  Read from
#: ``_configflags`` rather than ``OpenGL``: the flag is fixed when the wrappers
#: are built, and that is the module holding the value they were built with.
needs_size_checking = pytest.mark.skipif(
    not _configflags.ARRAY_SIZE_CHECKING,
    reason='ARRAY_SIZE_CHECKING is off, so a wrongly sized array is not refused',
)

#: For the cases whose subject *is* the conversion: a Python sequence, or an
#: array of the wrong element type, is copied into a buffer of the right one.
#: ``ERROR_ON_COPY`` is a caller refusing exactly that, so under it there is no
#: conversion to assert -- what there is instead is
#: ``TestWhatARunThatRefusesCopiesGets`` below.
converts_by_copying = pytest.mark.skipif(
    _configflags.ERROR_ON_COPY,
    reason='ERROR_ON_COPY refuses the copy this case is about',
)


class TestArrayAcceptance(GLTestCase):
    profile = 'compat'

    def test_matching_dtype_is_accepted(self):
        glVertex3dv(np.zeros(3, 'd'))

    @converts_by_copying
    def test_mismatched_dtype_is_converted(self):
        """Passing float32 where float64 is wanted is ordinary client code.

        numpy's own, since converting between element types is what its handler
        does. ``arraycompat``'s no-numpy shim hands back a plain ctypes array of
        the GL type asked for, and a ``c_float * 3`` where three doubles are
        wanted is twelve bytes against twenty-four -- a size error to refuse,
        not a dtype to convert.
        """
        pytest.importorskip('numpy')
        glVertex3dv(np.zeros(3, 'f'))
        glVertex3dv(np.zeros(3, 'i'))

    @converts_by_copying
    def test_sequences_are_converted(self):
        glVertex3dv([1.0, 2.0, 3.0])
        glVertex3dv((1.0, 2.0, 3.0))

    def test_ctypes_arrays_are_accepted(self):
        glVertex3dv((ctypes.c_double * 3)(1.0, 2.0, 3.0))

    @pytest.mark.skipif(
        sys.implementation.name != 'cpython',
        reason='the buffer handler reads the protocol through '
               'ctypes.pythonapi, which only CPython offers')
    def test_memoryview_is_accepted(self):
        glVertex3dv(memoryview(np.zeros(3, 'd')))

    @needs_size_checking
    def test_too_short_is_refused_rather_than_read_past(self):
        """A wrongly sized array must raise, not hand the driver a short read.

        An empty sequence is the case that matters most: it converts to a
        zero-length array whose data pointer is null, and a size check that
        skipped null pointers would let the driver read from address zero.
        """
        # A run that has refused implicit copies refuses the two sequences
        # before their size is looked at, which is the same outcome by a
        # different route -- CopyError rather than ValueError.
        for bad in ([], (), np.zeros(2, 'd'), np.zeros(0, 'd')):
            with pytest.raises((ValueError, TypeError, error.CopyError)):
                glVertex3dv(bad)

    @needs_size_checking
    def test_too_long_is_refused(self):
        with pytest.raises((ValueError, TypeError)):
            glVertex3dv(np.zeros(4, 'd'))

    def test_none_is_a_null_pointer_where_one_is_meaningful(self):
        """An unbound client array is a null pointer, not an error."""
        glVertexPointer(3, GL_FLOAT, 0, None)


class TestArraysReachingTheEntryPoints(GLTestCase):
    """The array forms a caller actually passes, on the calls that take them.

    ``TestArrayAcceptance`` above asks what is accepted and refused at the
    boundary; this asks that the accepted forms reach the driver and do the
    thing.  Between them they cover the conversion in both directions -- the
    pointer handed down, and the array handed back.
    """

    profile = 'compatibility'
    gl_version = (2, 1)

    def test_ctypes_array(self):
        color = (GLfloat * 3)(0, 1, 0)
        glColor3fv(color)

    @pytest.mark.skipif(
        OpenGL.ERROR_ON_COPY,
        reason='these forms are the ones that copy, which the flag refuses',
    )
    def test_pointers(self):
        """Test that basic pointer functions work"""
        vertex = GLdouble * 3
        vArray = vertex * 2
        glVertexPointerd([[2, 3, 4, 5], [2, 3, 4, 5]])
        glVertexPointeri(([2, 3, 4, 5], [2, 3, 4, 5]))
        glVertexPointers([[2, 3, 4, 5], [2, 3, 4, 5]])
        glVertexPointerd(vArray(vertex(2, 3, 4), vertex(2, 3, 4)))
        myVector = vArray(vertex(2, 3, 4), vertex(2, 3, 4))
        glVertexPointer(
            3, GL_DOUBLE, 0, ctypes.cast(myVector, ctypes.POINTER(GLdouble))
        )

        repr(glVertexPointerb([[2, 3], [4, 5]]))
        glVertexPointerf([[2, 3], [4, 5]])
        assert arrays.ArrayDatatype.dataPointer(None) is None
        glVertexPointerf(None)

        glNormalPointerd([[2, 3, 4], [2, 3, 4]])
        glNormalPointerd(None)

        glTexCoordPointerd([[2, 3, 4], [2, 3, 4]])
        glTexCoordPointerd(None)

        glColorPointerd([[2, 3, 4], [2, 3, 4]])
        glColorPointerd(None)

        glEdgeFlagPointerb([0, 1, 0, 0, 1, 0])
        glEdgeFlagPointerb(None)

        glIndexPointerd([0, 1, 0, 0, 1, 0])
        glIndexPointerd(None)

        glColor4fv([0, 0, 0, 1])

        # string data-types...
        s = struct.pack('>iiii', 2, 3, 4, 5) * 2
        glVertexPointer(4, GL_INT, 0, s)

    @pytest.mark.skipif(not HAVE_NUMPY, reason='needs numpy itself, not the shim')
    @converts_by_copying
    def test_numpyConversion(self):
        """Test that we can run a numpy conversion from double to float for glColorArray

        The refusal the flag makes of the same call is
        ``tests/gl/test_client_array_pointers.py``.
        """
        a = np.arange(0, 1.2, 0.1, 'd').reshape((-1, 3))
        glEnableClientState(GL_VERTEX_ARRAY)
        try:
            glColorPointerf(a)
            glColorPointerd(a)
        finally:
            glDisableClientState(GL_VERTEX_ARRAY)

    @pytest.mark.skipif(not HAVE_NUMPY, reason='needs numpy itself, not the shim')
    def test_glbuffersubdata_numeric(self):
        from OpenGL.arrays import vbo

        assert vbo.get_implementation()
        points = np.array(
            [
                [0, 0, 0],
                [0, 1, 0],
                [1, 0.5, 0],
                [1, 0, 0],
                [1.5, 0.5, 0],
                [1.5, 0, 0],
            ],
            dtype='f',
        )
        d = vbo.VBO(points)
        with d:
            glBufferSubData(
                d.target,
                12,
                12,
                np.array([1, 1, 1], dtype='f'),
            )

    @pytest.mark.skipif(not HAVE_NUMPY, reason='needs numpy itself, not the shim')
    @pytest.mark.skipif(OpenGL.ERROR_ON_COPY, reason="Test requires array copy")
    def test_copyNonContiguous(self):
        """Test that a non-contiguous (transposed) array gets applied as a copy"""
        glMatrixMode(GL_MODELVIEW)
        glPushMatrix()
        try:
            transf = np.identity(4, dtype=np.float32)
            # some arbitrary transformation...
            transf[0, 3] = 2.5
            transf[2, 3] = -80

            # what do we get with the un-transposed version...
            glMatrixMode(GL_MODELVIEW)
            glLoadIdentity()
            glMultMatrixf(transf)
            untransposed = glGetFloatv(GL_MODELVIEW_MATRIX)
            # now transposed...

            # with a copy it works...
            t2 = transf.transpose().copy()
            # This doesn't work:
            glLoadIdentity()
            glMultMatrixf(t2)
            # This does work:
            # glMultMatrixf(transf.transpose().copy())
            transposed = glGetFloatv(GL_MODELVIEW_MATRIX)

            assert not np.allclose(transposed, untransposed), (transposed, untransposed)

            t2 = transf.transpose()
            # This doesn't work:
            glLoadIdentity()
            glMultMatrixf(t2)
            # This does work:
            # glMultMatrixf(transf.transpose().copy())
            transposed = glGetFloatv(GL_MODELVIEW_MATRIX)

            assert not np.allclose(transposed, untransposed), (transposed, untransposed)
        finally:
            glMatrixMode(GL_MODELVIEW)
            glPopMatrix()

    def test_bytes_array_support(self):
        color = b'\000' * 12
        glColor3fv(color)

    @pytest.mark.skipif(
        not (OpenGL.USE_ACCELERATE and acceleratesupport.ACCELERATE_AVAILABLE),
        reason="Need OpenGL_accelerate for buffer support",
    )
    def test_bytearray_support(self):
        import struct

        data = struct.pack(b'fff', 0.5, 0.4, 0.3)
        color = bytearray(data)
        glColor3fv(color)

    @pytest.mark.skipif(
        not (OpenGL.USE_ACCELERATE and acceleratesupport.ACCELERATE_AVAILABLE),
        reason="Need OpenGL_accelerate for buffer support",
    )
    def test_memoryview_support(self):
        color = bytearray(b'\000' * 12)
        mem = memoryview(color)
        glColor3fv(mem)

    def test_a_non_contiguous_memoryview_is_refused(self):
        """Its address is not that of three consecutive floats"""
        colors = memoryview(array.array('f', [0.5] * 6))[::2]
        with pytest.raises((BufferError, ArgumentError)):
            glColor3fv(colors)

    def test_params_python3_strings(self):
        try:
            glGetUniformBlockIndex(0, unicode("Moo"))
        except ArgumentError:
            assert (
                OpenGL.ERROR_ON_COPY
            ), """Shouldn't have raised error on copy for unicode"""
        except TypeError:
            raise
        except GLError:
            # expected error, as we don't have a shader there...
            pass


class TestWhereTheResultGoes(GLTestCase):
    """A getter may allocate the result, or fill something the caller passed.

    Both are supported spellings of the same call, and they have to agree: a
    caller migrating from one to the other should not find the numbers change.
    """

    profile = 'compatibility'
    gl_version = (2, 1)

    def test_a_generator_allocates_when_it_is_not_given_somewhere(self):
        self.require_vertex_arrays()
        allocated = one(glGenVertexArrays(1))
        self.assertTrue(int(allocated), 'no name was generated')
        glDeleteVertexArrays(1, object_names(int(allocated)))

    def test_a_generator_fills_a_variable_it_is_given(self):
        self.require_vertex_arrays()
        target = GLuint()
        returned = glGenVertexArrays(1, target)
        self.assertTrue(target.value, 'the caller variable was not written to')
        self.assertTrue(returned)
        glDeleteVertexArrays(1, object_names(int(target.value)))

    def test_a_getter_answers_the_same_either_way(self):
        allocated = glGetFloatv(GL_FOG_COLOR)
        given = (GLfloat * 4)()
        glGetFloatv(GL_FOG_COLOR, given)
        self.assertEqual(list(allocated), list(given))
        self.check_error('glGetFloatv')


class TestWhatARunThatRefusesCopiesGets(GLTestCase):
    """``ERROR_ON_COPY``: the caller has said it will not pay for a conversion.

    PyOpenGL copies a Python sequence into a buffer of the right element type,
    and converts an array whose type does not match.  Both are conveniences a
    program optimising its data path wants to be told about rather than have
    performed, which is what the flag is for -- and what it does had no test at
    the entry-point boundary at all.

    The flag is read while ``OpenGL/arrays/lists.py`` is being imported, so the
    decorator that raises is applied once per process: the two configurations
    are two cases, each skipping under the other.
    """

    profile = 'compatibility'
    gl_version = (2, 1)

    @pytest.mark.skipif(
        not _configflags.ERROR_ON_COPY, reason='the run allows copies'
    )
    def test_a_list_is_refused_rather_than_copied(self):
        with self.assertRaises(error.CopyError):
            glVertex3dv([1.0, 2.0, 3.0])

    @pytest.mark.skipif(
        not _configflags.ERROR_ON_COPY, reason='the run allows copies'
    )
    def test_the_message_says_what_to_pass_instead(self):
        """A caller reading it has to be able to act on it."""
        with self.assertRaises(error.CopyError) as caught:
            glVertex3dv([1.0, 2.0, 3.0])
        message = str(caught.exception)
        self.assertIn('ERROR_ON_COPY', message)
        self.assertIn('numpy', message)

    @pytest.mark.skipif(
        not _configflags.ERROR_ON_COPY, reason='the run allows copies'
    )
    def test_an_array_of_the_right_type_is_still_accepted(self):
        """The flag refuses conversions, not arrays: the fast path still works."""
        glVertex3dv(np.zeros(3, 'd'))
        glVertex3dv((ctypes.c_double * 3)(1.0, 2.0, 3.0))
        self.check_error('passing an array of the declared type')

    @converts_by_copying
    def test_without_it_the_same_list_is_accepted(self):
        glVertex3dv([1.0, 2.0, 3.0])
        self.check_error('passing a list where copies are allowed')


class TestAnOutputArrayIsMeasuredAgainstTheCount(GLTestCase):
    """``glGenTextures(n, array)`` writes ``n`` names, whatever ``array`` holds.

    The count and the array are separate arguments and nothing in the call ties
    them together, so an array shorter than the count is written past the end:
    not an exception but a heap overrun, which surfaces later somewhere
    unrelated.  ``tests/README.md`` calls this out as the recurring
    memory-corrupting class of bug, and it is why ``get_checked`` exists.

    Asserted here rather than in ``test_review_fixes.py``, which asks the same
    question of the C dispatch layer alone: the guard has to hold under
    whichever implementation is selected, and on the pure-ctypes path -- what a
    ``pip install PyOpenGL`` without a compiler runs -- there was none.
    """

    profile = 'compatibility'
    gl_version = (2, 1)

    #: Every form a caller might reasonably pass, since they reach the
    #: converter by different routes: an array of the declared type is used
    #: as-is, one of another type is converted, and a list is built into one.
    def short_arrays(self):
        yield 'declared type', np.zeros(4, 'I')
        yield 'converted type', np.zeros(4, 'i')
        yield 'list', [0, 0, 0, 0]

    def test_an_array_shorter_than_the_count_is_refused(self):
        for label, target in self.short_arrays():
            with self.subTest(passing=label):
                with self.assertRaises((ValueError, TypeError, error.CopyError)):
                    glGenTextures(64, target)

    def test_an_array_long_enough_is_accepted(self):
        """A larger buffer is a caller reusing one, which is ordinary."""
        target = np.zeros(64, 'I')
        glGenTextures(4, target)
        self.check_error('glGenTextures into a larger array')
        glDeleteTextures(4, target)

    def test_asking_for_none_still_allocates(self):
        allocated = glGenTextures(4)
        self.assertEqual(len(allocated), 4)
        glDeleteTextures(4, allocated)
        self.check_error('glGenTextures allocating its own array')


class TestAMemoryViewAsTheSource(GLTestCase):
    """A ``memoryview`` handed to a call that uploads bytes.

    A memoryview is the ordinary way to hand over part of a buffer without
    copying it, and every path that reaches the driver has to measure it the
    same way: the length in bytes, and the address of the first one.  Reading
    either from the wrong place -- the element count where the byte count
    belongs, the view object where the buffer belongs -- hands the driver a
    length longer than the allocation, and it reads off the end of it.

    So each case asserts the size the buffer object ended up with, not merely
    that the call returned.  A wrong length that happens not to fault is the
    same defect one allocation luckier.

    https://github.com/mcfletch/pyopengl/issues/175
    """

    profile = 'core'
    gl_version = (3, 3)

    #: Something with a stride, so a view of it is not the whole of it.
    PAYLOAD = b''.join(bytes([n]) * 4 for n in range(64))

    def setUp(self):
        super().setUp()
        self.buffer = one(glGenBuffers(1))
        glBindBuffer(GL_ARRAY_BUFFER, self.buffer)

    def uploaded_size(self):
        return int(one(glGetBufferParameteriv(GL_ARRAY_BUFFER,
                                              GL_BUFFER_SIZE)))

    def test_a_memoryview_with_an_explicit_size(self):
        view = memoryview(self.PAYLOAD)
        glBufferData(GL_ARRAY_BUFFER, len(view), view, GL_STATIC_DRAW)
        self.check_error('glBufferData(size, memoryview)')
        self.assertEqual(self.uploaded_size(), len(self.PAYLOAD))

    def test_a_memoryview_measuring_itself(self):
        view = memoryview(self.PAYLOAD)
        glBufferData(GL_ARRAY_BUFFER, view, GL_STATIC_DRAW)
        self.check_error('glBufferData(memoryview)')
        self.assertEqual(self.uploaded_size(), len(self.PAYLOAD))

    def test_a_slice_of_a_memoryview(self):
        """A view that is not the whole object, which is what one is for."""
        view = memoryview(self.PAYLOAD)[16:48]
        glBufferData(GL_ARRAY_BUFFER, view, GL_STATIC_DRAW)
        self.check_error('glBufferData(memoryview slice)')
        self.assertEqual(self.uploaded_size(), 32)

    def test_the_bytes_it_uploaded_are_the_bytes_it_was_given(self):
        """Read the buffer back, so this is about the data and not the length."""
        view = memoryview(self.PAYLOAD)
        glBufferData(GL_ARRAY_BUFFER, view, GL_STATIC_DRAW)
        self.check_error('glBufferData(memoryview)')
        got = glGetBufferSubData(GL_ARRAY_BUFFER, 0, len(self.PAYLOAD))
        self.assertEqual(bytes(bytearray(got))[:len(self.PAYLOAD)],
                         self.PAYLOAD)

    def test_the_spellings_agree(self):
        """``bytes`` is the spelling the ticket found to work; a view of the
        same bytes has to reach the driver identically."""
        sizes = []
        for source in (self.PAYLOAD, memoryview(self.PAYLOAD)):
            glBufferData(GL_ARRAY_BUFFER, source, GL_STATIC_DRAW)
            self.check_error(f'glBufferData({type(source).__name__})')
            sizes.append(self.uploaded_size())
        self.assertEqual(sizes[0], sizes[1])


class TestAnOffsetIntoABoundBuffer(GLTestCase):
    """Where the C API says ``const void *`` but means a byte offset.

    ``glVertexAttribPointer``, ``glDrawElements`` and their neighbours take a
    pointer that, with a buffer bound, the driver reads as an offset from the
    start of that buffer rather than as an address.  Zero is the overwhelmingly
    common value and is the one a caller writes as ``0``.

    Refusing the integer is not a way of insisting on ``ctypes.c_void_p``: an
    ``int`` where a pointer is wanted has one meaning here, the message the
    refusal carries names an array-type handler the caller was never trying to
    supply, and the caller cannot tell from it that a cast is what is missing.

    https://github.com/mcfletch/pyopengl/issues/3
    https://github.com/mcfletch/pyopengl/issues/42
    """

    profile = 'core'
    gl_version = (3, 3)

    #: Enough vertices for one triangle, and indices naming them.
    VERTICES: ClassVar[list] = [0.0, 0.0, 1.0, 0.0, 0.0, 1.0]
    INDICES: ClassVar[list] = [0, 1, 2]

    #: The program every draw below runs.  A core profile has no
    #: fixed-function pipeline to fall back on, so a draw with no program in
    #: use is a ``GL_INVALID_OPERATION`` on a driver that says so -- Apple's
    #: does, llvmpipe lets it through -- and what these cases are asking is
    #: whether the offset argument reaches the driver, not what a driver makes
    #: of a draw with nothing to run.
    VERTEX_SHADER = '''#version 330 core
    layout(location=0) in vec2 position;
    void main() { gl_Position = vec4(position * 2.0 - 1.0, 0.0, 1.0); }
    '''
    FRAGMENT_SHADER = '''#version 330 core
    out vec4 colour;
    void main() { colour = vec4(1.0, 0.0, 0.0, 1.0); }
    '''

    def setUp(self):
        super().setUp()
        self.require_vertex_arrays()
        self.vao = one(glGenVertexArrays(1))
        glBindVertexArray(self.vao)
        self.vbo = one(glGenBuffers(1))
        glBindBuffer(GL_ARRAY_BUFFER, self.vbo)
        glBufferData(GL_ARRAY_BUFFER, np.array(self.VERTICES, 'f'),
                     GL_STATIC_DRAW)
        self.ebo = one(glGenBuffers(1))
        glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, self.ebo)
        glBufferData(GL_ELEMENT_ARRAY_BUFFER,
                     np.array(self.INDICES, 'H'), GL_STATIC_DRAW)
        self.program = self.compile_program(
            self.VERTEX_SHADER, self.FRAGMENT_SHADER
        )
        glUseProgram(self.program)
        self.check_error('setting up the buffers and the program')

    def test_vertex_attrib_pointer_takes_an_integer_offset(self):
        glVertexAttribPointer(0, 2, GL_FLOAT, False, 8, 0)
        self.check_error('glVertexAttribPointer at offset 0')

    def test_vertex_attrib_pointer_takes_a_non_zero_integer_offset(self):
        glVertexAttribPointer(0, 2, GL_FLOAT, False, 8, 8)
        self.check_error('glVertexAttribPointer at offset 8')

    def test_a_vertex_attrib_offset_is_an_offset_and_not_a_pointer(self):
        """The quiet half, and the worse one.

        ``glVertexAttribPointer`` accepts an int where ``glDrawElements``
        refuses one, which reads as the first being supported.  It is not: the
        int goes through the array machinery, becomes a one-element array
        holding that number, and the *address of that array* is handed over as
        the offset.  The driver is given a pointer into the heap where a small
        offset was meant, reads nothing an attribute could come from, and
        reports no error -- so the frame comes back empty and nothing anywhere
        says why.

        Drawn and counted rather than merely called, because ``glGetError``
        has nothing to say about it either way.
        """
        glEnableVertexAttribArray(0)

        drawn = {}
        for label, offset in (('c_void_p', ctypes.c_void_p(0)), ('int', 0)):
            glVertexAttribPointer(0, 2, GL_FLOAT, False, 8, offset)
            self.check_error(f'glVertexAttribPointer with {label}')
            glClearColor(0.0, 0.0, 0.0, 1.0)
            glClear(GL_COLOR_BUFFER_BIT)
            glDrawArrays(GL_TRIANGLES, 0, 3)
            self.check_error(f'glDrawArrays after {label}')
            glFinish()
            red = as_bytes(self.read_image())[0::4]
            drawn[label] = sum(1 for value in red if value > 128)

        self.assertTrue(drawn['c_void_p'], 'the c_void_p spelling drew nothing')
        self.assertEqual(
            drawn['int'], drawn['c_void_p'],
            'the integer offset drew %d lit pixels where the c_void_p drew %d'
            % (drawn['int'], drawn['c_void_p']),
        )

    def test_draw_elements_takes_an_integer_offset(self):
        glDrawElements(GL_TRIANGLES, 3, GL_UNSIGNED_SHORT, 0)
        self.check_error('glDrawElements at offset 0')

    def test_draw_elements_takes_a_non_zero_integer_offset(self):
        """One index in, which is two bytes for ``GL_UNSIGNED_SHORT``."""
        glDrawElements(GL_TRIANGLES, 2, GL_UNSIGNED_SHORT, 2)
        self.check_error('glDrawElements at offset 2')

    def test_draw_elements_takes_a_void_pointer(self):
        """The spelling that has always worked, so a fix does not lose it."""
        glDrawElements(GL_TRIANGLES, 3, GL_UNSIGNED_SHORT, ctypes.c_void_p(0))
        self.check_error('glDrawElements with a c_void_p')

    def test_the_two_spellings_of_an_offset_agree(self):
        """A drawn result, so this is about more than the call being accepted.

        An offset silently read as an address would draw from somewhere else,
        or from nothing; the two calls have to put the same pixels down.
        """
        glVertexAttribPointer(0, 2, GL_FLOAT, False, 8, ctypes.c_void_p(0))
        glEnableVertexAttribArray(0)

        frames = []
        for offset in (ctypes.c_void_p(0), 0):
            glClearColor(0.0, 0.0, 0.0, 1.0)
            glClear(GL_COLOR_BUFFER_BIT)
            glDrawElements(GL_TRIANGLES, 3, GL_UNSIGNED_SHORT, offset)
            self.check_error(f'glDrawElements with {offset!r}')
            glFinish()
            frames.append(as_bytes(self.read_image()))
        self.assertTrue(
            frames[0] == frames[1],
            'the integer offset drew a different frame from the c_void_p',
        )


if __name__ == '__main__':
    unittest.main()
