"""``X | Y`` in an annotation is postponed on the interpreters that cannot evaluate it

``requires-python`` admits 3.9, where ``int | None`` raises ``TypeError`` when
the ``def`` or class body it annotates runs.  ``from __future__ import
annotations`` leaves annotations unevaluated.  The ``floor`` environment's
vermin reads source for the constructs a version added, and does not tell an
annotation the interpreter evaluates from one it does not, so this is read here.
"""

import ast
import pathlib

import paths
import pytest

ROOT = pathlib.Path(paths.ROOT)
SOURCES = ('OpenGL', 'tests', 'src', 'accelerate')
#: Khronos's repositories and built trees are not this project's source.
SKIPPED = frozenset(('khronosapi', 'eglapi', 'build', '__pycache__'))


def annotations_of(tree):
    """Every annotation expression in ``tree``"""
    for node in ast.walk(tree):
        if isinstance(node, ast.AnnAssign):
            yield node.annotation
        elif isinstance(node, ast.arg) and node.annotation is not None:
            yield node.annotation
        elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.returns is not None:
            yield node.returns


def evaluated_union(source):
    """The line of the first ``X | Y`` annotation Python 3.9 would evaluate, or None"""
    tree = ast.parse(source)
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == '__future__':
            if any(alias.name == 'annotations' for alias in node.names):
                return None
    for annotation in annotations_of(tree):
        for node in ast.walk(annotation):
            if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
                return node.lineno
    return None


def test_no_union_annotation_is_evaluated():
    found = []
    for top in SOURCES:
        for path in sorted((ROOT / top).rglob('*.py')):
            if SKIPPED.intersection(path.relative_to(ROOT).parts):
                continue
            line = evaluated_union(path.read_text(encoding='utf-8', errors='replace'))
            if line is not None:
                found.append('%s:%d' % (path.relative_to(ROOT).as_posix(), line))
    assert not found, (
        'add "from __future__ import annotations" to: %s' % ', '.join(found))


@pytest.mark.parametrize('source', [
    'x: int | None = None\n',
    'def f(x: int | None): pass\n',
    'def f() -> int | None: pass\n',
])
def test_an_evaluated_union_is_found(source):
    assert evaluated_union(source) == 1


@pytest.mark.parametrize('source', [
    'from __future__ import annotations\nx: int | None = None\n',
    'x = 1 | 2\n',
    'def f(x=1 | 2): pass\n',
])
def test_a_postponed_annotation_or_an_ordinary_or_is_not(source):
    assert evaluated_union(source) is None
