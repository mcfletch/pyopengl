"""The ``.pyi`` stubs of ``OpenGL.vk``, held to the tables the commands run from.

A stub is read by a type checker and nothing else, so what keeps it true is a
test that reads it too.  No driver is needed.  The stubs are checked three ways:
that they name exactly what the tables declare, that a type checker accepts a
program written against them and infers the types it should, and that it
refuses the calls that are wrong.
"""

import ast
import importlib
import inspect
import os
import re

import pytest

import OpenGL
from OpenGL._vk import tables

PACKAGE = os.path.dirname(os.path.abspath(OpenGL.__file__))
ROOT = os.path.dirname(PACKAGE)
SAMPLES = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'data', 'vk', 'typing')


def _stub(relative):
    path = os.path.join(PACKAGE, *relative.split('/'))
    if not os.path.exists(path):
        pytest.fail('%s is not generated' % relative)
    with open(path, encoding='utf-8') as handle:
        return ast.parse(handle.read(), relative)


@pytest.fixture(scope='module')
def api_stub():
    return _stub('vk/__init__.pyi')


@pytest.fixture(scope='module')
def type_stub():
    return _stub('raw/vk/_types.pyi')


def _functions(tree):
    return {node.name: node for node in tree.body if isinstance(node, ast.FunctionDef)}


def _classes(tree):
    return {node.name: node for node in tree.body if isinstance(node, ast.ClassDef)}


def _annotated(tree):
    return {
        node.target.id: node for node in tree.body
        if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
    }


def _calls(tree):
    """``{command: its __call__}``: each command is an object of a class of its own."""
    found = {}
    for name, node in _classes(tree).items():
        calls = _functions(node)
        if name.startswith('_vk') and '__call__' in calls:
            found[name[1:]] = calls['__call__']
    return found


def _parameters(function):
    return [argument.arg for argument in function.args.args if argument.arg != 'self']


def _rename(name):
    """A parameter or member name as the stub spells it: a keyword gets an underscore."""
    import keyword

    return name + '_' if keyword.iskeyword(name) else name


class TestCommands:
    def test_every_command_is_an_object_that_can_be_called(self, api_stub):
        commands = set(tables.data()['commands'])
        assert commands <= set(_calls(api_stub))
        assert commands <= set(_annotated(api_stub))

    def test_a_command_says_whether_it_is_available_and_where_it_is(self, api_stub):
        base = _functions(_classes(api_stub)['_Command'])
        assert set(base) == {'address', 'available'}
        assert ast.unparse(base['available'].returns) == 'bool'
        assert ast.unparse(_annotated(api_stub)['vkCreateBuffer'].annotation) == '_vkCreateBuffer'

    def test_each_function_takes_the_parameters_of_its_command(self, api_stub):
        functions = _calls(api_stub)
        wrong = []
        for name, entry in tables.data()['commands'].items():
            expected = [_rename(parameter[0]) for parameter in entry[2]]
            if _parameters(functions[name]) != expected:
                wrong.append(name)
        assert not wrong, wrong[:10]

    def test_only_the_arguments_a_caller_may_leave_out_have_defaults(self, api_stub):
        functions = _calls(api_stub)
        wrong = []
        for name, entry in tables.data()['commands'].items():
            arguments = functions[name].args
            defaulted = len(arguments.defaults)
            if defaulted != len(entry[2]) - entry[3]:
                wrong.append(name)
        assert not wrong, wrong[:10]

    def test_a_command_the_loader_returns_a_handle_from_says_so(self, api_stub):
        function = _calls(api_stub)['vkCreateBuffer']
        assert ast.unparse(function.returns) == 'VkBuffer'

    def test_a_command_that_fills_an_array_returns_a_list(self, api_stub):
        function = _calls(api_stub)['vkEnumeratePhysicalDevices']
        assert ast.unparse(function.returns) == 'list[VkPhysicalDevice]'


class TestConstants:
    def test_every_constant_is_declared(self, api_stub):
        assert set(tables.data()['constants']) <= set(_annotated(api_stub))

    def test_an_integer_constant_is_a_vkconstant_and_a_string_a_str(self, api_stub):
        declared = _annotated(api_stub)
        assert ast.unparse(declared['VK_SUCCESS'].annotation) == 'VkConstant'
        assert ast.unparse(declared['VK_KHR_SWAPCHAIN_EXTENSION_NAME'].annotation) == 'str'


class TestTypes:
    def test_every_structure_and_union_is_a_class(self, type_stub):
        assert set(tables.data()['structs']) <= set(_classes(type_stub))

    def test_each_structure_declares_its_members_and_takes_them_in_order(self, type_stub):
        classes = _classes(type_stub)
        wrong = []
        for name, (_union, members, _returned) in tables.data()['structs'].items():
            expected = [_rename(member[0]) for member in members]
            constructor = _functions(classes[name])['__init__']
            declared = [
                node.target.id for node in classes[name].body
                if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
            ]
            if _parameters(constructor) != expected or declared != expected:
                wrong.append(name)
        assert not wrong, wrong[:10]

    def test_a_union_is_a_ctypes_union(self, type_stub):
        classes = _classes(type_stub)
        assert ast.unparse(classes['VkClearColorValue'].bases[0]) == 'ctypes.Union'
        assert ast.unparse(classes['VkBufferCreateInfo'].bases[0]) == 'ctypes.Structure'

    def test_every_handle_is_a_class_of_its_own(self, type_stub):
        classes = _classes(type_stub)
        for name in tables.data()['handles']:
            assert ast.unparse(classes[name].bases[0]) == 'VkHandle'

    def test_every_scalar_and_alias_is_named(self, type_stub):
        names = set(_annotated(type_stub))
        for node in type_stub.body:
            if isinstance(node, ast.Assign):
                names.update(target.id for target in node.targets if isinstance(target, ast.Name))
        data = tables.data()
        assert set(data['scalars']) | set(data['aliases']) <= names


class TestNamespace:
    def test_the_class_has_every_name_of_the_module(self):
        from OpenGL import vk

        tree = _stub('_vk/namespace.pyi')
        declared = {
            node.target.id for node in _classes(tree)['Namespace'].body
            if isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name)
        }
        names = {name for name in dir(vk) if not name.startswith('_') and not inspect.ismodule(getattr(vk, name))}
        missing = names - declared
        assert not missing, sorted(missing)[:10]


class TestErrors:
    def test_each_error_result_has_a_class(self):
        classes = _classes(_stub('raw/vk/_errors.pyi'))
        errors = [name for name in classes if name != 'VkError']
        assert 'VkErrorDeviceLost' in errors and 'VkErrorOutOfDateKHR' in errors
        for name in errors:
            assert ast.unparse(classes[name].bases[0]) == 'VkError'

    def test_the_classes_are_those_the_runtime_makes(self):
        from OpenGL.raw.vk import _errors

        classes = set(_classes(_stub('raw/vk/_errors.pyi')))
        made = {
            _errors.error_class(code).__name__
            for code, result in tables.data()['result_names'].items()
            if result.startswith('VK_ERROR_')
        }
        assert made <= classes


class TestModules:
    def test_each_version_and_extension_module_has_a_stub_naming_what_it_exports(self):
        data = tables.data()
        wrong = []
        for raw in data['modules']:
            relative = raw.replace('OpenGL.raw.vk.', 'vk/').replace('.', '/') + '.pyi'
            tree = _stub(relative)
            declared = {
                alias.asname
                for node in tree.body if isinstance(node, ast.ImportFrom)
                for alias in node.names
            }
            module = importlib.import_module(raw.replace('OpenGL.raw.vk.', 'OpenGL.vk.'))
            exported = set(module.__all__) - set(_functions(tree))
            if declared != exported:
                wrong.append(raw)
        assert not wrong, wrong[:10]

    def test_each_module_stub_says_whether_the_extension_is_available(self):
        tree = _stub('vk/KHR/swapchain.pyi')
        function = _functions(tree)['vkInitSwapchainKHR']
        assert ast.unparse(function.returns) == 'bool'


def _check(name):
    """The type checker's errors for one sample, as ``(line, code)``, and its notes."""
    api = pytest.importorskip('mypy.api', reason='mypy is not installed')
    path = os.path.join(SAMPLES, name)
    environment = dict(os.environ)
    os.environ['MYPYPATH'] = ROOT
    try:
        output, errors, _status = api.run([
            '--config-file=', '--python-version=3.12', '--follow-imports=silent', '--no-incremental',
            '--show-error-codes', '--no-error-summary', path,
        ])
    finally:
        os.environ.clear()
        os.environ.update(environment)
    assert not errors, errors
    found = []
    for line in output.splitlines():
        match = re.match(r'.*?:(\d+): error: .*\[([a-z-]+)\]$', line)
        if match:
            found.append((int(match.group(1)), match.group(2)))
    return found, output


class TestTypeChecker:
    def test_a_program_written_against_the_stubs_checks_clean(self):
        found, output = _check('usage.py')
        assert not found, output

    def test_the_calls_that_are_wrong_are_refused_and_nothing_else_is(self):
        with open(os.path.join(SAMPLES, 'misuse.py'), encoding='utf-8') as handle:
            marked = [
                (number, re.search(r'# error: \[([a-z-]+)\]', line))
                for number, line in enumerate(handle, 1)
                if '# error:' in line
            ]
        assert all(match for _, match in marked)
        expected = [(number, match.group(1)) for number, match in marked if match]
        found, output = _check('misuse.py')
        assert sorted(found) == expected, output
