"""``forget_context`` for a current context that holds an error nobody has read.

The debug callback is removed with GL calls.  An error of an unchecked call
made earlier is still in the context's queue then, and belongs to none of them.
A context with no callback, such as one on macOS, which has no ``GL_KHR_debug``,
gets no GL call from ``forget_context``, and its error stays for the program.
"""

import OpenGL.GL as GL
import pytest
from OpenGL import _configflags, dispatch, platform
from glcontext import Context

#: An enum ``glEnable`` refuses.
NOT_A_CAPABILITY = 0xDEAD


@pytest.mark.parametrize('debug_output', [True, False])
def test_an_unread_error_is_not_raised_by_forget_context(debug_output, monkeypatch):
    monkeypatch.setattr(_configflags, 'ERROR_DEBUG_OUTPUT', debug_output)
    context = Context()
    try:
        handle = platform.PLATFORM.GetCurrentContext()
        dispatch.make_current(handle)
        GL.glGetString(GL.GL_VERSION)
        has_callback = dispatch._as_address(handle) in dispatch._installed_callbacks
        assert debug_output or not has_callback
        # The driver's own entry point, which PyOpenGL does not check.
        platform.PLATFORM.GL.glEnable(NOT_A_CAPABILITY)
        dispatch.forget_context(handle)
        assert dispatch._as_address(handle) not in dispatch._installed_callbacks
        left = platform.PLATFORM.GL.glGetError()
        assert left == (GL.GL_NO_ERROR if has_callback else GL.GL_INVALID_ENUM)
    finally:
        context.release()
