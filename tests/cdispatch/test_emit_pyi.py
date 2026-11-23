"""The type stubs, generated from the same command record as the C.

The signature and the size annotations already say which parameter becomes the
return value and which arguments a caller must supply, so the stub is derivable
rather than written; that is what makes shipping stubs worth doing rather than
merely possible.
"""

import paths
import pytest

from cdispatch import emit_pyi, model
from cdispatch.ctypes_model import parse_type


def command(name='glBindTexture', return_type='void', parameters=(), **kwargs):
    kwargs.setdefault('api', 'GL')
    return model.Command(
        name=name,
        return_type=parse_type(return_type),
        parameters=[
            model.Parameter(name=n, ctype=parse_type(t), **extra)
            for n, t, extra in parameters
        ],
        **kwargs,
    )


class TestSignatures:
    def test_a_pass_through_call(self):
        text = emit_pyi.emit_signature(
            command(parameters=[('target', 'GLenum', {}), ('texture', 'GLuint', {})])
        )
        assert text == 'def glBindTexture(target: int, texture: int) -> None: ...'

    def test_a_float_argument(self):
        text = emit_pyi.emit_signature(
            command(
                name='glClearDepth',
                parameters=[('depth', 'GLdouble', {})],
            )
        )
        assert 'depth: float' in text

    def test_a_boolean_argument(self):
        """GLboolean is int: GL_TRUE and GL_FALSE are what a caller passes.

        They are ``IntConstant``, and ``bool`` is an ``int`` besides, so ``int``
        takes both forms where ``bool`` would refuse the specification's own.
        """
        text = emit_pyi.emit_signature(
            command(
                name='glDepthMask',
                parameters=[('flag', 'GLboolean', {})],
            )
        )
        assert 'flag: int' in text

    def test_an_input_array(self):
        text = emit_pyi.emit_signature(
            command(
                name='glUniform1fv',
                parameters=[
                    ('location', 'GLint', {}),
                    ('count', 'GLsizei', {}),
                    ('value', 'const GLfloat *', {}),
                ],
            )
        )
        assert 'value: FloatArray' in text

    def test_an_output_array_becomes_the_return(self):
        """``glGenTextures(n)`` returns an array; the size spec already said so."""
        text = emit_pyi.emit_signature(
            command(
                name='glGenTextures',
                parameters=[
                    ('n', 'GLsizei', {}),
                    (
                        'textures',
                        'GLuint *',
                        {'direction': model.OUT, 'size': model.FromArg(argument=0)},
                    ),
                ],
            )
        )
        assert (
            text
            == 'def glGenTextures(n: int, textures: UIntArray | None = None)'
            ' -> UIntArrayResult: ...'
        )

    def test_several_outputs_return_a_tuple(self):
        text = emit_pyi.emit_signature(
            command(
                name='glGetShaderPrecisionFormat',
                parameters=[
                    ('shadertype', 'GLenum', {}),
                    (
                        'precision',
                        'GLint *',
                        {'direction': model.OUT, 'size': model.Fixed(1)},
                    ),
                    (
                        'range',
                        'GLint *',
                        {
                            'direction': model.OUT,
                            'size': model.Fixed(2),
                            'output_order': 1,
                        },
                    ),
                ],
            )
        )
        assert text.endswith('-> tuple[IntArrayResult, IntArrayResult]: ...')

    def test_a_scalar_return(self):
        text = emit_pyi.emit_signature(
            command(
                name='glIsTexture',
                return_type='GLboolean',
                parameters=[('texture', 'GLuint', {})],
            )
        )
        assert text.endswith('-> int: ...')

    def test_a_string_return(self):
        text = emit_pyi.emit_signature(
            command(
                name='glGetString',
                return_type='const GLubyte *',
                parameters=[('name', 'GLenum', {})],
            )
        )
        assert text.endswith('-> bytes: ...')

    def test_a_reserved_python_word_is_not_used_as_a_parameter(self):
        """``lambda`` and friends appear as registry parameter names."""
        text = emit_pyi.emit_signature(
            command(
                name='glTexParameterf',
                parameters=[('lambda', 'GLfloat', {})],
            )
        )
        assert 'lambda:' not in text


class TestSubmodule:
    """One stub per friendly module, so an editor can see what it defines.

    ``OpenGL.GL.ARB.vertex_array_object`` fills its namespace from the
    declaration tables when it is imported, which is nothing a tool reading the
    file can follow: without a stub beside it, every name in it is invisible to
    completion and untyped to a checker.
    """

    def test_it_declares_the_entry_points_the_module_defines(self):
        text = emit_pyi.emit_submodule(
            'OpenGL.GL.ARB.vertex_array_object',
            [command(name='glBindVertexArray',
                     parameters=[('array', 'GLuint', {})])],
            constants=('GL_VERTEX_ARRAY_BINDING',),
        )
        assert 'def glBindVertexArray(array: int) -> None:' in text
        assert 'GL_VERTEX_ARRAY_BINDING: int' in text

    def test_a_constant_the_star_import_already_gives_is_not_repeated(self):
        """`GL_BYTE` is declared by `_types`, and a second declaration of it
        here is a name defined twice in one stub.  A checker reports that, and
        the second line says nothing the first did not."""
        text = emit_pyi.emit_submodule(
            'OpenGL.GL.VERSION.GL_1_0',
            [],
            constants=('GL_BYTE', 'GL_2_BYTES'),
            reexports=('OpenGL.raw.GL._types',),
        )
        assert 'from OpenGL.raw.GL._types import *' in text
        assert 'GL_BYTE: int' not in text
        # One the star-import does not provide is still declared.
        assert 'GL_2_BYTES: int' in text

    def test_it_does_not_repeat_itself_in_an_all(self):
        """A stub exports what it defines, so an __all__ would be a second
        copy of every name -- across 1,300 modules, most of their weight."""
        text = emit_pyi.emit_submodule(
            'OpenGL.GL.ARB.vertex_array_object',
            [command(name='glBindVertexArray',
                     parameters=[('array', 'GLuint', {})])],
            constants=('GL_VERTEX_ARRAY_BINDING',),
            extras=(('glInitVertexArrayObjectARB',
                     'def glInitVertexArrayObjectARB() -> bool: ...'),),
        )
        assert '__all__' not in text
        assert text.count('glBindVertexArray') == 1

    def test_every_array_alias_admits_a_vbo_and_an_offset_into_one(self):
        """A bound buffer stands for its data wherever an array is accepted,
        whatever the element type, so no alias omits it."""
        text = emit_pyi.emit_typing_stub()
        assert 'from OpenGL.arrays.vbo import VBO, VBOOffset' in text
        declared = [
            line for line in text.splitlines()
            if line.endswith('None') and ': TypeAlias = ' in line
        ]
        assert len(declared) == len(set(emit_pyi.ARRAY_ALIASES.values())) + 1
        for line in declared:
            assert 'VBO | VBOOffset' in line, line

    def test_the_aliases_it_uses_are_imported_by_name(self):
        """Named rather than starred: a stub re-exports an import only when
        asked to, so ``from this import *`` does not offer the aliases."""
        text = emit_pyi.emit_submodule(
            'OpenGL.GL.VERSION.GL_1_1',
            [command(name='glUniform1fv',
                     parameters=[('value', 'const GLfloat *', {})])],
        )
        assert 'from OpenGL._typing import FloatArray' in text
        assert 'import *' not in text

    def test_it_carries_what_the_module_states_itself(self):
        """The availability check and the constants a module aliases by hand
        are in the module, not in the tables, and are still names it has."""
        text = emit_pyi.emit_submodule(
            'OpenGL.GL.ARB.vertex_array_object',
            [],
            extras=(
                ('glInitVertexArrayObjectARB',
                 'def glInitVertexArrayObjectARB() -> bool: ...'),
                ('GL_INFO_LOG_LENGTH_ARB', 'GL_INFO_LOG_LENGTH_ARB: int'),
            ),
        )
        assert 'def glInitVertexArrayObjectARB() -> bool: ...' in text
        assert 'GL_INFO_LOG_LENGTH_ARB: int' in text

    def test_a_name_a_star_import_already_gives_is_left_out(self):
        """GL 1.1 aliases `GL_TEXTURE_COMPONENTS`, which GL 1.0 exports:
        declaring it here would define one name twice in one stub."""
        text = emit_pyi.emit_submodule(
            'OpenGL.GL.VERSION.GL_1_1',
            [],
            extras=(('GL_TEXTURE_COMPONENTS', 'GL_TEXTURE_COMPONENTS: int'),),
            reexports=('OpenGL.raw.GL.VERSION.GL_1_0',),
        )
        assert 'GL_TEXTURE_COMPONENTS: int' not in text

    def test_it_re_exports_what_the_module_re_exports(self):
        """A module that imports * from another has that one's names too."""
        text = emit_pyi.emit_submodule(
            'OpenGL.GL.VERSION.GL_1_1',
            [],
            reexports=('OpenGL.raw.GL.VERSION.GL_1_0',),
        )
        assert 'from OpenGL.GL.VERSION.GL_1_0 import *' in text

    def test_the_array_aliases_are_available_to_it(self):
        text = emit_pyi.emit_submodule(
            'OpenGL.GL.VERSION.GL_1_1',
            [command(name='glUniform1fv',
                     parameters=[('value', 'const GLfloat *', {})])],
        )
        assert 'FloatArray' in text


class TestModule:
    def test_a_stub_module_carries_its_docstrings(self):
        text = emit_pyi.emit_module(
            'GL',
            [command(parameters=[('target', 'GLenum', {}), ('texture', 'GLuint', {})])],
        )
        assert '"""glBindTexture(target: GLenum, texture: GLuint) -> None"""' in text

    def test_the_array_aliases_are_declared(self):
        text = emit_pyi.emit_module('GL', [])
        assert 'FloatArray' in text

    def test_an_alias_is_not_absorbed_into_any(self):
        """``Any | X`` is ``Any``, so a union containing it checks nothing
        while looking as though it does."""
        text = emit_pyi.emit_module('GL', [])
        for line in text.splitlines():
            if ': TypeAlias =' in line and 'Result' not in line:
                assert 'Any |' not in line, line
                assert '| Any' not in line, line

    def test_a_stub_does_not_import_from_future(self):
        """Stub files are never evaluated, so it is a no-op that reads as
        though it does something."""
        text = emit_pyi.emit_module('GL', [])
        assert 'from __future__ import annotations' not in text

    def test_the_alias_explanation_appears_once(self):
        text = emit_pyi.emit_module('GL', [])
        assert text.count('is `Any` to a type checker') == 1

    def test_every_name_the_aliases_use_is_imported(self):
        import ast
        import builtins

        tree = ast.parse(emit_pyi.emit_module('GL', []))
        defined = set(dir(builtins))
        used = set()
        for node in tree.body:
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                defined |= {(a.asname or a.name).split('.')[0] for a in node.names}
            elif isinstance(node, ast.If):
                defined |= {(a.asname or a.name).split('.')[0]
                            for branch in (node.body, node.orelse)
                            for inner in branch if isinstance(inner, ast.ImportFrom)
                            for a in inner.names}
            elif isinstance(node, ast.AnnAssign):
                defined.add(node.target.id)
                used |= {n.id for n in ast.walk(node.annotation) if isinstance(n, ast.Name)}
                used |= {n.id for n in ast.walk(node.value) if isinstance(n, ast.Name)}
        assert used - defined == set()


class TestReexports:
    """``OpenGL.GLES3`` star-imports ES 2.0 and ES 3.2 from the ``GLES2`` modules."""

    def test_the_stub_repeats_the_imports_of_another_api(self):
        text = emit_pyi.emit_module('GLES3', [])
        assert 'from OpenGL.GLES2.VERSION.GLES2_2_0 import *' in text
        assert 'from OpenGL.GLES2.ES.VERSION_3_2 import *' in text

    def test_a_namespace_with_only_its_own_modules_repeats_none(self):
        text = emit_pyi.emit_module('GLES2', [])
        assert 'import *' not in text

    def test_an_enum_the_imported_modules_declare_is_not_declared_again(self):
        """A second declaration of a name the star import provides is a redefinition to a checker."""
        text = emit_pyi.emit_module('GLES3', [], constants=['GL_STENCIL_INDEX', 'GL_ES_3_ONLY'])
        assert '\nGL_ES_3_ONLY: int\n' in text
        assert 'GL_STENCIL_INDEX: int' not in text


class TestValidPython:
    """A stub file that does not parse is worse than no stub file."""

    def test_a_module_parses(self):
        import ast

        text = emit_pyi.emit_module(
            'GL',
            [
                command(
                    parameters=[('target', 'GLenum', {}), ('texture', 'GLuint', {})]
                ),
                command(
                    name='glGenTextures',
                    parameters=[
                        ('n', 'GLsizei', {}),
                        (
                            'textures',
                            'GLuint *',
                            {
                                'direction': model.OUT,
                                'size': model.FromArg(argument=0),
                            },
                        ),
                    ],
                ),
                command(name='glShaderSource', api='GL'),
            ],
        )
        ast.parse(text)

    def test_the_whole_generated_tree_parses(self):
        import ast
        import os

        from cdispatch import extract

        here = paths.ROOT
        commands = extract.extract_tree(os.path.join(here, 'OpenGL'))
        for api in ('GL', 'GLES2', 'EGL'):
            selected = [c for key, c in commands.items() if key[0] == api]
            ast.parse(emit_pyi.emit_module(api, selected))


class TestConstants:
    """A stub that declares only the functions would reject GL_TEXTURE_2D.

    The enums are most of what a caller writes, so a stub without them makes a
    type checker reject correct code -- worse than shipping no stub at all.
    """

    def test_constants_are_declared(self):
        text = emit_pyi.emit_module(
            'GL', [], constants=['GL_TEXTURE_2D', 'GL_TRIANGLES']
        )
        assert 'GL_TEXTURE_2D: int' in text
        assert 'GL_TRIANGLES: int' in text

    def test_the_shipped_tree_declares_its_constants(self):
        import os

        from cdispatch import extract

        here = paths.ROOT
        constants = extract.extract_constants(os.path.join(here, 'OpenGL'))
        assert 'GL_TEXTURE_2D' in constants['GL']
        assert 'GL_ARRAY_BUFFER' in constants['GL']
        assert len(constants['GL']) > 5000

    @pytest.mark.parametrize(
        'api,least', [('GL', 5000), ('GLES2', 1900), ('EGL', 450)]
    )
    def test_the_shipped_stub_carries_them(self, api, least):
        """The checked-in .pyi, not the source it is generated from.

        Checking the source says the constants can be emitted, which is a
        different claim from the stub having them: a regeneration run against a
        tree the extractor could not read once produced stubs missing every
        enum -- 5,042 of them -- and every test still passed, because none of
        them read the file a user's type checker reads.
        """
        import os
        import re

        here = paths.ROOT
        path = os.path.join(here, 'OpenGL', api, '__init__.pyi')
        with open(path, encoding='utf-8') as handle:
            declared = set(re.findall(r'^(\w+):', handle.read(), re.M))
        from cdispatch import extract

        expected = set(extract.extract_constants(os.path.join(here, 'OpenGL'))[api])
        missing = expected - declared
        assert len(declared) >= least, (api, len(declared))
        assert not missing, (
            '%s/__init__.pyi is missing %d constants; regenerate with '
            'python src/regenerate_c.py' % (api, len(missing))
        )


def test_a_stub_is_not_exhaustive():
    """The namespace exports more than the registry describes.

    A stub is exhaustive unless it says otherwise, so without a fallback every
    array type, error class and sub-package would be an error in correct code.
    """
    text = emit_pyi.emit_module('GL', [], constants=['GL_TEXTURE_2D'])
    assert 'def __getattr__(name: str) -> Any:' in text
