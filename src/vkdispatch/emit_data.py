"""Write the tables both implementations read, ``OpenGL/raw/vk/_data/vk.dat``.

The layout is read by :mod:`OpenGL._vk.tables`, whose ``FORMAT`` this writes.
"""

import keyword
import marshal

from . import model

__all__ = ['FORMAT', 'build', 'dumps', 'module_name', 'signature']

FORMAT = 1


def module_name(block):
    """``(package, module)`` for a version or extension block."""
    if block.kind == 'version':
        return 'VERSION', 'VK_' + block.name[len('VK_VERSION_'):]
    if block.kind == 'video':
        return 'VIDEO', block.name
    _vk, vendor, rest = block.name.split('_', 2)
    if rest[0].isdigit() or keyword.iskeyword(rest):
        rest = '_' + rest
    return vendor, rest


def signature(plan):
    """The command's Python signature, with what it returns."""
    arguments = []
    for index, parameter in enumerate(plan.params):
        arguments.append(parameter.name + ('=None' if index >= plan.required else ''))
    returned = []
    for index, parameter in enumerate(plan.params):
        if index < plan.required and not (plan.count >= 0 and index > plan.count):
            continue
        kind = parameter.base.split(':')[1] if ':' in parameter.base else parameter.base
        if parameter.op in ('out', 'out_struct'):
            returned.append(kind)
        elif parameter.op == 'out_pointer':
            returned.append('int')
        elif parameter.op in ('out_array', 'items'):
            returned.append('list[%s]' % kind)
        elif parameter.op in ('out_bytes', 'blob'):
            returned.append('bytes')
    result = plan.result.split(':')[1] if ':' in plan.result else plan.result
    if plan.status or (not returned and result != 'void'):
        returned.insert(0, result)
    if not returned:
        answer = 'None'
    elif len(returned) == 1:
        answer = returned[0]
    else:
        answer = '(%s)' % ', '.join(returned)
    return '%s(%s) -> %s' % (plan.name, ', '.join(arguments), answer)


def _all_constants(registry):
    constants = dict(registry.constants)
    for values in registry.enums.values():
        constants.update(values)
    return constants


def _result_names(registry):
    names: dict[int, str] = {}
    for name, value in registry.enums['VkResult'].items():
        names.setdefault(value, name)
    return names


def _scalars(registry, referenced):
    scalars = {}
    for name, width in registry.enum_widths.items():
        scalars[name] = 'E:%s:%s' % (name, width)
    scalars.update(registry.scalar_typedefs)
    return scalars


def _modules(registry, types):
    """Each block's raw module name and what it declares."""
    shipped = types | set(registry.type_aliases)
    claimed: set[str] = set()
    modules = {}
    blocks = registry.versions + registry.extensions
    for block in blocks:
        constants = dict(block.constants)
        for name in block.types:
            enum = registry.resolve(name)
            enum = registry.bitmask_bits.get(enum, enum)
            for value in registry.base_enums.get(registry.resolve(enum), ()):
                constants[value] = registry.enums[registry.resolve(enum)][value]
        claimed.update(constants)
        package, module = module_name(block)
        modules['OpenGL.raw.vk.%s.%s' % (package, module)] = (
            block.name,
            block.kind,
            block.depends,
            block.platform,
            constants,
            tuple(dict.fromkeys(name for name in block.types if name in shipped)),
            tuple(dict.fromkeys(block.commands)),
        )
    # What no block names belongs to Vulkan 1.0, so every constant is in a module.
    first = 'OpenGL.raw.vk.VERSION.VK_1_0'
    entry = modules[first]
    constants = dict(entry[4])
    for name, value in _all_constants(registry).items():
        if name not in claimed:
            constants[name] = value
    modules[first] = entry[:4] + (constants,) + entry[5:]
    return modules


def _providers(registry):
    found: dict[str, list[str]] = {}
    for block in registry.versions + registry.extensions:
        for name in block.commands:
            found.setdefault(name, []).append(block.name)
    return {name: ' or '.join(dict.fromkeys(blocks)) for name, blocks in found.items()}


def build(registry):
    """The tables for ``registry``, as the plain data :mod:`marshal` writes."""
    plans = model.plans(registry)
    referenced = model.referenced_types(registry, plans)
    structs = {}
    stypes = {}
    for name in sorted(referenced & set(registry.structs)):
        struct = registry.structs[name]
        members = []
        for member in struct.members:
            if member.values:
                value = member.values.split(',')[0]
                stypes[value] = registry.enums['VkStructureType'][value]
            members.append(
                (member.name, member.base, member.stars, member.const, member.dims, member.bits,
                 member.lengths, member.values.split(',')[0])
            )
        structs[name] = (struct.union, tuple(members), struct.returned_only)
    handles = {name: registry.handles[name] for name in sorted(referenced & set(registry.handles))}
    funcpointers = {}
    for name in sorted(referenced & set(registry.funcpointers)):
        pointer = registry.funcpointers[name]
        funcpointers[name] = (
            (pointer.result.base, pointer.result.stars),
            tuple((member.base, member.stars) for member in pointer.params),
        )
    providers = _providers(registry)
    commands = {}
    for name, plan in plans.items():
        commands[name] = (
            plan.alias,
            plan.result,
            tuple(
                (p.name, p.op, p.base, p.stars, p.optional, p.length)
                for p in plan.params
            ),
            plan.required,
            plan.registers,
            plan.forgets,
            plan.status,
            plan.releases_gil,
            plan.count,
            providers[name],
            signature(plan),
        )
    known = set(structs) | set(handles) | set(funcpointers) | set(registry.enum_widths) | set(registry.scalar_typedefs)
    aliases = {
        name: target for name, target in sorted(registry.type_aliases.items())
        if registry.resolve(name) in known
    }
    modules = _modules(registry, known)
    versions = [
        'OpenGL.raw.vk.%s.%s' % module_name(block) for block in registry.versions
    ]
    return {
        'format': FORMAT,
        'header_version': registry.header_version,
        'result_names': _result_names(registry),
        'vendors': tuple(registry.vendors),
        'constants': _all_constants(registry),
        'aliases': aliases,
        'scalars': _scalars(registry, referenced),
        'handles': handles,
        'structs': structs,
        'stypes': stypes,
        'funcpointers': funcpointers,
        'commands': commands,
        'modules': modules,
        'versions': versions,
    }


def dumps(tables):
    """The bytes of ``vk.dat``.

    Version 2 of the marshal format writes no back references, so the same
    tables give the same bytes whatever the interpreter had interned.
    """
    return marshal.dumps(tables, 2)
