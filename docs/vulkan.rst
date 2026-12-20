Vulkan
======

:py:mod:`OpenGL.vk` binds the whole Vulkan API: every command, structure,
handle and constant of the Khronos registry, in core versions 1.0 to 1.4 and in
every extension, the platform and video extensions included.  It is generated
from ``vk.xml`` and ``video.xml`` (header version 370).

A Vulkan loader is needed at run time: ``libvulkan1`` on Debian and Ubuntu, the
graphics driver on Windows, the Vulkan SDK or MoltenVK on macOS.
``PYOPENGL_VULKAN_LIBRARY`` names another library.  No headers or SDK are
needed to install.

.. code-block:: python

   from OpenGL import vk

   instance = vk.vkCreateInstance(vk.VkInstanceCreateInfo(
       pApplicationInfo=vk.VkApplicationInfo(apiVersion=vk.VK_API_VERSION_1_3),
   ))
   physical = vk.vkEnumeratePhysicalDevices(instance)[0]
   print(vk.vkGetPhysicalDeviceProperties(physical).deviceName)

   device = vk.vkCreateDevice(physical, vk.VkDeviceCreateInfo(
       pQueueCreateInfos=[vk.VkDeviceQueueCreateInfo(queueFamilyIndex=0, pQueuePriorities=[1.0])],
   ))
   queue = vk.vkGetDeviceQueue(device, 0, 0)

Modules
-------

The layout follows :py:mod:`OpenGL.GL`.

``OpenGL.vk``
    Every name of the registry.  ``from OpenGL.vk import *`` imports the core
    versions; extension names are reached as attributes or from their modules.

``OpenGL.vk.VERSION.VK_1_3``
    What a core version adds.

``OpenGL.vk.KHR.swapchain``, ``OpenGL.vk.KHR.ray_tracing_pipeline``, ...
    One module per extension, by author.  Each has an ``vkInit...`` function:
    ``vkInitRayTracingPipelineKHR(physicalDevice)`` says whether the device
    offers the extension.  An instance extension is asked of the loader and
    needs no argument.

``OpenGL.vk.VIDEO.vulkan_video_codec_h264std``, ...
    The Vulkan Video standard types and constants.

``OpenGL.raw.vk``
    The same declarations, built from the tables on import.

Calling commands
----------------

A command takes the arguments of its C declaration, in order, under the same
names; keyword arguments work.  On top of that:

* A trailing output may be left out and is returned:
  ``vkCreateBuffer(device, info)`` returns a ``VkBuffer``.  Passing the
  output fills it and returns it, which is how a structure with a ``pNext``
  chain is queried: ``vkGetPhysicalDeviceProperties2(physical, chain)``.
* An enumeration returns a list, or ``bytes``:
  ``vkEnumeratePhysicalDevices(instance)``.  Passing the count (a
  ``ctypes.c_uint32``) makes the single C call and returns its ``VkResult``.
* ``pAllocator`` may be left out where only outputs follow it:
  ``vkDestroyBuffer(device, buffer)``.
* The members of ``VkAllocationCallbacks`` are ``vk.PFN_vk*`` objects around
  Python functions.  An allocation or reallocation function returns the block's
  address as an ``int``; for any other value ctypes reports a ``TypeError`` and
  the driver receives an undefined pointer.
* A ``VkResult`` error raises :py:exc:`OpenGL.vk.VkError`, or the subclass for
  the code: ``vk.VkErrorOutOfDateKHR``, ``vk.VkErrorDeviceLost``.  Success
  codes are returned.  A command whose success codes qualify its outputs
  (``vkAcquireNextImageKHR``: ``VK_TIMEOUT``, ``VK_SUBOPTIMAL_KHR``) returns
  ``(result, output)``.
* Input arrays accept lists, tuples, numpy arrays, ``ctypes`` arrays and
  ``bytes``.  An array shorter than the count passed with it is refused with a
  ``ValueError``; ``OpenGL.ARRAY_SIZE_CHECKING = False`` turns that off.
* ``None`` for a pointer the specification requires is refused, as is a handle
  or structure of the wrong type.  A pointer the specification allows to be null
  that the registry does not mark optional is accepted: ``pCounterBuffers`` of
  ``vkCmdBeginTransformFeedbackEXT`` and ``vkCmdEndTransformFeedbackEXT``
  (``NULLABLE`` in ``src/vkdispatch/registry.py`` lists them).
* A handle where an array or memory is expected raises ``TypeError``:
  ``vkResetFences(device, 1, [fence])`` takes a list.  Passing an output of your
  own, pass the memory the call writes, such as ``ctypes.byref(value)``; a null
  pointer there raises ``ValueError``.
* A command of an extension the instance or device was not created with raises
  ``OpenGL.error.NullFunctionError``.  ``vkCmdTraceRaysKHR.available(device)``
  asks first.

Structures
----------

Structures are ``ctypes`` structures laid out as the C compiler lays them out.

.. code-block:: python

   info = vk.VkDeviceQueueCreateInfo(queueFamilyIndex=0, pQueuePriorities=[1.0, 0.5])
   info.queueCount                  # 2, filled from the array
   info.sType                       # VK_STRUCTURE_TYPE_DEVICE_QUEUE_CREATE_INFO

* ``sType`` is filled in.
* A pointer member takes Python values: a structure, a list of structures or
  numbers, a string, a list of strings, ``bytes``, a numpy array.  The structure
  keeps what it points at alive.  A writable buffer is pointed at; a list is
  copied.
* A count member is filled from the arrays given to the constructor, unless it
  is given too.  Assigning an array to a structure sets its count to the
  array's length; assigning ``None`` leaves it.  ``codeSize`` is filled in
  bytes from ``pCode``.
* A keyword that names no member raises ``TypeError``.
* ``vk.chain(a, b, c)`` links ``pNext`` and returns ``a``.

Handles
-------

Each handle type is a subclass of ``int``: ``VkBuffer``, ``VkDevice``.  A
command accepts a plain integer, and refuses a handle of another type.

Commands on a device, queue or command buffer are looked up with
``vkGetDeviceProcAddr``, which skips the loader's dispatch.  The library records
which instance or device each handle it creates belongs to.  A handle from
another library (a GLFW surface's instance, an interop device) is registered
with ``vk.adopt(handle, kind, parent)``.

Memory
------

``vkMapMemory`` returns the address.  ``vk.map_memory(device, memory, offset,
size)`` returns a writable ``memoryview``, and ``vk.memory_view(address, size)``
makes one from an address.

Validation
----------

.. code-block:: python

   from OpenGL.vk import debug

   instance = vk.vkCreateInstance(vk.VkInstanceCreateInfo(
       ppEnabledLayerNames=[debug.VALIDATION_LAYER] if debug.validation_available() else [],
       ppEnabledExtensionNames=[vk.VK_EXT_DEBUG_UTILS_EXTENSION_NAME],
   ))
   with debug.DebugMessenger(instance) as messenger:
       ...
   assert not messenger.errors

Implementations and speed
-------------------------

The commands are implemented in C in ``PyOpenGL_accelerate``
(``OpenGL_accelerate.vkdispatch``), and in ctypes where that is not installed,
on PyPy, and with ``PYOPENGL_DISPATCH=ctypes``.  ``vk.implementation()`` says
which is in use.  Both give the same results and raise the same errors.
``OpenGL._vk.unavailable_reason()`` gives the reason the C implementation is not
in use, such as a ``PyOpenGL_accelerate`` built for another PyOpenGL version.  A
program that records hundreds of commands a frame is several times faster in C:
a ctypes call costs 1.3 to 3.2 µs on the machine below, against 0.35 to 0.6 µs
for the same commands in C.

Time per call while recording a command buffer, on lavapipe, an AMD Ryzen AI
Max+ 395, CPython 3.12.3:

.. list-table::
   :widths: auto
   :header-rows: 1

   * - Call
     - C
     - ctypes
   * - ``vkCmdSetLineWidth(cb, 1.0)``
     - 44 ns
     - 2.5 µs
   * - ``vkCmdBindIndexBuffer(cb, buffer, 0, VK_INDEX_TYPE_UINT32)``
     - 60 ns
     - 4.1 µs
   * - ``vkCmdBindVertexBuffers(cb, 0, 1, [buffer], [0])``
     - 107 ns
     - 5.9 µs
   * - ``vkCmdPushConstants`` with a numpy 4×4
     - 124 ns
     - 5.9 µs
   * - ``vkCmdSetViewport(cb, 0, 1, [viewport])``
     - 89 ns
     - 4.0 µs

For comparison, ``vkCmdSetLineWidth`` through the cffi-based ``vulkan`` package
1.3.275.1 takes 740 ns on the same machine.

Commands release the GIL while the driver runs, except the ``vkCmd...``
recording commands.  Vulkan's own rules on external synchronisation apply across
threads.

Windows
-------

``OpenGL.vk`` creates surfaces from the platform's own handles
(``vkCreateXlibSurfaceKHR``, ``vkCreateWaylandSurfaceKHR``,
``vkCreateWin32SurfaceKHR``); a toolkit supplies the window.
``OpenGL.Tk.VulkanFrame`` is a Tk frame that makes the surface on its own
native window; see :doc:`tk-widget`.

Type checking
-------------

``OpenGL.vk``, ``OpenGL.raw.vk._types``, ``OpenGL.raw.vk._errors`` and every
version and extension module ship ``.pyi`` stubs, written from the same tables
the commands run from.  A checker sees:

* each command with the parameter names of its C declaration, the arguments a
  caller may leave out as optional, and what it returns: ``vkCreateBuffer(device,
  info)`` is a ``VkBuffer``, ``vkEnumeratePhysicalDevices(instance)`` is a
  ``list[VkPhysicalDevice]``, and a command that reports ``VK_SUBOPTIMAL_KHR`` or
  ``VK_NOT_READY`` returns a tuple of the result and its outputs;
* each command as an object that can be called, with ``available(handle)`` and
  ``address(handle)`` and the ``alias``, ``argNames`` and ``extension`` it has at
  run time;
* each structure and union with its members, constructed by keyword or
  positionally in member order, so a misspelt member is an error;
* each handle as its own class, accepted wherever a plain ``int`` is, as it is at
  run time;
* each integer constant as ``VkConstant``, and each ``VK_..._NAME`` string as
  ``str``;
* each error result as an exception class: ``VkErrorDeviceLost`` is a
  ``VkError``.

``OpenGL._vk.namespace.Namespace`` is a stub-only class with the same names as
attributes, for code that passes the namespace of one implementation around as an
object; ``tests/vk`` types its ``Api`` with it.

``from OpenGL.vk.KHR.swapchain import vkCreateSwapchainKHR`` resolves to the
same declaration as ``vk.vkCreateSwapchainKHR``.  ``py.typed`` ships with the
package.

Limits
------

* A scalar type name such as ``VkFormat`` or ``VkImageUsageFlags`` is ``int``
  to a type checker, so passing the wrong enumeration where another is wanted
  is not reported.
* A pointer member of a structure reads back as ``Any``, since the value is a
  ctypes pointer whatever was assigned.
* Where a command that creates several objects fails
  (``vkCreateGraphicsPipelines``), the exception does not carry the handles of
  the objects that were created.
* ``vkMapMemory`` with ``VK_WHOLE_SIZE`` returns an address; the size of the
  view is the caller's to give.

Generating
----------

``python src/regenerate_vk.py`` clones KhronosGroup/Vulkan-Headers
(Apache-2.0 OR MIT) into ``src/vulkanapi`` and writes
``OpenGL/raw/vk/_data/vk.dat``, the ``OpenGL/vk`` modules and their stubs, and
``accelerate/src/c/vk/generated``.  The commit used is recorded in
``src/vkdispatch/registry_lock.json``; ``--update-registry`` moves to a newer
one.  ``tests/vk`` holds the output to the headers: every command and structure
present, and every structure laid out as the C compiler lays it out;
``tests/vk/test_vk_stubs.py`` holds the stubs to the tables and runs a type
checker over a program written against them and over calls it must refuse.
