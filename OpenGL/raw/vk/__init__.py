"""The raw Vulkan declarations, by core version and extension.

``OpenGL.raw.vk.VERSION.VK_1_3`` and ``OpenGL.raw.vk.KHR.swapchain`` declare
the constants, types and commands those blocks of the registry require.  The
modules are built from ``_data/vk.dat`` on import.  Types are in
:mod:`OpenGL.raw.vk._types` and exceptions in :mod:`OpenGL.raw.vk._errors`.
"""

from OpenGL._vk import modules as _modules

_modules.install()
