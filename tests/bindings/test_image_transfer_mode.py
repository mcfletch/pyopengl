#! /usr/bin/env python3
"""Setting the pixel-store state an image upload assumes, where the context refuses it.

An OpenGL ES context answers ``GL_PACK_SWAP_BYTES`` and ``GL_PACK_LSB_FIRST``
with ``GL_INVALID_ENUM``.  Both setters take that as "this context has no such
state" and carry on, so an image call made through a desktop entry point in an
ES context still reaches the driver.
"""

import pytest

from OpenGL import error, images
from OpenGL.raw.GL.VERSION import GL_1_1

REFUSAL = 0x500


@pytest.fixture
def refused_calls(monkeypatch):
    """The ``(pname, value)`` pairs sent to a ``glPixelStorei`` that refuses every one."""
    calls = []

    def refusing(pname, value):
        calls.append((pname, value))
        raise error.GLError(err=REFUSAL)

    monkeypatch.setattr(GL_1_1, 'glPixelStorei', refusing)
    return calls


def test_the_default_mode_is_set_through_glPixelStorei(refused_calls):
    images.setupDefaultTransferMode()
    assert refused_calls == [(GL_1_1.GL_PACK_SWAP_BYTES, 0)]


def test_a_refused_packing_does_not_stop_the_next_one(monkeypatch):
    sent = []

    def refusing(which, arg):
        sent.append((which, arg))
        raise error.GLError(err=REFUSAL)

    monkeypatch.setitem(images.RANK_PACKINGS, 99, [(refusing, 1, 2), (refusing, 3, 4)])
    images.rankPacking(99)
    assert sent == [(1, 2), (3, 4)]
