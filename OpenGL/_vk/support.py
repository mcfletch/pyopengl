"""The conversions and failures both implementations of the Vulkan commands share.

The C implementation converts numbers, handles, structures, buffers and lists
of them itself, and calls these for the rest.  The ctypes implementation calls
them for the same cases, so an argument means the same under either.
"""

import ctypes
from typing import Any, NoReturn

from _ctypes import CFuncPtr

from OpenGL import error
from OpenGL._vk import loader, structs
from OpenGL.raw.vk import _errors

__all__ = [
    'struct_class', 'handle_class', 'new_struct', 'new_array', 'elements', 'strings',
    'pointers', 'address', 'is_address', 'loader_address', 'raise_result', 'missing',
    'unregistered', 'group_handles',
]

struct_class = structs.struct_class
handle_class = structs.handle_class
new_struct = structs.new
new_array = structs.new_array
raise_result = _errors.raise_result
loader_address = loader.get_instance_proc_address

_CArgObject: Any = type(ctypes.byref(ctypes.c_int()))


def elements(array):
    """The structures of a ctypes array, as a list of views of it."""
    return [array[index] for index in range(len(array))]


def is_address(value):
    """Whether ``value`` is a ctypes object that stands for an address rather than its own memory."""
    return isinstance(value, (ctypes.c_void_p, ctypes.c_char_p, ctypes._Pointer, CFuncPtr, _CArgObject))


def address(value):
    """The address a ctypes pointer, ``c_void_p`` or ``byref`` stands for."""
    if isinstance(value, _CArgObject):
        return ctypes.addressof(value._obj)
    if isinstance(value, (ctypes.c_void_p, ctypes.c_char_p, ctypes._Pointer, CFuncPtr)):
        return ctypes.cast(value, ctypes.c_void_p).value or 0
    raise TypeError('%s is not a ctypes pointer' % type(value).__name__)


def strings(values):
    """A ``char **`` array of ``str`` or ``bytes``."""
    encoded = [value.encode('utf-8') if isinstance(value, str) else value for value in values]
    return (ctypes.c_char_p * len(encoded))(*encoded)


def pointers(base, values):
    """A ``T * const *`` array: one pointer per entry of ``values``, each to ``base`` elements.

    An entry is a structure, a list of structures or numbers, a buffer, an
    address, or None.
    """
    if not isinstance(values, (list, tuple)):
        raise TypeError('a pointer array needs a list or tuple, not %s' % type(values).__name__)
    element = None if base == 'void' else structs.ctype_for(base)
    array: Any = (ctypes.c_void_p * len(values))()
    keep = []
    for index, value in enumerate(values):
        if value is None:
            continue
        if isinstance(value, int):
            array[index] = structs.int_address(value)
        elif is_address(value):
            keep.append(value)
            array[index] = address(value)
        elif element is not None and isinstance(value, element):
            keep.append(value)
            array[index] = ctypes.addressof(value)
        elif isinstance(value, (list, tuple)):
            if element is None:
                raise TypeError('an entry of untyped pointers cannot be a list')
            built = (element * len(value))(*value)
            keep.append((value, built))
            array[index] = ctypes.addressof(built)
        else:
            holder = structs.void_pointer(value)
            keep.append((value, holder))
            array[index] = holder.value if isinstance(holder, ctypes.c_void_p) else holder
    array._vk_keep = keep
    return array


def missing(command, extension):
    """Raise for a command the instance or device does not provide."""
    raise error.NullFunctionError(
        'Attempt to call an unavailable Vulkan command %s: it is part of %s, which the '
        'instance or device must be created with' % (command, extension)
    )


def unregistered(command, handle) -> NoReturn:
    """Raise for a dispatchable handle nothing has told the library about."""
    raise ValueError(
        '%s: the handle 0x%x was not made through OpenGL.vk; register a handle from '
        'another library with OpenGL.vk.adopt()' % (command, handle)
    )


def group_handles(groups):
    """The physical devices named by the ``VkPhysicalDeviceGroupProperties`` in ``groups``."""
    found = []
    for group in groups:
        found.extend(group.physicalDevices[: group.physicalDeviceCount])
    return found
