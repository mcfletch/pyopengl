#! /usr/bin/env python3
"""``OpenGL.GLES2.glReadPixels`` writes the rows of a supplied array tightly packed.

A row of 3 one-byte pixels is padded to 4 bytes at the context's default
``GL_PACK_ALIGNMENT``, so a read into an array of exactly 3 bytes a row writes
past its end.  The wrapper sets the alignment to 1 as it does where it
allocates the array.  The check reads an ``R8`` framebuffer, the format an
implementation reports for it, into a view with guard bytes after it.
"""

import textwrap

import pytest

from escontext import assert_no_desktop, es_run

pytest.importorskip('numpy', reason='the program under test reads into a numpy view')

IMPLEMENTATIONS = ['c', 'ctypes']

READ_INTO_A_VIEW = textwrap.dedent('''
    import numpy
    from OpenGL import GLES3 as ES, dispatch, platform
    from OpenGL._scalar import as_int

    dispatch.make_current(platform.PLATFORM.GetCurrentContext(), api='GLES3')
    ES.glPixelStorei(ES.GL_UNPACK_ALIGNMENT, 1)
    texture = as_int(ES.glGenTextures(1))
    ES.glBindTexture(ES.GL_TEXTURE_2D, texture)
    ES.glTexImage2D(ES.GL_TEXTURE_2D, 0, ES.GL_R8, 3, 2, 0, ES.GL_RED, ES.GL_UNSIGNED_BYTE,
                    bytes([1, 2, 3, 4, 5, 6]))
    framebuffer = as_int(ES.glGenFramebuffers(1))
    ES.glBindFramebuffer(ES.GL_FRAMEBUFFER, framebuffer)
    ES.glFramebufferTexture2D(ES.GL_FRAMEBUFFER, ES.GL_COLOR_ATTACHMENT0, ES.GL_TEXTURE_2D,
                              texture, 0)
    ES.glPixelStorei(ES.GL_PACK_ALIGNMENT, 4)
    backing = numpy.full(16, 0xEE, dtype=numpy.uint8)
    ES.glReadPixels(0, 0, 3, 2, ES.GL_RED, ES.GL_UNSIGNED_BYTE, backing[:6])
    found = {
        'complete': int(ES.glCheckFramebufferStatus(ES.GL_FRAMEBUFFER)) == ES.GL_FRAMEBUFFER_COMPLETE,
        'rows': backing[:6].tolist(),
        'guard': backing[6:].tolist(),
        'alignment': as_int(ES.glGetIntegerv(ES.GL_PACK_ALIGNMENT)),
    }
''')


@pytest.mark.parametrize('implementation', IMPLEMENTATIONS)
def test_a_read_into_a_supplied_array_stays_inside_it(implementation):
    found = es_run(implementation, READ_INTO_A_VIEW)
    assert found['complete']
    assert found['rows'] == [1, 2, 3, 4, 5, 6]
    assert found['guard'] == [0xEE] * 10
    assert found['alignment'] == 1
    assert_no_desktop(found)
