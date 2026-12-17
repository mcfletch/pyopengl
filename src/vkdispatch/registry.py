"""Read the Vulkan registry, ``vk.xml`` and ``video.xml``.

The result is a :class:`Registry`: every constant, type and command the
``vulkan`` API declares, and which core version or extension requires each.
Elements marked for another API (``vulkansc``) and extensions the registry
marks as not supported are left out.

Types are reduced to tokens, the vocabulary the rest of the generator and the
shipped tables use:

=================  ===========================================================
``void`` ``char``  the C type itself
``i8`` ``u8`` ...  fixed-width integers, ``size``, ``int``, ``ulong``,
                   ``f32``, ``f64``, ``wchar``
``ptr``            a platform typedef of pointer size (``HANDLE``, ``HWND``)
``E:name:u32``     an enum or bitmask of the width given
``H:name``         a non-dispatchable handle, 64 bits
``D:name``         a dispatchable handle, a pointer
``S:name``         a structure or union
``F:name``         a function pointer type
``O:name``         a type only ever reached through a pointer (``Display``)
=================  ===========================================================
"""

import dataclasses
import os
import re
import xml.etree.ElementTree as ElementTree

__all__ = ['Registry', 'Member', 'Struct', 'FuncPointer', 'Command', 'Extension', 'load']

API = 'vulkan'

_PRIMITIVES = {
    'void': 'void',
    'char': 'char',
    'float': 'f32',
    'double': 'f64',
    'int8_t': 'i8',
    'uint8_t': 'u8',
    'int16_t': 'i16',
    'uint16_t': 'u16',
    'int32_t': 'i32',
    'uint32_t': 'u32',
    'int64_t': 'i64',
    'uint64_t': 'u64',
    'size_t': 'size',
    'int': 'int',
}

#: Platform types the registry names but does not define, by how they are passed.
#: An opaque type is only ever used through a pointer.
_PLATFORM = {
    'Display': 'O',
    'VisualID': 'ulong',
    'Window': 'ulong',
    'RROutput': 'ulong',
    'wl_display': 'O',
    'wl_surface': 'O',
    'ubm_device': 'O',
    'ubm_surface': 'O',
    'HINSTANCE': 'ptr',
    'HWND': 'ptr',
    'HMONITOR': 'ptr',
    'HANDLE': 'ptr',
    'SECURITY_ATTRIBUTES': 'O',
    'DWORD': 'u32',
    'LPCWSTR': 'wcharp',
    'xcb_connection_t': 'O',
    'xcb_visualid_t': 'u32',
    'xcb_window_t': 'u32',
    'IDirectFB': 'O',
    'IDirectFBSurface': 'O',
    'zx_handle_t': 'u32',
    'GgpStreamDescriptor': 'u32',
    'GgpFrameToken': 'u32',
    '_screen_context': 'O',
    '_screen_window': 'O',
    '_screen_buffer': 'O',
    'NvSciSyncAttrList': 'ptr',
    'NvSciSyncObj': 'ptr',
    'NvSciSyncFence': 'O',
    'NvSciBufAttrList': 'ptr',
    'NvSciBufObj': 'ptr',
}


@dataclasses.dataclass(frozen=True)
class Member:
    """A structure member or a command parameter.

    ``base`` is a type token and ``stars`` the pointer depth.  ``const`` says
    whether what the pointer reaches is const.  ``dims`` are the sizes of a
    fixed array, ``bits`` the width of a bit field.  ``lengths`` are the
    registry's ``len`` entries, one per level of indirection or dimension.
    ``values`` is the fixed value of an ``sType`` member.
    """

    name: str
    base: str
    stars: int = 0
    const: bool = False
    dims: tuple = ()
    bits: int = 0
    lengths: tuple = ()
    optional: tuple = ()
    values: str = ''

    @property
    def is_optional(self):
        """Whether the parameter itself may be null."""
        return bool(self.optional) and self.optional[0] == 'true'


@dataclasses.dataclass
class Struct:
    name: str
    union: bool
    members: list
    returned_only: bool = False


@dataclasses.dataclass
class FuncPointer:
    name: str
    result: Member
    params: list


@dataclasses.dataclass
class Command:
    name: str
    result: str
    params: list
    success: tuple = ()
    errors: tuple = ()
    alias: str = ''


@dataclasses.dataclass
class Extension:
    """A core version or an extension, and what it requires."""

    name: str
    #: ``version``, ``instance``, ``device``, ``video`` or ``''``
    kind: str
    constants: dict = dataclasses.field(default_factory=dict)
    types: list = dataclasses.field(default_factory=list)
    commands: list = dataclasses.field(default_factory=list)
    depends: str = ''
    platform: str = ''


@dataclasses.dataclass
class Registry:
    header_version: int = 0
    version: tuple = (1, 0)
    constants: dict = dataclasses.field(default_factory=dict)
    #: enum type name -> {value name: value}
    enums: dict = dataclasses.field(default_factory=dict)
    #: enum or bitmask type name -> token ``i32``, ``u32`` or ``u64``
    enum_widths: dict = dataclasses.field(default_factory=dict)
    #: bitmask type name -> the enum type its bits are declared in
    bitmask_bits: dict = dataclasses.field(default_factory=dict)
    handles: dict = dataclasses.field(default_factory=dict)  # name -> dispatchable
    structs: dict = dataclasses.field(default_factory=dict)
    funcpointers: dict = dataclasses.field(default_factory=dict)
    commands: dict = dataclasses.field(default_factory=dict)
    type_aliases: dict = dataclasses.field(default_factory=dict)
    #: enum type name -> the names its own ``<enums>`` block declares
    base_enums: dict = dataclasses.field(default_factory=dict)
    #: basetype name -> the token of the number it is a typedef of
    scalar_typedefs: dict = dataclasses.field(default_factory=dict)
    vendors: list = dataclasses.field(default_factory=list)
    versions: list = dataclasses.field(default_factory=list)
    extensions: list = dataclasses.field(default_factory=list)

    def resolve(self, name):
        """Follow type aliases from ``name`` to the type they name."""
        while name in self.type_aliases:
            name = self.type_aliases[name]
        return name


#: Parameters the specification's text allows to be NULL that the registry does not mark
#: ``optional``: ``pCounterBuffers`` of the transform feedback commands is "NULL or a pointer to
#: an array of counterBufferCount VkBuffer handles", NULL naming no counter buffer.
NULLABLE = frozenset({
    ('vkCmdBeginTransformFeedbackEXT', 'pCounterBuffers'),
    ('vkCmdEndTransformFeedbackEXT', 'pCounterBuffers'),
})


def _for_us(element):
    api = element.get('api')
    return api is None or API in api.split(',')


def _text(element):
    """The element's text and its children's, comments excluded."""
    parts = [element.text or '']
    for child in element:
        if child.tag != 'comment':
            parts.append(_text(child))
        parts.append(child.tail or '')
    return ''.join(parts)


class _Reader:
    def __init__(self):
        self.registry = Registry()
        self._basetypes = {}
        self._categories = {}
        self._raw_types = []
        self._api_constants = {}

    # -- types -----------------------------------------------------------
    def read_types(self, root):
        for element in root.findall('types/type'):
            if not _for_us(element):
                continue
            name = element.get('name') or element.findtext('name') or element.findtext('proto/name')
            if name is None:
                continue
            category = element.get('category')
            if category is None and name in self._categories:
                # vk.xml names the video types video.xml defines.
                continue
            if element.get('alias'):
                self.registry.type_aliases[name] = element.get('alias')
                continue
            self._categories[name] = category
            self._raw_types.append((name, category, element))

    def read_enums(self, root):
        for group in root.findall('enums'):
            kind = group.get('type')
            name = group.get('name')
            if name == 'API Constants' or kind == 'constants':
                for value in group.findall('enum'):
                    if value.get('alias'):
                        self.registry.constants[value.get('name')] = self.registry.constants[value.get('alias')]
                    else:
                        self.registry.constants[value.get('name')] = _constant(value.get('value'))
                    self._api_constants[value.get('name')] = self.registry.constants[value.get('name')]
                continue
            values = self.registry.enums.setdefault(name, {})
            if group.get('bitwidth') == '64':
                self.registry.enum_widths[name] = 'u64'
            elif kind == 'bitmask':
                self.registry.enum_widths[name] = 'u32'
            else:
                self.registry.enum_widths[name] = 'i32'
            for value in group.findall('enum'):
                if _for_us(value):
                    self._add_enum(values, value, None)
                    self.registry.base_enums.setdefault(name, []).append(value.get('name'))

    def _add_enum(self, values, element, extension_number):
        name = element.get('name')
        if element.get('alias'):
            target = element.get('alias')
            if target in values:
                values[name] = values[target]
            else:
                self._deferred.append((values, name, target))
            return values.get(name)
        if element.get('value') is not None:
            value = _constant(element.get('value'))
        elif element.get('bitpos') is not None:
            value = 1 << int(element.get('bitpos'))
        elif element.get('offset') is not None:
            number = int(element.get('extnumber') or extension_number)
            value = 1000000000 + (number - 1) * 1000 + int(element.get('offset'))
            if element.get('dir') == '-':
                value = -value
        else:
            return None
        values[name] = value
        return value

    _deferred: list

    def build_types(self):
        registry = self.registry
        for name, category, element in self._raw_types:
            if category == 'basetype':
                self._basetypes[name] = element
            elif category == 'handle':
                registry.handles[name] = element.findtext('type') == 'VK_DEFINE_HANDLE'
            elif category == 'bitmask':
                underlying = element.findtext('type')
                registry.enum_widths[name] = 'u64' if underlying == 'VkFlags64' else 'u32'
                bits = element.get('requires') or element.get('bitvalues')
                if bits:
                    registry.bitmask_bits[name] = bits
            elif category == 'enum':
                registry.enum_widths.setdefault(name, 'i32')
                registry.enums.setdefault(name, {})
        for name, element in self._basetypes.items():
            underlying = element.findtext('type')
            if underlying in _PRIMITIVES and '*' not in _text(element):
                registry.scalar_typedefs[name] = _PRIMITIVES[underlying]
        for name, category, element in self._raw_types:
            if category in ('struct', 'union'):
                members = [self.member(child) for child in element.findall('member') if _for_us(child)]
                registry.structs[name] = Struct(
                    name, category == 'union', members, element.get('returnedonly') == 'true'
                )
            elif category == 'funcpointer':
                registry.funcpointers[name] = FuncPointer(
                    name,
                    self.member(element.find('proto')),
                    [self.member(child) for child in element.findall('param') if _for_us(child)],
                )

    def token(self, name):
        """The type token of the registry type ``name``; pointer typedefs add a star."""
        name = self.registry.resolve(name)
        if name in _PRIMITIVES:
            return _PRIMITIVES[name], 0
        if name in _PLATFORM:
            kind = _PLATFORM[name]
            if kind == 'O':
                return 'O:%s' % name, 0
            if kind == 'wcharp':
                return 'wchar', 1
            return kind, 0
        category = self._categories.get(name)
        if category == 'handle':
            return ('D:%s' if self.registry.handles[name] else 'H:%s') % name, 0
        if category in ('struct', 'union'):
            return 'S:%s' % name, 0
        if category in ('enum', 'bitmask'):
            return 'E:%s:%s' % (name, self.registry.enum_widths[name]), 0
        if category == 'funcpointer':
            return 'F:%s' % name, 0
        if category == 'basetype':
            element = self._basetypes[name]
            text = ' '.join(_text(element).split())
            underlying = element.findtext('type')
            if underlying:
                token, stars = self.token(underlying)
                return token, stars + text.count('*')
            if text.startswith('typedef struct NativeWindow'):
                return 'O:%s' % name, 0
            if text.startswith('typedef struct') and '*' in text:
                return 'ptr', 0
            if 'typedef void*' in text and '__OBJC__' in text:
                return 'ptr', 0
            if text.startswith('typedef void*'):
                return 'ptr', 0
            if text.startswith('struct ') or 'typedef void' in text:
                return 'O:%s' % name, 0
            raise ValueError('unrecognised base type %s: %s' % (name, text))
        if name.startswith('StdVideo'):
            raise KeyError('video type %s has no definition; is video.xml loaded?' % name)
        raise KeyError('unknown type %s' % name)

    def member(self, element):
        """Read a ``<member>``, ``<param>`` or ``<proto>``."""
        type_element = element.find('type')
        name_element = element.find('name')
        base, extra = self.token(type_element.text)
        before = (element.text or '') + (type_element.text or '')
        between = type_element.tail or ''
        stars = between.count('*') + extra
        const = 'const' in before.split()
        after = name_element.tail or ''
        for child in list(element)[list(element).index(name_element) + 1:]:
            if child.tag != 'comment':
                after += (child.text or '') + (child.tail or '')
        dims = tuple(self.dimension(text) for text in re.findall(r'\[\s*([^\]]+?)\s*\]', after))
        bit = re.match(r'\s*:\s*(\d+)', after)
        lengths = element.get('altlen') or element.get('len') or ''
        return Member(
            name=name_element.text,
            base=base,
            stars=stars,
            const=const,
            dims=dims,
            bits=int(bit.group(1)) if bit else 0,
            lengths=tuple(part.strip() for part in lengths.split(',')) if lengths else (),
            optional=tuple((element.get('optional') or '').split(',')) if element.get('optional') else (),
            values=element.get('values') or '',
        )

    def dimension(self, text):
        if text.isdigit():
            return int(text)
        return int(self.registry.constants[text])

    # -- commands ----------------------------------------------------------
    def read_commands(self, root):
        aliases = []
        for element in root.findall('commands/command'):
            if not _for_us(element):
                continue
            if element.get('alias'):
                aliases.append((element.get('name'), element.get('alias')))
                continue
            proto = element.find('proto')
            result = self.member(proto)
            name = result.name
            if result.stars:
                raise ValueError('%s returns a pointer' % name)
            self.registry.commands[name] = Command(
                name,
                result.base,
                [
                    dataclasses.replace(member, optional=('true',)) if (name, member.name) in NULLABLE else member
                    for member in (self.member(child) for child in element.findall('param') if _for_us(child))
                ],
                tuple(filter(None, (element.get('successcodes') or '').split(','))),
                tuple(filter(None, (element.get('errorcodes') or '').split(','))),
            )
        pending = dict(aliases)
        for name, target in aliases:
            while target in pending:
                target = pending[target]
            original = self.registry.commands[target]
            self.registry.commands[name] = dataclasses.replace(original, name=name, alias=target)

    # -- features and extensions -------------------------------------------
    def read_requires(self, element, extension, number):
        for require in element.findall('require'):
            if not _for_us(require):
                continue
            for item in require:
                if not _for_us(item):
                    continue
                name = item.get('name')
                if item.tag == 'type':
                    extension.types.append(name)
                elif item.tag == 'command':
                    extension.commands.append(name)
                elif item.tag == 'enum':
                    self._require_enum(item, extension, number)

    def _require_enum(self, item, extension, number):
        name = item.get('name')
        extends = item.get('extends')
        constants = self.registry.constants
        if extends:
            values = self.registry.enums.setdefault(self.registry.resolve(extends), {})
            self._add_enum(values, item, number)
            extension.constants[name] = (self.registry.resolve(extends), name)
            return
        value = item.get('value')
        if value is not None:
            # The video extensions state a version by naming another constant.
            constants[name] = constants[value] if value in constants else _constant(value)
        elif item.get('alias') is not None:
            if item.get('alias') in constants:
                constants[name] = constants[item.get('alias')]
        elif item.get('bitpos') is not None:
            constants[name] = 1 << int(item.get('bitpos'))
        # A bare reference names a constant declared elsewhere.
        extension.constants[name] = (None, name)

    def read_features(self, root):
        features = {}
        for element in root.findall('feature'):
            if API in element.get('api', '').split(','):
                features[element.get('name')] = element
        for name in features:
            match = re.match(r'VK_VERSION_(\d+)_(\d+)$', name)
            if not match:
                continue
            major, minor = int(match.group(1)), int(match.group(2))
            extension = Extension(name, 'version')
            # A version is its own block plus the base, compute and graphics
            # blocks of the same number, which the registry declares apart.
            for part in ('BASE', 'COMPUTE', 'GRAPHICS', None):
                part_name = 'VK_%sVERSION_%d_%d' % (part + '_' if part else '', major, minor)
                if part_name in features:
                    self.read_requires(features[part_name], extension, None)
            if self.registry.versions:
                extension.depends = self.registry.versions[-1].name
            self.registry.versions.append(extension)
            self.registry.version = max(self.registry.version, (major, minor))

    def read_extensions(self, root, kind=None):
        for element in root.findall('extensions/extension'):
            if API not in element.get('supported', API).split(','):
                continue
            extension = Extension(
                element.get('name'),
                kind or element.get('type') or '',
                depends=element.get('depends') or '',
                platform=element.get('platform') or '',
            )
            self.read_requires(element, extension, element.get('number'))
            self.registry.extensions.append(extension)

    def finish(self):
        """Resolve aliases declared before their targets, and the constants each block names."""
        for values, name, target in self._deferred:
            if target not in values:
                raise KeyError('enum alias %s names %s, which is not declared' % (name, target))
            values[name] = values[target]
        registry = self.registry
        for block in registry.versions + registry.extensions:
            resolved = {}
            for name, (enum, key) in block.constants.items():
                if enum is None:
                    if key in registry.constants:
                        resolved[name] = registry.constants[key]
                else:
                    resolved[name] = registry.enums[enum][key]
            block.constants = resolved


def _constant(text):
    """The value of a C constant expression as the registry writes them."""
    text = text.strip()
    if text.startswith('"'):
        return text.strip('"')
    match = re.fullmatch(r'\(~(\d+)(U|ULL)\)', text)
    if match:
        mask = 0xFFFFFFFF if match.group(2) == 'U' else 0xFFFFFFFFFFFFFFFF
        return mask & ~int(match.group(1))
    if re.fullmatch(r'-?\d+\.\d+[Ff]?', text):
        return float(text.rstrip('Ff'))
    return int(text.rstrip('UL'), 0)


def _core_constants(root, reader):
    """The constants the registry states as ``#define`` lines in ``vk.xml``."""
    registry = reader.registry
    for element in root.findall('types/type'):
        if element.get('category') != 'define' or not _for_us(element):
            continue
        text = _text(element)
        name = element.findtext('name') or element.get('name')
        if name == 'VK_HEADER_VERSION':
            header = re.search(r'VK_HEADER_VERSION\s+(\d+)', text)
            if header:
                registry.header_version = int(header.group(1))
        version = re.match(r'VK_API_VERSION_(\d+)_(\d+)$', name or '')
        if version:
            registry.constants[name] = int(version.group(1)) << 22 | int(version.group(2)) << 12


def _video_constants(root, registry):
    for element in root.findall('types/type'):
        if element.get('category') != 'define':
            continue
        text = _text(element)
        match = re.search(r'#define\s+(VK_STD_\w+)\s+VK_MAKE_VIDEO_STD_VERSION\((\d+),\s*(\d+),\s*(\d+)\)', text)
        if match:
            major, minor, patch = (int(part) for part in match.groups()[1:])
            registry.constants[match.group(1)] = major << 22 | minor << 12 | patch


def load(directory):
    """Read ``vk.xml`` and ``video.xml`` from the registry directory."""
    vk = ElementTree.parse(os.path.join(directory, 'vk.xml')).getroot()
    video = ElementTree.parse(os.path.join(directory, 'video.xml')).getroot()
    reader = _Reader()
    reader._deferred = []
    # Video types are referenced by vk.xml, so both sets of types come first.
    reader.read_enums(video)
    reader.read_enums(vk)
    _video_constants(video, reader.registry)
    _core_constants(vk, reader)
    # The video blocks declare the constants their own arrays are sized by.
    for element in video.findall('extensions/extension'):
        for item in element.findall('require/enum'):
            value = item.get('value')
            if value is not None and not value.startswith('VK_') and item.get('extends') is None:
                reader.registry.constants[item.get('name')] = _constant(value)
    reader.read_types(video)
    reader.read_types(vk)
    reader.build_types()
    reader.registry.vendors = [tag.get('name') for tag in vk.findall('tags/tag')]
    reader.read_commands(vk)
    reader.read_features(vk)
    reader.read_extensions(vk)
    reader.read_extensions(video, kind='video')
    reader.finish()
    registry = reader.registry
    registry.constants['VK_NULL_HANDLE'] = 0
    registry.constants['VK_HEADER_VERSION'] = registry.header_version
    registry.constants['VK_HEADER_VERSION_COMPLETE'] = (
        registry.version[0] << 22 | registry.version[1] << 12 | registry.header_version
    )
    return registry
