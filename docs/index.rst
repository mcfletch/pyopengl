PyOpenGL 4.x
============

PyOpenGL is the cross-platform `Python <https://www.python.org/>`__ binding to
`OpenGL <https://www.opengl.org/>`__ and related APIs.  The binding is built on
ctypes, with an optional compiled dispatch layer beside it, and is provided
under a BSD-style licence.

.. carousel::
   :source: _static/screenshots.json
   :height: 340

.. code-block:: console

   $ uv run --pre --with 'pyopengl>=4.0.0a8'

if you are on Windows and need GLUT or GLE:

.. code-block:: console

   $ uv run --pre --with 'pyopengl[glut]>=4.0.0a8'

:doc:`installation` covers other details

The APIs
--------

PyOpenGL includes bindings for these APIs:

.. list-table::
   :widths: auto
   :header-rows: 1
   :class: entry-point-index

   * - Package
     - What it is
   * - :doc:`OpenGL.GL <reference/gl/index>`
     - Core desktop GL, 1.1 through 4.6
   * - :doc:`OpenGL.GLES1 <reference/gles1/index>`
     - Core embedded GL, version 1
   * - :doc:`OpenGL.GLES2 <reference/gles2/index>`
     - Core embedded GL, version 2
   * - :doc:`OpenGL.GLES3 <reference/gles3/index>`
     - Core embedded GL, version 3
   * - :doc:`OpenGL.GLU <reference/glu/index>`
     - Traditional utility library
   * - :doc:`OpenGL.GLUT <reference/glut/index>`
     - Traditional GL windowing library
   * - :doc:`OpenGL.GLE <reference/gle/index>`
     - Extrusion and tubing library
   * - :doc:`OpenGL.EGL <reference/egl/index>`
     - "Embedded" (modern Linux and Android) GL interfaces
   * - :doc:`OpenGL.WGL <reference/wgl/index>`
     - Windows GL interfaces
   * - :doc:`OpenGL.GLX <reference/glx/index>`
     - Tranditional Linux X Window System GL interfaces
   * - :doc:`OpenGL.vk <vulkan>`
     - Vulkan 1.0 through 1.4 and every extension
   * - :py:mod:`OpenGL.CGL`
     - macOS GL interfaces, with or without a window
   * - :py:mod:`OpenGL.Tk`
     - An OpenGL widget for Tkinter

Hundreds of extensions to GL, GLES, EGL, WGL and GLX come with each package;
each reference lists them.

The packages
------------

`PyOpenGL <https://github.com/mcfletch/pyopengl>`__
    The ``OpenGL`` package, everything in the table above.

`PyOpenGL_accelerate <https://github.com/mcfletch/pyopengl>`__
    Cython-coded accelerators and the C dispatch layer.  Optional, and worth
    having: a call reaches the driver several times faster through it except
    under the PyPy runtime.  Its source is in the PyOpenGL repository and it
    releases at the same version. See :doc:`c-dispatch`.

`PyOpenGL-glut-binaries <https://github.com/mcfletch/pyopengl-glut-binaries>`__
    Windows builds of freeglut and GLE, pulled in by
    ``(uv) pip install PyOpenGL[glut]``.

`OpenGLContext <https://github.com/mcfletch/openglcontext>`__
    A game engine and 3D viewer built on PyOpenGL, and the suite PyOpenGL is
    tested and validated against.  A separate project with its own
    documentation; PyOpenGL does not require it.

Getting a window
----------------

PyOpenGL draws into a context; something else has to create one.  If you want
something simple and cross-platform, `GLFW <https://pypi.org/project/glfw/>`__
is a strong choice: its portability and feature coverage are wide, including on
modern Wayland Linux systems, and it is what PyOpenGL 4.x's own test suite uses
by default.

.. code-block:: console

   $ pip install glfw

Any of these works as well, and PyOpenGL draws into whatever is current:

- `GLFW <https://github.com/FlorianRhiem/pyGLFW>`__ pyGLFW
- `PyGame <https://www.pygame.org/>`__
- `PyQt <https://riverbankcomputing.com/software/pyqt/>`__ and
  `PySide <https://doc.qt.io/qtforpython/>`__
- `wxPython <https://wxpython.org/>`__
- Tkinter, through :py:mod:`OpenGL.Tk`
- GLUT through :doc:`OpenGL.GLUT <reference/glut/index>`
- PyGTK
- MacOS
- Win32
- raw Xlib on Linux

Or no window at all, using :doc:`offscreen`.

Documentation
-------------

.. toctree::
   :maxdepth: 2
   :caption: Using PyOpenGL

   installation
   using
   vulkan
   opengl-programmers
   tk-widget
   reading

.. toctree::
   :maxdepth: 2
   :caption: Platforms

   offscreen
   platform-linux
   platform-macos
   platform-windows
   angle-gles

.. toctree::
   :maxdepth: 2
   :caption: Reference

   reference/index
   api/index

.. toctree::
   :maxdepth: 2
   :caption: Working on PyOpenGL

   development
   wrapping
   c-dispatch
   building-docs

The :doc:`reference <reference/index>` pages are the OpenGL man pages with
PyOpenGL's call signatures added to them.  The :doc:`API pages <api/index>`
describe every module, class and entry point the packages define, and both are
written from this checkout each time the set is built.

Source and support
------------------

.. code-block:: console

   $ git clone https://github.com/mcfletch/pyopengl.git

Bugs and feature requests go to the
`issue tracker <https://github.com/mcfletch/pyopengl/issues>`__.
:doc:`development` describes the layout of the code and how to run the suite.

Indices
-------

* :ref:`genindex`
* :ref:`modindex`
* :ref:`search`
