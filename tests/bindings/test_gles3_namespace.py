"""``OpenGL.GLES3`` is where an ES 3 program looks for ES 3.0, 3.1 and 3.2.

ES 3.2's entry points are declared in ``OpenGL.GLES2.ES.VERSION_3_2``, because
the registry's ES 3.2 feature belongs to the ``gles2`` API.  A program written
against ES 3.2 imports from ``OpenGL.GLES3`` all the same, as it does for 3.0
and 3.1, so the namespace has to carry every name each of the three versions
requires.
"""

import os
import xml.etree.ElementTree as ET

import paths
import pytest

import OpenGL.GLES2.ES.VERSION_3_2 as es32
import OpenGL.GLES3 as gles3

GL_XML = os.path.join(paths.ROOT, 'src', 'khronosapi', 'xml', 'gl.xml')

#: What ES 3.2 adds to ES 3.1, by the area of the API it belongs to.
ES32_COMMANDS = {
    'debug': (
        'glDebugMessageControl',
        'glDebugMessageInsert',
        'glDebugMessageCallback',
        'glGetDebugMessageLog',
        'glPushDebugGroup',
        'glPopDebugGroup',
        'glObjectLabel',
        'glGetObjectLabel',
        'glObjectPtrLabel',
        'glGetObjectPtrLabel',
        'glGetPointerv',
    ),
    'per-draw-buffer state': (
        'glEnablei',
        'glDisablei',
        'glIsEnabledi',
        'glBlendEquationi',
        'glBlendEquationSeparatei',
        'glBlendFunci',
        'glBlendFuncSeparatei',
        'glColorMaski',
    ),
    'base-vertex draws': (
        'glDrawElementsBaseVertex',
        'glDrawRangeElementsBaseVertex',
        'glDrawElementsInstancedBaseVertex',
    ),
    'textures and framebuffers': (
        'glTexBuffer',
        'glTexBufferRange',
        'glTexStorage3DMultisample',
        'glTexParameterIiv',
        'glTexParameterIuiv',
        'glGetTexParameterIiv',
        'glGetTexParameterIuiv',
        'glSamplerParameterIiv',
        'glSamplerParameterIuiv',
        'glGetSamplerParameterIiv',
        'glGetSamplerParameterIuiv',
        'glFramebufferTexture',
        'glCopyImageSubData',
    ),
    'robustness': (
        'glGetGraphicsResetStatus',
        'glReadnPixels',
        'glGetnUniformfv',
        'glGetnUniformiv',
        'glGetnUniformuiv',
    ),
    'other': (
        'glBlendBarrier',
        'glMinSampleShading',
        'glPatchParameteri',
        'glPrimitiveBoundingBox',
    ),
}

ES32_COMMAND_NAMES = tuple(
    name for group in ES32_COMMANDS.values() for name in group
)

ES32_CONSTANTS = (
    'GL_GEOMETRY_SHADER',
    'GL_TESS_CONTROL_SHADER',
    'GL_TESS_EVALUATION_SHADER',
    'GL_TEXTURE_BUFFER',
    'GL_TEXTURE_CUBE_MAP_ARRAY',
    'GL_CLAMP_TO_BORDER',
    'GL_DEBUG_OUTPUT',
    'GL_PATCH_VERTICES',
    'GL_MULTIPLY',
)


@pytest.mark.parametrize('name', ES32_COMMAND_NAMES)
def test_an_es32_entry_point_is_in_the_es3_namespace(name):
    assert getattr(gles3, name) is getattr(es32, name)


@pytest.mark.parametrize('name', ES32_CONSTANTS)
def test_an_es32_constant_is_in_the_es3_namespace(name):
    assert getattr(gles3, name) == getattr(es32, name)


def test_the_extension_check_for_es32_is_in_the_es3_namespace():
    assert gles3.glInitVersion32ES is es32.glInitVersion32ES


def test_the_list_above_is_all_of_es32():
    """A command ES 3.2 declares that this file does not list would be one
    nobody checked the namespace for."""
    declared = {name for name in dir(es32) if name.startswith('gl')}
    declared.discard('glInitVersion32ES')
    assert declared == set(ES32_COMMAND_NAMES)


@pytest.mark.skipif(
    not os.path.exists(GL_XML),
    reason='no Khronos registry checked out; run python src/fetch_registries.py',
)
@pytest.mark.parametrize(
    'feature', ('GL_ES_VERSION_3_0', 'GL_ES_VERSION_3_1', 'GL_ES_VERSION_3_2')
)
def test_every_name_a_version_of_es3_requires_is_in_the_es3_namespace(feature):
    root = ET.parse(GL_XML).getroot()
    (node,) = [
        found
        for found in root.findall('feature')
        if found.get('name') == feature and found.get('api') == 'gles2'
    ]
    required = [
        item.get('name')
        for require in node.findall('require')
        for kind in ('command', 'enum')
        for item in require.findall(kind)
    ]
    assert required
    missing = [name for name in required if not hasattr(gles3, name)]
    assert missing == [], '%s names %s requires are not in OpenGL.GLES3' % (
        len(missing),
        feature,
    )
