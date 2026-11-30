#! /usr/bin/env python3
"""GLES3.2 through ``OpenGL.GLES3`` alone, on a live ES 3.2 context."""

from arraycompat import one
from egltestcase import ESTestCase

from OpenGL.GLES3 import (
    GL_BLEND,
    GL_COLOR_ATTACHMENT0,
    GL_DEBUG_OUTPUT,
    GL_FRAMEBUFFER,
    GL_GEOMETRY_SHADER,
    GL_RGBA8,
    GL_TEXTURE_2D,
    glBindFramebuffer,
    glBindTexture,
    glBlendFunci,
    glDisablei,
    glEnablei,
    glFramebufferTexture2D,
    glGenFramebuffers,
    glGenTextures,
    glIsEnabled,
    glIsEnabledi,
    glTexStorage2D,
)


class TestES3NamespaceHasES32(ESTestCase):
    api = 'gles'
    gl_version = (3, 2)

    def test_per_draw_buffer_enable_round_trips(self):
        framebuffer = one(glGenFramebuffers(1))
        texture = one(glGenTextures(1))
        glBindTexture(GL_TEXTURE_2D, texture)
        glTexStorage2D(GL_TEXTURE_2D, 1, GL_RGBA8, 4, 4)
        glBindFramebuffer(GL_FRAMEBUFFER, framebuffer)
        glFramebufferTexture2D(
            GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, texture, 0
        )
        glEnablei(GL_BLEND, 0)
        assert glIsEnabledi(GL_BLEND, 0)
        glDisablei(GL_BLEND, 0)
        assert not glIsEnabledi(GL_BLEND, 0)
        assert not glIsEnabled(GL_BLEND)

    def test_per_draw_buffer_blend_function_is_accepted(self):
        from OpenGL.GLES3 import GL_ONE, GL_ZERO, glGetError, GL_NO_ERROR

        glBlendFunci(0, GL_ONE, GL_ZERO)
        assert glGetError() == GL_NO_ERROR

    def test_es32_constants_are_the_driver_enums(self):
        assert GL_GEOMETRY_SHADER == 0x8DD9
        assert GL_DEBUG_OUTPUT == 0x92E0
