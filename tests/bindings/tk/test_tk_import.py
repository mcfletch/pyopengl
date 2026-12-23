"""What importing ``OpenGL.Tk`` needs of the platform.

A process that runs OpenGL ES or Vulkan has no desktop OpenGL library to load,
and imports ``OpenGL.Tk`` for its widgets.  Each case runs in an interpreter of
its own, where the desktop modules refuse to import.
"""

import subprocess
import sys
import textwrap

import pytest

pytest.importorskip('tkinter')

REFUSE_DESKTOP_GL = '''
import sys


class Refuse:
    def find_spec(self, name, path=None, target=None):
        if name in ('OpenGL.GL', 'OpenGL.GLU') or name.startswith(('OpenGL.GL.', 'OpenGL.GLU.')):
            raise ImportError('desktop OpenGL was imported: %s' % name)


sys.meta_path.insert(0, Refuse())
'''


def run(code):
    program = REFUSE_DESKTOP_GL + textwrap.dedent(code)
    done = subprocess.run([sys.executable, '-c', program], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr


def test_the_widgets_import_without_desktop_opengl():
    run('''
        from OpenGL.Tk import ContextAttributes, GLFrame, NativeFrame, TkContextError
        import OpenGL.Tk
        assert OpenGL.Tk.Tk and OpenGL.Tk.Frame
        assert 'OpenGL.Tk.togl' not in sys.modules
    ''')


def test_the_togl_widgets_are_there_when_asked_for():
    """``RawOpengl`` draws with the fixed-function pipeline and needs ``OpenGL.GL``."""
    done = subprocess.run(
        [sys.executable, '-c', textwrap.dedent('''
            import OpenGL.Tk
            assert OpenGL.Tk.RawOpengl is OpenGL.Tk.togl.RawOpengl
            from OpenGL.Tk import *
            assert Opengl and Togl and loadTogl and TOGL_NORMAL == 1
        ''')], capture_output=True, text=True, timeout=120)
    assert done.returncode == 0, done.stderr


def test_an_unknown_name_is_an_attribute_error():
    run('''
        import OpenGL.Tk
        assert not hasattr(OpenGL.Tk, 'NoSuchWidget')
    ''')
