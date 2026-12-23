"""Vulkan in a Tkinter widget.

:class:`VulkanFrame` is an ordinary ``tkinter.Frame`` that owns a ``VkSurfaceKHR``
on its own native window.  It packs, grids, resizes and is destroyed like any
other widget.  The surface is made from the handles Tk provides, through
``VK_KHR_xlib_surface`` on X11 and ``VK_KHR_win32_surface`` on Windows.

    from OpenGL import vk
from OpenGL.platform import ctypesloader
    from OpenGL.Tk.vulkan import VulkanFrame
    import tkinter

    class Scene(VulkanFrame):
        def initvk(self):                  # once, with the surface made
            self.device = make_device(self.instance, self.surface)
            self.swapchain = make_swapchain(self.device, self.surface, self.size)
        def reshape(self, width, height):  # the widget's new size
            self.swapchain = make_swapchain(self.device, self.surface, (width, height))
        def redraw(self):                  # per frame
            present_a_frame(self.swapchain)
        def releasevk(self):               # before the surface is destroyed
            destroy_swapchain(self.device, self.swapchain)

    root = tkinter.Tk()
    Scene(root, width=640, height=480).pack(fill='both', expand=True)
    root.mainloop()

The widget makes the surface and tells the program when it exists, changes size
and is about to go.  The device, the swapchain and the frames are the program's.

A surface needs an instance made with the extensions of
:func:`surface_extensions`.  A widget made without an ``instance`` makes one with
exactly those and destroys it with the widget; a program that has its own
instance enables the extensions there and passes it.

The surface is made when the widget is mapped, because a Tk window has no native
handle before that.  :meth:`~OpenGL.Tk.widget.NativeFrame.waitForMap` processes
Tk events until the window is on screen and the surface exists.

macOS (Aqua) has no Vulkan surface here: MoltenVK presents to a ``CAMetalLayer``
and this module does not make one.
"""

from __future__ import annotations

import ctypes
import logging
from typing import Any, Optional

from OpenGL import vk
from OpenGL.platform import ctypesloader
from OpenGL.Tk.context import windowingSystem
from OpenGL.Tk.errors import TkContextError
from OpenGL.Tk.widget import NativeFrame

log = logging.getLogger(__name__)

__all__ = ['NativeWindow', 'VulkanFrame', 'surface_extensions']

#: The instance extensions a surface on each of Tk's windowing systems needs.
EXTENSIONS = {
    'x11': ('VK_KHR_surface', 'VK_KHR_xlib_surface'),
    'win32': ('VK_KHR_surface', 'VK_KHR_win32_surface'),
}


def surface_extensions(widget: Any) -> tuple[str, ...]:
    """The instance extensions a surface on ``widget``'s windowing system needs

    ``widget`` is any Tk widget; the answer follows Tk's ``windowingsystem``,
    not ``sys.platform``, so an X11 build of Tk on macOS answers for X11.
    Raises :class:`~OpenGL.Tk.errors.TkContextError` for a windowing system
    that has no Vulkan surface here.
    """
    system = windowingSystem(widget)
    try:
        return EXTENSIONS[system]
    except KeyError:
        raise TkContextError(
            'OpenGL.Tk.vulkan makes surfaces for the %s windowing systems, not %r'
            % (', '.join(sorted(EXTENSIONS)), system)) from None


class NativeWindow:
    """The handles of a mapped Tk widget's window, and the surface made on them

    platform - ``'x11'`` or ``'win32'``
    window - the X window id, or the ``HWND``
    display - the ``Display*`` of an X connection this object opened, or 0

    :meth:`close` closes that connection.  Surfaces are destroyed by the code
    that made them.
    """

    def __init__(self, widget: Any) -> None:
        widget.update_idletasks()       # so winfo_id() names a real window
        self.platform = windowingSystem(widget)
        self.window = int(widget.winfo_id())
        self.display = 0
        self._x11: Any = None
        if self.platform == 'x11':
            self._open(str(widget.winfo_screen()))
        elif self.platform != 'win32':
            raise TkContextError(
                'OpenGL.Tk.vulkan makes surfaces for the %s windowing systems, not %r'
                % (', '.join(sorted(EXTENSIONS)), self.platform))

    def _open(self, name: str) -> None:
        library = ctypesloader.loadLibrary(ctypes.cdll, 'X11')
        library.XOpenDisplay.argtypes = [ctypes.c_char_p]
        library.XOpenDisplay.restype = ctypes.c_void_p
        library.XCloseDisplay.argtypes = [ctypes.c_void_p]
        display = library.XOpenDisplay(name.encode('utf-8'))
        if not display:
            raise TkContextError('Could not open the X display %r that Tk is using' % (name,))
        self._x11, self.display = library, int(display)

    def create_surface(self, instance: Any) -> Any:
        """A ``VkSurfaceKHR`` on this window, made on ``instance``

        ``instance`` has the extensions of :func:`surface_extensions` enabled.
        """
        if self.platform == 'x11':
            return vk.vkCreateXlibSurfaceKHR(
                instance, vk.VkXlibSurfaceCreateInfoKHR(dpy=self.display, window=self.window))
        kernel = ctypes.windll.kernel32  # type: ignore[attr-defined]  # only Windows has windll
        kernel.GetModuleHandleW.restype = ctypes.c_void_p
        return vk.vkCreateWin32SurfaceKHR(
            instance, vk.VkWin32SurfaceCreateInfoKHR(
                hinstance=int(kernel.GetModuleHandleW(None)), hwnd=self.window))

    def close(self) -> None:
        """Close the X connection; a second call does nothing"""
        display, self.display = self.display, 0
        if display:
            self._x11.XCloseDisplay(display)


class VulkanFrame(NativeFrame):
    """A Tk frame that draws with Vulkan

    Subclass it and override :meth:`initvk`, :meth:`redraw`, :meth:`reshape`
    and :meth:`releasevk`.  The other methods have working defaults.  Options
    other than ``instance`` go to ``tkinter.Frame``.

    instance - a ``VkInstance`` with the extensions of :func:`surface_extensions`
        enabled; None for one the widget makes and destroys

    Attributes:
        instance - the ``VkInstance`` the surface is made on
        surface - the ``VkSurfaceKHR``, or None before the widget is mapped and
            after it is destroyed
        size - ``(width, height)`` in pixels of the widget as last configured
        surfaceError - the exception raised while making the surface, or None.
            It is stored rather than raised from the ``<Map>`` binding, where
            it would appear as a Tk callback error unrelated to the code that
            built the widget.  :meth:`waitForMap` and :meth:`render` raise it.
    """

    surface: Any = None
    surfaceError: Optional[BaseException] = None

    def __init__(self, master: Any = None, instance: Any = None, cnf: Optional[dict] = None, **kw: Any) -> None:
        # Tk paints a widget's background over whatever was presented, which
        # flickers on every expose; an empty background tells Tk not to.
        kw.setdefault('background', '')
        NativeFrame.__init__(self, master, cnf, **kw)
        self.instance = instance
        self.size = (0, 0)
        self._ownsInstance = False
        self._window: Optional[NativeWindow] = None
        self._initialised = False
        self.bind('<Map>', self._onMap)
        self.bind('<Expose>', self._onExpose)
        self.bind('<Configure>', self._onConfigure)
        self.bind('<Destroy>', self._onDestroy)

    ### customisation points
    def initvk(self) -> None:
        """Create what the program draws with: the device and the swapchain

        Called once, with :attr:`surface` made, as soon as it exists.  It is not
        repeated when the widget is resized or exposed.
        """

    def reshape(self, width: int, height: int) -> None:
        """Make the swapchain for the widget's new size

        Called when the size changes, and not before :meth:`initvk`.
        """

    def redraw(self) -> None:
        """Draw and present one frame"""

    def releasevk(self) -> None:
        """Destroy what :meth:`initvk` made

        Called once, before the surface is destroyed, when the widget is.  The
        swapchain is destroyed before its surface.
        """

    ### the surface's life
    def createInstance(self) -> Any:
        """A ``VkInstance`` with the extensions this widget's surface needs"""
        return vk.vkCreateInstance(vk.VkInstanceCreateInfo(
            pApplicationInfo=vk.VkApplicationInfo(apiVersion=vk.VK_API_VERSION_1_1),
            ppEnabledExtensionNames=list(surface_extensions(self))))

    def createSurface(self) -> Any:
        """This widget's surface, made if it does not exist yet

        Raises :class:`~OpenGL.Tk.errors.TkContextError` for a windowing system
        with no Vulkan surface here, and
        :class:`~OpenGL.error.NullFunctionError` where the instance lacks the
        extensions.  The widget still works as an ordinary frame, so a program
        can catch the error and fall back to something else.
        """
        if self.surface is not None:
            return self.surface
        window = NativeWindow(self)
        try:
            if self.instance is None:
                self.instance, self._ownsInstance = self.createInstance(), True
            self.surface = window.create_surface(self.instance)
        except BaseException:
            window.close()
            self._destroyInstance()
            raise
        self._window = window
        self.surfaceError = None
        return self.surface

    def destroySurface(self) -> None:
        """Destroy the surface, and the instance if the widget made it

        Called automatically when the widget is destroyed.  A second call does
        nothing.  :meth:`releasevk` runs first.
        """
        self.stopAnimation()
        if self.surface is None:
            return
        if self._initialised:
            self._initialised = False
            self.releasevk()
        surface, self.surface = self.surface, None
        vk.vkDestroySurfaceKHR(self.instance, surface)
        if self._window is not None:
            self._window.close()
            self._window = None
        self._destroyInstance()

    def _destroyInstance(self) -> None:
        if self._ownsInstance:
            instance, self.instance, self._ownsInstance = self.instance, None, False
            vk.vkDestroyInstance(instance)

    def _made(self) -> Any:
        return self.surface

    def _error(self) -> Optional[BaseException]:
        return self.surfaceError

    ### drawing
    def render(self) -> bool:
        """Draw one frame; False if there is no surface to draw on

        Calls :meth:`redraw`.  A program with its own loop calls this.  The
        widget also calls it on expose and while an animation is running.
        Raises the stored :attr:`surfaceError` if making the surface failed.
        """
        if self.surfaceError is not None:
            raise self.surfaceError
        if self.surface is None:
            return False
        self._ensureInitialised()
        self.redraw()
        return True

    ### Tk bindings
    def _onMap(self, event: Any = None) -> None:
        """Make the surface once the window system has mapped the widget"""
        if self.surface is not None:
            return
        try:
            self.createSurface()
        except Exception as error:  # noqa: BLE001 kept as surfaceError and raised by waitForMap and render
            self.surfaceError = error
            # Strings, not the objects: a log handler that keeps records would
            # keep this widget and its Tk root alive with them.
            log.error('could not make a Vulkan surface for %s: %s',  # noqa: TRY400 a record holding the traceback would hold its frames, and through them this widget
                      str(self), str(error))
            return
        self._ensureInitialised()
        self._onConfigure()
        self.render()

    def _ensureInitialised(self) -> None:
        """Run ``initvk`` once, with the surface made"""
        if self._initialised or self.surface is None:
            return
        self._initialised = True
        self.initvk()

    def _onExpose(self, event: Any = None) -> None:
        if self.surface is not None:
            self.render()

    def _onConfigure(self, event: Any = None) -> None:
        """Call :meth:`reshape` with the widget's new size and redraw"""
        if self.surface is None:
            return
        width = int(getattr(event, 'width', 0) or self.winfo_width())
        height = int(getattr(event, 'height', 0) or self.winfo_height())
        if width <= 0 or height <= 0 or (width, height) == self.size:
            return
        self.size = (width, height)
        self._ensureInitialised()
        self.reshape(width, height)
        self.render()

    def _onDestroy(self, event: Any = None) -> None:
        """Destroy the surface and clear :attr:`surfaceError` with the widget"""
        if event is not None and event.widget is not self:
            return                      # a child widget was destroyed
        self.destroySurface()
        # A stored error holds the frames it was raised through, and they hold
        # this widget; kept past destruction that is a cycle only the garbage
        # collector breaks, and then the root's Tcl interpreter is deleted on
        # whichever thread it runs on.
        self.surfaceError = None
