"""Generate the EGL bindings from the EGL registry.

Khronos publishes EGL as its own repository, ``EGL-Registry``, which
``src/fetch_registries.py`` fetches beside the OpenGL one.

What is written is what the rest of the EGL bindings are made of:

* ``OpenGL/raw/_declarations/EGL.dat`` -- the constants and entry points of
  each ``OpenGL.raw.EGL`` module;
* ``OpenGL/EGL/<VENDOR>/<name>.py`` -- the friendly module, a ``define()``
  call and an availability check.

Where the registry names a type ``OpenGL/raw/EGL/_types.py`` does not define,
:func:`undefined_types` reports it rather than the emitter guessing: a wrong
type is a crash in someone's driver, and there are only a handful of them.
"""

import os
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field

from . import extract, modules, upstream

__all__ = [
    'read', 'ctypes_for', 'missing_commands', 'missing_constants',
    'missing_modules', 'by_extension', 'undefined_types', 'undefined_sentinels', 'declare',
    'emit_friendly', 'module_path', 'write_missing',
]


@dataclass
class Command:
    """One entry point as the registry declares it."""

    name: str
    result: str
    argument_names: tuple = ()
    argument_types: tuple = ()


@dataclass
class Registry:
    """What ``egl.xml`` says."""

    commands: dict = field(default_factory=dict)
    #: ``{command: the feature or extension that declares it}``
    owner: dict = field(default_factory=dict)
    #: ``{extension: {constant: value}}``
    constants: dict = field(default_factory=dict)
    #: ``{extension: {name}}``, every command and enum it requires
    requires: dict = field(default_factory=dict)
    #: ``{constant: handle type}`` for the sentinels that are null handles
    sentinels: dict = field(default_factory=dict)


def _text_of(node):
    """A ``<proto>`` or ``<param>`` as the C text it stands for."""
    return ''.join(node.itertext()).strip()


def _type_of(node):
    """The type half of a ``<param>``: everything but the name."""
    name = node.find('name')
    text = _text_of(node)
    if name is not None and name.text:
        # The name is always the tail of the declaration.
        index = text.rfind(name.text)
        if index >= 0:
            text = text[:index] + text[index + len(name.text):]
    return re.sub(r'\s+', ' ', text).strip()


#: ``EGL_CAST(EGLnsecsANDROID,-1)`` -- the registry's way of writing a value
#: that carries a type.
_CAST = re.compile(r'^\s*EGL_CAST\s*\(\s*([^,]+?)\s*,\s*(-?\w+)\s*\)\s*$')

#: The types a cast may name and still be an integer constant.  A cast to any
#: other type is a handle, which compares equal only to a handle of its type.
_INTEGER_TYPES = frozenset(['EGLint', 'EGLnsecsANDROID', 'EGLNativeFileDescriptorKHR'])


def _value_of(text):
    """The integer an enum value denotes, or None where it is not one."""
    if text is None:
        return None
    match = _CAST.match(text)
    if match:
        kind, text = match.groups()
        if kind not in _INTEGER_TYPES:
            return None
    text = text.strip()
    try:
        int(text, 0)
    except ValueError:
        return None
    return text


def _handle_type(text):
    """The handle type an enum value is cast to, or None."""
    match = _CAST.match(text or '')
    if match and match.group(1) not in _INTEGER_TYPES:
        return match.group(1)
    return None


def read(path):
    """Read the registry into commands, ownership and constants."""
    root = ET.parse(path).getroot()
    registry = Registry()

    for node in root.findall('commands/command'):
        proto = node.find('proto')
        if proto is None or proto.find('name') is None:
            continue
        name = proto.find('name').text
        registry.commands[name] = Command(
            name=name,
            result=_type_of(proto),
            argument_names=tuple(
                p.find('name').text for p in node.findall('param')
                if p.find('name') is not None
            ),
            argument_types=tuple(
                _type_of(p) for p in node.findall('param')
                if p.find('name') is not None
            ),
        )

    values = {}
    for enum in root.findall('enums/enum'):
        name = enum.get('name')
        if not name:
            continue
        values[name] = _value_of(enum.get('value'))
        kind = _handle_type(enum.get('value'))
        if kind:
            registry.sentinels[name] = kind
    for group in list(root.findall('extensions/extension')) + list(
        root.findall('feature')
    ):
        label = group.get('name')
        for command in group.findall('.//command'):
            registry.owner.setdefault(command.get('name'), label)
        required = registry.requires.setdefault(label, set())
        required.update(
            item.get('name') for item in group.findall('require/*')
            if item.tag in ('command', 'enum')
        )
        holder = registry.constants.setdefault(label, {})
        for enum in group.findall('.//enum'):
            name = enum.get('name')
            if name in values and values[name] is not None:
                holder[name] = values[name]
    return registry


# ------------------------------------------------------------------ types

#: A scalar whose pointer form is one of PyOpenGL's array types.  These are the
#: only ones the registry uses in EGL, and naming them is what keeps the
#: mapping honest: anything else is reported rather than guessed at.
_ARRAY_FOR = {
    'EGLint': 'arrays.GLintArray',
    'EGLAttrib': 'arrays.EGLAttribArray',
    'EGLuint64KHR': 'arrays.GLuint64Array',
    'EGLTime': 'arrays.GLuint64Array',
    'EGLTimeKHR': 'arrays.GLuint64Array',
    'EGLuint64NV': 'arrays.GLuint64Array',
    'EGLnsecsANDROID': 'arrays.GLint64Array',
}

#: Written as a plain pointer: a handle the caller passes back to us, or a
#: struct belonging to somebody else's library.
_VOID_POINTER = 'ctypes.c_void_p'


def _base(text):
    """``const  EGLint *`` -> ``EGLint``, and how many stars followed."""
    cleaned = text.replace('const', ' ').replace('struct', ' ')
    stars = cleaned.count('*')
    cleaned = cleaned.replace('*', ' ')
    parts = cleaned.split()
    return (parts[0] if parts else ''), stars


def ctypes_for(text):
    """The ctypes expression a declaration writes for this C type."""
    base, stars = _base(text)
    if not base or base == 'void':
        return 'None' if not stars else _VOID_POINTER
    if not stars:
        if base == 'char':
            return 'ctypes.c_char_p'
        return '_cs.%s' % (base,)
    if base == 'char':
        # ``const char *`` is a string; ``char **`` is a list of them.
        return 'ctypes.c_char_p' if stars == 1 else 'ctypes.POINTER(ctypes.c_char_p)'
    if stars == 1 and base in _ARRAY_FOR:
        return _ARRAY_FOR[base]
    # A pointer to a handle, or to a foreign struct: an address either way.
    if stars == 1 and base.startswith('EGL'):
        return 'arrays.GLvoidpArray'
    return _VOID_POINTER


def undefined_types(registry, package_root, only_missing=False):
    """Types the registry names that ``EGL/_types.py`` does not define.

    Every command by default, not only the ones without bindings: three
    ``EGL_KHR_debug`` entry points had declarations that named
    ``EGLDEBUGPROCKHR``, which nothing defined, so they could not be built at
    all -- and looking only at what was missing would never have found them.
    """
    path = os.path.join(package_root, 'raw', 'EGL', '_types.py')
    try:
        with open(path, 'r', encoding='utf-8') as handle:
            source = handle.read()
    except OSError:
        return set()
    # Parsed rather than matched: the file chains its assignments --
    # ``EGLImageKHR = EGLImage = _opaque_pointer_cls('EGLImageKHR')`` -- and a
    # pattern that reads only the first name reports the others as undefined.
    import ast

    defined = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    defined.add(target.id)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            defined.add(node.target.id)
        elif isinstance(node, ast.ClassDef):
            # A struct is written as a class -- EGLClientPixmapHI is one.
            defined.add(node.name)
    needed = set()
    names = (
        missing_commands(registry, package_root)
        if only_missing
        else sorted(registry.commands)
    )
    for name in names:
        command = registry.commands[name]
        for text in (command.result,) + command.argument_types:
            base, _stars = _base(text)
            if base and base.startswith('EGL') and base not in defined:
                needed.add(base)
    return needed


# ------------------------------------------------------------------ what is absent


def _shipped(package_root):
    """Every EGL entry point the tree already declares.

    From the declaration table, and from any module still shipped beside it.
    """
    names = {
        command.name
        for _module, declared in extract.read_declarations(package_root, 'EGL')
        for command in declared.values()
    }
    root = os.path.join(package_root, 'raw', 'EGL')
    for directory, _folders, files in os.walk(root):
        if '__pycache__' in directory:
            continue
        for filename in files:
            if not filename.endswith('.py'):
                continue
            with open(os.path.join(directory, filename), 'r', encoding='utf-8') as f:
                names.update(re.findall(r'^def (egl\w+)\(', f.read(), re.M))
    return names


def missing_commands(registry, package_root):
    """Registry commands with no binding, in a stable order."""
    return sorted(set(registry.commands) - _shipped(package_root))


def missing_constants(registry, package_root):
    """Constants a feature or extension requires that nothing defines."""
    required = {name for group in registry.constants.values() for name in group}
    return sorted(required - upstream.shipped_enums(package_root))


def missing_modules(registry, package_root):
    """Extensions that require something and have no friendly module."""
    return sorted(
        extension
        for extension, required in registry.requires.items()
        if required
        and not os.path.exists(_friendly_path(package_root, extension))
    )


def _friendly_path(package_root, extension):
    vendor, short = module_path(extension)
    return os.path.join(package_root, 'EGL', vendor, short + '.py')


def undefined_sentinels(registry, package_root):
    """Handle sentinels ``EGL/_types.py`` does not define."""
    return sorted(set(registry.sentinels) - upstream.shipped_enums(package_root))


def by_extension(registry, names):
    """``{extension: [command, ...]}`` for the commands given."""
    groups = {}
    for name in names:
        groups.setdefault(registry.owner.get(name, 'EGL_VERSION_1_0'), []).append(name)
    return {key: sorted(value) for key, value in groups.items()}


def module_path(extension):
    """``EGL_WL_bind_wayland_display`` -> ``('WL', 'bind_wayland_display')``.

    A core version keeps the API prefix in the module name:
    ``EGL_VERSION_1_5`` -> ``('VERSION', 'EGL_1_5')``.  So does a name that
    starts with a digit, which Python could not import without it:
    ``EGL_NV_3dvision_surface`` -> ``('NV', 'EGL_3dvision_surface')``.
    """
    api, vendor, short = extension.split('_', 2)
    if vendor == 'VERSION' or short[0].isdigit():
        short = '%s_%s' % (api, short)
    return vendor, short


# ------------------------------------------------------------------ emission


def declare(registry, extension, commands=(), constants=()):
    """The ``RawModule`` declaring the named commands and constants."""
    return modules.RawModule(
        name='OpenGL.raw.EGL.%s.%s' % module_path(extension),
        extension=extension,
        constants={
            name: int(registry.constants[extension][name], 0) for name in constants
        },
        commands=[_command(registry.commands[name]) for name in commands],
        reexports=['OpenGL.raw.EGL._types'],
    )


def _command(command):
    return modules.RawCommand(
        name=command.name,
        argument_names=command.argument_names,
        types=tuple(
            ctypes_for(text) for text in (command.result,) + command.argument_types
        ),
    )


def _source_of(module):
    """The declarations of a ``RawModule`` as a module's source states them."""
    lines = [
        "%s=_C('%s',%d)" % (name, name, value)
        for name, value in sorted(module.constants.items())
    ]
    for command in module.commands:
        lines.append('@_f')
        lines.append('@_p.types(%s)' % (','.join(command.types),))
        lines.append(
            'def %s(%s):pass' % (command.name, ','.join(command.argument_names))
        )
    return '\n'.join(lines) + '\n'


#: What a generated module starts with: a checker reads the ``.pyi`` stub
#: beside the package, not the source.  The text ``mark_generated_untyped``
#: writes.
_UNTYPED = (
    '# mypy: ignore-errors\n'
    '# The names in this module arrive from the declaration tables at import\n'
    '# time, so a checker reading this file sees calls to things it cannot\n'
    '# find.  The typed surface is the .pyi stub beside the package.\n'
)

_FRIENDLY = '''%(untyped)s\'\'\'OpenGL extension %(vendor)s.%(short)s

This module customises the behaviour of the
OpenGL.raw.EGL.%(vendor)s.%(short)s to provide a more
Python-friendly API

The official definition of this extension is available here:
https://www.khronos.org/registry/EGL/extensions/%(vendor)s/%(extension)s.txt
\'\'\'
from OpenGL import platform, constant, arrays
from OpenGL import extensions, wrapper
import ctypes
from OpenGL.raw.EGL import _types, _glgets
from OpenGL._declarations import define as _define
_EXTENSION_NAME = _define(globals(), 'OpenGL.raw.EGL.%(vendor)s.%(short)s')

def eglInit%(camel)s():
    \'\'\'Return boolean indicating whether this extension is available\'\'\'
    from OpenGL import extensions
    return extensions.hasGLExtension( _EXTENSION_NAME )


### END AUTOGENERATED SECTION
'''


def _camel(vendor, short):
    """``WL, bind_wayland_display`` -> ``BindWaylandDisplayWL``."""
    return ''.join(part.title() for part in short.split('_')) + vendor


def emit_friendly(registry, extension):
    """The friendly module for one extension."""
    vendor, short = module_path(extension)
    return _FRIENDLY % {
        'untyped': _UNTYPED,
        'vendor': vendor,
        'short': short,
        'extension': extension,
        'camel': _camel(vendor, short),
    }


def write_missing(registry, package_root, dry_run=False):
    """Declare every command and constant the tree lacks; returns paths written.

    The declarations go into the EGL table, or onto the end of the source file
    where a module still has one.  An extension with no friendly module gets
    one, declaring all the constants it requires.
    """
    commands = by_extension(registry, missing_commands(registry, package_root))
    absent = set(missing_constants(registry, package_root))
    new = set(missing_modules(registry, package_root))
    constants = {
        extension: sorted(group if extension in new else absent.intersection(group))
        for extension, group in registry.constants.items()
    }
    tables = {
        module.name: module
        for module in modules.read_declaration_tables(package_root, ['EGL'])
    }
    written = []
    tabled = False
    wanted = new | set(commands)
    wanted.update(extension for extension, names in constants.items() if names)
    for extension in sorted(wanted):
        added = declare(
            registry,
            extension,
            commands.get(extension, ()),
            constants.get(extension, ()),
        )
        vendor, short = module_path(extension)
        raw = os.path.join(package_root, 'raw', 'EGL', vendor, short + '.py')
        friendly = _friendly_path(package_root, extension)
        if os.path.exists(raw):
            if not dry_run:
                with open(raw, 'r', encoding='utf-8') as handle:
                    existing = handle.read()
                _write(raw, existing.rstrip('\n') + '\n' + _source_of(added))
            written.append(raw)
        else:
            held = tables.setdefault(added.name, added)
            if held is not added:
                held.constants.update(added.constants)
                held.commands.extend(added.commands)
            tabled = True
        if not os.path.exists(friendly):
            if not dry_run:
                _package(os.path.dirname(raw), _UNTYPED)
                _package(os.path.dirname(friendly))
                _write(friendly, emit_friendly(registry, extension))
            written.append(friendly)
    if tabled:
        if not dry_run:
            modules.write_declarations(package_root, tables.values())
        written.append(os.path.join(package_root, modules.DECLARATIONS, 'EGL.dat'))
    return written


def _package(directory, text=''):
    """Make ``directory`` a package, its ``__init__.py`` holding ``text``."""
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, '__init__.py')
    if not os.path.exists(path):
        _write(path, text)


def _write(path, text):
    with open(path + '.partial', 'w', encoding='utf-8') as handle:
        handle.write(text)
    os.replace(path + '.partial', path)
