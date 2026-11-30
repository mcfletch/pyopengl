#! /usr/bin/env python3
"""A program that uses ``OpenGL.GLES3`` alone loads nothing of desktop OpenGL.

On a platform with only OpenGL ES (ANGLE on Windows, Android, an embedded Linux
without libGL) there is no desktop library to bind.  The child process here
refuses every import of ``OpenGL.GL``, ``OpenGL.GLU``, ``OpenGL.GLUT`` and of
the function and constant tables under ``OpenGL.raw.GL``, ``OpenGL.raw.GLU``
and ``OpenGL.raw.GLUT`` (the type definitions in ``OpenGL.raw.GL._types`` and
the glGet size lookup are shared by every API and are allowed), imports the ES
namespaces and the array and image support they share, makes an ES context
and calls what a renderer calls: state, a clear, a texture upload, a readback,
a size-by-query glGet.

In a child process because what a process has imported is settled once.  Run
under both dispatch implementations, since each resolves its first entry point
differently.
"""

import json
import textwrap

import pytest

from childenv import run_in_child
from escontext import GUARD, assert_no_desktop, es_run

IMPORTS = textwrap.dedent('''
    from OpenGL import GLES2, GLES3, EGL
    import OpenGL.arrays, OpenGL.images
    import json
    loaded = sorted(name for name in sys.modules
                    if any(name == root or name.startswith(root + '.') for root in ROOTS)
                    and name not in SHARED)
    print(json.dumps({'refused': refused, 'loaded': loaded}))
''')


@pytest.mark.parametrize('implementation', ['c', 'ctypes'])
def test_importing_the_es_namespaces_loads_no_desktop_tables(implementation):
    completed = run_in_child(
        GUARD + IMPORTS, check=False,
        PYOPENGL_DISPATCH=implementation, PYOPENGL_DISPATCH_STRICT='0',
        PYOPENGL_PLATFORM='egl',
    )
    # The child forces the EGL platform, so the parent's own platform cannot say whether it loads.
    if 'found no EGL library' in completed.stderr:
        pytest.skip('this machine has no EGL library')
    assert completed.returncode == 0, completed.stderr[-3000:]
    found = json.loads(completed.stdout.strip().splitlines()[-1])
    assert found['refused'] == []
    assert found['loaded'] == []


#: One block per question, each run in a child that has a context.  A block leaves its findings in
#: ``found``.
STATE = textwrap.dedent('''
    from OpenGL import GLES3 as ES, dispatch, platform

    dispatch.make_current(platform.PLATFORM.GetCurrentContext(), api='GLES3')
    ES.glEnable(ES.GL_DEPTH_TEST)
    ES.glClearColor(0.25, 0.5, 0.75, 1.0)
    ES.glClear(ES.GL_COLOR_BUFFER_BIT | ES.GL_DEPTH_BUFFER_BIT)
    found = {'version': ES.glGetString(ES.GL_VERSION).decode()}
''')

IMAGES = textwrap.dedent('''
    from OpenGL import GLES3 as ES
    from OpenGL._scalar import as_int

    ES.glPixelStorei(ES.GL_UNPACK_ALIGNMENT, 1)
    texture = as_int(ES.glGenTextures(1))
    ES.glBindTexture(ES.GL_TEXTURE_2D, texture)
    ES.glTexImage2D(ES.GL_TEXTURE_2D, 0, ES.GL_RGBA8, 2, 2, 0, ES.GL_RGBA,
                    ES.GL_UNSIGNED_BYTE, bytes(range(16)))
    ES.glTexSubImage2D(ES.GL_TEXTURE_2D, 0, 0, 0, 1, 1, ES.GL_RGBA, ES.GL_UNSIGNED_BYTE, bytes(4))
    ES.glClearColor(0.25, 0.5, 0.75, 1.0)
    ES.glClear(ES.GL_COLOR_BUFFER_BIT)
    ES.glTexImage3D(ES.GL_TEXTURE_3D, 0, ES.GL_RGBA8, 2, 2, 2, 0, ES.GL_RGBA,
                    ES.GL_UNSIGNED_BYTE, bytes(32))
    found = {'colour': list(bytes(ES.glReadPixels(0, 0, 1, 1, ES.GL_RGBA, ES.GL_UNSIGNED_BYTE)))}
''')

LOOKUPS = textwrap.dedent('''
    from OpenGL import GLES3 as ES
    from OpenGL._scalar import as_int

    formats = ES.glGetIntegerv(ES.GL_COMPRESSED_TEXTURE_FORMATS)
    found = {'formats': len(formats), 'advertised': as_int(ES.glGetIntegerv(ES.GL_NUM_COMPRESSED_TEXTURE_FORMATS))}
''')

EXTENSIONS = textwrap.dedent('''
    from OpenGL import GLES3 as ES, dispatch, extensions, platform
    from OpenGL._scalar import as_int

    dispatch.make_current(platform.PLATFORM.GetCurrentContext(), api='GLES3')
    count = ES.glGetIntegerv(ES.GL_NUM_EXTENSIONS)
    listed = {ES.glGetStringi(ES.GL_EXTENSIONS, i).decode() for i in range(as_int(count))}
    asked = ['GL_EXT_texture_rg', 'GL_KHR_debug', 'GL_OES_EGL_image', 'GL_EXT_no_such_extension']
    found = {'api': dispatch.context_api(),
             'agree': [bool(extensions.hasGLExtension(name)) == (name in listed) for name in asked],
             'listed_asked': [name in listed for name in asked],
             'listed': len(listed)}
''')

@pytest.mark.parametrize('implementation', ['c', 'ctypes'])
def test_an_es_context_clears_without_desktop_opengl(implementation):
    found = es_run(implementation, STATE)
    assert_no_desktop(found)
    assert found['version'].startswith('OpenGL ES')


@pytest.mark.parametrize('implementation', ['c', 'ctypes'])
def test_an_es_texture_upload_sends_no_desktop_pixel_store_state(implementation):
    """An upload through the C layer sets no GL_PACK_SWAP_BYTES, which ES answers with GL_INVALID_ENUM."""
    found = es_run(implementation, IMAGES)
    assert_no_desktop(found)
    assert all(abs(got - want) <= 1 for got, want in zip(found['colour'], (64, 128, 191, 255)))


@pytest.mark.parametrize('implementation', ['c', 'ctypes'])
def test_an_es_glget_sized_by_another_query_asks_its_own_library(implementation):
    found = es_run(implementation, LOOKUPS)
    assert_no_desktop(found)
    assert found['formats'] == found['advertised'] > 0


@pytest.mark.parametrize('implementation', ['c', 'ctypes'])
def test_an_es_extension_query_asks_the_es_library(implementation):
    found = es_run(implementation, EXTENSIONS)
    assert_no_desktop(found)
    assert found['api'] == 'GLES3'
    assert found['listed'] > 0
    assert found['agree'] == [True] * 4
    # The names are chosen so that the answer is not the same for each: an
    # extension the context lists and one it does not.
    assert True in found['listed_asked']
    assert False in found['listed_asked']
