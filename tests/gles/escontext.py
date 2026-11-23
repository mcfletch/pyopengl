#! /usr/bin/env python3
"""Run a fragment of PyOpenGL in a child process that has an OpenGL ES context and no desktop OpenGL.

What a process has imported is settled once, so each ES case runs in a child.
The child refuses every import of ``OpenGL.GL``, ``OpenGL.GLU``,
``OpenGL.GLUT`` and of the function and constant tables under
``OpenGL.raw.GL``, ``OpenGL.raw.GLU`` and ``OpenGL.raw.GLUT``.  The type
definitions in ``OpenGL.raw.GL._types`` and the glGet size lookup are shared by
every API and are allowed.  The fragment leaves what it found in ``found``,
and :func:`es_run` returns that with what the child refused and loaded.
"""

import json
import textwrap

import pytest

from childenv import run_in_child
from glcontext import CHILD_PREAMBLE, NOTHING_TO_TEST_WITH

GUARD = textwrap.dedent('''
    import importlib.abc, sys

    ROOTS = ('OpenGL.GL', 'OpenGL.GLU', 'OpenGL.GLUT',
             'OpenGL.raw.GL', 'OpenGL.raw.GLU', 'OpenGL.raw.GLUT')
    SHARED = ('OpenGL.raw.GL', 'OpenGL.raw.GL._types', 'OpenGL.raw.GL._lookupint')
    refused = []

    class Guard(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path=None, target=None):
            if name in SHARED:
                return None
            if any(name == root or name.startswith(root + '.') for root in ROOTS):
                frame = sys._getframe(1)
                while frame is not None and frame.f_globals.get('__name__', '').startswith(
                        ('importlib.', '_frozen_importlib')):
                    frame = frame.f_back
                where = '%s:%d' % (frame.f_globals.get('__file__'), frame.f_lineno) if frame else '?'
                refused.append('%s from %s' % (name, where))
                raise ImportError('desktop OpenGL: ' + name)
            return None

    sys.meta_path.insert(0, Guard())
''')

REPORT = textwrap.dedent('''
    import json
    errors = []
    while True:
        code = ES.glGetError()
        if code == ES.GL_NO_ERROR:
            break
        errors.append(int(code))
    loaded = sorted(name for name in sys.modules
                    if any(name == root or name.startswith(root + '.') for root in ROOTS)
                    and name not in SHARED)
    found.update(refused=refused, loaded=loaded, errors=errors)
    print(json.dumps(found))
''')


def es_run(implementation, block, before=''):
    """What ``block`` found in a child with an ES context, or a skip where there is none.

    ``before`` runs ahead of the context, for what the context's first calls read.
    """
    source = (
        GUARD + CHILD_PREAMBLE + before + '\n'
        + "context = context_or_exit(api='gles', gl_version=(3, 0))\n"
        + block + REPORT
    )
    completed = run_in_child(
        source, check=False,
        PYOPENGL_DISPATCH=implementation, PYOPENGL_DISPATCH_STRICT='0',
        PYOPENGL_PLATFORM='egl', TEST_WINDOWING='egl',
    )
    if completed.returncode == NOTHING_TO_TEST_WITH:
        pytest.skip('no ES context on this machine')
    assert completed.returncode == 0, completed.stderr[-3000:]
    return json.loads(completed.stdout.strip().splitlines()[-1])


def assert_no_desktop(found):
    assert found['refused'] == []
    assert found['loaded'] == []
    assert found['errors'] == []
