# OpenGL.vk: Vulkan bindings from the registry

**Status:** spike on branch `vk-spike`, 2026-12-05. Not merged. User
documentation is `docs/vulkan.rst`.

**Goal:** a complete, performant Vulkan binding generated from the Khronos
specification, laid out as `OpenGL.GL` is, with C dispatch and a ctypes
fallback, so that OpenGLContext can use Vulkan-only features such as ray
tracing.

## Shape

| part | where |
|---|---|
| generator | `src/vkdispatch/` (`registry.py`, `model.py`, `emit_*.py`), `src/regenerate_vk.py` |
| tables both implementations read | `OpenGL/raw/vk/_data/vk.dat` |
| runtime shared by both | `OpenGL/_vk/` |
| friendly modules, one per version and extension | `OpenGL/vk/<AUTHOR>/<name>.py` |
| raw modules | virtual, built from `vk.dat` |
| C implementation | `accelerate/src/c/vk/pyvk_runtime.c` and `generated/pyvk_commands.c` |
| ctypes implementation | `OpenGL/_vk/ctypes_impl.py` |
| tests | `tests/vk/` |

## Decisions

- **One command object serves raw and friendly.** The friendly signature accepts
  every C argument, so `OpenGL.raw.vk` and `OpenGL.vk` bind the same objects.
- **Structures are ctypes in both implementations.** The C reads their memory
  through the buffer protocol. One definition of every layout; construction
  costs ctypes prices. C structure types are the next step if construction
  shows up in a profile.
- **The C is a table-driven interpreter**, not a function body per command: each
  command contributes a parameter table and a typed call thunk, and the
  conversions live once in `pyvk_runtime.c`, mirroring `ctypes_impl.py`.
- **Dispatch tables per instance and device**, found through a registry of the
  dispatchable handles each command returns. The loader's dispatch key
  (the first word of a dispatchable object) is not read: a foreign integer
  would be dereferenced.
- **No Vulkan headers in the build.** Commands take numbers, handles and
  addresses. The headers are used by the tests, to check the generated layouts.
- **GIL released for every command except `vkCmd*`.**
- **Registry pinned** in `src/vkdispatch/registry_lock.json`, separately from the
  GL registries' lock, so a Vulkan update does not move the GL generation.

## Verified

- Every command and structure of Vulkan-Headers `ca4ece4` (header 370):
  849 commands, 1562 structures, 59 handles, 498 extensions.
- Structure sizes and member offsets against gcc, x86-64 Linux.
- Compute, dynamic rendering and ray tracing pipelines under the validation
  layer, both implementations, on lavapipe (Mesa 25.2.8) and RADV (Radeon
  8060S).
- An instance, device, buffer and submission script on lavapipe: the C
  implementation on CPython 3.9 and free-threaded 3.14, the ctypes one on PyPy
  3.11.

## Open

- `.pyi` stubs, as `src/cdispatch/emit_pyi.py` writes for GL.
- Windows, macOS (MoltenVK) and 32-bit not run.
- Free-threaded CPython: the module declares `Py_MOD_GIL_NOT_USED`; no
  concurrent stress has run on it, nor `tests/vk` on any interpreter but 3.12.
- The weekly registry workflow does not regenerate Vulkan.
- Preflight and CI have no job for `tests/vk` on a Vulkan driver.
- Partial failure of multi-object creation loses the created handles.
- The ctypes implementation takes 2.5 to 6 us per recording call: a general
  interpreter. Per-command compiled converters would be the way to lower it.
- Release packaging: `MANIFEST.in` and `package-data` list `vk.dat`; no wheel
  has been built from the branch.
