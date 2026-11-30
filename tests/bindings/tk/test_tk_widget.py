"""A Tk widget with a GL context of its own, against a real window server.

What the widget promises: importing it does nothing, a context appears when the
window does, ``initgl`` runs once and ``redraw`` runs per frame, the context is
the profile that was asked for, and it goes when the widget does.

The import test runs anywhere; the rest need somewhere to put a window, since a
Tk window is what there is to make a context on.  Which is a different question
on each platform -- ``DISPLAY`` names one only on Linux -- so it is put through
:func:`backends.has_window_server`, and these cases run on Windows against WGL
and on X11 against GLX rather than skipping wherever the variable is unset.

See `plans/TK-WIDGET.md`.
"""

import os
import subprocess
import sys

from arraycompat import one
import paths
import pytest
from backends import has_window_server
import platforms

pytest.importorskip('tkinter')

needs_display = pytest.mark.skipif(
    not has_window_server(), reason='no window server to open a Tk window on')

#: The library a widget's context is made through on this machine: GLX on X11,
#: WGL on Windows, CGL on macOS.  A run that selected a platform without it --
#: the OSMesa one, which has no window system at all -- has no path to a
#: widget's context and every entry point the widget reaches for is null.
pytestmark = platforms.needs(platforms.window_system_library())


def has_profile_mask(reported):
    """Whether a context reporting ``reported`` as ``GL_VERSION`` has profiles

    ``GL_CONTEXT_PROFILE_MASK`` is a GL 3.2 query.  Below that a context has no
    profile to name, and asking raises ``GL_INVALID_ENUM`` -- which is what the
    2.1 context macOS gives for a fixed-function request does.  A version that
    cannot be read is taken to have one, since that is the question being put.
    """
    from OpenGL.CGL import parse_gl_version

    found = parse_gl_version(reported)
    return found is None or found >= (3, 2)


def assert_the_old_pipeline_is_there():
    """The current context has fixed function in it, and does not say it is core.

    Not ``GL_CONTEXT_PROFILE_MASK & GL_CONTEXT_COMPATIBILITY_PROFILE_BIT``: a
    context created without profile attributes declares no profile at all, and
    NVIDIA answers 0 there where Mesa answers the compatibility bit.  Both are
    within the specification, so the mask is held only to *not* naming the core
    profile -- which a core context always does name, and which the case above
    asserts of one.  Where the context is below 3.2 there is no mask to read
    (see :func:`has_profile_mask`) and nothing to hold.

    What a compatibility request is actually asking for is the fixed-function
    pipeline, so that is asked directly: ``glMatrixMode`` exists in no core
    profile, and a driver that has taken it away says so.
    """
    from OpenGL.GL import (
        GL_CONTEXT_CORE_PROFILE_BIT, GL_CONTEXT_PROFILE_MASK, GL_MODELVIEW,
        GL_NO_ERROR, GL_VERSION, glGetError, glGetIntegerv, glGetString,
        glMatrixMode,
    )

    reported = glGetString(GL_VERSION)
    if isinstance(reported, bytes):
        reported = reported.decode('ascii', 'replace')
    if has_profile_mask(reported):
        mask = one(glGetIntegerv(GL_CONTEXT_PROFILE_MASK))
        assert not mask & GL_CONTEXT_CORE_PROFILE_BIT, (
            'asked for compatibility and the context says it is core '
            '(mask 0x%x)' % (mask,)
        )
    while glGetError() != GL_NO_ERROR:
        pass
    glMatrixMode(GL_MODELVIEW)
    assert glGetError() == GL_NO_ERROR, 'glMatrixMode is not available here'


class TestWhichContextsHaveAProfileMask:
    @pytest.mark.parametrize('reported', [
        '3.2 Mesa 25.2', '4.5 (Compatibility Profile) Mesa', '4.1 APPLE-21.1.1',
    ])
    def test_from_three_two(self, reported):
        assert has_profile_mask(reported)

    @pytest.mark.parametrize('reported', [
        '2.1 APPLE-21.1.1', '3.1 Mesa', '1.4 Mesa',
    ])
    def test_not_below_it(self, reported):
        assert not has_profile_mask(reported)

    def test_a_string_nobody_can_read_is_asked_anyway(self):
        assert has_profile_mask('') and has_profile_mask('unknown driver')


class TestImportingItDoesNothing:
    """It used to create a root window, need a display and load a Tcl package,
    all at import.  A library that opens a window when it is imported cannot be
    imported to ask what it offers."""

    def _run(self, script, environ=None):
        environment = dict(os.environ)
        environment.update(environ or {})
        return subprocess.run([sys.executable, '-c', script],
                              capture_output=True, text=True,
                              env=environment, check=False)

    def test_it_imports_with_no_display(self):
        result = self._run('import OpenGL.Tk; print(OpenGL.Tk.GLFrame)',
                           {'DISPLAY': ''})
        assert result.returncode == 0, result.stderr
        assert 'GLFrame' in result.stdout

    def test_it_makes_no_root_window(self):
        result = self._run(
            'import tkinter, OpenGL.Tk\n'
            'print(tkinter._default_root)\n', {'DISPLAY': ''})
        assert result.returncode == 0, result.stderr
        assert result.stdout.strip() == 'None'

    def test_it_registers_no_atexit_hook(self):
        """One that destroyed `tkinter._default_root`, whoever made it and
        whatever else was using it."""
        here = paths.ROOT
        for name in ('__init__.py', 'widget.py', 'togl.py'):
            with open(os.path.join(here, 'OpenGL', 'Tk', name),
                      encoding='utf-8') as handle:
                assert 'atexit' not in handle.read(), name

    def test_the_star_import_still_gives_the_tkinter_names(self):
        """`from OpenGL.Tk import *` has always meant tkinter's names too."""
        result = self._run(
            'from OpenGL.Tk import *\n'
            'print(Tk.__name__, Frame.__name__, GLFrame.__name__)\n',
            {'DISPLAY': ''})
        assert result.returncode == 0, result.stderr
        assert result.stdout.split() == ['Tk', 'Frame', 'GLFrame']


def make_root():
    """A new Tk root, or a skip saying why there cannot be one here

    Skipped where ``OpenGL.Tk`` has no context implementation for the
    windowing system Tk is using: the widget cannot make a context there, and
    the cases below are about one that has.  What it promises on such a
    platform instead -- a ``TkContextError`` naming what does work -- is
    :class:`TestAWindowingSystemWithNoImplementation`, which runs everywhere.

    Asked of Tk rather than of ``sys.platform``, for the reason the module
    docstring gives: an X11 build of Tk on macOS has X windows and is served.
    """
    import tkinter

    from OpenGL.Tk.context import IMPLEMENTATIONS, windowingSystem

    try:
        made = tkinter.Tk()
    except tkinter.TclError as error:
        # Tk imports but cannot start: its own script library is missing or
        # does not run against this Tcl.  There is no Tk here to hold the
        # widget to, which is the same condition `importorskip` above answers
        # for a Tk that is not installed at all.
        pytest.skip('tkinter imports but cannot open a window here: %s'
                    % (error,))
    made.geometry('200x150')
    system = windowingSystem(made)
    if system not in IMPLEMENTATIONS:
        made.destroy()
        pytest.skip(
            'OpenGL.Tk has no context implementation for Tk on %s; see '
            'plans/TK-WIDGET.md' % (system,)
        )
    return made


@pytest.fixture
def root():
    """A Tk root, as :func:`make_root` makes one, destroyed however the test ends

    And then a collection, here on the thread that made the root.  A test that
    gives a widget a callback closing over the widget -- ``redraw`` appending
    it to a list, a monkeypatched method put back on the instance -- leaves a
    cycle holding the widget, and through ``master`` the root.  Tcl requires an
    interpreter to be deleted by the thread that created it; left to the next
    automatic collection, that is whichever thread triggers one, and on Windows
    pytest-timeout's timer is a thread, so Tcl aborts the run ("Tcl_AsyncDelete:
    async handler deleted by the wrong thread").
    """
    import gc
    import tkinter

    made = make_root()
    try:
        yield made
    finally:
        try:
            made.destroy()
        except tkinter.TclError:
            pass
        del made
        gc.collect()


@pytest.fixture
def scene(root):
    """A mapped GLFrame that counts what it was asked to do"""
    from OpenGL.GL import GL_COLOR_BUFFER_BIT, glClear, glClearColor
    from OpenGL.Tk import GLFrame

    class Scene(GLFrame):
        initialised = 0
        drawn = 0

        def initgl(self):
            self.initialised += 1
            glClearColor(0.25, 0.5, 0.75, 1.0)

        def redraw(self):
            self.drawn += 1
            glClear(GL_COLOR_BUFFER_BIT)

    made = Scene(root, width=160, height=120)
    made.pack(fill='both', expand=True)
    made.waitForMap()
    return made


class TestWhatServesEachWindowingSystem:
    """`createContext` chooses by Tk's own `tk windowingsystem`.

    Asked with a stub rather than on the platform in question, so the choice is
    held to from wherever the suite runs; `tk windowingsystem` is all
    `createContext` reads to decide.
    """

    class Widget:
        """As much of a Tk widget as choosing an implementation reads."""

        def __init__(self, system):
            self.system = system
            self.tk = self

        def call(self, *arguments):
            assert arguments == ('tk', 'windowingsystem'), arguments
            return self.system

    @pytest.mark.parametrize('system,module,name', [
        ('x11', 'OpenGL.Tk.glx', 'GLXContext'),
        ('win32', 'OpenGL.Tk.win32', 'WGLContext'),
        ('aqua', 'OpenGL.Tk.aqua', 'AquaContext'),
    ])
    def test_each_system_has_an_implementation(self, system, module, name):
        from OpenGL.Tk.context import IMPLEMENTATIONS

        assert IMPLEMENTATIONS[system] == (module, name)

    def test_aqua_is_importable_where_there_is_no_mac(self):
        """What it decides is plain functions, so a Linux run can read them."""
        import OpenGL.Tk.aqua as aqua

        assert aqua.AquaContext

    def test_one_nobody_has_heard_of_is_refused_by_name(self):
        """A Tk built for something neither this nor the message knows."""
        from OpenGL.Tk.context import createContext
        from OpenGL.Tk.errors import TkContextError

        with pytest.raises(TkContextError) as raised:
            createContext(self.Widget('haiku'))
        assert 'haiku' in str(raised.value), raised.value


@needs_display
class TestTheContext:
    def test_a_mapped_widget_has_one(self, scene):
        assert scene.context is not None

    def test_it_is_the_profile_that_was_asked_for(self, scene):
        from OpenGL.GL import (
            GL_CONTEXT_CORE_PROFILE_BIT, GL_CONTEXT_PROFILE_MASK,
            glGetIntegerv,
        )

        scene.makeCurrent()
        assert one(glGetIntegerv(GL_CONTEXT_PROFILE_MASK)) \
            & GL_CONTEXT_CORE_PROFILE_BIT

    def test_a_compatibility_request_gets_the_old_pipeline(self, root):
        """Which is what the fixed-function widgets need."""
        from OpenGL.Tk import GLFrame

        made = GLFrame(root, width=64, height=64, profile='compatibility',
                       version=None)
        made.pack()
        made.waitForMap()
        made.makeCurrent()
        assert_the_old_pipeline_is_there()

    def test_a_version_the_driver_has_is_given(self, root):
        from OpenGL.GL import GL_MAJOR_VERSION, glGetIntegerv
        from OpenGL.Tk import GLFrame

        made = GLFrame(root, width=64, height=64, version=(3, 3))
        made.pack()
        made.waitForMap()
        made.makeCurrent()
        assert one(glGetIntegerv(GL_MAJOR_VERSION)) >= 3

    def test_an_impossible_request_is_an_error_rather_than_an_exit(self, root):
        """Xlib's default error handler prints and calls exit(); a library
        that leaves it in place ends the application instead of answering."""
        from OpenGL.Tk import GLFrame, TkContextError

        made = GLFrame(root, width=64, height=64, version=(9, 9))
        made.pack()
        with pytest.raises(TkContextError):
            made.waitForMap()

    def test_the_widget_still_works_after_a_refused_request(self, root):
        """A frame is a frame; only the GL half failed."""
        from OpenGL.Tk import GLFrame, TkContextError

        made = GLFrame(root, width=64, height=64, version=(9, 9))
        made.pack()
        with pytest.raises(TkContextError):
            made.waitForMap()
        assert made.winfo_exists()
        assert made.makeCurrent.__self__ is made


@needs_display
class TestAContextMadeToShare:
    """``share=`` names the context whose buffers, textures and programs the
    new one uses, so the driver numbers them together.  PyOpenGL is told, and
    a ``VBO`` made in either is deleted from the other."""

    def frame(self, root, **options):
        from OpenGL.Tk import GLFrame

        made = GLFrame(root, width=64, height=64, version=(3, 3), **options)
        made.pack(side='left')
        made.waitForMap()
        return made

    def a_buffer(self):
        np = pytest.importorskip('numpy', reason='a VBO is built from a numpy array')
        from OpenGL.arrays import vbo
        from OpenGL.GL import glIsBuffer

        buffer = vbo.VBO(np.zeros((3, 3), 'f'))
        buffer.bind()
        buffer.unbind()
        assert glIsBuffer(int(buffer))
        return buffer

    def test_the_contexts_have_one_identity(self, root):
        from OpenGL import dispatch

        first = self.frame(root)
        second = self.frame(root, share=first.context)
        first.makeCurrent()
        owner = dispatch.context_identity()
        second.makeCurrent()
        assert dispatch.context_identity() is owner

    def test_contexts_that_were_not_made_to_share_have_two(self, root):
        from OpenGL import dispatch

        first = self.frame(root)
        second = self.frame(root)
        first.makeCurrent()
        owner = dispatch.context_identity()
        second.makeCurrent()
        assert dispatch.context_identity() is not owner

    def test_a_buffer_dropped_while_the_other_is_current_is_deleted(self, root):
        import gc

        from OpenGL.GL import glIsBuffer

        first = self.frame(root)
        second = self.frame(root, share=first.context)
        first.makeCurrent()
        buffer = self.a_buffer()
        name = int(buffer)
        second.makeCurrent()
        del buffer
        gc.collect()
        assert not glIsBuffer(name)

    def test_a_buffer_dropped_where_nothing_is_shared_is_left_alone(self, root):
        import gc

        from OpenGL.GL import glIsBuffer

        first = self.frame(root)
        second = self.frame(root)
        first.makeCurrent()
        buffer = self.a_buffer()
        name = int(buffer)
        second.makeCurrent()
        del buffer
        gc.collect()
        first.makeCurrent()
        assert glIsBuffer(name)


@needs_display
class TestTheSwapIntervalRequest:
    """``swapInterval`` is applied once, before the first frame is drawn: the
    first swap is made by the ``<Map>`` binding, before any code of the
    caller's can say anything."""

    def recorded(self, root, **options):
        import importlib

        from OpenGL.Tk import GLFrame
        from OpenGL.Tk.context import IMPLEMENTATIONS, windowingSystem

        module, name = IMPLEMENTATIONS[windowingSystem(root)]
        implementation = getattr(importlib.import_module(module), name)
        calls = []
        original = implementation.setSwapInterval

        def record(self, interval):
            calls.append(interval)
            return original(self, interval)

        implementation.setSwapInterval = record
        try:
            made = GLFrame(root, width=64, height=64, **options)
            made.pack()
            made.waitForMap()
        finally:
            implementation.setSwapInterval = original
        return calls

    def test_a_named_interval_is_set(self, root):
        assert self.recorded(root, swapInterval=1)[:1] == [1]

    def test_zero_is_named_too(self, root):
        assert self.recorded(root, swapInterval=0)[:1] == [0]

    def test_an_unnamed_one_is_left_to_the_platform(self, root):
        from OpenGL.Tk.context import windowingSystem

        calls = self.recorded(root)
        if windowingSystem(root) == 'aqua':
            assert calls[:1] == [0]
        else:
            assert calls == []


@needs_display
class TestWhatADestroyedWidgetLeaves:
    """Nothing for the garbage collector to find.

    Tcl requires an interpreter to be deleted by the thread that created it,
    and the interpreter goes when the last reference to its ``tkinter.Tk``
    does.  A reference cycle through a widget puts that off to whichever
    collection finds it, on whatever thread happens to trigger one -- in a
    program with a worker thread, or under pytest-timeout on Windows, where the
    timer is a thread, that is Tcl aborting the process with "Tcl_AsyncDelete:
    async handler deleted by the wrong thread".  So with the collector off, a
    destroyed root and its widget have to go as soon as nothing names them.
    """

    def what_is_gone(self, build):
        """(root gone, widget gone) once *build*'s widget and its root are
        destroyed and dropped, with no collection in between"""
        import gc
        import weakref

        enabled = gc.isenabled()
        gc.collect()
        gc.disable()
        try:
            root = make_root()
            widget = build(root)
            references = weakref.ref(root), weakref.ref(widget)
            root.destroy()
            del root, widget
            return tuple(reference() is None for reference in references)
        finally:
            if enabled:
                gc.enable()

    def test_after_a_context_was_made(self):
        from OpenGL.Tk import GLFrame

        def build(root):
            made = GLFrame(root, width=64, height=64)
            made.pack()
            made.waitForMap()
            return made

        assert self.what_is_gone(build) == (True, True)

    def test_after_a_context_was_refused(self):
        """The refusal is kept for waitForMap to raise, and an exception keeps
        the frames it passed through -- which hold the widget."""
        from OpenGL.Tk import GLFrame, TkContextError

        def build(root):
            made = GLFrame(root, width=64, height=64, version=(9, 9))
            made.pack()
            with pytest.raises(TkContextError):
                made.waitForMap()
            with pytest.raises(TkContextError):
                made.makeCurrent()
            return made

        assert self.what_is_gone(build) == (True, True)


@needs_display
class TestDrawing:
    def test_initgl_runs_once(self, scene):
        scene.render()
        scene.render()
        assert scene.initialised == 1

    def test_redraw_runs_per_frame(self, scene):
        before = scene.drawn
        scene.render()
        assert scene.drawn == before + 1

    def test_what_was_drawn_is_in_the_buffer(self, scene):
        """The clear colour the fixture set, read back while it is still there.

        Read after ``render()`` instead, this would be asking for something no
        driver promises: ``render`` ends in ``swapBuffers``, and what a swap
        leaves in the back buffer is undefined.  A driver that flips rather
        than copies leaves whatever was on screen -- here, zeros on the first
        frame and the frame before on every one after, which is the same colour
        and so reads as a pass for the wrong reason.  So the frame is drawn the
        way ``render`` draws it and read before the swap.

        Within one count per channel, because the conversion from float to
        eight bits is the implementation's: 0.5 is 127.5 of 255, exactly
        between two values, and Mesa rounds it up where NVIDIA rounds it down.
        A driver is required to be near, not exact -- so asking for exact is
        asking one driver's arithmetic of every driver.
        """
        from OpenGL.GL import GL_RGB, GL_UNSIGNED_BYTE, glReadPixels

        assert scene.makeCurrent(), 'the widget is mapped, so it has a context'
        scene.redraw()
        pixel = list(bytes(glReadPixels(2, 2, 1, 1, GL_RGB, GL_UNSIGNED_BYTE)))
        assert len(pixel) == 3, pixel
        for channel, (found, wanted) in enumerate(zip(pixel, (64, 128, 191))):
            assert abs(found - wanted) <= 1, (
                'channel %d read back %d, not %d' % (channel, found, wanted)
            )

    def test_a_resize_does_not_run_initgl_again(self, scene):
        """It would rebuild every texture and shader each time somebody
        dragged a corner."""
        scene.configure(width=200, height=100)
        scene.update()
        assert scene.initialised == 1

    def test_a_resize_follows_with_the_viewport(self, root):
        from OpenGL.GL import GL_VIEWPORT, glGetIntegerv
        from OpenGL.Tk import GLFrame

        made = GLFrame(root, width=64, height=64)
        made.pack()                     # packed to its own size, not the root's
        made.waitForMap()
        made.configure(width=120, height=90)
        made.update()
        made.makeCurrent()
        assert [int(value) for value in glGetIntegerv(GL_VIEWPORT)][2:] == [120, 90]

    def test_rendering_before_the_window_exists_says_so(self, root):
        from OpenGL.Tk import GLFrame

        made = GLFrame(root, width=64, height=64)
        assert made.render() is False


@needs_display
class TestTheContextsLife:
    def test_destroying_the_widget_takes_the_context(self, scene):
        scene.destroy()
        scene.update()
        assert scene.context is None

    def test_letting_it_go_twice_is_letting_it_go_once(self, scene):
        scene.destroyContext()
        scene.destroyContext()
        assert scene.context is None

    def test_a_second_widget_gets_a_context_of_its_own(self, root, scene):
        from OpenGL.Tk import GLFrame

        other = GLFrame(root, width=64, height=64)
        other.pack()
        other.waitForMap()
        assert other.context is not scene.context
        assert other.context.handle != scene.context.handle


@needs_display
class TestTheAnimation:
    def _pump(self, scene, passes=10):
        """Let Tk's timers come due; `after` with no callback is its sleep"""
        for _ in range(passes):
            scene.after(5)
            scene.update()

    def test_it_renders_without_being_asked(self, scene):
        before = scene.drawn
        scene.startAnimation(1)
        try:
            self._pump(scene)
        finally:
            scene.stopAnimation()
        assert scene.drawn > before

    def test_stopping_it_stops_the_rendering(self, scene):
        scene.startAnimation(1)
        self._pump(scene, 2)
        scene.stopAnimation()
        self._pump(scene, 2)
        settled = scene.drawn
        self._pump(scene)
        assert scene.drawn == settled


@needs_display
class TestTheOldWidgets:
    """`RawOpengl` and `Opengl` keep working, and no longer need Togl."""

    def test_the_examination_widget_renders(self, root):
        from OpenGL.Tk import Opengl

        drawn = []
        made = Opengl(root, width=120, height=90, double=1)
        made.redraw = lambda widget: drawn.append(widget)
        made.pack()
        made.waitForMap()
        made.render()
        assert drawn, 'the widget never called its redraw'

    def test_rendering_puts_the_matrix_mode_back(self, root):
        """And does not raise doing it.

        The mode is an enum, and it was read with the double getter -- which
        answers 5888.0, a float the enum parameter refuses.  That came out of
        the finally that restores it, and the buffers are swapped after that
        block, so the frame was lost with it.  A Tk callback prints such an
        exception and carries on, which is why nothing here noticed.
        """
        from OpenGL.GL import GL_MATRIX_MODE, glGetIntegerv
        from OpenGL.Tk import RawOpengl

        # RawOpengl's render is the one that saves and restores the mode;
        # Opengl overrides it with its own.
        made = RawOpengl(root, width=120, height=90, double=1)
        made.pack()
        made.waitForMap()
        made.makeCurrent()
        before = one(glGetIntegerv(GL_MATRIX_MODE))
        made.render()
        made.makeCurrent()
        assert one(glGetIntegerv(GL_MATRIX_MODE)) == before

    def test_a_matrix_mode_that_could_not_be_read_is_not_put_back(
        self, root, monkeypatch
    ):
        """The frame still reaches the screen.

        ``glGetIntegerv`` answers 0 -- not an error, the untouched output
        buffer -- when no context is current, and 0 is not a matrix mode.
        Feeding that back raises ``GLError(1280)`` out of the ``finally``,
        which loses the frame: the buffers are swapped after that block.

        Staging a genuinely lost context underneath a mapped widget is not
        something a test can do without tearing down the window it is drawing
        into, so the read is what answers 0 here.  What is being held is the
        widget's response to it.
        """
        from OpenGL.Tk import RawOpengl, togl

        made = RawOpengl(root, width=64, height=64, double=1)
        made.pack()
        made.waitForMap()

        swapped = []
        monkeypatch.setattr(togl, 'glGetIntegerv', lambda pname: 0)
        monkeypatch.setattr(made, 'swapBuffers', lambda: swapped.append(True))

        assert made.render() is True
        assert swapped, 'the frame was drawn and then thrown away'

    def test_it_gets_a_compatibility_context(self, root):
        """It draws with glMatrixMode and gluPerspective, so it needs them."""
        from OpenGL.Tk import RawOpengl

        made = RawOpengl(root, width=64, height=64)
        made.pack()
        made.waitForMap()
        made.makeCurrent()
        assert_the_old_pipeline_is_there()

    def test_it_needs_no_togl(self, root):
        """Togl is a Tcl extension nobody has."""
        from OpenGL.Tk import RawOpengl

        made = RawOpengl(root, width=64, height=64)
        made.pack()
        made.waitForMap()
        assert made.context is not None
        assert 'Togl' not in root.tk.call('info', 'commands')

    @pytest.mark.parametrize('options, wanted', [
        ({'double': 1}, ('doubleBuffer', True)),
        ({'double': 0}, ('doubleBuffer', False)),
        ({'depth': 1}, ('depthSize', 24)),
        ({'depth': 0}, ('depthSize', 0)),
        ({'depthsize': 16}, ('depthSize', 16)),
        ({'stencil': 1}, ('stencilSize', 8)),
        ({'alpha': 1}, ('alphaSize', 8)),
        ({'stereo': 1}, ('stereo', True)),
    ])
    def test_the_togl_options_still_mean_what_they_meant(self, options, wanted):
        """`Opengl(master, double=1, depth=1)` is the idiom in every example
        this package has ever shipped."""
        from OpenGL.Tk.togl import attributesFromToglOptions

        attributes, remaining, _ = attributesFromToglOptions(options)
        assert getattr(attributes, wanted[0]) == wanted[1]
        assert remaining == {}

    def test_a_tk_option_is_left_for_tk(self):
        from OpenGL.Tk.togl import attributesFromToglOptions

        remaining = attributesFromToglOptions(
            {'width': 120, 'double': 1, 'cursor': 'crosshair'})[1]
        assert remaining == {'width': 120, 'cursor': 'crosshair'}

    def test_an_option_with_nothing_behind_it_is_ignored_not_refused(self):
        """`privatecmap` and friends describe a choice a context made through
        the window system does not have."""
        from OpenGL.Tk.togl import attributesFromToglOptions

        remaining = attributesFromToglOptions(
            {'privatecmap': 0, 'rgba': 1, 'accum': 1, 'ident': 'view'})[1]
        assert remaining == {}

    def test_togls_timer_becomes_the_animation_interval(self):
        from OpenGL.Tk.togl import attributesFromToglOptions

        _, remaining, animate = attributesFromToglOptions({'time': 20})
        assert animate == 20
        assert remaining == {}
