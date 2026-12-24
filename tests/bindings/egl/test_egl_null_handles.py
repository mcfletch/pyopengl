"""A null handle a call returns compares equal to its ``EGL_NO_*`` sentinel.

``eglGetCurrentContext() == EGL_NO_CONTEXT`` is how a program asks whether a
context is current.  A handle compares equal only to a handle of its type, so
both implementations have to return a null handle object rather than None.
"""

import pytest
from childenv import run_in_child

pytest.importorskip('OpenGL.EGL', exc_type=ImportError)

#: Run in a fresh interpreter, where nothing has made a context current.
NOTHING_CURRENT = """
from OpenGL import EGL
for returned, sentinel in (
    (EGL.eglGetCurrentContext(), EGL.EGL_NO_CONTEXT),
    (EGL.eglGetCurrentDisplay(), EGL.EGL_NO_DISPLAY),
    (EGL.eglGetCurrentSurface(EGL.EGL_DRAW), EGL.EGL_NO_SURFACE),
):
    assert returned == sentinel, repr(returned)
    assert not returned, repr(returned)
"""


def test_with_nothing_current_each_query_returns_its_sentinel():
    completed = run_in_child(NOTHING_CURRENT, check=False, PYOPENGL_PLATFORM='egl')
    # The child forces the EGL platform, so the parent's own platform cannot say whether it loads.
    if 'found no EGL library' in completed.stderr:
        pytest.skip('this machine has no EGL library')
    assert completed.returncode == 0, completed.stderr[-3000:]
