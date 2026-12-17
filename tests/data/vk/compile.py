#! /usr/bin/env python
"""Compile the GLSL sources beside this file to the SPIR-V the tests load.

Needs glslangValidator (Debian: glslang-tools).  The ``.spv`` files are kept in
the repository so that the tests run without it.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = ('fill.comp', 'flat.vert', 'flat.frag', 'pair.frag', 'trace.rgen', 'trace.rmiss', 'trace.rchit')


def main():
    for name in SOURCES:
        subprocess.run(
            ['glslangValidator', '-V', '--target-env', 'vulkan1.2', '-o',
             os.path.join(HERE, name + '.spv'), os.path.join(HERE, name)],
            check=True,
        )
    return 0


if __name__ == '__main__':
    sys.exit(main())
