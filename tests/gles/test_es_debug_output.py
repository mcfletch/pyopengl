#! /usr/bin/env python3
"""GL_KHR_debug error checking for OpenGL ES contexts.

An ES context is offered debug output through the ES entry points: the core
ones from ES 3.2, the ``KHR`` ones where an earlier version lists
``GL_KHR_debug``, and ``glGetError`` where it has neither.  The offer imports
no desktop table, so each case runs in a child with desktop imports refused,
under the C and the ctypes layers.

The C layer raises the driver's own message as the error's description.  The
ctypes layer reads the flag the callback sets and raises the description
``glGetError`` gives, so the mode, not the text, shows it is active there.

The software rasteriser gives ES 3.2 whatever version is asked for, so the
entry points a version selects are forced where a case needs the ``KHR`` ones
or none.
"""

import textwrap

import pytest

from OpenGL import dispatch
from test_no_desktop_gl import assert_no_desktop, es_run

IMPLEMENTATIONS = ['c', 'ctypes']

#: The calls a renderer makes, one invalid call, and what the error looked like.  ``context`` is
#: the call that names the context.
PROGRAM = textwrap.dedent('''
    from OpenGL import GLES3 as ES, dispatch, platform
    from OpenGL.error import GLError

    %(context)s
    found = {'layer': dispatch.active()}
    ES.glEnable(ES.GL_DEPTH_TEST)
    ES.glClearColor(0.25, 0.5, 0.75, 1.0)
    ES.glClear(ES.GL_COLOR_BUFFER_BIT | ES.GL_DEPTH_BUFFER_BIT)
    found['mode'] = dispatch.error_checking_mode()
    found['api'] = dispatch.context_api()
    try:
        ES.glBindTexture(0xDEAD, 0)
    except GLError as raised:
        found['err'] = int(raised.err)
        found['description'] = raised.description
        found['operation'] = str(raised.baseOperation)
    else:
        found['err'] = None
    ES.glEnable(ES.GL_BLEND)
    ES.glBindTexture(ES.GL_TEXTURE_2D, 0)
    found['pointer'] = int(ES.glGetPointerv(ES.GL_DEBUG_CALLBACK_FUNCTION))
''')

NAMED = "dispatch.make_current(platform.PLATFORM.GetCurrentContext(), api='GLES3')"
FORCE_KHR = "from OpenGL import dispatch\ndispatch._es_debug_variant = lambda version, extensions: dispatch.ES_KHR"
FORCE_NONE = "from OpenGL import dispatch\ndispatch._es_debug_variant = lambda version, extensions: None"


def run(implementation, patch='', context=NAMED):
    """What the program found.  ``patch`` runs before the context's first call."""
    found = es_run(implementation, PROGRAM % {'context': context}, before=patch)
    if implementation == 'c' and found['layer'] != 'c':
        pytest.skip('the C dispatch layer is not installed')
    return found


def assert_invalid_call_raised(found):
    assert found['err'] == 0x500
    assert found['errors'] == []


@pytest.mark.parametrize('implementation', IMPLEMENTATIONS)
def test_an_es_context_is_checked_through_debug_output(implementation):
    found = run(implementation)
    assert found['mode'] == dispatch.DEBUG_OUTPUT
    assert found['pointer'] != 0
    assert_invalid_call_raised(found)
    assert_no_desktop(found)


def test_the_c_layer_raises_the_drivers_own_message():
    found = run('c')
    assert 'glBindTexture' in found['operation']
    assert 'INVALID_ENUM in glBindTexture' in found['description']


@pytest.mark.parametrize('implementation', IMPLEMENTATIONS)
def test_the_khr_entry_points_check_a_context_that_lists_the_extension(implementation):
    found = run(implementation, patch=FORCE_KHR)
    assert found['mode'] == dispatch.DEBUG_OUTPUT
    assert found['pointer'] != 0
    assert_invalid_call_raised(found)
    assert_no_desktop(found)


@pytest.mark.parametrize('implementation', IMPLEMENTATIONS)
def test_a_context_with_neither_is_checked_with_glGetError(implementation):
    found = run(implementation, patch=FORCE_NONE)
    assert found['mode'] == dispatch.GET_ERROR
    assert found['pointer'] == 0
    assert_invalid_call_raised(found)
    assert_no_desktop(found)


@pytest.mark.parametrize('implementation', IMPLEMENTATIONS)
def test_a_context_that_was_not_named_is_offered_at_its_first_calls(implementation):
    found = run(implementation, context='')
    assert found['api'] in ('GLES2', 'GLES3')
    assert found['mode'] == dispatch.DEBUG_OUTPUT
    assert_invalid_call_raised(found)
    assert_no_desktop(found)


@pytest.mark.parametrize('implementation', IMPLEMENTATIONS)
def test_a_program_can_decline_it(implementation):
    found = run(
        implementation,
        patch='import OpenGL\nOpenGL.ERROR_DEBUG_OUTPUT = False',
    )
    assert found['mode'] == dispatch.GET_ERROR
    assert found['pointer'] == 0
    assert_invalid_call_raised(found)


class TestWhichEntryPointsAnEsContextUses:
    """The selection from a context's version and extension list."""

    CORE = ['GL_EXT_texture_format_BGRA8888']
    KHR = ['GL_OES_depth24', 'GL_KHR_debug']

    def test_es_3_2_uses_the_core_entry_points(self):
        assert dispatch._es_debug_variant([3, 2], self.CORE) == dispatch.ES_CORE

    def test_es_3_2_uses_them_when_the_extension_is_listed_too(self):
        assert dispatch._es_debug_variant([3, 2], self.KHR) == dispatch.ES_CORE

    def test_a_later_version_uses_them(self):
        assert dispatch._es_debug_variant([4, 0], []) == dispatch.ES_CORE

    @pytest.mark.parametrize('version', [[3, 0], [3, 1], [2, 0]])
    def test_an_earlier_version_listing_the_extension_uses_the_khr_ones(self, version):
        assert dispatch._es_debug_variant(version, self.KHR) == dispatch.ES_KHR

    def test_extension_names_may_be_bytes(self):
        assert dispatch._es_debug_variant([3, 1], [b'GL_KHR_debug']) == dispatch.ES_KHR

    @pytest.mark.parametrize('version', [[3, 0], [3, 1], [2, 0]])
    def test_an_earlier_version_without_the_extension_uses_neither(self, version):
        assert dispatch._es_debug_variant(version, self.CORE) is None

    def test_a_similar_name_is_not_the_extension(self):
        assert dispatch._es_debug_variant([3, 1], ['GL_KHR_debug_extra']) is None

    @pytest.mark.parametrize('version', [False, None, []])
    def test_an_unknown_version_depends_on_the_extension_list(self, version):
        assert dispatch._es_debug_variant(version, self.KHR) == dispatch.ES_KHR
        assert dispatch._es_debug_variant(version, self.CORE) is None

    def test_no_extension_list_is_no_extension(self):
        assert dispatch._es_debug_variant([3, 0], False) is None
