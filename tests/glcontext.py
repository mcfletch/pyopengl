#! /usr/bin/env python3
"""Shared, windowing- and API-agnostic base class for rendering tests.

Every suite here rests on this: the gl, glu and gles ones, and the stand-alone
check scripts through ``testdecorator``.  It holds the machinery they share so
they differ only where they genuinely must:

* :class:`ContextTestCase` -- the API-agnostic base.  It owns the fixture
  (create a context, clear it, tear it down), the ``TEST_VISIBLE`` / dwell
  behaviour, and the readback / introspection helpers.  It never imports an
  OpenGL entry-point module itself; instead it reaches GL through ``self.gl``
  (the core module, e.g. ``OpenGL.GL`` or ``OpenGL.GLES2``) and ``self.gl3``
  (the module exporting the indexed ``glGetStringi`` query), which the
  API-specific subclasses set.  GL enum *values* are identical across the
  modules, so ``self.gl.GL_RGBA`` and friends work for every backend.

* :func:`pick_backend` -- chooses the backend mixin from ``TEST_WINDOWING`` and
  what is installed: glfw or pygame for a window, egl or cgl for none.  It is
  the suite's one backend choice -- the suite base cases and ``testdecorator``
  all ask it -- and the backend module is imported lazily, so a glfw run never
  imports pygame.

A concrete test case is ``class Case(pick_backend(), SomeAPIBase)`` -- the
backend mixin supplies ``_create_context`` / ``_swap`` / ``_destroy_context``;
the API base supplies ``self.gl`` and any API-specific helpers.
"""

from __future__ import annotations
from __future__ import print_function

import os
import sys
import time
import ctypes
import logging

import backends
import unittest
import contextlib
import importlib.util
from typing import ClassVar

from OpenGL.CGL import parse_gl_version, version_shortfall  # noqa: F401 re-exported; the backends and checks import them from here

log = logging.getLogger(__name__)

#: The GL errors a driver uses to say it will not serve an entry point it
#: advertised: GL_INVALID_ENUM, GL_INVALID_VALUE, GL_INVALID_OPERATION.  These
#: are what `ContextTestCase.exercise` tolerates, and no others -- an
#: out-of-memory or an incomplete framebuffer says the call went wrong rather
#: than that the driver declined it.
TOLERATED = frozenset((0x0500, 0x0501, 0x0502))

#: ``(test id, reason, code)`` for every error `exercise()` forgave, so the
#: run can say how much of it proved reachability rather than behaviour.
FORGIVEN = []


# ---------------------------------------------------------------------------
# Backend selection
# ---------------------------------------------------------------------------
def _installed(name):
    """Return True if ``name`` is importable, without importing it.

    Importing glfw/pygame has side effects (subsystem init, allocations), so we
    only probe for the package metadata here.
    """
    try:
        return importlib.util.find_spec(name) is not None
    except (ImportError, ValueError):
        return False


#: The vocabulary is :mod:`backends`', so that this module and
#: ``testdecorator`` cannot disagree about which names TEST_WINDOWING may
#: take -- a name one accepts and another does not is a collection error.
_WINDOWED = backends.WINDOWED
_ALL_BACKENDS = backends.ALL


def pick_backend():
    """Return the windowing backend mixin class requested by the environment.

    Selection order:

    1. A headless backend when one is asked for by name: ``TEST_WINDOWING=egl``
       renders on an EGL device (see glcontext_egl), ``cgl`` on a macOS CGL
       context (see glcontext_cgl), ``wgl`` on a Windows pbuffer (see
       glcontext_wgl) and ``osmesa`` into an array in this process's memory
       (see glcontext_osmesa).  None needs a toolkit or a display.
    2. Otherwise probe which windowed backends are importable (``glfw``,
       ``pygame``, ``tk``), honour ``TEST_WINDOWING`` when set and available,
       and default to glfw, then pygame, then tk.
    """
    requested = backends.requested()

    if requested == 'egl':
        log.info('Test windowing backend: egl (headless EGL device)')
        from glcontext_egl import EGLDeviceBackend
        return EGLDeviceBackend

    if requested == 'cgl':
        log.info('Test windowing backend: cgl (headless macOS context)')
        from glcontext_cgl import CGLBackend
        return CGLBackend

    if requested == 'wgl':
        log.info('Test windowing backend: wgl (headless Windows pbuffer)')
        from glcontext_wgl import WGLBackend
        return WGLBackend

    if requested == 'osmesa':
        log.info('Test windowing backend: osmesa (software, into our own array)')
        from glcontext_osmesa import OSMesaBackend
        return OSMesaBackend

    available = [name for name in _WINDOWED
                 if _installed(backends.module_for(name))]
    if not available:
        raise ImportError(
            'No windowing backend available for tests; install glfw, pygame '
            'or tkinter (or run headless with TEST_WINDOWING=egl)'
        )
    if requested and requested not in available:
        raise ImportError(
            'TEST_WINDOWING=%s requested but %s is not installed'
            % (requested, requested)
        )

    backend = requested or available[0]
    log.info(
        'Test windowing backend: %s (TEST_WINDOWING=%s, available=%s)',
        backend, requested or '<unset>', ','.join(available),
    )
    if backend == 'glfw':
        from glcontext_glfw import GLFWBackend
        return GLFWBackend
    elif backend == 'pygame':
        from glcontext_pygame import PygameBackend
        return PygameBackend
    elif backend == 'tk':
        from glcontext_tk import TkBackend
        return TkBackend
    raise RuntimeError('Unhandled backend: %s' % (backend,))


class Context(object):
    """A GL context outside a TestCase, on whichever backend this machine has.

    :func:`pick_backend` hands out a mixin for a rendering case; this is the
    same backend, the same ``TEST_WINDOWING`` choice and the same skips, for
    the cases that cannot be one -- a fixture holding two contexts at once, a
    worker thread taking one, a child process settling a question that is
    settled once per process.  Such a case that opens a GLFW window of its own
    is absent on every machine whose contexts come from somewhere else: an EGL
    device in a container, CGL on a macOS runner with no window server.

    Requirements are :class:`ContextTestCase`'s, as keywords::

        with Context(profile='core', gl_version=(3, 3)) as context:
            ...

    ``share_with`` is another :class:`Context`: the new one is created to share
    its buffers, textures and programs with that one, as ``glfwCreateWindow``'s
    ``share`` argument or ``eglCreateContext``'s ``share_context`` does.  It
    skips on a backend that cannot make a shared context.  The harness does not
    tell PyOpenGL about the sharing -- that is
    :func:`OpenGL.dispatch.share_context`, which a case calls where it means a
    program to have done so.

    Raises :exc:`unittest.SkipTest` where the machine cannot serve the
    request -- which is what the backends raise, and what pytest and unittest
    both read as a skip -- including where the context that came back is older
    than the one asked for.  See :func:`version_shortfall` for why that gap is
    a skip and not a failure.
    """

    #: the entry-point module each API's version string is read through.
    _API_MODULES: ClassVar[dict] = {'gl': 'OpenGL.GL', 'gles': 'OpenGL.GLES2', 'es': 'OpenGL.GLES2'}

    def __init__(self, share_with=None, **requirements):
        namespace = dict(
            requirements, runTest=lambda self: None,
            share_with=None if share_with is None else share_with._case,
        )
        self._case = type(
            'StandaloneContext', (pick_backend(), ContextTestCase), namespace,
        )('runTest')
        self._case._open_context()
        self._released = False
        try:
            self._check_version()
        except BaseException:
            self.release()
            raise

    def _check_version(self):
        """Refuse a context older than the one asked for, as setUp does."""
        case = self._case
        if case.profile == 'any':
            return
        module = importlib.import_module(
            self._API_MODULES[getattr(case, 'api', 'gl').lower()]
        )
        case.gl = case.gl3 = module
        shortfall = version_shortfall(
            case.getString(module.GL_VERSION), case.gl_version)
        if shortfall:
            raise unittest.SkipTest(shortfall)

    @property
    def gl_version(self):
        return self._case.gl_version

    @property
    def profile(self):
        return self._case.profile

    @property
    def handle(self):
        """This context's handle, whichever context is current now."""
        return self._case._context_handle()

    def make_current(self):
        """Make this the context the calling thread draws through."""
        self._case._make_current()
        return self

    def let_go(self):
        """Leave the calling thread with no context current.

        A worker that made this context current calls it before it ends.  A
        context is current on one thread at a time, and GLX answers another
        thread that takes it with ``BadAccess``, for which Xlib ends the
        process.
        """
        self._case._let_go()

    def release(self, forget=True):
        """Destroy the context and tell the dispatch layer it is gone.

        Safe to call twice, so a caller that released explicitly can still
        leave the ``with`` block.

        ``forget=False`` destroys it *without* saying so, which is the state a
        program is in when it tears a context down and does not notify
        PyOpenGL -- what a cleanup handler running after its context has gone
        actually faces.  A case about that behaviour asks for it; everything
        else wants the notification, since the handle is an address the driver
        hands out again.
        """
        if not self._released:
            self._released = True
            if forget:
                self._case._release_context()
            else:
                self._case._destroy_context()

    def __enter__(self):
        return self

    def __exit__(self, *exception):
        self.release()


#: The ``GL_RENDERER`` names of Mesa's software rasterizers.
MESA_SOFTWARE_RENDERERS = ('llvmpipe', 'softpipe')

#: What a child process exits with to say there is nothing here to test with.
NOTHING_TO_TEST_WITH = 77

#: The first lines of a child process that needs a context.
#:
#: Several cases run in a fresh interpreter, because what they check is settled
#: once per process: which dispatch implementation is installed, what a call
#: with no context does, what the attribute surface looks like.  They need a
#: context on the same backend the in-process suites use, or they are absent on
#: every machine whose contexts do not come from GLFW.  This puts this
#: directory on the child's path and hands it :func:`context_or_exit`;
#: interpolate it at the top of the script.
CHILD_PREAMBLE = (
    'import sys\n'
    'sys.path.insert(0, %r)\n'
    'from glcontext import context_or_exit, NOTHING_TO_TEST_WITH\n'
) % (os.path.dirname(os.path.abspath(__file__)),)


def es_refusal():
    """Why this process cannot serve an OpenGL ES context, or None.

    ES contexts come through EGL, and the entry points through an ES library:
    Windows and macOS have neither unless ANGLE is installed, and a Linux
    machine may lack libGLESv2.  Without the library the ES namespaces fall
    back to the desktop one, which answers a different API.
    """
    if backends.requested() == 'egl':
        refusal = backends.egl_refusal()
        if refusal is not None:
            return 'no EGL here: %s' % (refusal,)
    from OpenGL.platform import PLATFORM

    if PLATFORM.GLES2 is None:
        return 'this platform has no OpenGL-ES library'
    return None


def context_or_exit(**requirements):
    """A :class:`Context` for a child process, or exit saying there is none.

    A child cannot skip itself -- the parent reads its exit status -- so a
    machine that cannot serve the request ends the child with
    :data:`NOTHING_TO_TEST_WITH` and the reason on stderr, which the parents
    here turn into a skip.
    """
    if requirements.get('api', 'gl').lower() in ('gles', 'es'):
        missing = es_refusal()
        if missing:
            print(missing, file=sys.stderr)
            raise SystemExit(NOTHING_TO_TEST_WITH)
    try:
        return Context(**requirements)
    except unittest.SkipTest as reason:
        print(reason, file=sys.stderr)
        raise SystemExit(NOTHING_TO_TEST_WITH) from reason


def window_was_made(window):
    """Whether GLFW actually made the window it was asked for.

    ``glfw.create_window`` answers a **NULL** ``LP__GLFWwindow`` where it could
    not -- no accelerated pixel format, no display, a version the driver will
    not give -- and a NULL ctypes pointer is falsy but *not* ``None``.  So
    ``window is None`` reads a refusal as a window: the caller makes it
    current, gets no context, and every call through it answers zero.  The
    cases that follow then fail on what they assert rather than skipping on
    what they have, and the reason is nowhere in the failure.

    Used by the fixtures here; a child-process script writes ``if not window``,
    which is the same test.
    """
    return bool(window)


def forget_context(handle):
    """Tell the dispatch layer a context is gone.

    Its table of resolved entry points is keyed by the context handle, and a
    handle is an address the driver hands out again -- three hundred contexts
    through this suite reuse a couple of dozen addresses.  A context torn down
    without saying so leaves its resolved pointers behind for whichever context
    lands on that address next, which then answers about a context that no
    longer exists: not a leak but a wrong answer, and one that surfaces as an
    entry point reported missing where it is supported, or present where it is
    not.

    :class:`ContextTestCase` does this for every context it makes; a test that
    makes its own calls this.
    """
    if not handle:
        return
    try:
        from OpenGL import _dispatch
    except ImportError:                    # pragma: no cover - ctypes-only build
        return
    _dispatch.forget_context(handle)


# ---------------------------------------------------------------------------
# API-agnostic base test case
# ---------------------------------------------------------------------------
class ContextTestCase(unittest.TestCase):
    """Toolkit- and API-agnostic base for context-backed rendering tests.

    Subclasses set :attr:`gl` / :attr:`gl3` to the relevant OpenGL entry-point
    modules and may override the context-requirement attributes below; a
    backend mixin supplies the window/context creation hooks.
    """

    # --- context requirements (override on subclasses / individual tests) --
    #: 'gl' for desktop OpenGL, 'gles' for OpenGL-ES (consumed by the backend).
    api = 'gl'
    #: 'core' or 'compatibility' (a.k.a. full) profile (desktop GL only).
    profile = 'compatibility'
    #: (major, minor) version to request.
    gl_version = (2, 1)
    red_size = green_size = blue_size = alpha_size = 8
    depth_size = 24
    stencil_size = 8
    #: accumulation-buffer bits (legacy; request non-zero to use glAccum).
    accum_size = 0
    #: Ask for a debug context, so the driver will report through
    #: GL_KHR_debug.  A backend with no way to ask makes an ordinary context:
    #: the extension is the authority on whether reporting is available, and a
    #: case that needs it checks for it.
    debug_context = False
    width = height = 128
    #: Off by default: a suite that maps windows takes over the screen of
    #: whoever runs it, and steals focus while they are doing something
    #: else.  ``TEST_VISIBLE=1`` to watch a run.  A hidden window still
    #: has a real context on the real driver, so nothing is given up.
    visible = os.environ.get('TEST_VISIBLE', '0').lower() in ('1', 'true', 'yes')
    #: seconds to leave a visible window on screen after rendering.  Override
    #: with TEST_DWELL (e.g. TEST_DWELL=5 to eyeball the window/backend).
    dwell = float(os.environ.get('TEST_DWELL', '0.017' if not visible else '0.2'))

    #: core entry-point module (e.g. OpenGL.GL / OpenGL.GLES2); set by subclass.
    gl = None
    #: module exporting the indexed glGetStringi query (GL / GLES3); subclass.
    gl3 = None

    #: The case whose context this one is created to share objects with, or
    #: ``None``.  Set by :class:`Context`; a backend that can share reads it
    #: through :meth:`_sharing`.
    share_with = None

    # --- backend hooks (a mixin must implement these) --------------------
    def _create_context(self):
        raise NotImplementedError(
            'No windowing backend mixed in; compose with a backend from '
            'pick_backend()'
        )

    def _swap(self):
        raise NotImplementedError

    def _native_context(self):
        """What the toolkit takes as the context to share with (a GLFW window,
        an EGL context handle).  A backend that can make a shared context
        defines this and reads :meth:`_sharing` where it creates one."""
        raise NotImplementedError

    def _sharing(self):
        """The native context to create this one sharing with, or ``None``.

        Skips where the backend has no :meth:`_native_context`, which is how a
        backend says it cannot make a shared context.
        """
        if self.share_with is None:
            return None
        try:
            return self.share_with._native_context()
        except NotImplementedError:
            self.skipTest(
                'the %s backend cannot make a context that shares with another'
                % (getattr(self, 'backend_name', type(self).__name__),))

    def _make_current(self):
        """Make this instance's context current on the calling thread.

        Every backend can, and a case that holds more than one context at a
        time -- or hands one to a worker thread -- has no other way to say
        which context it means.
        """
        raise NotImplementedError

    def _let_go(self):
        """Leave the calling thread with no context current.

        Provided by each backend whose contexts can share objects, which are
        the ones a case makes current on a worker thread.
        """
        raise NotImplementedError

    def _destroy_context(self):
        raise NotImplementedError

    # --- taking a context and giving it back ------------------------------
    def _open_context(self):
        """Create the requested context, with no abandoned block left open.

        A GL context cannot be created while a ``glBegin`` block is open on
        the current one: a block is closed in the context that opened it, the
        specification defines nothing for a context made or destroyed inside
        one, and Intel's Windows ICD faults in ``wglCreateContext`` -- so the
        crash lands on whichever case asks for the next context rather than on
        the one that abandoned the block.  The toolkits here make their own
        contexts, so PyOpenGL is never told this is about to happen and the
        owner of the call says it: see
        :func:`OpenGL.error.end_abandoned_block`.
        """
        from OpenGL import error

        error.end_abandoned_block()
        self._sharing()  # skips on a backend that cannot honour share_with
        self._create_context()

    # --- giving a context back -------------------------------------------
    def _context_handle(self):
        """The GL context handle the dispatch table is keyed by, or ``None``.

        This instance's, not whichever context happens to be current: another
        case's may have been made current since, and the table to forget is
        the one belonging to the context about to be destroyed.  So the
        context is made current first.
        """
        try:
            from OpenGL import platform

            self._make_current()
            return platform.PLATFORM.GetCurrentContext()
        except Exception:  # noqa: BLE001 a context already gone fails as its platform does  # pragma: no cover
            return None

    def _release_context(self):
        """Destroy the context and tell the dispatch layer it is gone.

        The layer's table of resolved entry points is keyed by the context
        handle, and a handle is an address the driver is free to hand out
        again -- three hundred contexts through this fixture reuse a couple of
        dozen addresses.  A context torn down without saying so leaves its
        resolved pointers behind for whichever context lands on that address
        next, which then answers about a context that no longer exists: not a
        leak but a wrong answer, showing up as a test passing for the wrong
        reason or a call into a function the new context does not have.

        Here rather than in each backend, because it is true of all of them.
        """
        handle = self._context_handle()
        try:
            self._destroy_context()
        finally:
            forget_context(handle)

    # --- fixture ----------------------------------------------------------
    def setUp(self):
        """Create the requested context and leave it current and cleared.

        A context that does not provide the version the case asked for skips
        it: not every backend refuses such a request, and calling an entry
        point the context does not implement is a crash rather than a failure
        on a platform whose entry points resolve regardless -- see
        :func:`version_shortfall`.
        """
        self._open_context()
        # Registered here rather than done in tearDown, for two reasons.
        # unittest runs tearDown() before doCleanups(), so destroying the
        # context there would destroy it before any addCleanup() the test
        # registered -- and cleanups run newest-first, so registering this one
        # now puts it last of all.  It also means a setUp that fails after this
        # point still gives the context back.
        self.addCleanup(self._release_context)
        self._cleanup = []
        if self.profile != 'any':
            shortfall = version_shortfall(
                self.getString(self.gl.GL_VERSION), self.gl_version)
            if shortfall:
                self.skipTest(shortfall)
        self._setup_default_objects()
        self.gl.glViewport(0, 0, self.width, self.height)
        self.gl.glClearColor(0.0, 0.0, 0.25, 1.0)
        self.gl.glClear(self.gl.GL_COLOR_BUFFER_BIT | self.gl.GL_DEPTH_BUFFER_BIT)
        self.check_error('setUp')

    def _setup_default_objects(self):
        """Hook for API-specific post-context setup (e.g. a core-profile VAO)."""

    def tearDown(self):
        cleanups = getattr(self, '_cleanup', [])
        failed = None
        while cleanups:
            try:
                cleanups.pop()()
            except Exception as err:  # noqa: BLE001 every cleanup runs; the first failure is raised after them
                failed = failed or err
        self._swap()  # present, so a visible run shows the frame
        if self.visible and self.dwell:
            time.sleep(self.dwell)
        if failed is not None:
            raise failed

    def defer_cleanup(self, fn):
        """Register ``fn`` to run at teardown, newest first.

        Every registered cleanup runs; the first one to raise fails the case,
        once the others have run.
        """
        self._cleanup.append(fn)

    # --- introspection helpers -------------------------------------------
    def getString(self, enum):
        value = self.gl.glGetString(enum)
        if isinstance(value, bytes):
            return value.decode('ascii', 'replace')
        return value

    def getStringi(self, enum, index):
        value = self.gl3.glGetStringi(enum, index)
        if isinstance(value, bytes):
            return value.decode('ascii', 'replace')
        return value

    def getInteger(self, enum, count=1):
        buf = (ctypes.c_int * count)()
        self.gl.glGetIntegerv(enum, buf)
        return buf[0] if count == 1 else list(buf)

    def version(self):
        """The context's version as a ``(major, minor)`` int tuple.

        Read from ``GL_VERSION``, which every context answers.
        ``GL_MAJOR_VERSION`` arrived with GL 3.0 and ES 3.0, so asking a 2.1
        context for it is ``GL_INVALID_ENUM`` rather than a version -- and 2.1
        is the only profile macOS gives with fixed function in it, which is the
        one every compatibility case here runs on.

        The integer queries answer where the driver's string cannot be read;
        they exist wherever such a string does.
        """
        found = parse_gl_version(self.getString(self.gl.GL_VERSION))
        if found is not None:
            return found
        return (
            self.getInteger(self.gl.GL_MAJOR_VERSION),
            self.getInteger(self.gl.GL_MINOR_VERSION),
        )

    def extensions(self):
        """Return the set of supported extension strings.

        Uses the GL3/ES3 indexed query when available, falling back to the
        space-separated ``GL_EXTENSIONS`` string for older contexts.
        """
        if self.gl_version >= (3, 0):
            count = self.getInteger(self.gl3.GL_NUM_EXTENSIONS)
            return {self.getStringi(self.gl3.GL_EXTENSIONS, i) for i in range(count)}
        raw = self.getString(self.gl.GL_EXTENSIONS) or ''
        return set(raw.split())

    def require_extension(self, name):
        if name not in self.extensions():
            self.skipTest('extension %s not available' % (name,))

    def skip_on_mesa_software(self, entry_point, reason):
        """Skip where Mesa's software rasterizer is the renderer.

        For an entry point that llvmpipe and softpipe list the extension of
        and leave with no implementation behind it: the call jumps to address
        0 and ends the process, from C as from Python.  ``reason`` says what
        the driver does not have.
        """
        renderer = self.getString(self.gl.GL_RENDERER) or ''
        if any(name in renderer for name in MESA_SOFTWARE_RENDERERS):
            self.skipTest('%s: %s (%s)' % (entry_point, reason, renderer))

    def require_feature(self, name, core, extension):
        """Skip unless this context implements `name`, by version or extension.

        ``bool(some_entry_point)`` answers a different question: whether the
        *library* exports the symbol.  macOS exports every one of them from the
        framework whatever the current context implements, so a 2.1 context
        there resolves ``glGenVertexArrays``, calls it, and answers
        ``GL_INVALID_OPERATION`` -- a GL error naming a call the guard had
        already decided was available.  What a context implements is said by
        its own version, or by an extension it lists.
        """
        found = self.version()
        if found >= tuple(core) or extension in self.extensions():
            return
        self.skipTest(
            'this context has no %s: it is GL %d.%d, below the %d.%d that '
            'introduced them, and does not offer %s'
            % (name, found[0], found[1], core[0], core[1], extension)
        )

    def require_version(self, major, minor):
        if self.version() < (major, minor):
            self.skipTest('GL %d.%d required' % (major, minor))

    @contextlib.contextmanager
    def allow_missing(self):
        """Skip the test if an entry point is not exported by the driver."""
        from OpenGL import error

        try:
            yield
        except error.NullFunctionError as err:
            self.skipTest('entry point not exported: %s' % (err,))

    @contextlib.contextmanager
    def exercise(self, reason):
        """Reach an entry point, tolerating a driver that does not serve it.

        For the case where what is being asked is *reachability*: the binding
        exists, the arguments convert, the call gets to the driver.  A driver
        that advertises an extension and then refuses one of its entry points
        is a real and common thing, and that refusal is not this suite's to
        fail on -- but it is worth naming, which is what `reason` is for and
        why it is required.

        Only the three codes a driver uses to say "not really, no" are
        tolerated.  ``GL_OUT_OF_MEMORY``, ``GL_INVALID_FRAMEBUFFER_OPERATION``
        and ``GL_CONTEXT_LOST`` are never a known gap: they say the call went
        wrong, or the case set its context up wrong, and swallowing them is how
        a suite passes while proving nothing.

        Every error forgiven here is recorded in :data:`FORGIVEN`, and the run
        prints the tally, so how much of the suite is proving reachability
        rather than behaviour stays visible.

        Prefer :meth:`tolerate_glerror` where the code is known exactly, and
        plain calls with :meth:`check_error` where the driver should succeed.
        """
        from OpenGL import error

        assert reason, 'exercise() needs a reason: what is being tolerated, and why'
        try:
            yield
        except error.NullFunctionError as err:
            self.skipTest('entry point not exported: %s' % (err,))
        except error.GLError as err:
            code = getattr(err, 'err', None)
            if code not in TOLERATED:
                raise
            FORGIVEN.append((self.id(), reason, int(code)))
        drained = []
        while True:
            code = self.gl.glGetError()
            if code == self.gl.GL_NO_ERROR:
                break
            drained.append(int(code))
        unexpected = [code for code in drained if code not in TOLERATED]
        if unexpected:
            raise AssertionError(
                'the driver reported %s, which is not a refusal to serve an '
                'entry point: %s'
                % (', '.join('0x%x' % code for code in unexpected), reason)
            )
        if drained:
            FORGIVEN.append((self.id(), reason, tuple(drained)))

    @contextlib.contextmanager
    def tolerate_glerror(self, *codes):
        """Run a block, tolerating the given GLError ``codes`` (any if omitted).

        For exercising an entry point whose *reachability* is the point, where a
        well-defined GLError is an acceptable outcome on some drivers -- e.g. a
        driver that advertises KHR_robustness but does not actually serve a
        rarely-used robust getter, which the equivalent non-robust call proves
        is otherwise valid.  An *unlisted* error still propagates, so this does
        not hide unexpected failures.  Drains the error queue afterwards.
        """
        from OpenGL import error

        try:
            yield
        except error.GLError as err:
            if codes and err.err not in codes:
                raise
        while self.gl.glGetError() != self.gl.GL_NO_ERROR:
            pass

    def require_entrypoint(self, fn, name):
        """Skip unless ``fn`` resolved to a real entry point on this driver.

        Some ES-only EXT commands share a name with a desktop-GL command; under
        the shared headless ``PYOPENGL_PLATFORM=egl`` process PyOpenGL can cache
        a null for the ES variant once the GL one has been used.  Guarding keeps
        a combined run robust instead of raising NullFunctionError.
        """
        if not bool(fn):
            self.skipTest('entry point %s did not resolve in this process' % (name,))

    #: dtype code -> ctypes scalar, for get_checked's canary buffer.
    _CANARY_CTYPES: ClassVar[dict] = {
        'i': ctypes.c_int, 'i4': ctypes.c_int,
        'I': ctypes.c_uint, 'u4': ctypes.c_uint,
        'f': ctypes.c_float, 'f4': ctypes.c_float,
        'd': ctypes.c_double, 'f8': ctypes.c_double,
        'B': ctypes.c_ubyte, 'u1': ctypes.c_ubyte,
        'q': ctypes.c_longlong, 'i8': ctypes.c_longlong,
        'Q': ctypes.c_ulonglong, 'u8': ctypes.c_ulonglong,
    }

    def get_checked(self, fn, args, count, dtype='i'):
        """Call a ``glGet*v``-style command with an oversized, canary-filled
        output buffer and assert it wrote no further than ``count`` elements.

        A too-small output buffer silently overruns the heap (manifesting later
        as nondeterministic corruption), so allocate generously, stamp every
        slot with a sentinel, call ``fn(*args, buffer)``, and verify the slots
        past ``count`` still hold the sentinel.  Returns the first ``count``
        elements as a list.  Uses ctypes (no numpy dependency).
        """
        sentinel = 123  # representable as int / uint / float / ubyte
        slots = max(count + 64, 256)
        buf = (self._CANARY_CTYPES[dtype] * slots)(*([sentinel] * slots))
        fn(*args, buf)
        overrun = [i for i in range(count, slots) if buf[i] != sentinel]
        self.assertFalse(
            overrun,
            'glGet overran its output buffer past %d element(s); wrote into slots %r'
            % (count, overrun[:8]),
        )
        return [buf[i] for i in range(count)]

    # --- error / pixel helpers -------------------------------------------
    def check_error(self, context=''):
        err = self.gl.glGetError()
        self.assertEqual(
            err, self.gl.GL_NO_ERROR, 'GL error 0x%x during %s' % (err, context or '?')
        )

    def read_pixel(self, x, y):
        buf = (ctypes.c_ubyte * 4)()
        self.gl.glReadPixels(
            x, y, 1, 1, self.gl.GL_RGBA, self.gl.GL_UNSIGNED_BYTE, buf
        )
        self.check_error('glReadPixels')
        return tuple(buf)

    def read_image(self, x=0, y=0, width=None, height=None):
        width = self.width if width is None else width
        height = self.height if height is None else height
        image = self.gl.glReadPixels(
            x, y, width, height, self.gl.GL_RGBA, self.gl.GL_UNSIGNED_BYTE,
            outputType=None,
        )
        self.check_error('glReadPixels')
        return image

    #: What ``glGetGraphicsResetStatus`` answers, by the value it returns.  A
    #: context that has been reset keeps accepting calls and drawing nothing,
    #: so this is the only place the difference is visible.
    _RESET_STATUS: ClassVar[dict] = {
        0x8253: 'GL_GUILTY_CONTEXT_RESET -- this context caused a reset',
        0x8254: 'GL_INNOCENT_CONTEXT_RESET -- another context caused a reset',
        0x8255: 'GL_UNKNOWN_CONTEXT_RESET -- a reset of unattributed cause',
    }

    def reset_status(self):
        """Say whether the driver has reset this context, or ``None``.

        ``None`` where the query is not available: it is core desktop GL from
        4.5 and comes with ``KHR_robustness`` / ``ARB_robustness`` before that,
        while on ES it lives only in the extension modules -- the ``GLES2`` and
        ``GLES3`` namespaces do not carry it.  ``''`` where the driver reports
        no reset.
        """
        from OpenGL import error

        for holder, name in self._reset_queries():
            query = getattr(holder, name, None)
            if query is None or not bool(query):
                continue
            try:
                status = query()
            except error.GLError:
                continue    # advertised, and refused by this context
            if not status:
                return ''
            return self._RESET_STATUS.get(status, 'reset status 0x%x' % (status,))
        return None

    #: Where the query lives on ES, since the API namespace does not carry it.
    _ES_ROBUSTNESS = (
        ('OpenGL.GLES2.KHR.robustness', 'glGetGraphicsResetStatusKHR'),
        ('OpenGL.GLES2.EXT.robustness', 'glGetGraphicsResetStatusEXT'),
    )

    def _reset_queries(self):
        """``(module, name)`` pairs that might answer, best first."""
        found = [
            (self.gl, 'glGetGraphicsResetStatus'),
            (self.gl, 'glGetGraphicsResetStatusKHR'),
            (self.gl, 'glGetGraphicsResetStatusARB'),
        ]
        if getattr(self, 'api', 'gl').lower().startswith('gles'):
            for name, entry in self._ES_ROBUSTNESS:
                try:
                    found.append((importlib.import_module(name), entry))
                except ImportError:
                    pass
        return found

    def assert_pixel(self, x, y, expected, tolerance=8):
        actual = self.read_pixel(x, y)
        # A frame that read back entirely empty is the shape a reset context
        # gives -- it accepts every call, reports no error and draws nothing --
        # so ask before reporting it as a wrong colour.
        note = ''
        if not any(actual):
            status = self.reset_status()
            if status:
                note = '; %s' % (status,)
            elif status == '':
                note = '; the driver reports no context reset'
        for chan, (a, e) in enumerate(zip(actual, expected)):
            self.assertLessEqual(
                abs(a - e),
                tolerance,
                'pixel (%d,%d) channel %d = %r, expected ~%r (got %r)%s'
                % (x, y, chan, a, e, actual, note),
            )
