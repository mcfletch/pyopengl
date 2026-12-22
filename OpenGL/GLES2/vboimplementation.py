from OpenGL.arrays import vbo
from OpenGL.GLES2.VERSION import GLES2_2_0
from OpenGL.GLES2.OES import mapbuffer

class Implementation( vbo.Implementation ):
    """OpenGL-based implementation of VBO interfaces"""
    def __init__( self ):
        self.bind_names(GLES2_2_0, mapbuffer)
        if GLES2_2_0.glBufferData:
            self.available = True
Implementation.register()
