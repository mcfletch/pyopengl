#!/usr/bin/env python
"""Builds accelleration functions for PyOpenGL
"""
from setuptools import setup, Extension

try:
    from Cython.Distutils import build_ext
except ImportError:
    have_cython = False
    build_ext = False
else:
    have_cython = True

import sys, os

HERE = os.path.normpath(os.path.abspath(os.path.dirname(__file__)))

extensions = []


def _our_version():
    """This package's version, read without importing it.

    Importing ``OpenGL_accelerate`` during its own build would need the
    extensions that are not built yet, so the assignment is read out of the
    source the way the build backend reads it.
    """
    import re

    with open(
        os.path.join(HERE, 'OpenGL_accelerate', '__init__.py'), encoding='utf-8'
    ) as handle:
        source = handle.read()
    found = re.search(r'^__version__\s*=\s*["\']([^"\']+)["\']', source, re.M)
    if not found:
        raise RuntimeError('OpenGL_accelerate/__init__.py states no __version__')
    return found.group(1)


def pyopengl_requirement():
    """The PyOpenGL this accelerate pairs with, as a requirement string.

    Exact, because the two are released together from one repository and the
    dispatch extension's tables are generated from that PyOpenGL: a mismatched
    pair does not degrade, it dispatches through the wrong slot indices.
    ``OpenGL._dispatch`` refuses one at import; this stops pip assembling one
    in the first place, which is a better place to learn it than the first
    entry point a program calls.

    Read from this package's own version so there is one number to bump.
    """
    return 'PyOpenGL==%s' % (_our_version(),)


VERSION_HEADER = 'src/c/generated/pygl_version.h'


def write_version_header():
    """State the version in a header, and answer where it was written.

    The extension reports at import which PyOpenGL its tables came from, so
    that number has to reach the C.  A ``-D`` on the command line would too,
    but a compiler driver's flags are not something the build compares against
    an object file it already has: bump the version, and the existing
    ``pygl_runtime.o`` is still newer than every source and header, so it is
    linked as it stands and the new build announces the old version.  A header
    is compared, being in ``depends``, so a bump recompiles what includes it.

    Rewritten only when the contents change, so an unchanged version does not
    invalidate the objects on every build.
    """
    path = os.path.join(HERE, VERSION_HEADER)
    contents = (
        '/* Written by accelerate\'s setup.py from OpenGL_accelerate.__version__.\n'
        ' * The pair is released together and carries one number, so this is\n'
        ' * the PyOpenGL whose generated tables this extension holds. */\n'
        '#define PYOPENGL_VERSION "%s"\n' % (_our_version(),)
    )
    try:
        with open(path, encoding='utf-8') as handle:
            if handle.read() == contents:
                return VERSION_HEADER
    except OSError:
        pass
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + '.partial', 'w', encoding='utf-8') as handle:
        handle.write(contents)
    os.replace(path + '.partial', path)
    return VERSION_HEADER


def c_dispatch_flags():
    """The compiler flags for the dispatch extensions' own C.

    Where the extensions are required, a pointer of the wrong type is an error
    under every gcc and clang: gcc 14 refuses one by default and older releases
    only warn, so the build that requires the extension is the one that would
    otherwise pass here and fail on the next compiler.
    """
    if sys.platform == 'win32' or not os.environ.get('PYOPENGL_REQUIRE_C_DISPATCH'):
        return []
    return ['-Werror=incompatible-pointer-types']


def dispatch_extension():
    """The registry-generated C implementation of the OpenGL entry points.

    It lives here rather than in ``pyopengl`` so that ``pyopengl`` stays a
    single universal wheel: the C is what needs a compiler and a wheel per
    platform, and this package is already the optional compiled companion.
    "Is the fast path available?" is then the question it has always been --
    is accelerate installed?

    Both packages are released together from one repository, and the two
    share generated tables, so the versions must match exactly; the module
    checks that at import.
    """
    import glob

    if os.environ.get('PYOPENGL_NO_C_DISPATCH'):
        return []
    if sys.implementation.name != 'cpython':
        # The extension reaches CPython's vectorcall protocol directly.  On
        # PyPy it would compile, import, and route every call through an
        # emulated vectorcall across the cpyext boundary -- the slowest path
        # available, chosen by default, on the interpreter the ctypes
        # implementation exists to serve.
        return []
    generated = os.path.join(HERE, 'src', 'c', 'generated')
    sources = sorted(
        os.path.relpath(path, HERE).replace(os.sep, '/')
        for path in glob.glob(os.path.join(generated, '*.c'))
    )
    if not sources:
        return []
    sources.insert(0, 'src/c/pygl_handwritten.c')
    sources.insert(0, 'src/c/pygl_runtime.c')
    # setuptools does not work out header dependencies, so a change to pygl.h
    # would otherwise leave the generated objects stale and the build mixed:
    # objects compiled against one version of a macro linked with a runtime
    # compiled against another.
    headers = [
        'src/c/pygl.h',
        'src/c/generated/pygl_elements.h',
        'src/c/generated/pygl_glgets.h',
        # Says which PyOpenGL these tables were generated from, so that a
        # mismatched pair is refused with a sentence rather than dispatching
        # through the wrong slot indices.
        write_version_header(),
    ]
    return [
        Extension(
            'OpenGL_accelerate.dispatch',
            sources=sources,
            include_dirs=['src/c', 'src/c/generated'],
            extra_compile_args=c_dispatch_flags(),
            depends=[
                path for path in headers if os.path.exists(os.path.join(HERE, path))
            ],
            # Optional so a source install without a compiler still yields a
            # working accelerate; PyOpenGL falls back to ctypes on its own.
            # Set PYOPENGL_REQUIRE_C_DISPATCH=1 while working on it, or a
            # compile error is a warning and the stale object is kept.
            optional=not os.environ.get('PYOPENGL_REQUIRE_C_DISPATCH'),
        )
    ]


def vulkan_extension():
    """The registry-generated C implementation of the Vulkan commands.

    ``OpenGL.vk`` uses it as ``OpenGL`` uses the GL dispatch extension, under
    the same conditions and with the same version requirement.  No Vulkan
    headers or libraries are needed to build it: the loader is opened at run
    time, from Python.
    """
    import glob

    if os.environ.get('PYOPENGL_NO_C_DISPATCH') or sys.implementation.name != 'cpython':
        return []
    generated = os.path.join(HERE, 'src', 'c', 'vk', 'generated')
    sources = sorted(
        os.path.relpath(path, HERE).replace(os.sep, '/')
        for path in glob.glob(os.path.join(generated, '*.c'))
    )
    if not sources:
        return []
    headers = ['src/c/vk/pyvk.h', write_version_header()]
    return [
        Extension(
            'OpenGL_accelerate.vkdispatch',
            sources=['src/c/vk/pyvk_runtime.c'] + sources,
            include_dirs=['src/c/vk', 'src/c/generated'],
            extra_compile_args=c_dispatch_flags(),
            depends=[path for path in headers if os.path.exists(os.path.join(HERE, path))],
            optional=not os.environ.get('PYOPENGL_REQUIRE_C_DISPATCH'),
        )
    ]


extensions.extend(dispatch_extension())
extensions.extend(vulkan_extension())


#: Where the toolchain the generated C was written against is recorded.
TOOLCHAIN_STAMP = os.path.join(HERE, 'src', '.cython-toolchain')


def _toolchain():
    """Cython and numpy as the generated C sees them: version strings.

    numpy is in here because these modules ``cimport numpy``, and what that
    expands to is numpy's own declarations rather than anything in this
    package.
    """
    from Cython import __version__ as cython_version

    try:
        from numpy import __version__ as numpy_version
    except ImportError:                     # the numpy extension is skipped
        numpy_version = 'none'
    return 'cython %s\nnumpy %s\n' % (cython_version, numpy_version)


def drop_c_from_another_toolchain():
    """Delete generated C that a different Cython or numpy wrote.

    ``cythonize`` decides whether to rewrite a ``.c`` by comparing it against
    the ``.pyx`` and the ``.pxd`` files that ``.pyx`` cimports.  A
    wheel-installed numpy carries the timestamps recorded in the wheel, so its
    declarations can be years older than a ``.c`` generated from a *previous*
    numpy last week -- and the stale C is then compiled against headers that no
    longer match it.  What that reports is a compile error inside a numpy
    internal, naming nothing in this package.

    The generated C is not tracked by git and every ``.pyx`` beside it is
    shipped, so it can always be written again.  Only with Cython installed:
    an install from an sdist without one has the C and no way to make more.
    """
    import glob

    if not have_cython:
        return
    wanted = _toolchain()
    try:
        with open(TOOLCHAIN_STAMP, encoding='utf-8') as handle:
            if handle.read() == wanted:
                return
    except OSError:
        pass
    for path in glob.glob(os.path.join(HERE, 'src', '*.c')):
        os.unlink(path)
    with open(TOOLCHAIN_STAMP + '.partial', 'w', encoding='utf-8') as handle:
        handle.write(wanted)
    os.replace(TOOLCHAIN_STAMP + '.partial', TOOLCHAIN_STAMP)


def cython_extension(
    name,
    include_dirs=(),
):
    """Create a cython extension object"""
    filenames = "%(name)s.c" % locals(), "%(name)s.pyx" % locals()
    filename = filenames[bool(have_cython)]
    return Extension(
        "OpenGL_accelerate.%(name)s" % locals(),
        [
            os.path.join("src", filename),
        ],
        include_dirs=[
            os.path.join(HERE, "src"),
            HERE,
        ]
        + list(include_dirs),
        define_macros=[
            ('NPY_NO_DEPRECATED_API', 'NPY_1_7_API_VERSION'),
        ],
        compiler_directives={'language_level': "3"} if have_cython else {},
    )


extensions.extend(
    [
        cython_extension("wrapper"),
        cython_extension("formathandler"),
        cython_extension("arraydatatype"),
        cython_extension("errorchecker"),
        cython_extension("vbo"),
        cython_extension("nones_formathandler"),
        cython_extension("latebind"),
    ]
)
if sys.version_info[:2] >= (2, 7):
    extensions.extend(
        [
            cython_extension("buffers_formathandler"),
        ]
    )

try:
    import numpy
except ImportError:
    sys.stderr.write("""Unable to import numpy, skipping numpy extension building\n""")
else:
    if hasattr(numpy, "get_include"):
        includeDirectories = [
            numpy.get_include(),
        ]
    else:
        includeDirectories = [
            os.path.join(
                os.path.dirname(numpy.__file__),
                "core",
                "include",
            ),
        ]
    extensions.append(
        cython_extension(
            "numpy_formathandler",
            includeDirectories,
        )
    )

if (  # Prevents running of setup during code introspection imports
    __name__ == "__main__"
):
    # Here rather than at module level: importing this file is how the suite
    # and the packaging tools read what it declares, and an import that
    # deleted generated C would make reading the declarations a build step.
    drop_c_from_another_toolchain()
    # Workaround for Broken apple Python build params echoed in distutils
    # Approach taken from the PyMongo driver. OS-X Python builds were created with
    # non-existent flag, and distutils passes those flags to the extension
    # build, newer clangs now treat those flags as errors rather than warnings.
    import platform, sys

    if sys.platform == "darwin" and "clang" in platform.python_compiler().lower():
        from distutils.sysconfig import get_config_vars

        res = get_config_vars()
        for key in ("CFLAGS", "PY_CFLAGS"):
            if key in res:
                res[key] = res[key].replace("-mno-fused-madd", "")

    extraArguments = {}
    ### Now the actual set up call
    if have_cython:
        extraArguments["cmdclass"] = {
            "build_ext": build_ext,
        }
    setup(
        build_requires=['cython'],
        install_requires=[pyopengl_requirement()],
        options={
            "sdist": {
                "formats": ["gztar"],
                "force_manifest": True,
            },
        },
        ext_modules=extensions,
        **extraArguments
    )
