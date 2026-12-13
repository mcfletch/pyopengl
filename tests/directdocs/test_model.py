"""What the documentation generator needs installed.

``directdocs`` runs from a checkout, beside whatever Python packages the
machine has. Its tests run on Windows and on a bare virtualenv, where the only
packages are the ones the project declares, so a third-party import that no
declaration names is a failure on any machine that lacks it.
"""

from childenv import run_in_child


class TestImportingTheModel:
    def test_it_imports_without_six(self):
        """``six`` is not a dependency of PyOpenGL or of its test extra, and
        Python 3 has no use for it."""
        run_in_child(
            'import sys\n'
            'sys.modules["six"] = None\n'
            'sys.modules["six.moves"] = None\n'
            'import directdocs.model\n'
        )
