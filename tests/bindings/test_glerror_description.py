"""A GLError names the error its code stands for without a GLU library."""
import sys

import pytest

from OpenGL import error

NAMES = {
    0x500: b'invalid enumerant',
    0x501: b'invalid value',
    0x502: b'invalid operation',
    0x503: b'stack overflow',
    0x504: b'stack underflow',
    0x505: b'out of memory',
    0x506: b'invalid framebuffer operation',
}


@pytest.fixture
def no_glu(monkeypatch):
    """Importing OpenGL.GLU raises, as it does where no desktop library exists."""
    monkeypatch.setitem(sys.modules, 'OpenGL.GLU', None)


@pytest.mark.parametrize('code', sorted(NAMES))
def test_the_description_of_a_code_needs_no_glu(no_glu, code):
    problem = error.GLError(err=code)
    assert problem.format_description('description', None) == 'description = %r' % (NAMES[code],)
    assert problem.description == NAMES[code]


def test_a_code_with_no_name_has_no_description(no_glu):
    assert error.GLError(err=0x7777).format_description('description', None) is None


@pytest.mark.parametrize('code', [[0x500], {0x500: 1}, object()], ids=['list', 'dict', 'object'])
def test_a_code_that_cannot_be_looked_up_is_formatted_without_raising(no_glu, code):
    """Formatting an error being raised must not raise a second one."""
    assert error.GLError(err=code).format_description('description', None) is None
    assert 'GLError' in str(error.GLError(err=code))


@pytest.mark.parametrize('code', sorted(NAMES))
def test_the_names_are_the_ones_glu_gives(code):
    """Where a GLU library exists, its text for the seven glGetError codes is the table's."""
    try:
        from OpenGL.GLU import gluErrorString
        text = gluErrorString(code)
    except Exception as unavailable:  # noqa: BLE001 - GLU is absent on an ES-only platform
        pytest.skip('no GLU library here: %s' % (unavailable,))
    if text is None and code == 0x506:
        pytest.skip('this GLU predates GL_INVALID_FRAMEBUFFER_OPERATION, as Windows glu32 does')
    assert text == NAMES[code]


def test_the_table_is_the_class_attribute_the_description_reads():
    assert error.GLError.ERROR_NAMES == NAMES
