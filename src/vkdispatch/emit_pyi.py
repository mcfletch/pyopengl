"""Write the ``.pyi`` stubs of ``OpenGL.vk``.

The tables :mod:`emit_data` builds say what every command takes and returns,
what every structure holds and which names each version and extension
declares, so the stubs are derived from them.  Five kinds of file come out:

=============================================  =========================================
``OpenGL/raw/vk/_types.pyi``                   handles, structures, unions, scalar types
``OpenGL/raw/vk/_errors.pyi``                  ``VkError`` and the class of each result
``OpenGL/vk/__init__.pyi``                     every constant and command by its C name
``OpenGL/vk/<AUTHOR>/<name>.pyi``              what one version or extension declares
``OpenGL/_vk/namespace.pyi``                   the type of the ``OpenGL.vk`` namespace
=============================================  =========================================

The names reach a checker the way they reach a program: ``OpenGL.vk`` has the
whole surface, and each version and extension module re-exports its part.
``OpenGL._vk.namespace.Namespace`` gives the same surface as a class, for code
that passes the namespace of one implementation around as an object.
"""

import keyword

from . import emit_data, emit_modules

__all__ = ['files']

_WIDTH = 100

#: What one value of each primitive token is to a checker.
_PRIMITIVE = {
    'char': 'bytes',
    'wchar': 'str',
    'f32': 'float',
    'f64': 'float',
    'ptr': 'int | None',
}

_ARRAY = 'Sequence[%s] | Buffer | ctypes.Array[Any]'

_HEADER = '''"""%s -- generated; regenerate with src/regenerate_vk.py."""
'''

_TYPES_PREAMBLE = '''"""The types of Vulkan: handles, structures, unions and the scalar types.

Generated; regenerate with src/regenerate_vk.py.  A scalar type name stands for
``int``: an enumeration or a flags type is a number to the commands that take
it.  A handle type is an ``int`` of its own kind; a command takes a plain
integer where it takes a handle.
"""

import ctypes
import sys
from collections.abc import Sequence
from typing import Any, ClassVar, TypeAlias

if sys.version_info >= (3, 12):
    from collections.abc import Buffer
else:  # PEP 688 arrived in 3.12.
    from typing_extensions import Buffer

class VkHandle(int):
    dispatchable: ClassVar[bool]

class VkConstant(int):
    name: str
    def __new__(cls, name: str, value: int) -> VkConstant: ...

def make_api_version(variant: int, major: int, minor: int, patch: int) -> int: ...
def make_version(major: int, minor: int, patch: int) -> int: ...
def api_version_variant(version: int) -> int: ...
def api_version_major(version: int) -> int: ...
def api_version_minor(version: int) -> int: ...
def api_version_patch(version: int) -> int: ...

VK_MAKE_VERSION = make_version
VK_MAKE_API_VERSION = make_api_version
VK_VERSION_MAJOR = api_version_major
VK_VERSION_MINOR = api_version_minor
VK_VERSION_PATCH = api_version_patch
VK_API_VERSION_VARIANT = api_version_variant
VK_API_VERSION_MAJOR = api_version_major
VK_API_VERSION_MINOR = api_version_minor
VK_API_VERSION_PATCH = api_version_patch
'''

_ERRORS_PREAMBLE = '''"""The exceptions Vulkan commands raise.

Generated; regenerate with src/regenerate_vk.py.
"""

from OpenGL import error as _error

class VkError(_error.Error):
    result: int
    command: str
    def __init__(self, result: int, command: str = '') -> None: ...

def result_name(code: int) -> str: ...
def error_class(code: int) -> type[VkError]: ...
def raise_result(code: int, command: str) -> None: ...
'''

_INIT_PREAMBLE = '''"""Vulkan: every command, structure, handle and constant under its C name.

Generated; regenerate with src/regenerate_vk.py.
"""

import ctypes
import sys
from collections.abc import Sequence
from typing import Any

if sys.version_info >= (3, 12):
    from collections.abc import Buffer
else:  # PEP 688 arrived in 3.12.
    from typing_extensions import Buffer

from OpenGL.raw.vk._errors import *
from OpenGL.raw.vk._types import *
from OpenGL.vk.helpers import (
    adopt as adopt,
    chain as chain,
    forget as forget,
    implementation as implementation,
    instance_version as instance_version,
    loader_available as loader_available,
    map_memory as map_memory,
    memory_view as memory_view,
    version_string as version_string,
)

class _Command:
    __name__: str
    alias: str
    argNames: tuple[str, ...]
    extension: str
    def address(self, handle: int | None = None) -> int: ...
    def available(self, handle: int | None = None) -> bool: ...
'''


def _split(base):
    """``(kind, name)`` of a type token: ``('S', 'VkOffset2D')`` or ``('', 'u32')``."""
    if ':' in base:
        kind, _, rest = base.partition(':')
        return kind, rest.split(':')[0]
    return '', base


def _type(base):
    """What one value of ``base`` is."""
    kind, name = _split(base)
    if kind in ('S', 'H', 'D', 'E'):
        return name
    if kind in ('O', 'F'):
        return 'Any'
    if name in _PRIMITIVE:
        return _PRIMITIVE[name]
    return 'int'


def _incoming(base):
    """What a command or a structure takes for one value of ``base``."""
    kind, name = _split(base)
    if kind in ('H', 'D'):
        return '%s | int' % name
    return _type(base)


def _identifier(name):
    return name + '_' if keyword.iskeyword(name) else name


def _wrap(head, parameters, tail):
    """``head(parameters) tail``, one parameter to a line where it is too long."""
    line = '%s(%s)%s' % (head, ', '.join(parameters), tail)
    if len(line) <= _WIDTH:
        return line
    return '%s(\n%s\n)%s' % (head, ''.join('    %s,\n' % parameter for parameter in parameters).rstrip('\n'), tail)


# ---- structures ------------------------------------------------------------


def _member_type(base, stars, dims):
    """What reading a structure member gives."""
    kind, name = _split(base)
    if dims:
        return 'bytes' if name == 'char' and not kind else 'ctypes.Array[Any]'
    if stars:
        return 'Any'
    if kind in ('H', 'D'):
        return 'int'
    return _type(base)


def _member_argument(base, stars, dims, lengths):
    """What the constructor takes for a member."""
    kind, name = _split(base)
    if dims:
        if name == 'char' and not kind:
            return 'bytes | str'
        return _ARRAY % 'Any'
    if not stars:
        return _incoming(base)
    if name == 'char' and not kind:
        return ('Sequence[str | bytes] | int | None' if stars == 2 else 'str | bytes | int | None')
    if name == 'void' or stars > 1 or kind in ('O', 'F'):
        return 'Any'
    element = _incoming(base)
    if lengths:
        return '%s | int | None' % (_ARRAY % element)
    return '%s | %s | int | None' % (element, _ARRAY % element)


def _structure(name, entry):
    union, members, _returned = entry
    base = 'ctypes.Union' if union else 'ctypes.Structure'
    lines = ['class %s(%s):' % (name, base)]
    arguments = []
    for member in members:
        member_name, token, stars, _const, dims, _bits, lengths = member[:7]
        member_name = _identifier(member_name)
        lines.append('    %s: %s' % (member_name, _member_type(token, stars, dims)))
        arguments.append('%s: %s = ...' % (member_name, _member_argument(token, stars, dims, lengths)))
    lines.append('    ' + _wrap('def __init__', ['self'] + arguments, ' -> None: ...').replace('\n', '\n    '))
    return '\n'.join(lines)


def _types(tables):
    """The text of ``OpenGL/raw/vk/_types.pyi``."""
    out = [_TYPES_PREAMBLE]
    scalars = sorted(tables['scalars'])
    out.append('\n'.join('%s: TypeAlias = int' % name for name in scalars))
    for name in sorted(tables['handles']):
        out.append('class %s(VkHandle): ...' % name)
    for name in sorted(tables['funcpointers']):
        out.append('%s: type[ctypes._CFunctionType]' % name)
    for name in sorted(tables['structs']):
        out.append(_structure(name, tables['structs'][name]))
    aliases = tables['aliases']
    out.append('\n'.join('%s = %s' % (name, target) for name, target in sorted(aliases.items())))
    return '\n\n'.join(out) + '\n'


# ---- commands --------------------------------------------------------------


def _element(base):
    """What one element of an array of ``base`` is."""
    return _incoming(base)


def _argument(parameter):
    """The annotation of an argument a caller supplies."""
    name, op, base, _stars, optional, _length = parameter
    if op in ('dispatch', 'handle'):
        text = _incoming(base)
    elif op == 'value':
        text = _incoming(base)
    elif op == 'struct':
        text = _type(base)
    elif op == 'array':
        text = _ARRAY % _element(base) if _split(base)[1] != 'void' else _ARRAY % 'Any'
    elif op == 'bytes':
        text = 'Buffer | ctypes.Array[Any] | int'
    elif op == 'string':
        text = 'str | bytes'
    elif op == 'strings':
        text = 'Sequence[str | bytes]'
    elif op == 'pointers':
        text = 'Sequence[Any]'
    else:
        return 'Any'
    nullable = optional or op in ('array', 'bytes', 'string', 'strings', 'pointers')
    return text + ' | None' if nullable else text


def _produced(parameter):
    """What a trailing output of the command is once the command returns it."""
    _name, op, base, _stars, _optional, _length = parameter
    if op in ('out', 'out_struct'):
        return _type(base)
    if op == 'out_pointer':
        return 'int'
    if op in ('out_array', 'items'):
        return 'list[%s]' % _type(base)
    return 'bytes'


def _result(entry):
    """What the command returns, as the Python signature of ``emit_data`` says."""
    result, parameters, required, status, count = entry[1], entry[2], entry[3], entry[6], entry[8]
    returned = []
    for index, parameter in enumerate(parameters):
        if index < required and not (count >= 0 and index > count):
            continue
        if parameter[1] in ('out', 'out_struct', 'out_pointer', 'out_array', 'items', 'out_bytes', 'blob'):
            returned.append(_produced(parameter))
    kind = _type(result)
    if status or (not returned and result != 'void'):
        returned.insert(0, kind)
    if not returned:
        return 'None'
    if len(returned) == 1:
        return returned[0]
    return 'tuple[%s]' % ', '.join(returned)


def _command(name, entry):
    parameters = entry[2]
    required = entry[3]
    arguments = []
    for index, parameter in enumerate(parameters):
        annotation = _argument(parameter)
        if index < required:
            arguments.append('%s: %s' % (_identifier(parameter[0]), annotation))
            continue
        if annotation != 'Any' and annotation.split(' | ')[-1] != 'None':
            annotation += ' | None'
        arguments.append('%s: %s = None' % (_identifier(parameter[0]), annotation))
    call = _wrap('def __call__', ['self'] + arguments, ' -> %s: ...' % _result(entry))
    return 'class _%s(_Command):\n    %s\n%s: _%s' % (name, call.replace('\n', '\n    '), name, name)


# ---- constants -------------------------------------------------------------


def _constant(name, value):
    if isinstance(value, str):
        return '%s: str' % name
    if isinstance(value, float):
        return '%s: float' % name
    return '%s: VkConstant' % name


# ---- errors ----------------------------------------------------------------


def _error_names(tables):
    """The class name of each ``VK_ERROR_`` result, as ``OpenGL.raw.vk._errors`` makes them."""
    vendors = set(tables['vendors'])
    names = []
    for result in tables['result_names'].values():
        if not result.startswith('VK_ERROR_'):
            continue
        words = result[len('VK_ERROR_'):].split('_')
        suffix = words.pop() if words[-1] in vendors else ''
        names.append('VkError' + ''.join(word.capitalize() for word in words) + suffix)
    return sorted(set(names))


def _errors(tables):
    return _ERRORS_PREAMBLE + ''.join('\nclass %s(VkError): ...\n' % name for name in _error_names(tables))


# ---- the namespace ---------------------------------------------------------

_NAMESPACE_PREAMBLE = '''"""The type of the ``OpenGL.vk`` namespace, as an object.

Generated; regenerate with src/regenerate_vk.py.  A stub-only module: nothing
imports it at run time.  The attributes are the names of ``OpenGL.vk``, so a
class that presents the commands of one implementation beside the types and
constants can be checked as the module is.
"""

from typing import Any

import OpenGL.vk as v
from OpenGL.raw.vk import _errors as e
from OpenGL.raw.vk import _types as t
'''


#: The functions of ``OpenGL.vk`` that are not commands: the helpers and the version arithmetic.
_HELPERS = (
    'error_class', 'result_name', 'adopt', 'chain', 'forget', 'implementation', 'instance_version',
    'loader_available', 'map_memory', 'memory_view', 'version_string', 'make_version', 'make_api_version',
    'api_version_variant', 'api_version_major', 'api_version_minor', 'api_version_patch',
    'VK_MAKE_VERSION', 'VK_MAKE_API_VERSION', 'VK_VERSION_MAJOR', 'VK_VERSION_MINOR', 'VK_VERSION_PATCH',
    'VK_API_VERSION_VARIANT', 'VK_API_VERSION_MAJOR', 'VK_API_VERSION_MINOR', 'VK_API_VERSION_PATCH',
)


def _namespace(tables):
    """The text of ``OpenGL/_vk/namespace.pyi``."""
    commands = sorted(tables['commands'])
    lines = [_NAMESPACE_PREAMBLE]
    lines.append('class Namespace:')
    for name in commands:
        lines.append('    %s: v._%s' % (name, name))
    for name in sorted(tables['constants']):
        lines.append('    ' + _constant(name, tables['constants'][name]).replace('VkConstant', 't.VkConstant'))
    for name in sorted(set(tables['structs']) | set(tables['handles'])):
        lines.append('    %s: type[t.%s]' % (name, name))
    for name in sorted(tables['funcpointers']):
        lines.append('    %s: Any' % name)
    for name in sorted(tables['scalars']):
        lines.append('    %s: Any' % name)
    for name in sorted(tables['aliases']):
        lines.append('    %s: Any' % name)
    for name in _error_names(tables) + ['VkError']:
        lines.append('    %s: type[e.%s]' % (name, name))
    lines.append('    VkHandle: type[t.VkHandle]')
    lines.append('    VkConstant: type[t.VkConstant]')
    for name in _HELPERS:
        lines.append('    %s: Any' % name)
    return '\n'.join(lines) + '\n'


# ---- the modules -----------------------------------------------------------


def _reexport(source, names):
    """``from source import a as a, b as b``, one name to a line."""
    if not names:
        return ''
    return 'from %s import (\n%s)\n' % (source, ''.join('    %s as %s,\n' % (name, name) for name in names))


def _module(block, tables, registry):
    """The stub of one version's or extension's module."""
    package, module = emit_data.module_name(block)
    entry = tables['modules']['OpenGL.raw.vk.%s.%s' % (package, module)]
    constants, types, commands = entry[4], entry[5], entry[6]
    names = sorted(set(constants) | set(types) | set(commands))
    text = _HEADER % ('The names %s declares' % block.name)
    if names:
        text += '\n' + _reexport('OpenGL.vk', names)
    text += '\ndef %s(physicalDevice: int | None = None) -> bool: ...\n' % emit_modules.init_name(block)
    return text


def files(registry, tables):
    """``{relative path: text}`` of every stub."""
    found = {
        'OpenGL/raw/vk/_types.pyi': _types(tables),
        'OpenGL/raw/vk/_errors.pyi': _errors(tables),
        'OpenGL/_vk/namespace.pyi': _namespace(tables),
    }
    init = [_INIT_PREAMBLE]
    init.append('\n'.join(_constant(name, value) for name, value in sorted(tables['constants'].items())))
    init.append('\n\n'.join(_command(name, tables['commands'][name]) for name in sorted(tables['commands'])))
    found['OpenGL/vk/__init__.pyi'] = '\n'.join(init) + '\n'
    for block in registry.versions + registry.extensions:
        package, module = emit_data.module_name(block)
        found['OpenGL/vk/%s/%s.pyi' % (package, module)] = _module(block, tables, registry)
    return found
