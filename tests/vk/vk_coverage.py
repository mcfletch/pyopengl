#! /usr/bin/env python3
"""Measure Vulkan entry-point test coverage against what this machine offers.

A command is *available* where a device of this machine has the core version
that introduced it, or the loader or a device offers its extension.  It is
*called* where a test run under ``VK_CALL_LOG=<file>`` reached it through
:class:`vkharness.Api` and it returned without raising.

    VK_CALL_LOG=/tmp/vk-calls.log python -m pytest tests/vk
    python tests/vk/vk_coverage.py /tmp/vk-calls.log             # summary
    python tests/vk/vk_coverage.py /tmp/vk-calls.log --uncalled  # what is left

The devices measured are those the loader offers, so ``VK_DRIVER_FILES``
narrows the answer to one driver.
"""

import argparse
import collections
import sys

from OpenGL import vk
from OpenGL._vk import tables


def offered():
    """``{extension or version: [device names offering it]}`` for this machine."""
    found = collections.defaultdict(list)
    for each in vk.vkEnumerateInstanceExtensionProperties(None):
        found[each.extensionName.decode()].append('instance')
    instance = vk.vkCreateInstance(vk.VkInstanceCreateInfo(
        pApplicationInfo=vk.VkApplicationInfo(apiVersion=vk.VK_API_VERSION_1_4)))
    try:
        for physical in vk.vkEnumeratePhysicalDevices(instance):
            properties = vk.vkGetPhysicalDeviceProperties(physical)
            name = properties.deviceName.decode()
            for minor in range(vk.api_version_minor(properties.apiVersion) + 1):
                found['VK_VERSION_1_%d' % minor].append(name)
            for each in vk.vkEnumerateDeviceExtensionProperties(physical, None):
                found[each.extensionName.decode()].append(name)
    finally:
        vk.vkDestroyInstance(instance)
    return found


def available():
    """``{command: (owner, [device names])}`` for the commands of this machine."""
    owners = offered()
    return {
        name: (entry[9], owners[entry[9]])
        for name, entry in tables.data()['commands'].items()
        if entry[9] in owners
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    parser.add_argument('log', nargs='?', help='the file a run under VK_CALL_LOG wrote')
    parser.add_argument('--uncalled', action='store_true', help='list the commands not called')
    options = parser.parse_args(argv)
    commands = available()
    called = set()
    if options.log:
        with open(options.log) as handle:
            called = set(handle.read().split())
    missing = collections.defaultdict(list)
    for name, (owner, _devices) in commands.items():
        if name not in called:
            missing[owner].append(name)
    count = sum(map(len, missing.values()))
    print('%d commands available, %d called, %d uncalled'
          % (len(commands), len(commands) - count, count))
    if options.uncalled:
        for owner in sorted(missing):
            devices = sorted(set(commands[missing[owner][0]][1]))
            print('\n%s  [%s]' % (owner, ', '.join(devices)))
            for name in sorted(missing[owner]):
                print('  ' + name)
    return 0


if __name__ == '__main__':
    sys.exit(main())
