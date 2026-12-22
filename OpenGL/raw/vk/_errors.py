"""The exceptions Vulkan commands raise.

A command returning a ``VkResult`` error code raises :class:`VkError`, or the
subclass for that code: ``VK_ERROR_OUT_OF_DATE_KHR`` raises
``VkErrorOutOfDateKHR``, ``VK_ERROR_DEVICE_LOST`` raises
``VkErrorDeviceLost``.  Success codes are returned, never raised.
"""

from OpenGL import error as _error
from OpenGL._vk import tables as _tables

__all__ = ['VkError', 'error_class', 'result_name', 'raise_result']


class VkError(_error.Error):
    """A Vulkan command failed.

    ``result`` is the ``VkResult`` the driver returned and ``command`` the name
    of the command.
    """

    def __init__(self, result, command=''):
        self.result = result
        self.command = command
        super().__init__(result, command)

    def __str__(self):
        return '%s returned %s (%d)' % (self.command or 'a Vulkan command', result_name(self.result), self.result)


_classes = {}


def result_name(code):
    """The name of the ``VkResult`` value ``code``."""
    return _tables.data()['result_names'].get(code, 'an unknown VkResult')


def _class_name(result):
    words = result[len('VK_ERROR_'):].split('_')
    suffix = ''
    if words[-1] in _tables.data()['vendors']:
        suffix = words.pop()
    return 'VkError' + ''.join(word.capitalize() for word in words) + suffix


def error_class(code):
    """The exception class for the ``VkResult`` value ``code``."""
    found = _classes.get(code)
    if found is None:
        name = result_name(code)
        if not name.startswith('VK_ERROR_'):
            return VkError
        class_name = _class_name(name)
        found = _classes[code] = type(
            class_name, (VkError,), {'__doc__': 'A Vulkan command returned %s.' % name}
        )
        found.__module__ = __name__
        globals()[class_name] = found
    return found


def __getattr__(name):
    if name.startswith('VkError'):
        for code, result in _tables.data()['result_names'].items():
            if result.startswith('VK_ERROR_') and _class_name(result) == name:
                return error_class(code)
    raise AttributeError('module %r has no attribute %r' % (__name__, name))


def raise_result(code, command):
    """Raise the exception for ``code``, returned by ``command``."""
    raise error_class(code)(code, command)
