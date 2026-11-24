"""The class each API's error checker is built from is chosen by a loader."""
import logging
import sys
import types

from OpenGL import acceleratesupport, error


def test_an_unavailable_accelerator_leaves_the_python_checker(monkeypatch):
    monkeypatch.setattr(acceleratesupport, 'ACCELERATE_AVAILABLE', False)
    assert error._accelerated_error_checker() is None


def test_an_accelerator_without_its_checker_leaves_the_python_checker(
    monkeypatch, caplog
):
    """A package installed with no importable errorchecker logs and falls back."""
    monkeypatch.setattr(acceleratesupport, 'ACCELERATE_AVAILABLE', True)
    monkeypatch.setitem(sys.modules, 'OpenGL_accelerate.errorchecker', None)
    with caplog.at_level(logging.WARNING, logger=error._log.name):
        assert error._accelerated_error_checker() is None
    assert 'unable to import error checking entry point' in caplog.text


def test_an_available_accelerator_supplies_its_checker_class(monkeypatch):
    class _ErrorChecker:
        pass

    module = types.ModuleType('OpenGL_accelerate.errorchecker')
    module._ErrorChecker = _ErrorChecker
    monkeypatch.setattr(acceleratesupport, 'ACCELERATE_AVAILABLE', True)
    monkeypatch.setitem(sys.modules, 'OpenGL_accelerate.errorchecker', module)
    assert error._accelerated_error_checker() is _ErrorChecker

