"""The current value of a generic vertex attribute is four numbers.

``glGetVertexAttribIiv(index, GL_CURRENT_VERTEX_ATTRIB)`` and its unsigned
form write the four components of the attribute's current value. The output
array has to hold four elements before the call, because the driver writes
four whatever the array holds; one element is a heap overrun that the Windows
heap reports as ``0xC0000374`` when the process exits.

The size depends on the pname, so these entry points are sized from the glGet
table, as ``glGetVertexAttribLdv`` is.
"""

import pytest

from gltestcase import GLTestCase
from OpenGL import _declarations
from OpenGL.GL import *

#: Every entry point that answers GL_CURRENT_VERTEX_ATTRIB (or the NV
#: enumerant with the same value) through a pointer to the result.
CURRENT_VALUE_QUERIES = [
    'GL.glGetVertexAttribIiv',
    'GL.glGetVertexAttribIivEXT',
    'GL.glGetVertexAttribIuiv',
    'GL.glGetVertexAttribIuivEXT',
    'GL.glGetVertexAttribdvNV',
    'GL.glGetVertexAttribfvNV',
    'GL.glGetVertexAttribivNV',
    'GLES3.glGetVertexAttribIiv',
    'GLES3.glGetVertexAttribIuiv',
]


def components(value):
    """The numbers in an answer, whatever array type the run is returning"""
    try:
        return [int(item) for item in value]
    except TypeError:
        return [int(value)]


class TestWhatIsDeclared:
    """Needs no driver, so it reaches the extensions and APIs none here has."""

    @pytest.mark.parametrize('name', CURRENT_VALUE_QUERIES)
    def test_the_result_is_sized_by_the_pname(self, name):
        parameters = _declarations.annotations()[name]['parameters']
        assert parameters['params']['size'] == {
            'kind': 'glget-table',
            'pname': 'pname',
        }


class TestCurrentVertexAttrib(GLTestCase):
    def test_integer_value_has_four_components(self):
        glVertexAttribI4i(2, 1, -2, 3, -4)
        value = glGetVertexAttribIiv(2, GL_CURRENT_VERTEX_ATTRIB)
        assert components(value) == [1, -2, 3, -4]

    def test_unsigned_value_has_four_components(self):
        glVertexAttribI4ui(2, 1, 2, 3, 4)
        value = glGetVertexAttribIuiv(2, GL_CURRENT_VERTEX_ATTRIB)
        assert components(value) == [1, 2, 3, 4]

    def test_a_single_valued_query_still_answers_one_number(self):
        size = glGetVertexAttribIiv(2, GL_VERTEX_ATTRIB_ARRAY_SIZE)
        assert len(components(size)) == 1
