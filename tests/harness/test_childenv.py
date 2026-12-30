"""What :mod:`childenv` reports for a child that does not finish."""

import pytest

from childenv import CHILD_TIMEOUT, run_in_child


def test_the_child_limit_is_reached_before_the_limit_on_the_case(pytestconfig):
    """pytest-timeout ends the whole run where it cannot interrupt the case."""
    assert CHILD_TIMEOUT < float(pytestconfig.getini('timeout'))


@pytest.mark.parametrize('check', [True, False])
def test_a_child_that_hangs_fails_with_its_output_and_its_stack(check):
    with pytest.raises(AssertionError) as failure:
        run_in_child(
            'import time\n'
            'def stuck_here():\n'
            '    time.sleep(60)\n'
            'print("got this far", flush=True)\n'
            'stuck_here()\n',
            check=check, timeout=4)
    message = str(failure.value)
    assert 'did not finish within 4 seconds' in message
    assert 'got this far' in message
    assert 'stuck_here' in message


def test_a_child_that_finishes_prints_nothing_of_the_runners():
    completed = run_in_child('print("done")')
    assert (completed.stdout.strip(), completed.stderr) == ('done', '')
