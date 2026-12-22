"""The names each OpenGL ES version gives :class:`OpenGL.arrays.vbo.VBO`."""

import importlib

import pytest

VERSIONS = ['OpenGL.GLES2.vboimplementation', 'OpenGL.GLES3.vboimplementation']


@pytest.mark.parametrize('module', VERSIONS)
def test_every_buffer_function_is_bound(module):
    implementation = importlib.import_module(module).Implementation()
    for name in implementation.EXPORTED_NAMES:
        if name.startswith('gl'):
            assert getattr(implementation, name, None) is not None, name
    assert implementation.GL_ARRAY_BUFFER == 0x8892
    assert implementation.GL_STATIC_DRAW == 0x88E4


@pytest.mark.parametrize('module', VERSIONS)
def test_a_missing_buffer_function_is_reported(module):
    found = importlib.import_module(module)

    class Wanting(found.Implementation):
        EXPORTED_NAMES = ['glGenBuffers', 'glNotABufferFunction']

    with pytest.raises(AttributeError, match='glNotABufferFunction'):
        Wanting()


def test_a_constant_a_version_lacks_is_left_out():
    """OpenGL ES 2.0 has no read or copy usage hints."""
    implementation = importlib.import_module(VERSIONS[0]).Implementation()
    assert not hasattr(implementation, 'GL_STATIC_READ')
