"""What ``OpenGL.Tk.vulkan`` reports where a surface cannot be made

Each case stands in for the widget or its window, so none needs a window
server or a Vulkan loader.
"""

from types import SimpleNamespace

import pytest

pytest.importorskip('tkinter')


class TestFailuresWithNoWindow:
    """What is reported where the surface cannot be made, on a stand-in widget"""

    def test_a_windowing_system_with_no_surface_says_which_have_one(self, monkeypatch):
        from OpenGL.Tk import TkContextError, vulkan

        monkeypatch.setattr(vulkan, 'windowingSystem', lambda widget: 'aqua')
        with pytest.raises(TkContextError, match="x11.*not 'aqua'"):
            vulkan.surface_extensions(object())

    def test_a_surface_that_fails_closes_the_window_handles(self, monkeypatch):
        from OpenGL.Tk import vulkan

        undone = []

        class Window:
            def __init__(self, widget):
                pass

            def create_surface(self, instance):
                raise KeyboardInterrupt

            def close(self):
                undone.append('window')

        monkeypatch.setattr(vulkan, 'NativeWindow', Window)
        widget = SimpleNamespace(surface=None, instance=object(), _destroyInstance=lambda: undone.append('instance'))
        with pytest.raises(KeyboardInterrupt):
            vulkan.VulkanFrame.createSurface(widget)
        assert undone == ['window', 'instance']

    def test_an_error_on_map_is_kept_for_the_caller(self, caplog):
        from OpenGL.Tk import vulkan

        failure = RuntimeError('no surface here')

        def fail():
            raise failure

        widget = SimpleNamespace(surface=None, createSurface=fail)
        vulkan.VulkanFrame._onMap(widget)
        assert widget.surfaceError is failure
        assert 'no surface here' in caplog.text
