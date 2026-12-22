"""``OpenGL.vk`` held to the Khronos C headers and registry it is generated from.

The headers are compiled with a C compiler and every structure's size and
member offsets compared with the ctypes classes, on this platform.  Skipped
where the registry checkout (``src/vulkanapi``, fetched by
``src/regenerate_vk.py``) or a compiler is missing.
"""

import ctypes
import os
import re
import shutil
import subprocess
import sys

import pytest

from OpenGL._vk import structs, tables

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECKOUT = os.path.join(ROOT, 'src', 'vulkanapi')
INCLUDE = os.path.join(CHECKOUT, 'include')

#: What the platform headers expect to have been declared before them.
PLATFORM = """
#include <stddef.h>
#include <stdint.h>
#include <stdio.h>
#include <wchar.h>
typedef void *HINSTANCE, *HWND, *HMONITOR, *HANDLE;
typedef uint32_t DWORD;
typedef const wchar_t *LPCWSTR;
typedef struct _SECURITY_ATTRIBUTES SECURITY_ATTRIBUTES;
typedef struct _XDisplay Display;
typedef unsigned long Window, VisualID, RROutput;
struct wl_display; struct wl_surface;
typedef struct xcb_connection_t xcb_connection_t;
typedef uint32_t xcb_window_t, xcb_visualid_t;
typedef struct IDirectFB IDirectFB;
typedef struct IDirectFBSurface IDirectFBSurface;
typedef uint32_t zx_handle_t;
typedef uint32_t GgpStreamDescriptor, GgpFrameToken;
struct _screen_context; struct _screen_window; struct _screen_buffer;
struct ubm_device; struct ubm_surface;
"""

HEADERS = (
    'vulkan_core.h', 'vulkan_android.h', 'vulkan_beta.h', 'vulkan_directfb.h', 'vulkan_fuchsia.h',
    'vulkan_ggp.h', 'vulkan_ios.h', 'vulkan_macos.h', 'vulkan_metal.h', 'vulkan_ohos.h',
    'vulkan_screen.h', 'vulkan_ubm.h', 'vulkan_vi.h', 'vulkan_wayland.h', 'vulkan_win32.h',
    'vulkan_xcb.h', 'vulkan_xlib.h', 'vulkan_xlib_xrandr.h',
)


def _need_headers():
    if not os.path.isdir(INCLUDE):
        pytest.skip('src/vulkanapi is not here; python src/regenerate_vk.py fetches it')


#: The headers of the loader's own interfaces to drivers and layers, which are
#: not part of the API.
INTERNAL = ('vk_icd.h', 'vk_layer.h', 'vk_platform.h')


def _header_text():
    text = []
    for directory, _names, files in os.walk(INCLUDE):
        for name in files:
            if name.endswith('.h') and name not in INTERNAL:
                with open(os.path.join(directory, name), encoding='utf-8') as handle:
                    text.append(handle.read())
    return '\n'.join(text)


def test_every_command_in_the_headers_is_generated():
    _need_headers()
    declared = set(re.findall(r'\(VKAPI_PTR \*PFN_(vk\w+)\)', _header_text()))
    # Function pointer types that name callbacks rather than commands.
    callbacks = {name[len('PFN_'):] for name in tables.data()['funcpointers']}
    missing = declared - callbacks - set(tables.data()['commands'])
    assert not missing, 'commands the headers declare and OpenGL.vk does not: %s' % sorted(missing)
    assert len(declared - callbacks) > 800


def test_every_structure_in_the_headers_is_generated():
    _need_headers()
    declared = set(re.findall(r'^typedef (?:struct|union) (\w+) \{', _header_text(), re.MULTILINE))
    known = set(tables.data()['structs']) | set(tables.data()['aliases'])
    missing = {name for name in declared - known if name.startswith(('Vk', 'StdVideo'))}
    assert not missing, 'structures the headers declare and OpenGL.vk does not: %s' % sorted(missing)


def test_every_structure_is_laid_out_as_the_compiler_lays_it_out(tmp_path):
    _need_headers()
    compiler = shutil.which('cc') or shutil.which('gcc') or shutil.which('clang')
    if compiler is None or sys.platform == 'win32':
        pytest.skip('needs a C compiler taking gcc options')
    text = _header_text()
    declared = set(re.findall(r'^typedef (?:struct|union) (\w+) \{', text, re.MULTILINE))
    data = tables.data()['structs']
    names = sorted(set(data) & declared)
    lines = [PLATFORM, '#define VK_ENABLE_BETA_EXTENSIONS 1']
    lines.extend('#include <vulkan/%s>' % header for header in HEADERS if os.path.exists(
        os.path.join(INCLUDE, 'vulkan', header)))
    lines.append('int main(void) {')
    for name in names:
        lines.append('printf("%s . %%zu\\n", sizeof(%s));' % (name, name))
        for member in data[name][1]:
            if not member[5]:  # a bit field has no offset
                lines.append('printf("%s %s %%zu\\n", offsetof(%s, %s));' % (name, member[0], name, member[0]))
    lines.append('return 0; }')
    source = tmp_path / 'layout.c'
    source.write_text('\n'.join(lines))
    program = tmp_path / 'layout'
    compiled = subprocess.run(
        [compiler, '-I', INCLUDE, str(source), '-o', str(program)], capture_output=True, text=True
    )
    assert compiled.returncode == 0, compiled.stderr[:4000]
    printed = subprocess.run([str(program)], capture_output=True, text=True, check=True).stdout
    wrong = []
    for line in printed.splitlines():
        name, member, expected = line.split()
        cls = structs.struct_class(name)
        found = ctypes.sizeof(cls) if member == '.' else getattr(cls, member).offset
        if found != int(expected):
            wrong.append('%s %s: ctypes %d, C %s' % (name, member, found, expected))
    assert not wrong, '\n'.join(wrong[:40])
    # Only what no header declares may go uncompared.
    assert len(names) > 1500, sorted(set(data) - declared)


def test_generation_is_current(tmp_path):
    """The committed files are what the registry checkout generates."""
    _need_headers()
    from vkdispatch import generate

    copy = tmp_path / 'tree'
    for relative in ('OpenGL/vk', 'OpenGL/_vk', 'OpenGL/raw/vk', 'accelerate/src/c/vk'):
        shutil.copytree(os.path.join(ROOT, relative), copy / relative,
                        ignore=shutil.ignore_patterns('__pycache__'))
    written, _summary = generate.generate(os.path.join(CHECKOUT, 'registry'), str(copy))
    assert not written, 'out of date; run python src/regenerate_vk.py: %s' % [
        os.path.relpath(path, copy) for path in written]
