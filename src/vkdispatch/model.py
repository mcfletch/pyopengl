"""What each Vulkan command takes and returns in Python.

:func:`plan` reduces a registry :class:`~vkdispatch.registry.Command` to one
:class:`Plan`: how each argument is converted, which arguments a caller may
leave out, and what comes back.  The C emitter and the shipped data tables
both read the plan, so the C implementation and the ctypes one follow the same
description.

The Python signature keeps the C parameter order and names.  On top of it:

* trailing outputs may be omitted, and are then allocated and returned;
* an output count followed by its array is filled by calling twice, and
  returned as a list (or ``bytes``);
* ``pAllocator`` may be omitted where nothing but outputs follows it.

Passing every C argument remains valid.
"""

import dataclasses
import re

__all__ = ['Parameter', 'Plan', 'plan', 'OPERATIONS', 'RELEASES_GIL', 'STATUS_CODES']

#: The conversions an argument can take, in the order the C numbers them.
OPERATIONS = (
    'dispatch',  # the handle the command is dispatched on
    'value',  # a number, enum, flags or platform scalar
    'handle',  # a handle passed by value
    'struct',  # a pointer to one input structure
    'array',  # a pointer to input elements
    'bytes',  # a pointer to input bytes
    'string',  # a null-terminated string
    'strings',  # an array of strings
    'pointers',  # an array of pointers to arrays
    'address',  # a pointer the caller manages, passed through
    'out',  # one number or handle written by the driver
    'out_pointer',  # one address written by the driver
    'out_struct',  # one structure written by the driver
    'out_array',  # an array written by the driver, sized by another argument
    'out_bytes',  # bytes written by the driver, sized by another argument
    'count',  # the count of an enumeration
    'items',  # an array an enumeration fills
    'blob',  # bytes an enumeration fills
)

#: Success codes that say the outputs need a look, so the result is returned
#: beside them.
STATUS_CODES = ('VK_NOT_READY', 'VK_TIMEOUT', 'VK_SUBOPTIMAL_KHR', 'VK_INCOMPATIBLE_SHADER_BINARY_EXT')

_OUTPUTS = ('out', 'out_pointer', 'out_struct', 'out_array', 'out_bytes', 'count', 'items', 'blob')


@dataclasses.dataclass(frozen=True)
class Parameter:
    name: str
    op: str
    base: str
    stars: int = 0
    const: bool = False
    optional: bool = False
    #: ``()``, ``('arg', index)``, ``('member', index, name)`` or ``('fixed', n)``
    length: tuple = ()


@dataclasses.dataclass(frozen=True)
class Plan:
    name: str
    alias: str
    result: str
    params: tuple
    required: int
    success: tuple
    #: ``''``, ``'instance'``, ``'device'``, ``'child'`` or ``'groups'``: what to
    #: do with the dispatchable handles the command returns.
    registers: str = ''
    #: Whether the command destroys the instance or device it is dispatched on.
    forgets: bool = False
    status: bool = False
    #: Whether other threads may run while the driver has the call.
    releases_gil: bool = True
    #: The index of the count of an enumeration, or -1.
    count: int = -1

    @property
    def level(self):
        """``global``, ``instance`` or ``device``: what the command is looked up on."""
        if not self.params or self.params[0].op != 'dispatch':
            return 'global'
        if self.params[0].base in ('D:VkInstance', 'D:VkPhysicalDevice'):
            return 'instance'
        return 'device'


def RELEASES_GIL(name):
    """Whether ``name`` releases the GIL while the driver runs.

    Command-buffer recording does not block and is the per-frame path, so it
    keeps the GIL.  Everything else may wait on the device, compile, or call
    back from another thread.
    """
    return not name.startswith('vkCmd')


def _scalar(base):
    return not base.startswith(('S:', 'D:', 'H:', 'O:')) and base not in ('void', 'char')


def _length(member, params):
    """The checkable length of ``member``, from its first ``len`` entry."""
    if member.dims:
        total = 1
        for size in member.dims:
            total *= size
        return ('fixed', total)
    if not member.lengths:
        return ()
    text = member.lengths[0]
    names = [parameter.name for parameter in params]
    if text in names:
        return ('arg', names.index(text))
    match = re.fullmatch(r'(\w+)->(\w+)', text)
    if match and match.group(1) in names:
        return ('member', names.index(match.group(1)), match.group(2))
    return ()


def _is_output_candidate(member):
    if member.const or member.stars == 0 or member.dims:
        return False
    if member.base.startswith('O:') and member.stars == 1:
        return False
    if member.base == 'char':
        return False
    if member.base == 'void' and member.stars == 1 and not member.lengths:
        return False
    if member.base.startswith('S:VkBase'):
        # An output typed as the base structure is whatever the caller made it.
        return False
    return True


def _input(member, params):
    """The operation and length of a parameter the caller supplies."""
    base, stars = member.base, member.stars
    length = _length(member, params)
    if member.dims:
        return 'array', length
    if stars == 0:
        if base.startswith(('H:', 'D:')):
            return 'handle', ()
        if base.startswith(('S:', 'O:')) or base == 'void':
            raise ValueError('%s: %s passed by value' % (member.name, base))
        return 'value', ()
    if not member.const:
        if base.startswith('S:VkBase'):
            return 'struct', ()
        return ('opaque' if base.startswith('O:') else 'address'), ()
    if stars == 1:
        if base.startswith('O:'):
            return 'address', ()
        if base == 'void':
            return 'bytes', length
        if base == 'char':
            return 'string', ()
        if base.startswith('S:') and not member.lengths:
            return 'struct', ()
        if base.startswith('S:VkBase'):
            return 'struct', ()
        return 'array', length
    if stars == 2:
        if base == 'char':
            return 'strings', length
        if base.startswith('S:') or base == 'void' or _scalar(base):
            return 'pointers', length
    return 'address', ()


def _outputs(params, first):
    """The operations of the trailing outputs ``params[first:]``, or None.

    None where the run mixes shapes that cannot be filled for the caller, in
    which case every one of them is passed through.
    """
    count = -1
    for index in range(first, len(params)):
        member = params[index]
        if (
            member.base in ('u32', 'size')
            and member.stars == 1
            and member.optional == ('false', 'true')
            and any(later.lengths[:1] == (member.name,) for later in params[index + 1:])
        ):
            count = index
            break
    result: list[tuple[str, tuple]] = []
    for index in range(first, len(params)):
        member = params[index]
        length = _length(member, params)
        if count >= 0 and index >= count:
            if index == count:
                result.append(('count', ()))
                continue
            if member.lengths[:1] != (params[count].name,):
                return None, -1
            result.append(('blob' if member.base == 'void' else 'items', ('arg', count)))
            continue
        if member.stars == 2:
            result.append(('out_pointer', ()))
        elif member.base == 'void':
            if not length or length[0] != 'arg' or params[length[1]].stars:
                return None, -1
            result.append(('out_bytes', length))
        elif length and length[0] in ('arg', 'member'):
            source = params[length[1]]
            if length[0] == 'arg' and source.stars:
                return None, -1
            result.append(('out_array', length))
        elif member.lengths:
            return None, -1
        elif member.base.startswith('S:'):
            result.append(('out_struct', ()))
        else:
            result.append(('out', ()))
    return result, count


def plan(command, registry):
    """The :class:`Plan` of ``command``."""
    params = command.params
    first_output = len(params)
    while first_output and _is_output_candidate(params[first_output - 1]):
        first_output -= 1
    outputs, count = ([], -1)
    if first_output < len(params):
        outputs, count = _outputs(params, first_output)
        if outputs is None:
            outputs, count, first_output = [], -1, len(params)

    planned = []
    for index, member in enumerate(params):
        if index == 0 and member.stars == 0 and member.base.startswith('D:'):
            planned.append(Parameter(member.name, 'dispatch', member.base, optional=member.is_optional))
            continue
        if index >= first_output:
            op, length = outputs[index - first_output]
        else:
            op, length = _input(member, params)
        if op == 'opaque':
            op = 'address'
        planned.append(
            Parameter(
                member.name, op, member.base, member.stars, member.const,
                member.is_optional, length,
            )
        )

    required = first_output
    if required and params[required - 1].base == 'S:VkAllocationCallbacks':
        required -= 1

    produced = [p for p in planned[first_output:]]
    status = (
        command.result == 'E:VkResult:i32'
        and bool(produced)
        and count < 0
        and any(code in STATUS_CODES for code in command.success)
    )
    canonical = command.alias or command.name
    registers = ''
    if canonical == 'vkCreateInstance':
        registers = 'instance'
    elif canonical == 'vkCreateDevice':
        registers = 'device'
    elif canonical in ('vkEnumeratePhysicalDeviceGroups', 'vkEnumeratePhysicalDeviceGroupsKHR'):
        registers = 'groups'
    elif any(p.base.startswith('D:') for p in produced):
        registers = 'child'
    values = registry.enums['VkResult']
    return Plan(
        command.name,
        command.alias,
        command.result,
        tuple(planned),
        required,
        tuple(values[code] for code in command.success),
        registers,
        canonical in ('vkDestroyInstance', 'vkDestroyDevice'),
        status,
        RELEASES_GIL(command.name),
        count,
    )


def plans(registry):
    """The plan of every command a version or an extension requires, by name."""
    required = set()
    for block in registry.versions + registry.extensions:
        required.update(block.commands)
    return {
        name: plan(registry.commands[name], registry)
        for name in sorted(required)
    }


def referenced_types(registry, commands):
    """Every structure, handle and function pointer the blocks or commands reach."""
    pending = []
    for block in registry.versions + registry.extensions:
        pending.extend(block.types)
    for name in commands:
        command = registry.commands[name]
        pending.extend(_names(member.base for member in command.params))
        pending.extend(_names([command.result]))
    seen = set()
    while pending:
        name = registry.resolve(pending.pop())
        if name in seen:
            continue
        seen.add(name)
        if name in registry.structs:
            pending.extend(_names(member.base for member in registry.structs[name].members))
        elif name in registry.funcpointers:
            pointer = registry.funcpointers[name]
            pending.extend(_names([pointer.result.base] + [m.base for m in pointer.params]))
    return seen


def _names(tokens):
    for token in tokens:
        if ':' in token:
            yield token.split(':')[1]
