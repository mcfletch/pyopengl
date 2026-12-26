"""The Vulkan commands called through ctypes.

This is the implementation used where ``PyOpenGL_accelerate`` is not
installed, on interpreters other than CPython, and with
``PYOPENGL_DISPATCH=ctypes``.  It defines the behaviour the C implementation
(``accelerate/src/c/vk``) is tested against.

A command is looked up on the handle it is dispatched on: global commands
through the loader, instance and physical-device commands through
``vkGetInstanceProcAddr`` of their instance, and device, queue and
command-buffer commands through ``vkGetDeviceProcAddr`` of their device, which
skips the loader's own dispatch.
"""

import ctypes
import functools
import operator
import sys
import threading

from OpenGL import _configflags
from OpenGL._vk import loader, structs, support, tables
from OpenGL.raw.vk._types import VkHandle

__all__ = ['Command', 'command', 'adopt', 'forget', 'registered']

if sys.platform == 'win32':
    _FUNCTYPE = ctypes.WINFUNCTYPE
else:
    _FUNCTYPE = ctypes.CFUNCTYPE
_GET_PROC = _FUNCTYPE(ctypes.c_void_p, ctypes.c_void_p, ctypes.c_char_p)

_VK_INCOMPLETE = 5

_RANGES = {
    'i8': (-(1 << 7), 1 << 7), 'u8': (0, 1 << 8), 'i16': (-(1 << 15), 1 << 15),
    'u16': (0, 1 << 16), 'i32': (-(1 << 31), 1 << 31), 'u32': (0, 1 << 32),
    'i64': (-(1 << 63), 1 << 63), 'u64': (0, 1 << 64), 'size': (0, 1 << (8 * ctypes.sizeof(ctypes.c_size_t))),
    'int': (-(1 << 31), 1 << 31), 'ulong': (0, 1 << (8 * ctypes.sizeof(ctypes.c_ulong))),
}


@functools.lru_cache(maxsize=None)
def _width(base):
    """The token a number of type ``base`` is checked as."""
    return base.split(':')[2] if base.startswith('E:') else base


@functools.lru_cache(maxsize=None)
def _numeric(base):
    """How a number of type ``base`` is converted: ``(width, low, high)``, the range being that of its width, and None for ``low`` and ``high`` where it is a float."""
    width = _width(base)
    if width in ('f32', 'f64'):
        return width, None, None
    low, high = _RANGES['u64' if width == 'ptr' else width]
    return width, low, high


# -- the tables commands are looked up in -----------------------------------------------


class _Table:
    """The function pointers of one instance or device, or the loader's global ones."""

    def __init__(self, handle, get_proc, instance):
        self.handle = handle
        self.instance = instance
        self._get_proc = get_proc
        self.addresses = {}
        #: Each command's function object for this table, made at its first call.
        self.callables = {}

    def get(self, name):
        found = self.addresses.get(name)
        if found is None:
            if self._get_proc is None:
                self._get_proc = _GET_PROC(loader.get_instance_proc_address())
            found = self.addresses[name] = self._get_proc(self.handle or None, name.encode('ascii')) or 0
        return found


_global = _Table(0, None, 0)
_handles: dict[int, _Table] = {}
_lock = threading.Lock()


def _register(handle, table):
    with _lock:
        _handles[int(handle)] = table


def _new_instance(handle):
    _register(handle, _Table(int(handle), _GET_PROC(loader.get_instance_proc_address()), int(handle)))


def _new_device(handle, parent):
    address = _Table(parent.instance, _GET_PROC(loader.get_instance_proc_address()), parent.instance).get(
        'vkGetDeviceProcAddr'
    )
    _register(handle, _Table(int(handle), _GET_PROC(address), parent.instance))


def adopt(handle, kind, parent=0):
    """Register an instance (``kind='instance'``) or device (``'device'``, with its physical device as ``parent``) made elsewhere."""
    if kind == 'instance':
        _new_instance(handle)
    elif kind == 'device':
        table = _handles.get(int(parent))
        if table is None:
            support.unregistered('adopt', int(parent))
        _new_device(handle, table)
    elif kind == 'child':
        table = _handles.get(int(parent))
        if table is None:
            support.unregistered('adopt', int(parent))
        _register(handle, table)
    else:
        raise ValueError("kind is 'instance', 'device' or 'child', not %r" % (kind,))


def forget(handle):
    """Drop an instance or device, and every handle dispatched through it."""
    with _lock:
        table = _handles.get(int(handle))
        if table is None:
            return
        for key in [key for key, value in _handles.items() if value is table]:
            del _handles[key]


def registered(handle):
    """Whether commands can be dispatched on ``handle``."""
    return int(handle) in _handles


# -- argument conversion ----------------------------------------------------------------


@functools.lru_cache(maxsize=None)
def _wanted(base):
    """The handle class a parameter of type ``base`` (``H:...`` or ``D:...``) takes."""
    return structs.handle_class(base[2:])


class _Call:
    """One call: converts the arguments of ``command`` and holds what they point at."""

    __slots__ = ('command', 'args', 'keep')

    def __init__(self, command, args):
        self.command = command
        self.args = args
        self.keep = []

    def fail(self, kind, message, *values):
        raise kind('%s: %s' % (self.command.__name__, message % values))

    def number(self, name, base, value):
        width, low, high = _numeric(base)
        if low is None:
            return float(value)
        if width == 'ptr':
            if value is None:
                return 0
            if isinstance(value, ctypes.c_void_p):
                return value.value or 0
        number = operator.index(value)
        if not low <= number < high:
            self.fail(OverflowError, '%s is %d, outside the range of its type', name, number)
        return number

    def handle(self, name, base, value):
        if type(value) is not int:
            if value is None:
                return 0
            if isinstance(value, VkHandle):
                wanted = _wanted(base)
                if not isinstance(value, wanted):
                    self.fail(TypeError, '%s needs a %s, not a %s', name, wanted.__name__, type(value).__name__)
                return int(value)
        return self.number(name, 'u64' if base.startswith('H:') else 'ptr', value)

    def int_address(self, name, value):
        """The address an int stands for; a handle, an int too, is refused."""
        if isinstance(value, VkHandle):
            self.fail(TypeError, '%s takes an array or memory, not a single %s', name, type(value).__name__)
        return value

    def required_output(self, name, address):
        """``address``, refused where it is NULL: a single output is always written."""
        if not address:
            self.fail(ValueError, '%s is a null pointer; leave it out to have the value returned, '
                      'or pass ctypes.byref() of the variable', name)
        return address

    def writable(self, name, value, needed):
        """The address of memory the driver writes, held by ``value``."""
        if value is None:
            return 0
        if isinstance(value, int):
            return self.int_address(name, value)
        if support.is_address(value):
            self.keep.append(value)
            return support.address(value)
        if isinstance(value, (ctypes.Structure, ctypes.Union, ctypes.Array, ctypes._SimpleCData)):
            self._check(name, ctypes.sizeof(value), needed)
            self.keep.append(value)
            return ctypes.addressof(value)
        view = memoryview(value)
        if view.readonly:
            self.fail(TypeError, '%s needs writable memory, and %s is read-only', name, type(value).__name__)
        if not view.c_contiguous:
            self.fail(ValueError, '%s needs a contiguous buffer', name)
        self._check(name, view.nbytes, needed)
        holder = (ctypes.c_char * view.nbytes).from_buffer(view.cast('B'))
        self.keep.append(holder)
        return ctypes.addressof(holder)

    def _check(self, name, have, needed):
        if _configflags.ARRAY_SIZE_CHECKING and have < needed:
            self.fail(ValueError, '%s holds %d bytes and the call asks for %d', name, have, needed)

    def readable(self, name, value, needed):
        """The address of input bytes."""
        if isinstance(value, int):
            return self.int_address(name, value)
        if support.is_address(value):
            self.keep.append(value)
            return support.address(value)
        if isinstance(value, bytes):
            self._check(name, len(value), needed)
            pointer = ctypes.c_char_p(value)
            self.keep.append((value, pointer))
            return ctypes.cast(pointer, ctypes.c_void_p).value
        if isinstance(value, (ctypes.Structure, ctypes.Union, ctypes.Array, ctypes._SimpleCData)):
            self._check(name, ctypes.sizeof(value), needed)
            self.keep.append(value)
            return ctypes.addressof(value)
        view = memoryview(value)
        if not view.c_contiguous:
            self.fail(ValueError, '%s needs a contiguous buffer', name)
        self._check(name, view.nbytes, needed)
        if view.readonly:
            holder = (ctypes.c_char * view.nbytes).from_buffer_copy(view.tobytes())
        else:
            holder = (ctypes.c_char * view.nbytes).from_buffer(view.cast('B'))
        self.keep.append(holder)
        return ctypes.addressof(holder)

    def absent(self, parameter, needed):
        """The value for None where ``needed`` elements would be read."""
        if parameter.optional or needed == 0:
            return 0
        self.fail(ValueError, '%s may not be None', parameter.name)

    def length(self, parameter):
        """How many elements the parameter's length says are read or written, or None."""
        if not parameter.length:
            return None
        kind = parameter.length[0]
        if kind == 'fixed':
            return parameter.length[1]
        value = self.args[parameter.length[1]] if parameter.length[1] < len(self.args) else None
        if kind == 'member':
            if isinstance(value, (ctypes.Structure, ctypes.Union)):
                return getattr(value, parameter.length[2])
            return None
        return None if value is None else operator.index(value)

    def struct_pointer(self, parameter, value):
        if value is None:
            return self.absent(parameter, 1)
        if isinstance(value, int):
            return self.int_address(parameter.name, value)
        if parameter.base.startswith('S:VkBase'):
            accepted = (ctypes.Structure, ctypes.Union)
        else:
            accepted = structs.struct_class(parameter.base[2:])
        if isinstance(value, accepted):
            self.keep.append(value)
            return ctypes.addressof(value)
        if support.is_address(value):
            self.keep.append(value)
            return support.address(value)
        self.fail(TypeError, '%s needs a %s, not a %s', parameter.name, parameter.base[2:], type(value).__name__)

    def array(self, parameter, value):
        needed = self.length(parameter)
        if value is None:
            return self.absent(parameter, needed or 0)
        if isinstance(value, int):
            return self.int_address(parameter.name, value)
        base = parameter.base
        if base.startswith('S:'):
            return self._struct_array(parameter, value, needed)
        element = structs.ctype_for(base)
        if isinstance(value, (list, tuple)):
            if base.startswith(('H:', 'D:')):
                items = [self.handle(parameter.name, base, item) for item in value]
            else:
                items = [self.number(parameter.name, base, item) for item in value]
            return self._built(parameter, (element * len(items))(*items), len(items), needed)
        if support.is_address(value):
            self.keep.append(value)
            return support.address(value)
        try:
            view = memoryview(value)
        except TypeError:
            return self.array(parameter, list(value))
        size = ctypes.sizeof(element)
        floating = element in (ctypes.c_float, ctypes.c_double)
        if view.itemsize != size or (view.format[-1:] in ('f', 'd', 'e')) != floating:
            if view.itemsize == 1:
                return self._buffer(parameter, value, view, view.nbytes // size, needed)
            values = value.ravel().tolist() if hasattr(value, 'ravel') else view.tolist()
            return self.array(parameter, values)
        return self._buffer(parameter, value, view, view.nbytes // size, needed)

    def _buffer(self, parameter, value, view, have, needed):
        self._count(parameter, have, needed)
        return self.readable(parameter.name, value, 0)

    def _count(self, parameter, have, needed):
        if _configflags.ARRAY_SIZE_CHECKING and needed is not None and have < needed:
            self.fail(
                ValueError, '%s holds %d element%s and the call asks for %d',
                parameter.name, have, '' if have == 1 else 's', needed,
            )

    def _built(self, parameter, array, have, needed):
        self._count(parameter, have, needed)
        self.keep.append(array)
        return ctypes.addressof(array)

    def _struct_array(self, parameter, value, needed):
        base = parameter.base
        element = structs.struct_class(base[2:])
        if isinstance(value, element):
            self._count(parameter, 1, needed)
            self.keep.append(value)
            return ctypes.addressof(value)
        if isinstance(value, (list, tuple)):
            for item in value:
                if not isinstance(item, element):
                    self.fail(TypeError, '%s needs %s items, not %s', parameter.name, base[2:], type(item).__name__)
            self.keep.append(value)
            return self._built(parameter, (element * len(value))(*value), len(value), needed)
        if isinstance(value, ctypes.Array):
            if value._type_ is not element:
                self.fail(TypeError, '%s needs an array of %s', parameter.name, base[2:])
            return self._built(parameter, value, len(value), needed)
        if support.is_address(value):
            self.keep.append(value)
            return support.address(value)
        view = memoryview(value)
        return self._buffer(parameter, value, view, view.nbytes // ctypes.sizeof(element), needed)

    def input(self, parameter, value):
        op = parameter.op
        if op == 'value':
            return self.number(parameter.name, parameter.base, value)
        if op == 'handle':
            return self.handle(parameter.name, parameter.base, value)
        if op == 'struct':
            return self.struct_pointer(parameter, value)
        if op == 'array':
            return self.array(parameter, value)
        if op == 'bytes':
            needed = self.length(parameter) or 0
            if value is None:
                return self.absent(parameter, needed)
            return self.readable(parameter.name, value, needed)
        if op == 'string':
            if value is None:
                return self.absent(parameter, 1)
            if isinstance(value, str):
                value = value.encode('utf-8')
            if not isinstance(value, bytes):
                self.fail(TypeError, '%s needs str or bytes, not %s', parameter.name, type(value).__name__)
            return self.readable(parameter.name, value, 0)
        if op in ('strings', 'pointers'):
            needed = self.length(parameter)
            if value is None:
                return self.absent(parameter, needed or 0)
            if isinstance(value, int):
                return self.int_address(parameter.name, value)
            if not isinstance(value, ctypes.Array):
                value = list(value)
                self._count(parameter, len(value), needed)
                built = support.strings(value) if op == 'strings' else support.pointers(parameter.base, value)
                self.keep.append(value)
            else:
                built = value
                self._count(parameter, len(built), needed)
            self.keep.append(built)
            return ctypes.addressof(built)
        # 'address' and caller-managed outputs
        return self.writable(parameter.name, value, 0)


# -- outputs ------------------------------------------------------------------------------


class _Output:
    """Memory the driver writes, and the Python value read from it."""

    def __init__(self, address, read, handles=None):
        self.address = address
        self.read = read
        #: The dispatchable handles written, once the call has returned.
        self.handles = handles


def _wrapper(base):
    """Convert one element read back to the Python value for it."""
    if base.startswith(('H:', 'D:')):
        cls = structs.handle_class(base[2:])
        return lambda value: cls(value or 0)
    return lambda value: value or 0


def _output(call, parameter, given):
    """The :class:`_Output` for a trailing output ``parameter``, filling ``given`` where there is one."""
    op, base = parameter.op, parameter.base
    if op == 'out':
        element = structs.ctype_for(base)
        if given is not None:
            address = call.writable(parameter.name, given, ctypes.sizeof(element))
            return _Output(call.required_output(parameter.name, address), lambda: given)
        holder = element()
        call.keep.append(holder)
        wrap = _wrapper(base)
        written = (lambda: [holder.value]) if base.startswith('D:') else None
        return _Output(ctypes.addressof(holder), lambda: wrap(holder.value), written)
    if op == 'out_pointer':
        if given is not None:
            address = call.writable(parameter.name, given, ctypes.sizeof(ctypes.c_void_p))
            return _Output(call.required_output(parameter.name, address), lambda: given)
        holder = ctypes.c_void_p()
        call.keep.append(holder)
        return _Output(ctypes.addressof(holder), lambda: holder.value or 0)
    if op == 'out_struct':
        if given is not None:
            address = call.struct_pointer(parameter, given)
            return _Output(call.required_output(parameter.name, address), lambda: given)
        value = structs.new(base[2:])
        call.keep.append(value)
        return _Output(ctypes.addressof(value), lambda: value)
    needed = call.length(parameter) or 0
    if op == 'out_bytes':
        if given is not None:
            return _Output(call.writable(parameter.name, given, needed), lambda: given)
        holder = (ctypes.c_char * needed)()
        call.keep.append(holder)
        return _Output(ctypes.addressof(holder), lambda: holder.raw)
    return _array_output(call, parameter, needed, given)


def _read_elements(array, wrap):
    return [wrap(item) for item in array]


def _array_output(call, parameter, count, given):
    base = parameter.base
    element = structs.ctype_for(base)
    if given is not None:
        return _Output(call.writable(parameter.name, given, count * ctypes.sizeof(element)), lambda: given)
    if base.startswith('S:'):
        array = structs.new_array(base[2:], count)
        read = functools.partial(support.elements, array)
    else:
        array = (element * count)()
        read = functools.partial(_read_elements, array, _wrapper(base))
    call.keep.append(array)
    written = (lambda: list(array)) if base.startswith('D:') else None
    return _Output(ctypes.addressof(array), read, written)


# -- commands ---------------------------------------------------------------------------------


#: What the call does with a parameter, from its operation: the dispatch handle, a trailing output, memory
#: the caller manages for a count, or an input converted by :meth:`_Call.input`.
_DISPATCH, _OUTPUT, _MANAGED, _INPUT = range(4)
_OUTPUTS = frozenset(('out', 'out_pointer', 'out_struct', 'out_array', 'out_bytes'))
_MANAGED_OPS = frozenset(('count', 'items', 'blob'))


class _Parameter:
    __slots__ = ('name', 'op', 'base', 'stars', 'optional', 'length', 'kind', 'plain')

    def __init__(self, name, op, base, stars, optional, length):
        self.name, self.op, self.base = name, op, base
        self.stars, self.optional, self.length = stars, optional, length
        if op == 'dispatch':
            self.kind = _DISPATCH
        elif op in _OUTPUTS:
            self.kind = _OUTPUT
        elif op in _MANAGED_OPS:
            self.kind = _MANAGED
        else:
            self.kind = _INPUT
        #: For a number or handle most calls give as it is: ``(type, low, high)``, the type of such a value
        #: besides ``int`` and the range it may be in, so that the call can take it without conversion.
        self.plain: 'tuple[type, float, float] | None' = None
        if self.kind == _INPUT and not stars:
            if op == 'value':
                width, low, high = _numeric(base)
                if low is None:
                    self.plain = (float, float('-inf'), float('inf'))
                elif width != 'ptr':
                    self.plain = (int, low, high)
            elif op == 'handle':
                self.plain = (_wanted(base), 0, 1 << 64)


class Command:
    """A Vulkan command: call it with the arguments of its C declaration.

    Trailing outputs may be left out and are returned.  ``argNames`` lists the
    parameters, ``extension`` names what declares the command, and
    :meth:`available` asks whether a given instance or device provides it.
    """

    def __init__(self, name, record):
        (alias, result, parameters, required, registers, forgets, status, _gil,
         count, extension, signature) = record
        self.__name__ = self.__qualname__ = name
        self.__doc__ = signature
        self.alias = alias
        self.extension = extension
        self._result = result
        self._parameters = tuple(_Parameter(*parameter) for parameter in parameters)
        self._required = required
        self._registers = registers
        self._forgets = forgets
        self._status = status
        self._count = count
        self.argNames = tuple(parameter.name for parameter in self._parameters)
        self._prototype = None
        self._checked = result == 'E:VkResult:i32'
        self._void = result == 'void'

    def __repr__(self):
        return '<Vulkan command %s (ctypes)>' % self.__name__

    def _function_type(self):
        if self._prototype is None:
            arguments = []
            for parameter in self._parameters:
                if parameter.op == 'dispatch' or parameter.stars or parameter.op not in ('value', 'handle'):
                    if parameter.op == 'handle':
                        arguments.append(structs.ctype_for(parameter.base))
                    else:
                        arguments.append(ctypes.c_void_p)
                else:
                    arguments.append(structs.ctype_for(parameter.base))
            result = self._result
            if result == 'void':
                restype = None
            elif result.startswith('F:'):
                restype = ctypes.c_void_p
            else:
                restype = structs.ctype_for(result)
            self._prototype = _FUNCTYPE(restype, *arguments)
        return self._prototype

    def _table(self, handle):
        """The table the command is looked up in when dispatched on ``handle``."""
        if not self._parameters or self._parameters[0].op != 'dispatch':
            return _global, 0
        parameter = self._parameters[0]
        if isinstance(handle, VkHandle) and handle and isinstance(handle, _wanted(parameter.base)):
            # The handle of the type the command is dispatched on, which is what a caller gives.
            value = int(handle)
            table = _handles.get(value)
            if table is None:
                support.unregistered(self.__name__, value)
            return table, value
        if handle is None or (type(handle) is int and not handle):
            if parameter.optional:
                return _global, 0
        value = _Call(self, ()).handle(parameter.name, parameter.base, handle)
        if not value:
            if parameter.optional:
                return _global, 0
            raise ValueError('%s needs a %s, not a null handle' % (self.__name__, parameter.base[2:]))
        table = _handles.get(value)
        if table is None:
            support.unregistered(self.__name__, value)
        return table, value

    def address(self, handle=None):
        """The address of the command for the instance or device ``handle`` belongs to; 0 where it is not provided."""
        table = _global if handle is None else _handles.get(int(handle))
        if table is None:
            support.unregistered(self.__name__, int(handle))
        return table.get(self.__name__)

    def available(self, handle=None):
        """Whether the command can be called on ``handle``, or globally where it is None."""
        return bool(self.address(handle))

    def __call__(self, *args, **named):
        parameters = self._parameters
        if named:
            args = self._merge(args, named)
        given = len(args)
        if not self._required <= given <= len(parameters):
            if self._required == len(parameters):
                expected = '%d' % self._required
            else:
                expected = '%d to %d' % (self._required, len(parameters))
            raise TypeError('%s expects %s arguments, got %d' % (self.__name__, expected, given))
        table, dispatch = self._table(args[0] if args else None)
        if self._forgets and not dispatch:
            return None
        function = table.callables.get(self)
        if function is None:
            address = table.get(self.__name__)
            if not address:
                support.missing(self.__name__, self.extension)
            function = table.callables[self] = self._function_type()(address)
        call = _Call(self, args)
        if self._count >= 0 and (given <= self._count or args[self._count] is None):
            return self._enumerate(call, function, table, dispatch)
        values = [0] * len(parameters)
        outputs = []
        managed = self._count >= 0
        for index, parameter in enumerate(parameters):
            kind = parameter.kind
            if kind == _INPUT and index < given and not (managed and index > self._count):
                value = args[index]
                plain = parameter.plain
                if plain is not None:
                    found = type(value)
                    if (found is plain[0] or found is int) and plain[1] <= value < plain[2]:
                        values[index] = value if found is int or found is float else int(value)
                        continue
                values[index] = call.input(parameter, value)
                continue
            value = args[index] if index < given else None
            if kind == _DISPATCH:
                values[index] = dispatch
            elif kind == _OUTPUT and not (managed and index > self._count):
                output = _output(call, parameter, value)
                outputs.append(output)
                values[index] = output.address
            elif kind == _MANAGED or (managed and index > self._count):
                values[index] = call.writable(parameter.name, value, 0)
                if index == self._count:
                    # Written even when only counting; the array may be NULL.
                    call.required_output(parameter.name, values[index])
            elif index >= given:
                values[index] = 0
            else:
                values[index] = call.input(parameter, value)
        result = function(*values)
        if self._checked and result < 0:
            support.raise_result(result, self.__name__)
        if self._registers or self._forgets:
            self._after(table, dispatch, outputs)
        if self._void and not outputs:
            return None
        return self._returned(result, [output.read() for output in outputs])

    def _merge(self, args, named):
        merged = list(args)
        names = self.argNames
        for name in named:
            if name not in names:
                raise TypeError('%s has no argument %r' % (self.__name__, name))
            if names.index(name) < len(args):
                raise TypeError('%s got %r twice' % (self.__name__, name))
        last = max(names.index(name) for name in named)
        while len(merged) <= last:
            name = names[len(merged)]
            if name not in named and len(merged) < self._required:
                raise TypeError('%s is missing the argument %r' % (self.__name__, name))
            merged.append(named.get(name))
        return tuple(merged)

    def _check(self, result):
        if self._result == 'E:VkResult:i32' and result < 0:
            support.raise_result(result, self.__name__)

    def _after(self, table, dispatch, outputs):
        if self._registers:
            for output in outputs:
                if self._registers == 'groups':
                    for handle in support.group_handles(output.read()):
                        _register(handle, table)
                    continue
                if output.handles is None:
                    continue
                for handle in output.handles():
                    if not handle:
                        continue
                    if self._registers == 'instance':
                        _new_instance(handle)
                    elif self._registers == 'device':
                        _new_device(handle, table)
                    else:
                        _register(handle, table)
        if self._forgets:
            forget(dispatch)

    def _returned(self, result, values):
        if self._result == 'void':
            if not values:
                return None
        elif not values:
            if self._result.startswith(('H:', 'D:')):
                return _wrapper(self._result)(result)
            return result or 0
        if self._status:
            return (result, *values)
        if len(values) == 1:
            return values[0]
        return tuple(values)

    def _enumerate(self, call, function, table, dispatch):
        """Ask how many, then fetch them, again while the answer grows."""
        parameters = self._parameters
        values = [0] * len(parameters)
        singles = []
        for index, parameter in enumerate(parameters):
            value = call.args[index] if index < len(call.args) else None
            if parameter.op == 'dispatch':
                values[index] = dispatch
            elif index >= self._count:
                continue
            elif parameter.op in ('out', 'out_pointer', 'out_struct', 'out_array', 'out_bytes'):
                output = _output(call, parameter, value)
                singles.append(output)
                values[index] = output.address
            else:
                values[index] = call.input(parameter, value)
        count = structs.ctype_for(parameters[self._count].base)()
        values[self._count] = ctypes.addressof(count)
        items = list(range(self._count + 1, len(parameters)))
        while True:
            for index in items:
                values[index] = 0
            result = function(*values)
            self._check(result)
            total = count.value
            filled = []
            if total:
                for index in items:
                    parameter = parameters[index]
                    if parameter.op == 'blob':
                        holder = (ctypes.c_char * total)()
                        call.keep.append(holder)
                        filled.append(_Output(ctypes.addressof(holder), (lambda h: lambda: h.raw)(holder)))
                    else:
                        filled.append(_array_output(call, parameter, total, None))
                    values[index] = filled[-1].address
                result = function(*values)
                if self._result == 'E:VkResult:i32' and result == _VK_INCOMPLETE:
                    continue
                self._check(result)
            break
        total = count.value
        read = []
        for position, index in enumerate(items):
            if filled:
                read.append(filled[position].read()[:total])
            else:
                read.append(b'' if parameters[index].op == 'blob' else [])
        self._after(table, dispatch, filled)
        read = [output.read() for output in singles] + read
        if len(read) == 1:
            return read[0]
        return tuple(read)


_commands: dict[str, Command] = {}


def command(name):
    """The :class:`Command` called ``name``; KeyError where the registry declares none."""
    found = _commands.get(name)
    if found is None:
        found = _commands[name] = Command(name, tables.data()['commands'][name])
    return found
