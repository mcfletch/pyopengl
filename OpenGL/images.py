"""Image and texture support.

This module provides the Pan-OpenGL operations OpenGL image handling needs.
Most of the code sets OpenGL parameters so that Python's usual assumptions
about data ordering hold, which eases interaction with projects such as PIL
or Numpy.

Three pieces of information control how the system processes an image:

    format - this is the pixel format, such as GL_RGB/GL_RED/GL_ABGR_EXT
    dims - tuple of dimensions for the image, (width,height,depth) order
    type - the storage data-type for the image, normally GL_UNSIGNED_BYTE
        when working in Python. Any standard OpenGL image type can be used
        for data in another format.
    
    OpenGL.UNSIGNED_BYTE_IMAGES_AS_STRING - if this global value is set,
        glReadPixels and glGetTexImage return unsigned byte images as a
        string instead of the default array format.

Attributes:

    COMPONENT_COUNTS - how many units of a storage type one unit of a
        given format needs
    
    TYPE_TO_ARRAYTYPE - maps Image storage types to their array data-type
        constants, e.g. GL_UNSIGNED_SHORT_4_4_4_4 to GL_UNSIGNED_SHORT, so
        the standard array types can manipulate image arrays.
    
    RANK_PACKINGS - commands that set up default array-transfer
        operations for an array of the given rank.

New image formats and types must be registered in these tables. Extension
modules that add image types or formats alter the tables above.

    XXX Should be an API to handle that instead of direct modification.

"""
from OpenGL import arrays
from OpenGL.arrays import _arrayconstants
from OpenGL import error
from OpenGL import _configflags
import ctypes

def SetupPixelRead( format, dims, type):
    """Return a target array for a pixel read, after setting the transfer mode.
    
    Calls setupDefaultTransferMode and rankPacking, then returns
    createTargetArray for the parameters.
    """
    setupDefaultTransferMode()
    # XXX this is wrong? dims may grow or it may not, depends on whether
    # the format can fit in the type or not, but rank is a property of the 
    # image itself?  Don't know, should test.
    rankPacking( len(dims)+1 )
    return createTargetArray( format, dims, type )

def setupDefaultTransferMode( ):
    """Set the pixel transfer mode to the structure PyOpenGL assumes for arrays.
    
    OpenGL-ctypes and PyOpenGL assume image data is in non-byte-swapped
    order, with big-endian ordering of bytes (which seldom matters in image
    data).  That holds for Python libraries which expose byte arrays.

    The state is desktop OpenGL's, so the desktop entry points are imported
    here, and a program that uses only OpenGL ES never loads them.
    """
    from OpenGL.raw.GL.VERSION import GL_1_1 as _simple
    try:
        _simple.glPixelStorei(_simple.GL_PACK_SWAP_BYTES, 0)
        _simple.glPixelStorei(_simple.GL_PACK_LSB_FIRST, 0)
    except error.GLError:
        # GLES doesn't support pixel storage swapping...
        pass
        
def rankPacking( rank ):
    """Set the pixel-transfer modes for an image "rank" (number of dims).
    
    Issues the glPixelStorei calls listed in RANK_PACKINGS for the rank.
    """
    for func,which,arg in RANK_PACKINGS[rank]:
        try:
            func(which,arg)
        except error.GLError:
            pass

def createTargetArray( format, dims, type ):
    """Return a zeroed storage array for the given parameters.
    
    If the storage type needs more than one unit per format pixel, dims is
    extended by 1. RGB with GL_UNSIGNED_BYTE gives an array of dims + (3,)
    dimensions.  COMPONENT_COUNTS controls which formats produce larger
    dimensions.  The secondary table TIGHT_PACK_FORMATS overrides this, so
    types registered there return a dims-shaped value.  They raise
    ValueError for a format whose component count exceeds the one they define.
    
    The base storage type must provide a zeros method, which needs a
    registered default array implementation for the storage type.  The default
    installation of OpenGL-ctypes returns Numpy arrays.
    """
    # calculate the number of storage elements required to store 
    # a single pixel of format, that's the dimension of the resulting array
    componentCount = formatToComponentCount( format )
    if componentCount > 1:
        if type not in TIGHT_PACK_FORMATS:
            # requires multiple elements to store a single pixel (common)
            # e.g. byte array (typeBits = 8) with RGB (24) or RGBA (32)
            dims += (componentCount, )
        elif TIGHT_PACK_FORMATS[ type ] < componentCount:
            raise ValueError(
                """Image type: %s supports %s components, but format %s requires %s components"""%(
                    type,
                    TIGHT_PACK_FORMATS[ type ],
                    format,
                    componentCount,
                )
            )
    arrayType = arrays.GL_CONSTANT_TO_ARRAY_TYPE[ TYPE_TO_ARRAYTYPE.get(type,type) ]
    return arrayType.zeros( dims )

def formatToComponentCount( format ):
    """Return the number of components per pixel for an OpenGL image format."""
    size = COMPONENT_COUNTS.get( format )
    if size is None:
        raise ValueError( """Unrecognised image format: %r"""%(format,))
    return size

def returnFormat( data, type ):
    """Return ``data``, converted to a string for PyOpenGL 2.x compatibility.
    
    OpenGL.UNSIGNED_BYTE_IMAGES_AS_STRING controls whether the conversion
    happens.
    """
    if _configflags.UNSIGNED_BYTE_IMAGES_AS_STRING:
        if type == _arrayconstants.GL_UNSIGNED_BYTE:
            if hasattr( data, 'tobytes' ):
                return data.tobytes()
            elif hasattr( data, 'tostring' ):
                return data.tostring()
            elif hasattr( data, 'raw' ):
                return data.raw 
            elif hasattr( data, '_type_' ):
                s = ctypes.string_at( ctypes.cast( data, ctypes.c_voidp ), ctypes.sizeof( data ))
                result = s[:] # copy into a new string
                return result
    return data


COMPONENT_COUNTS = {
    # Image-format-constant: number-of-components (integer)
}
TYPE_TO_BITS = { 
    # GL-image-storage-type-constant: number-of-bits (integer)
}
TYPE_TO_ARRAYTYPE = { 
    # GL-image-storage-type-constant: GL-datatype (constant)
}
TIGHT_PACK_FORMATS = {
}
RANK_PACKINGS = {
    # rank (integer): list of (function,**arg) to setup for that rank
}
