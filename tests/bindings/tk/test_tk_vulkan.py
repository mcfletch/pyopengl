"""A Tk widget with a Vulkan surface of its own, against a real window server.

What the widget promises: the surface appears when the window does, ``initvk``
runs once, ``reshape`` follows the widget's size, ``redraw`` runs per frame, and
the surface, the display connection and an instance the widget made go when the
widget does.  The cases need somewhere to put a window and a Vulkan driver that
presents to it.

See `plans/TK-WIDGET.md`.
"""

import pytest

from backends import has_window_server

pytest.importorskip('tkinter')

pytestmark = pytest.mark.skipif(
    not has_window_server(), reason='no window server to open a Tk window on')


@pytest.fixture
def root():
    """A Tk root, destroyed after the case"""
    import tkinter

    try:
        window = tkinter.Tk()
    except tkinter.TclError as error:
        pytest.skip('Tk cannot open a window here: %s' % (error,))
    yield window
    window.destroy()


@pytest.fixture
def vulkan(root):
    """``OpenGL.vk``, skipped where there is no loader or the surface extensions"""
    from OpenGL import vk
    from OpenGL.Tk import surface_extensions

    if not vk.loader_available():
        pytest.skip('no Vulkan loader')
    offered = {each.extensionName.decode() for each in vk.vkEnumerateInstanceExtensionProperties(None)}
    missing = set(surface_extensions(root)) - offered
    if missing:
        pytest.skip('the loader offers no %s' % (', '.join(sorted(missing)),))
    return vk


def recording_frame(root, **options):
    """A VulkanFrame that records the calls made on it, mapped"""
    from OpenGL.Tk import VulkanFrame

    class Recorded(VulkanFrame):
        def __init__(self, *arguments, **keywords):
            VulkanFrame.__init__(self, *arguments, **keywords)
            self.calls = []

        def initvk(self):
            self.calls.append(('initvk', self.surface))

        def reshape(self, width, height):
            self.calls.append(('reshape', width, height))

        def redraw(self):
            self.calls.append(('redraw',))

        def releasevk(self):
            self.calls.append(('releasevk', self.surface))

    frame = Recorded(root, width=200, height=120, **options)
    frame.pack()
    frame.waitForMap()
    root.update()
    return frame


class TestImport:
    def test_importing_opens_no_window(self):
        """``OpenGL.Tk.vulkan`` imports with no display and no loader."""
        import subprocess
        import sys

        code = 'import OpenGL.Tk.vulkan as v; print(sorted(v.EXTENSIONS))'
        done = subprocess.run([sys.executable, '-c', code], env={'PATH': '/usr/bin'},
                              capture_output=True, text=True, check=False)
        assert done.returncode == 0, done.stderr
        assert done.stdout.split() == ["['win32',", "'x11']"]


class TestSurface:
    def test_the_surface_is_made_when_the_window_is_mapped(self, root, vulkan):
        """A mapped frame has a surface that a device of the instance can present to."""
        frame = recording_frame(root)
        assert frame.surface is not None
        physical = vulkan.vkEnumeratePhysicalDevices(frame.instance)[0]
        limits = vulkan.vkGetPhysicalDeviceSurfaceCapabilitiesKHR(physical, frame.surface)
        assert (limits.currentExtent.width, limits.currentExtent.height) == (200, 120)
        assert vulkan.vkGetPhysicalDeviceSurfaceFormatsKHR(physical, frame.surface)

    def test_the_callbacks_run_in_order(self, root, vulkan):
        """``initvk`` runs once before the first ``reshape``, and a frame follows each."""
        frame = recording_frame(root)
        names = [call[0] for call in frame.calls]
        assert names.count('initvk') == 1
        assert names.index('initvk') < names.index('reshape')
        assert frame.calls[names.index('initvk')][1] == frame.surface
        assert ('reshape', 200, 120) in frame.calls
        assert 'redraw' in names

    def test_a_resize_reshapes_without_initialising_again(self, root, vulkan):
        """A new size calls ``reshape`` with it and ``initvk`` is not repeated."""
        frame = recording_frame(root)
        frame.calls.clear()
        frame.configure(width=300, height=150)
        root.update()
        assert ('reshape', 300, 150) in frame.calls
        assert 'initvk' not in [call[0] for call in frame.calls]
        assert frame.size == (300, 150)

    def test_render_draws_one_frame(self, root, vulkan):
        """``render`` calls ``redraw`` once and says it drew."""
        frame = recording_frame(root)
        frame.calls.clear()
        assert frame.render() is True
        assert frame.calls == [('redraw',)]

    def test_an_animation_renders_until_stopped(self, root, vulkan):
        """``startAnimation`` renders on a timer and ``stopAnimation`` ends it."""
        frame = recording_frame(root)
        frame.calls.clear()
        frame.startAnimation(5)
        deadline_calls = 3
        while len(frame.calls) < deadline_calls:
            root.update()
        frame.stopAnimation()
        count = len(frame.calls)
        for _ in range(20):
            root.update()
        assert len(frame.calls) == count


class TestInstance:
    def test_a_frame_without_an_instance_makes_and_destroys_its_own(self, root, vulkan):
        """The instance is the widget's and is gone with it."""
        frame = recording_frame(root)
        assert frame.instance is not None
        frame.destroy()
        assert frame.instance is None
        assert frame.surface is None

    def test_a_given_instance_is_left_alone(self, root, vulkan):
        """An instance the program passes is not destroyed with the widget."""
        from OpenGL.Tk import surface_extensions

        instance = vulkan.vkCreateInstance(vulkan.VkInstanceCreateInfo(
            ppEnabledExtensionNames=list(surface_extensions(root))))
        try:
            frame = recording_frame(root, instance=instance)
            assert frame.instance is instance
            frame.destroy()
            assert frame.instance is instance
            assert vulkan.vkEnumeratePhysicalDevices(instance)
        finally:
            vulkan.vkDestroyInstance(instance)

    def test_an_instance_without_the_extensions_is_a_stored_error(self, root, vulkan):
        """The error is raised by ``waitForMap`` and not from the ``<Map>`` binding."""
        from OpenGL.error import NullFunctionError
        from OpenGL.Tk import VulkanFrame

        bare = vulkan.vkCreateInstance(vulkan.VkInstanceCreateInfo())
        try:
            frame = VulkanFrame(root, instance=bare, width=50, height=50)
            frame.pack()
            with pytest.raises(NullFunctionError) as caught:
                frame.waitForMap()
            assert frame.surfaceError is caught.value
            assert frame.surface is None
            frame.destroy()
        finally:
            vulkan.vkDestroyInstance(bare)


class TestDestruction:
    def test_destroying_releases_before_the_surface_goes(self, root, vulkan):
        """``releasevk`` runs once, with the surface still made, and a second destroy does nothing."""
        frame = recording_frame(root)
        surface = frame.surface
        frame.destroy()
        released = [call for call in frame.calls if call[0] == 'releasevk']
        assert released == [('releasevk', surface)]
        frame.destroySurface()
        assert [call for call in frame.calls if call[0] == 'releasevk'] == released

    def test_the_x_connection_is_closed(self, root, vulkan):
        """A widget's own display connection is closed with it."""
        frame = recording_frame(root)
        window = frame._window
        if window.platform != 'x11':
            pytest.skip('only X11 has a connection of its own')
        assert window.display
        frame.destroy()
        assert window.display == 0
