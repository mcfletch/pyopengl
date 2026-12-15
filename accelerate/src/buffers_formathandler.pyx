"""Cython memoryview implementation of buffer-api format handler"""
#cython: language_level=3

from ctypes import c_void_p
from OpenGL_accelerate.formathandler cimport FormatHandler
import traceback, weakref
from OpenGL.error import CopyError
from OpenGL._bytes import bytes,unicode

# Following is from the old python_buffer.pxd
cdef extern from "Python.h":

    cdef enum:
        PyBUF_SIMPLE,
        PyBUF_WRITABLE,
        PyBUF_WRITEABLE, # backwards compatability
        PyBUF_FORMAT,
        PyBUF_ND,
        PyBUF_STRIDES,
        PyBUF_C_CONTIGUOUS,
        PyBUF_F_CONTIGUOUS,
        PyBUF_ANY_CONTIGUOUS,
        PyBUF_INDIRECT,
        PyBUF_CONTIG,
        PyBUF_CONTIG_RO,
        PyBUF_STRIDED,
        PyBUF_STRIDED_RO,
        PyBUF_RECORDS,
        PyBUF_RECORDS_RO,
        PyBUF_FULL,
        PyBUF_FULL_RO,
        PyBUF_SHADOW

    bint PyObject_CheckBuffer(object obj)

    int PyObject_GetBuffer(object obj, Py_buffer *view, int flags) except -1
    void PyBuffer_Release(object obj, object view)
    void* PyBuffer_GetPointer(Py_buffer *view, Py_ssize_t *indices)
    int PyObject_CopyToObject(object obj, void *buf, Py_ssize_t len, char fortran) except -1
    bint PyBuffer_IsContiguous(Py_buffer *view, char fort)
    
    object PyMemoryView_FromObject(object obj)
    object PyMemoryView_FromBuffer(Py_buffer *view)

    bint PyMemoryView_Check(object obj)
    Py_buffer *PyMemoryView_GET_BUFFER(object obj)

cdef class MemoryviewHandler(FormatHandler):
    cdef public dict array_to_gl_constant
    cdef public dict gl_constant_to_array
    isOutput = True
    
    def __init__( self, ERROR_ON_COPY=None, a_to_gl=None ):
        if ERROR_ON_COPY is None:
            from OpenGL import _configflags
            ERROR_ON_COPY = _configflags.ERROR_ON_COPY
        if a_to_gl is None:
            try:
                from OpenGL.arrays._arrayconstants import ARRAY_TO_GL_TYPE_MAPPING
            except ImportError as err:
                raise RuntimeError( "Unable to load array constants" )
            a_to_gl = ARRAY_TO_GL_TYPE_MAPPING
        self.ERROR_ON_COPY = ERROR_ON_COPY
        self.array_to_gl_constant = a_to_gl

    cdef object c_as_memoryview( self, object instance ):
        """Return instance as a memoryview of the same memory"""
        if not PyMemoryView_Check( instance ):
            instance = PyMemoryView_FromObject( instance )
        return instance
    cdef c_from_param( self, object instance, object typeCode ):
        """simple function-based from_param"""
        if not PyMemoryView_Check( instance ):
            raise TypeError( '''Need a MemoryView instance in from_param (call asArray first)''' )
        return c_void_p( self.c_dataPointer( instance ) )
    cdef c_dataPointer( self, object instance ):
        """Return the address of the data

        Raises BufferError for a view which is not C-contiguous.  The GL reads
        and writes consecutive bytes from this address, which are not the
        items of a stepped view, and run past the buffer of a reversed one.
        """
        cdef Py_buffer * buffer
        # `view` keeps the memoryview alive; see `c_arraySize`.
        view = self.c_as_memoryview( instance )
        buffer = PyMemoryView_GET_BUFFER( view )
        if not PyBuffer_IsContiguous( buffer, b'C' ):
            raise BufferError( 'memoryview: underlying buffer is not C-contiguous' )
        return <size_t> buffer.buf
    cdef c_zeros( self, object dims, object typeCode ):
        """Create an array initialized to zeros"""
        raise NotImplementedError( "Need to use a subclass to get zeros support" )
    cdef c_arraySize( self, object instance, object typeCode ):
        """Retrieve array size reference"""
        cdef Py_buffer * buffer
        # `view` holds the memoryview for as long as `buffer` points into it.
        # `c_as_memoryview` builds one where the instance is not already a
        # memoryview, and a temporary of it lives only to the end of the
        # statement that made it -- so reading through `buffer` on the next
        # line reads a Py_buffer inside a freed object.
        view = self.c_as_memoryview( instance )
        buffer = PyMemoryView_GET_BUFFER( view )
        return buffer.len//buffer.itemsize
    cdef c_arrayByteCount( self, object instance ):
        """Given a data-value, calculate number of bytes required to represent"""
        return PyMemoryView_GET_BUFFER( self.c_as_memoryview( instance ) ).len
        
    cdef c_arrayToGLType( self, object instance ):
        """Given a value, guess OpenGL type of the corresponding pointer"""
        cdef Py_buffer * buffer
        # `view` keeps the memoryview alive; see `c_arraySize`.
        view = self.c_as_memoryview( instance )
        buffer = PyMemoryView_GET_BUFFER( view )
        cdef object constant = self.array_to_gl_constant.get( buffer.format )
        if constant is None:
            if isinstance(buffer.format,bytes):
                constant = self.array_to_gl_constant.get(buffer.format.decode('utf-8'))
        if constant is None:
            raise TypeError(
                """Don't know GL type for array of type %r, known types: %s\nvalue:%s"""%(
                    buffer.format, self.array_to_gl_constant.keys(), buffer.format,
                )
            )
        return constant
        
    cdef c_asArray( self, object instance, object typeCode ):
        """Retrieve the given value as a (contiguous) array of type typeCode"""
        return self.c_as_memoryview( instance )
#        cdef Py_buffer * buffer
#        cdef object result
#        result = self.c_as_memoryview( instance )
#        buffer = PyMemoryView_GET_BUFFER( result )
#        actual_type = self.array_to_gl_constant.get( buffer.format, self.array_to_gl_constant )
#        if actual_type != typeCode:
#            raise TypeError( 'Incompatible type: %s, needed %s', buffer.format, typeCode )
#        return result
    cdef c_unitSize( self, object instance, typeCode ):
        """Retrieve last dimension of the array"""
        cdef Py_buffer * buffer
        view = self.c_as_memoryview( instance )
        buffer = PyMemoryView_GET_BUFFER( view )
        return buffer.shape[buffer.ndim-1]
    cdef c_dimensions( self, object instance ):
        """Retrieve full set of dimensions for the array as tuple"""
        cdef Py_buffer * buffer
        # `view` keeps the memoryview alive; see `c_arraySize`.
        view = self.c_as_memoryview( instance )
        buffer = PyMemoryView_GET_BUFFER( view )
        cdef dim = 0
        cdef list result
        result = []
        for dim in range(buffer.ndim):
            result.append( buffer.shape[dim] )
        # A tuple, as the shape of an array is everywhere else here and as
        # `OpenGL.arrays.buffers.BufferHandler.dimensions` answers.
        return tuple( result )
