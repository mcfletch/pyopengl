"""Collection on the Tk thread after every Tk case

Tcl requires an interpreter to be deleted by the thread that created it, and
the interpreter goes when the last reference to its ``tkinter.Tk`` does.  A
case can leave that reference in a cycle: a callback closing over its widget, or
a ``pytest.raises`` result whose traceback holds the test's frame.  Left to the
next automatic collection the cycle is broken on whichever thread triggers one,
and under pytest-timeout's ``thread`` method that is its timer, where Tcl aborts
the run ("Tcl_AsyncDelete: async handler deleted by the wrong thread").
"""

import gc

import pytest


@pytest.fixture(autouse=True)
def collected_on_this_thread():
    """Collect what a case left, after its own fixtures are torn down"""
    yield
    gc.collect()
