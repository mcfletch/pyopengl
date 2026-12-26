"""Helper class for OpenGL vertex buffer objects (VBOs)

Basic usage:

    my_data = numpy.array( data, 'f')
    my_vbo = vbo.VBO( my_data )
    ...
    my_vbo.bind()
    try:
        ...
        glVertexPointer( my_vbo, ... )
        ...
        glNormalPointer( my_vbo + 12, ... )
    finally:
        my_vbo.unbind()
    
    or 
    
    with my_vbo:
        ...
        glVertexPointer( my_vbo, ... )
        ...
        glNormalPointer( my_vbo + 12, ... )        

The OpenGLContext shader tutorials introduce VBO usage:

    http://pyopengl.sourceforge.net/context/tutorials/shader_intro.xhtml

The module uses either the ARB or the core (OpenGL 1.5) implementation of the
VBO functions.
"""

from OpenGL.arrays.arraydatatype import ArrayDatatype
from OpenGL.arrays.formathandler import FormatHandler
from OpenGL.raw.GL import _types
from OpenGL._scalar import as_int
from OpenGL import dispatch, error, platform
from OpenGL._bytes import bytes, unicode, as_8_bit
import ctypes, logging

_log = logging.getLogger('OpenGL.arrays.vbo')
from OpenGL._bytes import long, integer_types

import weakref
from typing import TYPE_CHECKING, ClassVar

__all__ = ('VBO', 'VBOHandler', 'mapVBO')


class Implementation(object):
    """Base class for the per-API VBO function sets (GL, ARB, GLES2, GLES3)"""

    IMPLEMENTATION_CLASSES: ClassVar[list] = []
    CHOSEN = None

    @classmethod
    def register(cls):
        cls.IMPLEMENTATION_CLASSES.append(cls)

    @classmethod
    def get_implementation(cls, *args):
        if cls.CHOSEN is None:
            for possible in cls.IMPLEMENTATION_CLASSES:
                implementation = possible()
                if possible:
                    Implementation.CHOSEN = implementation
                    break
        return cls.CHOSEN

    EXPORTED_NAMES = '''glGenBuffers
    glBindBuffer 
    glBufferData 
    glBufferSubData 
    glDeleteBuffers
    glMapBuffer
    glUnmapBuffer
    GL_STATIC_DRAW
    GL_STATIC_READ
    GL_STATIC_COPY
    GL_DYNAMIC_DRAW
    GL_DYNAMIC_READ
    GL_DYNAMIC_COPY
    GL_STREAM_DRAW
    GL_STREAM_READ
    GL_STREAM_COPY
    GL_ARRAY_BUFFER
    GL_ELEMENT_ARRAY_BUFFER
    GL_UNIFORM_BUFFER
    GL_TEXTURE_BUFFER
    GL_TRANSFORM_FEEDBACK_BUFFER'''.split()
    available = False

    def bind_names(self, *sources):
        """Set each of EXPORTED_NAMES from the first of ``sources`` that has it

        A name is looked up as written and then with the ``OES`` suffix.  A
        function that no source has raises :exc:`AttributeError`; a constant
        that none has is one the API lacks, and is left unset.
        """
        for name in self.EXPORTED_NAMES:
            for source in sources:
                value = getattr(source, name, getattr(source, name + 'OES', None))
                if value is not None:
                    setattr(self, name, value)
                    break
            else:
                if name.startswith('gl'):
                    raise AttributeError(
                        'No buffer object function %s in %s'
                        % (name, ', '.join(source.__name__ for source in sources))
                    )

    def _arbname(self, name):
        return (
            (name.startswith('gl') and name.endswith('ARB'))
            or (name.startswith('GL_') and name.endswith('ARB'))
        ) and (name != 'glInitVertexBufferObjectARB')

    def basename(self, name):
        if name.endswith('_ARB'):
            return name[:-4]
        elif name.endswith('ARB'):
            return name[:-3]
        else:
            return name

    def __nonzero__(self):
        return self.available

    __bool__ = __nonzero__

    def deleter(self, buffers, key, owner):
        """Return a callback that deletes the given buffers

        owner - the :func:`OpenGL.dispatch.context_identity` of the context
            the buffers were made in; they are deleted only while that same
            context is current
        """
        # Bound locally so module teardown cannot set them to None and raise.
        nfe = error.NullFunctionError
        gluint = _types.GLuint
        current_identity = dispatch.context_identity

        def doBufferDeletion(*args, **named):
            # A deleter runs from a weakref callback, on whichever thread the
            # garbage collector runs.  In a program that loads in the
            # background this is often a worker thread with no GL context
            # current.  In a program with several contexts, another context
            # may be current.  Buffer names belong to the context that made
            # them, and each context numbers its own from 1.  With no context
            # current, the call does nothing or, on some drivers, crashes the
            # process.  With another context current, it deletes that
            # context's buffer with the same number.  So the names are deleted
            # only in their own context, identified by context identity
            # because the driver reuses handles.  Elsewhere they are dropped,
            # and the driver frees them with their context.
            try:
                deletable = owner is not None and current_identity() is owner
            except Exception:  # noqa: BLE001 at interpreter shutdown any global it reads may already be None
                # During interpreter shutdown the globals it reads may already
                # be None, and nothing can be freed.
                deletable = False
            while buffers:
                try:
                    buffer = buffers.pop()
                except IndexError as err:
                    break
                else:
                    if not deletable:
                        continue
                    try:
                        # An array-compatible type avoids ERROR_ON_COPY errors.
                        buf = gluint(buffer)
                        self.glDeleteBuffers(1, buf)
                    except (AttributeError, nfe, TypeError) as err:
                        pass
            try:
                self._DELETERS_.pop(key)
            except KeyError as err:
                pass

        return doBufferDeletion

    _DELETERS_: ClassVar[dict] = {}


get_implementation = Implementation.get_implementation

from OpenGL import acceleratesupport


def _accelerated():
    """Return OpenGL_accelerate's ``vbo`` module, or None if it is unavailable"""
    if not acceleratesupport.ACCELERATE_AVAILABLE:
        return None
    try:
        from OpenGL_accelerate import vbo
    except ImportError:
        _log.warning("Unable to load VBO accelerator from OpenGL_accelerate")
        return None
    return vbo


_ACCELERATED = _accelerated()
# A type checker reads the Python classes: OpenGL_accelerate's have the same
# interface and ship no declarations of their own.
if TYPE_CHECKING or _ACCELERATED is None:

    class VBO(object):
        """Buffer object that array-handling routines accept as an argument

        Test whether VBOs are supported through the implementation:

            if bool(vbo.get_implementation()):
                # vbo version of code
            else:
                # fallback version of code
        """

        copied = False
        _no_cache_ = True  # do not cache in context data arrays

        def __init__(
            self,
            data,
            usage='GL_DYNAMIC_DRAW',
            target='GL_ARRAY_BUFFER',
            size=None,
        ):
            """Create a VBO holding ``data``

            data - PyOpenGL-compatible array-data structure, numpy arrays, ctypes arrays, etc.
            usage - OpenGL usage constant describing expected data-flow patterns (this is a hint
                to the GL about where/how to cache the data)

                GL_STATIC_DRAW_ARB
                GL_STATIC_READ_ARB
                GL_STATIC_COPY_ARB
                GL_DYNAMIC_DRAW_ARB
                GL_DYNAMIC_READ_ARB
                GL_DYNAMIC_COPY_ARB
                GL_STREAM_DRAW_ARB
                GL_STREAM_READ_ARB
                GL_STREAM_COPY_ARB

                DRAW constants suggest to the card that the data will be primarily used to draw
                on the card.  READ that the data will be read back into the GL.  COPY means that
                the data will be used both for DRAW and READ operations.

                STATIC suggests that the data will only be written once (or a small number of times).
                DYNAMIC suggests that the data will be used a small number of times before being
                discarded.
                STREAM suggests that the data will be updated approximately every time that it is
                used (that is, it will likely only be used once).

            target - VBO target to which to bind (array or indices)
                GL_ARRAY_BUFFER - array-data binding
                GL_ELEMENT_ARRAY_BUFFER - index-data binding
                GL_UNIFORM_BUFFER - used to pass mid-size arrays of data packed into a buffer
                GL_TEXTURE_BUFFER - used to pass large arrays of data as a pseudo-texture
                GL_TRANSFORM_FEEDBACK_BUFFER - used to receive transformed vertices for processing

            size - number of bytes. If omitted, ``arrayByteCount`` determines it.
                It is required for opaque data sources such as ctypes pointers.
            """
            self.usage = usage
            self.set_array(data, size)
            self.target = target
            self.buffers = []
            self._copy_segments = []

        _I_ = None
        implementation = property(
            get_implementation,
        )

        def resolve(self, value):
            """Return the GL constant named by ``value``; other values pass through"""
            if isinstance(value, (bytes, unicode)):
                return getattr(self.implementation, self.implementation.basename(value))
            return value

        def set_array(self, data, size=None):
            """Replace the whole data array with ``data``

            data - PyOpenGL-compatible array-data structure, numpy arrays, ctypes arrays, etc.
            size - number of bytes. If omitted, ``arrayByteCount`` determines it.
                It is required for opaque data sources such as ctypes pointers.
            """
            self.data = data
            self.copied = False
            if size is not None:
                self.size = size
            elif self.data is not None:
                self.size = ArrayDatatype.arrayByteCount(self.data)

        def __setitem__(self, slice, array):
            """Set a slice of the array and, if already copied, of the VBO

            slice - the Python slice object selecting where the data is
                copied into the vbo/array
            array - array-compatible source of the data. Its format must
                match the internal data array, otherwise the amount of data
                copied is wrong.

            The GL sees the buffer as bytes, so the slice is converted to a
            byte range before it is copied.
            """
            if slice.step and not slice.step == 1:
                raise NotImplementedError(
                    """Don't know how to map stepped arrays yet"""
                )
            # TODO: handle e.g. mapping character data into an integer data-set
            data = ArrayDatatype.asArray(array)
            # data_length = ArrayDatatype.arrayByteCount(array)
            start = slice.start or 0
            stop = slice.stop or len(self.data)
            if start < 0:
                start += len(self.data)
                start = max((start, 0))
            if stop < 0:
                stop += len(self.data)
                stop = max((stop, 0))
            self.data[slice] = data
            if self.copied and self.buffers:
                if start - stop == len(self.data):
                    # re-copy the whole data-set
                    self.copied = False
                elif len(data):
                    # The array must match the structure of the array being
                    # copied into, and "size" must match the amount copied in.
                    # A 2D array may need several mappings to copy into the
                    # memory area.

                    # step size from the dimensions and base size
                    size = ArrayDatatype.arrayByteCount(self.data[0])
                    # baseSize = ArrayDatatype.unitSize( data )
                    # byte offsets
                    start *= size
                    stop *= size
                    # the copy is deferred until bind
                    self._copy_segments.append((start, (stop - start), data))

        def __len__(self):
            """Return the length of the data array"""
            return len(self.data)

        def __getattr__(self, key):
            """Delegate failing attribute lookups to the data array"""
            if key not in (
                'data',
                'usage',
                'target',
                'buffers',
                'copied',
                '_I_',
                'implementation',
                '_copy_segments',
            ):
                return getattr(self.data, key)
            else:
                raise AttributeError(key)

        def create_buffers(self):
            """Create the internal buffer(s)"""
            assert not self.buffers, """Already created the buffer"""
            # Uses `as_int`, because `SIZE_1_ARRAY_UNPACK` decides whether
            # a call that makes one object returns the name or a
            # one-element array holding it.  The caller sets that flag, so
            # both forms are accepted.
            self.buffers = [as_int(self.implementation.glGenBuffers(1))]
            self.target = self.resolve(self.target)
            self.usage = self.resolve(self.usage)
            self.implementation._DELETERS_[id(self)] = weakref.ref(
                self,
                self.implementation.deleter(
                    self.buffers, id(self), dispatch.context_identity()
                ),
            )
            return self.buffers

        def copy_data(self):
            """Copy the data into the GL buffer if the GL copy is out of date

            The whole data set goes over with glBufferData. Segments changed
            after the first copy go over with glBufferSubData.
            """
            assert self.buffers, """Should do create_buffers before copy_data"""
            if self.copied:
                if self._copy_segments:
                    while self._copy_segments:
                        start, size, data = self._copy_segments.pop(0)
                        dataptr = ArrayDatatype.voidDataPointer(data)
                        self.implementation.glBufferSubData(
                            self.target, start, size, dataptr
                        )
            else:
                if self.data is not None and self.size is None:
                    self.size = ArrayDatatype.arrayByteCount(self.data)
                self.implementation.glBufferData(
                    self.target,
                    self.size,
                    self.data,
                    self.usage,
                )
                self.copied = True

        def delete(self):
            """Delete this buffer explicitly"""
            if self.buffers:
                while self.buffers:
                    try:
                        # An array instead of the bare name, as in the deleter
                        # that runs at collection.  With ERROR_ON_COPY set, a
                        # bare int is refused and the buffer could not be
                        # deleted.
                        name = _types.GLuint(self.buffers.pop(0))
                        self.implementation.glDeleteBuffers(1, name)
                    except (AttributeError, error.NullFunctionError) as err:
                        pass

        def __int__(self):
            """Return the buffer name, creating the buffer if needed"""
            if not self.buffers:
                self.create_buffers()
            return self.buffers[0]

        def bind(self):
            """Bind this buffer for use in vertex calls

            The buffer is created first if it does not exist. After binding,
            ``copy_data`` runs.
            """
            if not self.buffers:
                self.create_buffers()
            self.implementation.glBindBuffer(self.target, self.buffers[0])
            self.copy_data()

        def unbind(self):
            """Unbind the buffer (make normal array operations active)"""
            self.implementation.glBindBuffer(self.target, 0)

        def __add__(self, other):
            """Return a VBOOffset of this VBO plus an integer"""
            if hasattr(other, 'offset'):
                other = other.offset
            assert isinstance(
                other, integer_types
            ), """Only know how to add integer/long offsets"""
            return VBOOffset(self, other)

        __enter__ = bind

        def __exit__(self, exc_type=None, exc_val=None, exc_tb=None):
            """Unbind the buffer on leaving the ``with`` block"""
            self.unbind()
            return False  # exceptions propagate

    class VBOOffset(object):
        """Offset into a VBO instance

        ``my_vbo + int`` creates it. Operations that take a VBO accept it and
        pass the integer offset to the GL.
        """

        def __init__(self, vbo, offset):
            """Store the vbo and its offset (unsigned integer)"""
            self.vbo = vbo
            self.offset = offset

        def __getattr__(self, key):
            """Delegate undefined attributes, except ``vbo``, to the VBO"""
            if key != 'vbo':
                return getattr(self.vbo, key)
            raise AttributeError('No %r key in VBOOffset' % (key,))

        def __add__(self, other):
            """Return a VBOOffset of the same VBO, offset by ``other``

            The new offset is ``self.offset + other.offset`` if ``other`` has an
            offset, otherwise ``self.offset + other``.
            """
            if hasattr(other, 'offset'):
                other = other.offset
            return VBOOffset(self.vbo, self.offset + other)

    class VBOHandler(FormatHandler):
        """Format handler for VBO instances passed as array data

        It is registered with PyOpenGL when this module is imported.
        """

        vp0 = ctypes.c_void_p(0)

        def dataPointer(self, instance):
            """Return 0, a NULL pointer, so the GL uses the bound buffer"""
            return 0

        def from_param(self, instance, typeCode=None):
            """Return ``c_void_p(0)``"""
            return self.vp0

        def zeros(self, dims, typeCode):
            """Raise NotImplementedError; VBO output is unsupported"""
            raise NotImplementedError("""Don't have VBO output support yet""")

        ones = zeros

        def asArray(self, value, typeCode=None):
            """Return ``value`` unchanged"""
            return value

        def arrayToGLType(self, value):
            """Return the GL type of the VBO's data array"""
            return ArrayDatatype.arrayToGLType(value.data)

        def arrayByteCount(self, value):
            return ArrayDatatype.arrayByteCount(value.data)

        def arraySize(self, value, typeCode=None):
            """Return the size of the VBO's data array"""
            return ArrayDatatype.arraySize(value.data)

        def unitSize(self, value, typeCode=None):
            """Return the unit size of the data array, if it can be determined"""
            return ArrayDatatype.unitSize(value.data)

        def dimensions(self, value, typeCode=None):
            """Return the dimensions of the data array, if they can be determined"""
            return ArrayDatatype.dimensions(value.data)

    class VBOOffsetHandler(VBOHandler):
        """Format handler for VBOOffset instances passed as array data

        It is registered when this module is imported.
        """

        def dataPointer(self, instance):
            """Return the offset of the instance"""
            return instance.offset

        def from_param(self, instance, typeCode=None):
            """Return ``c_void_p(instance.offset)``"""
            return ctypes.c_void_p(instance.offset)

else:
    VBO = _ACCELERATED.VBO
    VBOOffset = _ACCELERATED.VBOOffset
    VBOHandler = _ACCELERATED.VBOHandler
    VBOOffsetHandler = _ACCELERATED.VBOOffsetHandler


_cleaners = {}


def _cleaner(vbo):
    """Return a callback that unmaps ``vbo.target`` when the mapped array is collected"""

    def clean(ref):
        try:
            _cleaners.pop(vbo)
        except Exception as err:
            pass
        else:
            vbo.implementation.glUnmapBuffer(vbo.target)

    return clean


def mapVBO(vbo, access=0x88BA):  # GL_READ_WRITE
    """Return a numpy array mapped onto the given buffer

    Method taken from:
     http://www.mail-archive.com/numpy-discussion@lists.sourceforge.net/msg01161.html

    This API is experimental and may be removed in a future release.

    The ctypes cast comes from a comment by 'sashimi' on the author's blog.
    """
    from numpy import frombuffer

    vp = vbo.implementation.glMapBuffer(vbo.target, access)
    # TODO: each format handler should convert the pointer itself.
    vp_array = ctypes.cast(vp, ctypes.POINTER(ctypes.c_byte * vbo.size))
    # The raw ctypes.c_byte array could be returned instead.
    array = frombuffer(vp_array, 'B')
    _cleaners[vbo] = weakref.ref(array, _cleaner(vbo))
    return array
