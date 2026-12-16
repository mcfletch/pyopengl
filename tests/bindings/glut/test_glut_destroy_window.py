"""Destroying a GLUT window lets go of its context data

The names stored against a window's context -- textures, buffers, arrays --
belong to a context that stops existing with the window, so they are dropped
first.  Whether that succeeds or not the window still has to be destroyed, so
:func:`OpenGL.GLUT.special.cleanupWindowContext` answers with a flag and raises
nothing.
"""
import logging
import types

import pytest

from OpenGL import contextdata
from OpenGL.GLUT import special


@pytest.fixture
def store(monkeypatch):
    """The context store and GLUT standing in, so no window is needed

    ``special.GLUT`` is the library the platform loaded, and it is ``None``
    where there was none to load -- which is any machine without freeglut,
    a Windows one that did not ask for ``PyOpenGL[glut]`` among them.  So the
    stand-in replaces the name rather than putting an attribute on whatever
    happens to be there.
    """
    seen = {}
    monkeypatch.setattr(
        special,
        'GLUT',
        types.SimpleNamespace(
            glutSetWindow=lambda window: seen.__setitem__('current', window)
        ),
    )
    monkeypatch.setattr(contextdata, 'getContext', lambda: 'ctx')
    monkeypatch.setattr(contextdata, 'cleanupContext',
                        lambda context: seen.__setitem__('cleaned', context))
    return seen


def _fails(monkeypatch, message='no valid context'):
    def raiser():
        raise RuntimeError(message)
    monkeypatch.setattr(contextdata, 'getContext', raiser)


def test_the_window_s_context_data_is_dropped(store):
    assert special.cleanupWindowContext(7) is True
    assert store['current'] == 7
    assert store['cleaned'] == 'ctx'


def test_a_context_that_cannot_be_found_is_reported_not_raised(store, monkeypatch):
    """The caller is about to destroy the window and must not be stopped."""
    _fails(monkeypatch)
    assert special.cleanupWindowContext(7) is False


def test_the_report_says_what_went_wrong(store, monkeypatch, caplog):
    _fails(monkeypatch, 'no valid context')
    with caplog.at_level(logging.ERROR, logger=special._log.name):
        special.cleanupWindowContext(7)
    assert 'no valid context' in caplog.text


def test_a_machine_with_no_glut_is_reported_too(monkeypatch, caplog):
    """``PLATFORM.GLUT`` is None where the library was not found, and the
    caller is still about to destroy a window."""
    monkeypatch.setattr(special, 'GLUT', None)
    with caplog.at_level(logging.ERROR, logger=special._log.name):
        assert special.cleanupWindowContext(7) is False
    assert 'window 7' in caplog.text


def test_the_report_carries_the_traceback(store, monkeypatch, caplog):
    """The failure is raised somewhere under the cleanup, not in it."""
    _fails(monkeypatch)
    with caplog.at_level(logging.ERROR, logger=special._log.name):
        special.cleanupWindowContext(7)
    assert caplog.records[-1].exc_info is not None


class Callback:
    """Stands in for a C callback, which a weak reference can follow."""


@pytest.fixture
def stored(monkeypatch):
    """The callbacks stored against the window's context, by key"""
    held = {}
    monkeypatch.setattr(contextdata, 'getValue', held.get)
    monkeypatch.setattr(special, '_retired', type(special._retired)(maxlen=8))
    return held


def test_the_close_callbacks_outlive_the_cleanup_of_their_window(store, stored):
    """freeglut runs a destroyed window's close callback after the main loop's pass,
    and the cleanup drops every callback stored for the window."""
    import weakref
    close = Callback()
    stored['glutCloseFunc'] = close
    seen = weakref.ref(close)
    assert special.retireCloseCallbacks(7) is True
    del close
    stored.clear()
    assert seen() is not None


def test_a_window_with_no_close_callback_keeps_nothing(store, stored):
    assert special.retireCloseCallbacks(7) is True
    assert len(special._retired) == 0


def test_the_number_of_windows_whose_callbacks_are_kept_is_bounded(store, stored):
    for window in range(20):
        stored['glutCloseFunc'] = Callback()
        special.retireCloseCallbacks(window)
    assert len(special._retired) == 8


def test_a_failed_lookup_is_reported_not_raised(store, stored, monkeypatch, caplog):
    def raiser(key):
        raise RuntimeError('no valid context')
    monkeypatch.setattr(contextdata, 'getValue', raiser)
    with caplog.at_level(logging.ERROR, logger=special._log.name):
        assert special.retireCloseCallbacks(7) is False
    assert 'no valid context' in caplog.text
