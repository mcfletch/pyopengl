"""The handlers of ``OpenGL.vk`` that a working loader and driver never enter

Each is reached by taking away what it handles: the extension, the loader, the
tables, the callback.  None of these cases needs a Vulkan device.
"""

import ctypes
import importlib.resources
import logging
import pathlib

import pytest
from OpenGL import _configflags, _vk, vk
from OpenGL._vk import ctypes_impl, loader, tables
from OpenGL.vk import debug


def test_a_c_implementation_that_will_not_load_leaves_ctypes(monkeypatch):
    real = _vk.load

    def load(name):
        if name == 'c':
            raise ImportError('no extension built here')
        return real(name)

    monkeypatch.setattr(_vk, 'load', load)
    monkeypatch.setattr(_vk, '_active', None)
    monkeypatch.setattr(_vk, '_reason', None)
    monkeypatch.setattr(_configflags, 'DISPATCH', 'c')
    monkeypatch.setattr(_configflags, 'USE_ACCELERATE', True)
    assert _vk.implementation() == 'ctypes'
    assert _vk.unavailable_reason() == 'no extension built here'


def test_an_iterable_that_is_no_buffer_is_listed(monkeypatch):
    """A range is neither a sequence type ctypes takes nor a buffer."""
    class Call(ctypes_impl._Call):
        """A call whose methods can be replaced: the class itself has slots."""

    call = Call.__new__(Call)
    seen = []
    monkeypatch.setattr(call, 'length', lambda parameter: None)
    monkeypatch.setattr(call, 'number', lambda name, base, item: item)
    monkeypatch.setattr(call, '_built', lambda parameter, array, have, needed: seen.append(list(array)))

    class Parameter:
        name, base = 'values', 'u32'

    call.array(Parameter, range(3))
    assert seen == [[0, 1, 2]]


@pytest.fixture
def no_loader(monkeypatch):
    """A process where no Vulkan library opens"""
    monkeypatch.setattr(loader, '_library', None)
    monkeypatch.setattr(loader, '_address', None)
    monkeypatch.setattr(loader, 'candidates', lambda: ('pyopengl-no-such-vulkan-loader',))


@pytest.mark.usefixtures('no_loader')
def test_a_library_that_will_not_open_is_named():
    with pytest.raises(loader.LoaderUnavailable, match='pyopengl-no-such-vulkan-loader'):
        loader.library()


@pytest.mark.usefixtures('no_loader')
def test_with_no_loader_vulkan_is_not_available():
    assert loader.available() is False


def test_tables_that_cannot_be_read_are_an_import_error(monkeypatch, tmp_path):
    monkeypatch.setattr(tables, '_data', None)
    monkeypatch.setattr(importlib.resources, 'files', lambda package: pathlib.Path(tmp_path))
    with pytest.raises(ImportError, match='cannot read its Vulkan tables'):
        tables.data()


def test_a_debug_callback_that_raises_is_logged(caplog):
    """Nothing may be raised back into the layer that sent the message."""

    def refuse(message):
        raise RuntimeError('the program callback failed')

    messenger = debug.DebugMessenger.__new__(debug.DebugMessenger)
    messenger.messages, messenger._callback = [], refuse
    data = vk.VkDebugUtilsMessengerCallbackDataEXT()
    with caplog.at_level(logging.ERROR, logger='OpenGL.vk.debug'):
        answered = messenger._receive(0, 0, ctypes.addressof(data), None)
    assert answered == vk.VK_FALSE
    assert 'could not be read' in caplog.text
