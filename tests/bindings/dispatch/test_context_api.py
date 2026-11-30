#! /usr/bin/env python3
"""The API ``make_current`` records for a context.

``make_current(handle, api)`` names the API a context belongs to, and
``context_api`` answers it.  A call that does not name one leaves the record
alone: an ES context that PyOpenGL recorded at its first call stays an ES
context when a toolkit's context-switch hook calls ``make_current(handle)``.
An API outside the known set is refused before anything changes.
"""

import pytest

from OpenGL import dispatch

HANDLE = 0x0A91C0DE


@pytest.fixture
def context():
    """A handle no driver gave out, forgotten and unselected afterwards."""
    yield HANDLE
    dispatch.make_current(0)
    dispatch.forget_context(HANDLE)


class TestTheApiIsRecorded:
    @pytest.mark.parametrize('api', dispatch.CONTEXT_APIS)
    def test_a_named_api_is_answered(self, context, api):
        dispatch.make_current(context, api=api)
        assert dispatch.context_api(context) == api

    def test_a_context_nothing_named_is_desktop(self, context):
        dispatch.make_current(context)
        assert dispatch.context_api(context) == 'GL'

    def test_a_call_that_names_none_keeps_the_record(self, context):
        dispatch.make_current(context, api='GLES3')
        dispatch.make_current(context)
        assert dispatch.context_api(context) == 'GLES3'

    def test_a_call_that_names_one_replaces_the_record(self, context):
        dispatch.make_current(context, api='GLES3')
        dispatch.make_current(context, api='GL')
        assert dispatch.context_api(context) == 'GL'

    def test_a_context_the_entry_points_recorded_keeps_that_record(self, context):
        """An ES entry point resolved in an unnamed context records the API, as the offer does."""
        dispatch._context_apis[context] = 'GLES2'
        dispatch.make_current(context)
        assert dispatch.context_api(context) == 'GLES2'

    def test_forgetting_a_context_forgets_its_api(self, context):
        dispatch.make_current(context, api='GLES2')
        dispatch.forget_context(context)
        assert dispatch.context_api(context) == 'GL'


class TestAnUnknownApiIsRefused:
    @pytest.mark.parametrize('api', ['gles3', 'GLES4', 'EGL', 'GLX', '', 3, ('GL',)])
    def test_a_name_that_is_no_context_api_raises(self, context, api):
        with pytest.raises(ValueError, match='GL'):
            dispatch.make_current(context, api=api)

    def test_nothing_is_recorded_for_a_refused_call(self, context):
        dispatch.make_current(context, api='GLES2')
        with pytest.raises(ValueError):
            dispatch.make_current(context, api='gles3')
        assert dispatch.context_api(context) == 'GLES2'


class TestEveryContextApiHasAnErrorChecker:
    """The ctypes checker lookup is keyed by the recorded name."""

    @pytest.mark.parametrize('api', dispatch.CONTEXT_APIS)
    def test_the_lookup_answers_for_each_api(self, api):
        found = dispatch._loaded_checker(api)
        assert found is None or hasattr(found, 'setErrorReader')

    @pytest.mark.parametrize('api', ['GLES1', 'GLSC2'])
    def test_the_checker_of_an_api_not_offered_debug_output_is_its_own(self, api):
        import importlib

        module = importlib.import_module(f'OpenGL.raw.{api}._errors')
        assert dispatch._loaded_checker(api) is module._error_checker


def test_the_context_apis_are_the_ones_the_dispatch_tables_name():
    """The names are written in several tables; this keeps them one set."""
    from OpenGL._dispatch import _GL_FAMILY, support
    from OpenGL.raw.GL import _lookupint

    assert set(dispatch.CONTEXT_APIS) == set(_GL_FAMILY)
    assert set(dispatch.CONTEXT_APIS) <= set(support._API_NAMES)
    assert set(dispatch._DEBUG_APIS) <= set(dispatch.CONTEXT_APIS)
    assert set(dispatch._CHECKER_MODULES) == set(dispatch._DEBUG_APIS)
    assert set(support._IMAGE_SETUP_APIS) <= set(dispatch.CONTEXT_APIS)
    assert set(_lookupint.GETTER_MODULES) <= set(dispatch.CONTEXT_APIS)


class TestNoCurrentContext:
    def test_a_platform_that_cannot_say_which_context_is_current_answers_desktop(self, monkeypatch):
        from OpenGL import platform

        def unable():
            raise OSError('no library to ask')

        monkeypatch.setattr(platform.PLATFORM, 'GetCurrentContext', unable)
        assert dispatch.context_api() == 'GL'
