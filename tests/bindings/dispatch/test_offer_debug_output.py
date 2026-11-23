#! /usr/bin/env python3
"""What ``offer_debug_output`` does before it offers anything.

The offer is called for every entry point a context resolves and at every
``make_current``.  A context it has already been made to costs the read of
the context key.  The offer in progress belongs to one thread, so another
thread's context is offered while it runs.
"""

import threading
import types

import pytest

from OpenGL import dispatch


@pytest.fixture
def offers(monkeypatch):
    """``offer_debug_output`` over contexts that need no driver.

    Each thread's context key is ``local.key``.  ``use_debug_output`` appends
    the key it is offered to to ``made``.
    """
    local = threading.local()
    local.key = 1
    made = []

    def use(enable=True):
        made.append(local.key)
        return True

    monkeypatch.setattr(dispatch, '_debug_output_wanted', lambda: True)
    monkeypatch.setattr(dispatch, '_context_key', lambda: local.key)
    monkeypatch.setattr(dispatch, '_current_context', lambda: 0)
    monkeypatch.setattr(dispatch, '_has_current_context', lambda: True)
    monkeypatch.setattr(dispatch, '_offered', set())
    monkeypatch.setattr(dispatch, 'use_debug_output', use)
    return types.SimpleNamespace(local=local, made=made)


def test_a_context_is_offered_once(offers):
    dispatch.offer_debug_output()
    dispatch.offer_debug_output()
    assert offers.made == [1]


def test_an_offered_context_asks_the_platform_nothing(offers, monkeypatch):
    dispatch.offer_debug_output()

    def asked():
        raise AssertionError('the platform was asked which context is current')

    monkeypatch.setattr(dispatch, '_current_context', asked)
    dispatch.offer_debug_output()
    assert offers.made == [1]


def test_an_offer_in_progress_on_one_thread_does_not_stop_another(offers, monkeypatch):
    local = offers.local
    entered, release = threading.Event(), threading.Event()
    inner = dispatch.use_debug_output

    def blocked(enable=True):
        found = inner(enable)
        if local.key == 1:
            entered.set()
            assert release.wait(10)
        return found

    monkeypatch.setattr(dispatch, 'use_debug_output', blocked)
    first = threading.Thread(target=lambda: (setattr(local, 'key', 1), dispatch.offer_debug_output()))
    first.start()
    try:
        assert entered.wait(10)
        local.key = 2
        dispatch.offer_debug_output()
        assert sorted(offers.made) == [1, 2]
    finally:
        release.set()
        first.join(10)
