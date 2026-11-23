#! /usr/bin/env python3
"""The stub of an API namespace names what the namespace holds.

``OpenGL.GLES3`` is built from three registry features that sit under two
APIs: ES 3.0 and 3.1 are the ``gles3`` API's commands, and ES 2.0 and ES 3.2
are ``gles2``'s, which the namespace imports.  The stub carries the same
imports, so a checker finds ``glClear``, ``glEnablei`` and ``GL_GEOMETRY_SHADER``
through ``OpenGL.GLES3`` as it finds them at run time.

The names a stub cannot give are the ones the raw ``_types`` table declares,
which no stub describes, and the ``glInit...`` availability checks the friendly
modules define.  The stub's ``__getattr__`` answers ``Any`` for those.
"""

import ast
import importlib
import os

import paths
import pytest

from cdispatch import emit_pyi

PACKAGE = paths.PACKAGE

#: APIs whose namespace is the registry's commands and nothing imported from another API.
OWN_NAMESPACE = ['GLES1', 'GLES2']


def stub_names(module, seen=None):
    """The names ``module``'s stub declares, following its ``import *`` lines."""
    seen = set() if seen is None else seen
    if module in seen:
        return set()
    seen.add(module)
    base = os.path.join(PACKAGE, *module.split('.')[1:])
    for candidate in (base + '.pyi', os.path.join(base, '__init__.pyi')):
        if os.path.exists(candidate):
            break
    else:
        return set()
    with open(candidate, encoding='utf-8') as handle:
        tree = ast.parse(handle.read())
    found = set()
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            found.add(node.name)
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            found.add(node.target.id)
        elif isinstance(node, ast.ImportFrom) and any(a.name == '*' for a in node.names):
            found |= stub_names(node.module, seen)
    return found


def runtime_names(api):
    namespace = importlib.import_module('OpenGL.%s' % (api,))
    return {name for name in vars(namespace) if name.startswith(('gl', 'GL_'))}


def left_to_getattr(api, names):
    """Of ``names``, those a stub is allowed to leave to ``__getattr__``."""
    types = importlib.import_module('OpenGL.raw.%s._types' % (api,))
    return {name for name in names if name.startswith('glInit') or hasattr(types, name)}


@pytest.mark.parametrize('api', ['GLES1', 'GLES2', 'GLES3'])
def test_the_stub_names_what_the_namespace_holds(api):
    missing = runtime_names(api) - stub_names('OpenGL.%s' % (api,))
    assert missing == left_to_getattr(api, missing)


@pytest.mark.parametrize('name', [
    'glClear',
    'glEnablei',
    'glTexBuffer',
    'glDebugMessageControl',
    'GL_GEOMETRY_SHADER',
    'GL_COLOR_BUFFER_BIT',
    'glDispatchCompute',
])
def test_an_es_3_program_finds_each_version_through_the_es_3_stub(name):
    assert name in stub_names('OpenGL.GLES3')


def test_the_stub_repeats_the_imports_of_the_namespace():
    assert emit_pyi.foreign_star_imports(PACKAGE, 'GLES3') == [
        'OpenGL.GLES2.VERSION.GLES2_2_0',
        'OpenGL.GLES2.ES.VERSION_3_2',
    ]


@pytest.mark.parametrize('api', OWN_NAMESPACE + ['GL'])
def test_a_namespace_built_from_its_own_modules_imports_nothing_from_another_api(api):
    assert emit_pyi.foreign_star_imports(PACKAGE, api) == []
