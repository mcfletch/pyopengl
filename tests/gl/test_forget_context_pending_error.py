"""``forget_context`` for a current context that holds an error nobody has read.

The debug callback is removed with GL calls.  An error of an unchecked call
made earlier is still in the context's queue then, and belongs to none of them.
"""

import OpenGL.GL as GL
from OpenGL import dispatch, platform
from glcontext import Context

#: An enum ``glEnable`` refuses.
NOT_A_CAPABILITY = 0xDEAD


def test_an_unread_error_is_not_raised_by_forget_context():
    context = Context()
    try:
        handle = platform.PLATFORM.GetCurrentContext()
        dispatch.make_current(handle)
        GL.glGetString(GL.GL_VERSION)
        # The driver's own entry point, which PyOpenGL does not check.
        platform.PLATFORM.GL.glEnable(NOT_A_CAPABILITY)
        dispatch.forget_context(handle)
        assert dispatch._as_address(handle) not in dispatch._installed_callbacks
        assert GL.glGetError() == GL.GL_NO_ERROR
    finally:
        context.release()
