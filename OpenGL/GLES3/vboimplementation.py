from OpenGL.arrays import vbo
from OpenGL.GLES2.VERSION import GLES2_2_0
from OpenGL.GLES3.VERSION import GLES3_3_0
# GLES3_3_0 holds what ES 3.0 added.  The buffer functions of ES 2.0 are in
# GLES2_2_0, and glMapBuffer is GL_OES_mapbuffer's, an ES 2.0 extension with
# no ES 3 package of its own.
from OpenGL.GLES2.OES import mapbuffer

class Implementation( vbo.Implementation ):
    """OpenGL-based implementation of VBO interfaces"""
    def __init__( self ):
        self.bind_names(GLES3_3_0, GLES2_2_0, mapbuffer)
        if GLES2_2_0.glBufferData:
            self.available = True
Implementation.register()
