"""Write the generated half of ``OpenGL_accelerate.vkdispatch``.

For each command: a row of parameter descriptions, and a function making the
typed call through the pointer the runtime found.  The runtime,
``accelerate/src/c/vk/pyvk_runtime.c``, does the rest.  An alias shares the
rows and the function of the command it names.
"""

from . import model

__all__ = ['render', 'MAX_PARAMS']

#: ``PYVK_MAX_PARAMS`` in ``pyvk.h``.
MAX_PARAMS = 32

_OPS = {name: 'PYVK_OP_%s' % name.upper() for name in model.OPERATIONS}

#: token -> (runtime type, C type of the thunk's argument, PyVkValue member)
_NUMBERS = {
    'i8': ('I8', 'int8_t', 'i8'),
    'u8': ('U8', 'uint8_t', 'u8'),
    'i16': ('I16', 'int16_t', 'i16'),
    'u16': ('U16', 'uint16_t', 'u16'),
    'i32': ('I32', 'int32_t', 'i32'),
    'u32': ('U32', 'uint32_t', 'u32'),
    'i64': ('I64', 'int64_t', 'i64'),
    'u64': ('U64', 'uint64_t', 'u64'),
    'f32': ('F32', 'float', 'f32'),
    'f64': ('F64', 'double', 'f64'),
    'size': ('SIZE', 'size_t', 'size'),
    'int': ('INT', 'int', 'int_'),
    'ulong': ('ULONG', 'unsigned long', 'ulong_'),
    'ptr': ('PTR', 'void *', 'ptr'),
}

_REGISTERS = {'': 'NONE', 'instance': 'INSTANCE', 'device': 'DEVICE', 'child': 'CHILD', 'groups': 'GROUPS'}


def _type(base):
    """``(runtime type, type name or None)`` for a token."""
    kind, _, rest = base.partition(':')
    if kind == 'E':
        return _NUMBERS[rest.split(':')[1]][0], None
    if kind == 'H':
        return 'HANDLE', rest
    if kind == 'D':
        return 'DHANDLE', rest
    if kind == 'S':
        return 'STRUCT', rest
    if kind == 'F':
        return 'PTR', None
    if kind == 'O' or base == 'wchar':
        return 'OPAQUE', None
    if base == 'void':
        return 'VOID', None
    if base == 'char':
        return 'CHAR', None
    return _NUMBERS[base][0], None


def _argument(index, parameter):
    """``(C type, expression)`` of one argument of the typed call."""
    if parameter.op in ('value', 'handle') and not parameter.stars:
        kind, _, rest = parameter.base.partition(':')
        if kind == 'H':
            return 'uint64_t', 'v[%d].u64' % index
        if kind in ('D', 'F'):
            return 'void *', 'v[%d].ptr' % index
        _runtime, ctype, member = _NUMBERS[rest.split(':')[1] if kind == 'E' else parameter.base]
        return ctype, 'v[%d].%s' % (index, member)
    return 'void *', 'v[%d].ptr' % index


def _result(token):
    """``(C type, PyVkValue member)`` of a command's return."""
    kind, _, rest = token.partition(':')
    if token == 'void':
        return 'void', None
    if kind == 'F':
        return 'void *', 'ptr'
    if kind == 'H':
        return 'uint64_t', 'u64'
    _runtime, ctype, member = _NUMBERS[rest.split(':')[1] if kind == 'E' else token]
    return ctype, member


def _thunk(plan):
    arguments = [_argument(index, parameter) for index, parameter in enumerate(plan.params)]
    types = ', '.join(ctype for ctype, _expression in arguments) or 'void'
    values = ', '.join(expression for _ctype, expression in arguments)
    result, member = _result(plan.result)
    call = '((%s (PYVK_API *)(%s))function)(%s);' % (result, types, values)
    if member:
        call = 'result->%s = %s' % (member, call)
    unused = ''
    if not arguments:
        unused += '    (void)v;\n'
    if not member:
        unused += '    (void)result;\n'
    return (
        'static void pyvk_call_%s(void *function, const PyVkValue *v, PyVkValue *result)\n'
        '{\n%s    %s\n}\n' % (plan.name, unused, call)
    )


def _string(text):
    return '"%s"' % text.replace('\\', '\\\\').replace('"', '\\"') if text is not None else 'NULL'


def render(plans, tables, header):
    """The source of ``pyvk_commands.c`` for the ``plans`` and the shipped ``tables``."""
    type_names: list[str] = []
    indices = {}

    def type_index(name):
        if name is None:
            return -1
        if name not in indices:
            indices[name] = len(type_names)
            type_names.append(name)
        return indices[name]

    out = [header, '#include "pyvk.h"', '']
    rows = []
    for name in sorted(plans):
        plan = plans[name]
        if len(plan.params) > MAX_PARAMS:
            raise ValueError('%s takes %d parameters; raise PYVK_MAX_PARAMS' % (name, len(plan.params)))
    for name in sorted(plans):
        plan = plans[name]
        if plan.alias:
            continue
        lines = []
        for parameter in plan.params:
            runtime, type_name = _type(parameter.base)
            kind, argument, fixed, member = 'NONE', 0, 0, None
            if parameter.length:
                kind = parameter.length[0].upper()
                if kind == 'FIXED':
                    fixed = parameter.length[1]
                else:
                    argument = parameter.length[1]
                    if kind == 'MEMBER':
                        member = parameter.length[2]
            if parameter.op == 'pointers':
                member = parameter.base
            lines.append(
                '    {%s, %s, PYVK_T_%s, %d, PYVK_LEN_%s, %d, %du, %s, %d},'
                % (
                    _string(parameter.name), _OPS[parameter.op], runtime, int(parameter.optional),
                    kind, argument, fixed, _string(member), type_index(type_name),
                )
            )
        if lines:
            out.append('static const PyVkParam pyvk_params_%s[] = {' % name)
            out.extend(lines)
            out.append('};')
        out.append(_thunk(plan))
    for name in sorted(plans):
        plan = plans[name]
        canonical = plan.alias or name
        record = tables['commands'][name]
        if plan.result == 'void':
            result, result_index = 'VOID', -1
        elif plan.result == 'E:VkResult:i32':
            result, result_index = 'I32', -2
        else:
            result, type_name = _type(plan.result)
            result_index = type_index(type_name)
        flags = []
        if plan.releases_gil:
            flags.append('PYVK_F_RELEASE_GIL')
        if plan.status:
            flags.append('PYVK_F_STATUS')
        if plan.forgets:
            flags.append('PYVK_F_FORGETS')
        rows.append(
            '    {%s, %s,\n     %s, %s, %s, %d, %d, PYVK_T_%s, %s, PYVK_REG_%s, %d, %d, pyvk_call_%s},'
            % (
                _string(name), _string(record[10]), _string(record[9]), _string(plan.alias),
                'pyvk_params_%s' % canonical if plan.params else 'NULL',
                len(plan.params), plan.required, result, ' | '.join(flags) or '0',
                _REGISTERS[plan.registers], plan.count, result_index, canonical,
            )
        )
    out.append('const PyVkCommand pyvk_commands[] = {')
    out.extend(rows)
    out.append('};')
    out.append('const int pyvk_command_count = %d;' % len(rows))
    out.append('')
    out.append('const char *const pyvk_type_names[] = {')
    out.extend('    %s,' % _string(name) for name in type_names)
    out.append('};')
    out.append('const int pyvk_type_count = %d;' % len(type_names))
    out.append('')
    return '\n'.join(out)
