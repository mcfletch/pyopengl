#! /usr/bin/env python
"""Regenerate ``OpenGL.vk`` and its C implementation from the Vulkan registry.

The registry is KhronosGroup/Vulkan-Headers (``registry/vk.xml`` and
``video.xml``, Apache-2.0 OR MIT), cloned into ``src/vulkanapi`` and ignored by
git.  The commit generated from is recorded in
``src/vkdispatch/registry_lock.json``; a run that finds another stops, unless
``--update-registry`` records the new one.

    python src/regenerate_vk.py                    # fetch and generate
    python src/regenerate_vk.py --no-fetch         # generate from what is here
    python src/regenerate_vk.py --update-registry  # move to a newer registry
"""

import argparse
import datetime
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import fetch_registries
from vkdispatch import generate

URL = 'https://github.com/KhronosGroup/Vulkan-Headers.git'
DIRECTORY = 'vulkanapi'
LOCK = os.path.join(HERE, 'vkdispatch', 'registry_lock.json')


def _recorded():
    try:
        with open(LOCK, encoding='utf-8') as handle:
            return json.load(handle)
    except (OSError, ValueError):
        return {}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--no-fetch', action='store_true', help='generate from the checkout that is here')
    parser.add_argument('--update-registry', action='store_true', help='record the fetched commit in the lock')
    options = parser.parse_args(argv)
    checkout = os.path.join(HERE, DIRECTORY)
    fetch_registries.WANTED[DIRECTORY] = os.path.join('registry', 'vk.xml')
    if not options.no_fetch:
        commit = fetch_registries.fetch(DIRECTORY, URL)
        if commit is None:
            return 1
        known = _recorded().get('commit')
        if options.update_registry or known is None:
            record = {
                'url': URL,
                'commit': commit,
                'generated': datetime.datetime.now(datetime.timezone.utc).date().isoformat(),
            }
            with open(LOCK + '.partial', 'w', encoding='utf-8') as handle:
                json.dump(record, handle, indent=2, sort_keys=True)
                handle.write('\n')
            os.replace(LOCK + '.partial', LOCK)
        elif known != commit:
            print(
                'the Vulkan registry is at %s and the lock records %s; pass --update-registry '
                'to move to it' % (commit[:12], known[:12])
            )
            return 1
    written, summary = generate.generate(os.path.join(checkout, 'registry'), os.path.dirname(HERE))
    print(
        'header version %(header_version)d: %(commands)d commands, %(structures)d structures, '
        '%(handles)d handles, %(versions)d versions, %(extensions)d extensions' % summary
    )
    print('%d files written' % len(written))
    return 0


if __name__ == '__main__':
    sys.exit(main())
