#! /usr/bin/env python
"""Compile the GLSL sources beside this file to the SPIR-V the tests load.

Needs glslangValidator (Debian: glslang-tools).  The ``.spv`` files are kept in
the repository so that the tests run without it.

``solid.h264`` is one 64x64 baseline profile intra frame of the colour (192, 32, 32), the
sequence and picture parameter sets and the IDR slice with start codes, made with::

    ffmpeg -f lavfi -i color=c=0xC02020:s=64x64:r=1 -frames:v 1 -c:v libx264 -profile:v baseline \\
        -pix_fmt yuv420p -x264-params keyint=1:bframes=0:ref=1:cabac=0:repeat-headers=1:aud=0 -f h264 out.h264

and the SEI unit removed.
"""

import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCES = (
    'fill.comp', 'xfb.vert', 'flat.vert', 'flat.frag', 'pair.frag', 'trace.rgen', 'trace.rmiss', 'trace.rchit',
    'count.mesh', 'embed.comp', 'rate.vert', 'rate.frag',
)


def main():
    for name in SOURCES:
        subprocess.run(
            ['glslangValidator', '-V', '--target-env', 'vulkan1.2', *(['--target-env', 'spirv1.4'] if name.endswith('.mesh') else []),
             '-o', os.path.join(HERE, name + '.spv'), os.path.join(HERE, name)],
            check=True,
        )
    return 0


if __name__ == '__main__':
    sys.exit(main())
