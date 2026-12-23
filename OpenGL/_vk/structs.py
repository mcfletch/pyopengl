"""Build Vulkan's types from the shipped tables, on first use.

A structure is a :class:`ctypes.Structure` laid out as the C compiler lays it
out, so both implementations hand the driver the object's own memory.  On top
of ctypes:

* ``sType`` is filled in;
* a pointer member accepts Python values -- a structure, a list of structures
  or numbers, a string, a list of strings, ``bytes``, a numpy array -- and the
  structure keeps what it points at alive;
* a count member is filled from the arrays given to the constructor where it is
  not given, and a count larger than an array given is refused;
* a keyword that names no member is refused.

``OpenGL.ARRAY_SIZE_CHECKING = False`` turns the count check off.
"""

from __future__ import annotations

import ctypes
import sys
import threading
from typing import Any

from _ctypes import CFuncPtr

from OpenGL import _configflags
from OpenGL._vk import tables as _tables

__all__ = ['type_named', 'struct_class', 'handle_class', 'funcpointer_type', 'ctype_for', 'new', 'new_array']

_structs: dict[str, Any] = {}
_handles: dict[str, Any] = {}
_funcpointers: dict[str, Any] = {}
_incomplete: dict[str, Any] = {}
_lock = threading.RLock()

_PRIMITIVES = {
    'char': ctypes.c_char,
    'i8': ctypes.c_int8,
    'u8': ctypes.c_uint8,
    'i16': ctypes.c_int16,
    'u16': ctypes.c_uint16,
    'i32': ctypes.c_int32,
    'u32': ctypes.c_uint32,
    'i64': ctypes.c_int64,
    'u64': ctypes.c_uint64,
    'f32': ctypes.c_float,
    'f64': ctypes.c_double,
    'size': ctypes.c_size_t,
    'int': ctypes.c_int,
    'ulong': ctypes.c_ulong,
    'wchar': ctypes.c_wchar,
    'ptr': ctypes.c_void_p,
}

if sys.platform == 'win32':
    _FUNCTYPE = ctypes.WINFUNCTYPE
else:
    _FUNCTYPE = ctypes.CFUNCTYPE


def resolve(name):
    """Follow type aliases from ``name``."""
    aliases = _tables.data()['aliases']
    while name in aliases:
        name = aliases[name]
    return name


def type_named(name):
    """The class for the Vulkan type ``name``, or None where there is no such type."""
    tables = _tables.data()
    canonical = resolve(name)
    if canonical in tables['structs']:
        return struct_class(canonical)
    if canonical in tables['handles']:
        return handle_class(canonical)
    if canonical in tables['funcpointers']:
        return funcpointer_type(canonical)
    return None


def handle_class(name):
    """The :class:`~OpenGL.raw.vk._types.VkHandle` subclass for handles of type ``name``."""
    name = resolve(name)
    found = _handles.get(name)
    if found is None:
        from OpenGL.raw.vk._types import VkHandle

        with _lock:
            found = _handles.get(name)
            if found is None:
                dispatchable = _tables.data()['handles'][name]
                found = _handles[name] = type(
                    name,
                    (VkHandle,),
                    {'dispatchable': dispatchable, '__module__': 'OpenGL.raw.vk._types',
                     '__doc__': 'A %s handle.' % name},
                )
    return found


def funcpointer_type(name):
    """The ctypes function type of the function pointer type ``name``."""
    name = resolve(name)
    found = _funcpointers.get(name)
    if found is None:
        result, parameters = _tables.data()['funcpointers'][name]
        with _lock:
            found = _funcpointers.get(name)
            if found is None:
                found = _funcpointers[name] = _FUNCTYPE(
                    _argument_type(*result), *[_argument_type(*parameter) for parameter in parameters]
                )
    return found


def _argument_type(base, stars):
    """The type of a function pointer's argument or result."""
    kind, _, rest = base.partition(':')
    if stars or kind == 'F':
        return ctypes.c_void_p
    if base == 'void':
        return None
    if kind == 'E':
        return _PRIMITIVES[rest.split(':')[1]]
    if kind == 'H':
        return ctypes.c_uint64
    if kind == 'D':
        return ctypes.c_void_p
    if kind == 'S':
        return struct_class(rest)
    return _PRIMITIVES[base]


def ctype_for(base):
    """The ctypes type of one value of the token ``base``, for elements and scalars."""
    kind, _, rest = base.partition(':')
    if kind == 'E':
        return _PRIMITIVES[rest.split(':')[1]]
    if kind == 'H':
        return ctypes.c_uint64
    if kind == 'D':
        return ctypes.c_void_p
    if kind == 'S':
        return struct_class(rest)
    if kind == 'F':
        return funcpointer_type(rest)
    if kind == 'O' or base == 'void':
        return None
    return _PRIMITIVES[base]


# -- structures --------------------------------------------------------------------


class _StructureBase:
    """The behaviour every Vulkan structure and union shares."""

    _vk_name_: str = ''
    _vk_stype_: int | None = None
    _vk_members_: tuple[str, ...] = ()
    _vk_member_set_: frozenset[str] = frozenset()
    #: member -> (count member, divisor or None for an array count, array members sharing it)
    _vk_counts_: tuple[tuple[str, int | None, tuple[str, ...]], ...] = ()

    def __init__(self, *args, **named):
        super().__init__()
        if self._vk_stype_ is not None:
            self.sType = self._vk_stype_
        if args:
            if len(args) > len(self._vk_members_):
                raise TypeError('%s takes at most %d positional arguments' % (self._vk_name_, len(self._vk_members_)))
            for name, value in zip(self._vk_members_, args):
                if name in named:
                    raise TypeError('%s got %r twice' % (self._vk_name_, name))
                named[name] = value
        for name, value in named.items():
            if name not in self._vk_member_set_:
                raise TypeError('%s has no member %r' % (self._vk_name_, name))
            setattr(self, name, value)
        if self._vk_counts_ and named:
            self._vk_fill_counts(named)

    def _vk_fill_counts(self, named):
        """Check the counts of the constructor's arrays; a count it was given stands."""
        for count, kind, arrays in self._vk_counts_:
            lengths = {}
            for name in arrays:
                value = named.get(name)
                if value is None:
                    continue
                length = _length_of(value, kind)
                if length is not None:
                    lengths[name] = length
            if not lengths:
                continue
            if count in named:
                if _configflags.ARRAY_SIZE_CHECKING:
                    for name, length in lengths.items():
                        if named[count] > length:
                            raise ValueError(
                                '%s: %s is %d and %s holds %d' % (self._vk_name_, count, named[count], name, length)
                            )
                # Assigning the arrays set the count to their length.
                setattr(self, count, named[count])
                continue
            if len(set(lengths.values())) > 1:
                raise ValueError(
                    '%s: the arrays sharing %s differ in length: %s'
                    % (self._vk_name_, count, ', '.join('%s=%d' % item for item in sorted(lengths.items())))
                )
            setattr(self, count, next(iter(lengths.values())))

    def __repr__(self):
        parts = []
        for name in self._vk_members_:
            if name == 'sType':
                continue
            value = getattr(self, name)
            if isinstance(value, ctypes.Array):
                if getattr(value, '_type_', None) is not ctypes.c_char:
                    value = list(value)
            elif isinstance(value, ctypes._Pointer):
                value = '<%s>' % type(value._type_).__name__ if not value else '<pointer>'
            if value:
                parts.append('%s=%r' % (name, value))
        return '%s(%s)' % (self._vk_name_, ', '.join(parts))


def _length_of(value, kind):
    """How many elements, or bytes where ``kind`` is a byte divisor, ``value`` holds; None where unknown."""
    if isinstance(value, (ctypes.Structure, ctypes.Union)):
        return ctypes.sizeof(value) // kind if kind else 1
    if isinstance(value, (bytes, bytearray, memoryview)):
        size = memoryview(value).nbytes
        return size // kind if kind else size
    if isinstance(value, (list, tuple)):
        if kind:
            return len(value) * 4 // kind
        return len(value)
    if isinstance(value, ctypes.Array):
        if kind:
            return ctypes.sizeof(value) // kind
        return len(value)
    nbytes = getattr(value, 'nbytes', None)
    if nbytes is not None:
        if kind:
            return nbytes // kind
        return getattr(value, 'size', None)
    return None


class _CountedMember:
    """An array member a count member measures: assigning an array sets the count to its length.

    ``None`` leaves the count, which for some structures says how many of
    another thing there are.
    """

    def __init__(self, member, count, kind):
        self.member = member
        self.count = count
        self.kind = kind

    def __get__(self, instance, owner=None):
        return self.member.__get__(instance, owner)

    def __set__(self, instance, value):
        self.member.__set__(instance, value)
        if value is not None:
            length = _length_of(value, self.kind)
            if length is not None:
                setattr(instance, self.count, length)


class _Member:
    """A pointer member: converts what is assigned, and reads as ctypes reads it."""

    def __init__(self, field, convert):
        self.field = field
        self.convert = convert

    def __get__(self, instance, owner=None):
        if instance is None:
            return self.field
        return self.field.__get__(instance, owner)

    def __set__(self, instance, value):
        self.field.__set__(instance, self.convert(value))


def _address_of_buffer(value):
    """A ``c_void_p`` to the memory of ``value``, which keeps it alive.

    ``bytes`` are pointed at where they are.  A writable buffer is pointed at,
    so changes to it are seen; a read-only one is copied.
    """
    if isinstance(value, bytes):
        return ctypes.cast(ctypes.c_char_p(value), ctypes.c_void_p)
    view = memoryview(value)
    holder = ctypes.c_char * view.nbytes
    if view.readonly:
        copied = holder.from_buffer_copy(view.tobytes())
    else:
        if not view.c_contiguous:
            raise ValueError('a pointer member needs a contiguous buffer')
        copied = holder.from_buffer(view.cast('B'))
    return ctypes.cast(copied, ctypes.c_void_p)


def void_pointer(value):
    """The value for a ``void *`` member."""
    if value is None or isinstance(value, (int, ctypes.c_void_p)):
        return value
    if isinstance(value, (ctypes.Structure, ctypes.Union)):
        return ctypes.cast(ctypes.pointer(value), ctypes.c_void_p)
    if isinstance(value, (ctypes.Array, ctypes._Pointer, CFuncPtr)):
        return ctypes.cast(value, ctypes.c_void_p)
    if isinstance(value, str):
        return ctypes.cast(ctypes.c_char_p(value.encode('utf-8')), ctypes.c_void_p)
    return _address_of_buffer(value)


def _typed_array(element, value):
    """A ctypes array of ``element`` holding ``value``, sharing its memory where it can."""
    if isinstance(value, (list, tuple)):
        if issubclass(element, ctypes._Pointer):
            return (element * len(value))(*[_pointer_to(element._type_, item) for item in value])
        return (element * len(value))(*value)
    view = memoryview(value)
    size = ctypes.sizeof(element)
    matches = view.itemsize in (1, size)
    if matches and view.itemsize != 1:
        floating = view.format[-1:] in ('f', 'd', 'e')
        matches = floating == (element in (ctypes.c_float, ctypes.c_double))
    if not matches:
        # Another element type: its values are converted one by one.
        values = value.ravel().tolist() if hasattr(value, 'ravel') else view.tolist()
        return (element * len(values))(*values)
    if view.nbytes % size:
        raise ValueError('%d bytes do not hold a whole number of %s' % (view.nbytes, element.__name__))
    kind = element * (view.nbytes // size)
    if view.readonly:
        return kind.from_buffer_copy(view.tobytes())
    return kind.from_buffer(view.cast('B'))


def int_address(value):
    """The address an int stands for in a pointer field; a handle, an int too, is refused."""
    from OpenGL.raw.vk._types import VkHandle

    if isinstance(value, VkHandle):
        raise TypeError('a pointer takes an array or memory, not a single %s' % type(value).__name__)
    return value


def _pointer_to(element, value):
    """A ``POINTER(element)`` value for ``value``."""
    if value is None:
        return ctypes.POINTER(element)()
    if isinstance(value, ctypes.Array):
        return value
    if isinstance(value, element):
        return ctypes.pointer(value)
    if isinstance(value, ctypes._Pointer):
        return value
    if isinstance(value, int):
        return ctypes.cast(ctypes.c_void_p(int_address(value)), ctypes.POINTER(element))
    return _typed_array(element, value)


def _pointer_converter(element):
    def convert(value):
        return _pointer_to(element, value)

    return convert


def _string(value):
    if isinstance(value, str):
        return value.encode('utf-8')
    return value


def _strings(value):
    if isinstance(value, (list, tuple)):
        return (ctypes.c_char_p * len(value))(*[_string(item) for item in value])
    return value


def _string_into(size):
    def convert(value):
        encoded = _string(value)
        if len(encoded) >= size:
            raise ValueError('a string of %d bytes does not fit in %d with its terminator' % (len(encoded), size))
        return encoded

    return convert


def _nested(value):
    """A fixed array member given as nested sequences or a numpy array."""
    tolist = getattr(value, 'tolist', None)
    if tolist is not None:
        value = tolist()
    if isinstance(value, list):
        return tuple(_nested(item) for item in value)
    return value


def _funcpointer(kind):
    def convert(value):
        if value is None:
            return kind()
        if isinstance(value, kind):
            return value
        # An address, or a Python callable the structure then keeps alive.
        return kind(value)

    return convert


def _member_type(base, stars, dims):
    """The ctypes type of a member, and the converter for what is assigned to it."""
    kind, _, rest = base.partition(':')
    convert = None
    if stars == 0:
        if kind == 'S':
            result = _complete(rest)
        elif kind == 'F':
            result = funcpointer_type(rest)
            convert = _funcpointer(result)
        else:
            result = ctype_for(base)
    elif stars == 1:
        if base == 'char':
            result, convert = ctypes.c_char_p, _string
        elif base == 'wchar':
            result = ctypes.c_wchar_p
        elif base == 'void' or kind in ('O', 'F'):
            result, convert = ctypes.c_void_p, void_pointer
        else:
            element = _shell(rest) if kind == 'S' else ctype_for(base)
            result = ctypes.POINTER(element)
            convert = _pointer_converter(element)
    else:
        if base == 'char':
            result, convert = ctypes.POINTER(ctypes.c_char_p), _strings
        elif base == 'void' or kind == 'O':
            result = ctypes.POINTER(ctypes.c_void_p)
            convert = _pointer_converter(ctypes.c_void_p)
        else:
            element = ctypes.POINTER(_shell(rest) if kind == 'S' else ctype_for(base))
            result = ctypes.POINTER(element)
            convert = _pointer_converter(element)
    if dims:
        for size in reversed(dims):
            result = result * size
        if base == 'char' and len(dims) == 1 and not stars:
            convert = _string_into(dims[0])
        else:
            convert = _nested
    return result, convert


def _shell(name):
    """The class of structure ``name``, possibly without its fields yet.

    A pointer needs only the class; the fields are added before the structure
    that was asked for is returned.
    """
    name = resolve(name)
    found = _structs.get(name)
    if found is not None:
        return found
    found = _incomplete.get(name)
    if found is None:
        union, members, _returned = _tables.data()['structs'][name]
        base = ctypes.Union if union else ctypes.Structure
        found = _incomplete[name] = type(
            name, (_StructureBase, base),
            {'_vk_name_': name, '__module__': 'OpenGL.raw.vk._types',
             '__doc__': 'The Vulkan %s %s.' % ('union' if union else 'structure', name)},
        )
    return found


def _complete(name):
    """The class of structure ``name`` with its fields."""
    name = resolve(name)
    found = _structs.get(name)
    if found is not None:
        return found
    cls = _shell(name)
    if cls.__dict__.get('_vk_building_'):
        return cls
    cls._vk_building_ = True
    union, members, _returned = _tables.data()['structs'][name]
    fields = []
    converters = {}
    names = []
    for member_name, base, stars, _const, dims, bits, _lengths, values in members:
        member_type, convert = _member_type(base, stars, dims)
        fields.append((member_name, member_type, bits) if bits else (member_name, member_type))
        names.append(member_name)
        if convert is not None:
            converters[member_name] = convert
        if values:
            cls._vk_stype_ = _tables.data()['stypes'][values]
    cls._vk_members_ = tuple(names)
    cls._vk_member_set_ = frozenset(names)
    cls._vk_counts_ = _counts(members, names)
    cls._fields_ = fields
    for member_name, convert in converters.items():
        setattr(cls, member_name, _Member(cls.__dict__[member_name], convert))
    for count, kind, arrays in cls._vk_counts_:
        for member_name in arrays:
            setattr(cls, member_name, _CountedMember(cls.__dict__[member_name], count, kind))
    _structs[name] = cls
    del _incomplete[name]
    return cls


def _counts(members, names):
    """The count members the constructor can fill, from the registry's lengths."""
    found: dict[tuple[str, int | None], list[str]] = {}
    for member_name, base, stars, _const, dims, _bits, lengths, _values in members:
        if dims or not stars or not lengths:
            continue
        length = lengths[0]
        kind: int | None = None
        if length == 'codeSize / 4':
            length, kind = 'codeSize', 1
        elif base == 'void':
            kind = 1
        if length not in names:
            continue
        count = found.setdefault((length, kind), [])
        count.append(member_name)
    return tuple((count, kind, tuple(arrays)) for (count, kind), arrays in found.items())


def struct_class(name):
    """The :class:`ctypes.Structure` or :class:`ctypes.Union` named ``name``."""
    name = resolve(name)
    found = _structs.get(name)
    if found is not None:
        return found
    with _lock:
        found = _complete(name)
        # The structures reached only through pointers get their fields now, so
        # no class is handed out without them.
        while True:
            waiting = [key for key, cls in _incomplete.items() if not cls.__dict__.get('_vk_building_')]
            if not waiting:
                break
            _complete(waiting[0])
    return found


def new(name):
    """A structure of type ``name`` with its ``sType`` set."""
    return struct_class(name)()


def new_array(name, count):
    """An array of ``count`` structures of type ``name``, each with its ``sType`` set."""
    cls = struct_class(name)
    array = (cls * count)()
    if cls._vk_stype_ is not None:
        for element in array:
            element.sType = cls._vk_stype_
    return array
