"""Messages from the Vulkan validation layer and the driver, through ``VK_EXT_debug_utils``.

::

    layers = [debug.VALIDATION_LAYER] if debug.validation_available() else []
    instance = vk.vkCreateInstance(vk.VkInstanceCreateInfo(
        ppEnabledLayerNames=layers,
        ppEnabledExtensionNames=[vk.VK_EXT_DEBUG_UTILS_EXTENSION_NAME],
    ))
    with debug.DebugMessenger(instance) as messenger:
        ...
        assert not messenger.errors

The instance must enable ``VK_EXT_debug_utils``.
"""

from __future__ import annotations

import collections
import logging

from OpenGL import vk

__all__ = ['VALIDATION_LAYER', 'validation_available', 'DebugMessenger', 'Message']

VALIDATION_LAYER = 'VK_LAYER_KHRONOS_validation'

log = logging.getLogger('OpenGL.vk.debug')

#: One message: its severity and type bits, the identifier the layer gives it, and its text.
Message = collections.namedtuple('Message', 'severity types name text')


def validation_available():
    """Whether the Khronos validation layer can be enabled."""
    wanted = VALIDATION_LAYER.encode('ascii')
    return any(layer.layerName == wanted for layer in vk.vkEnumerateInstanceLayerProperties())


class DebugMessenger:
    """A ``VkDebugUtilsMessengerEXT`` collecting what it is sent.

    ``severity`` and ``types`` are the message bits asked for; warnings and
    errors of every type by default.  ``callback``, where given, is called with
    each :class:`Message` as it arrives; otherwise errors are logged to
    ``OpenGL.vk.debug``.  Close the messenger before destroying its instance.
    """

    def __init__(self, instance, callback=None, severity=None, types=None):
        if severity is None:
            severity = (
                vk.VK_DEBUG_UTILS_MESSAGE_SEVERITY_WARNING_BIT_EXT
                | vk.VK_DEBUG_UTILS_MESSAGE_SEVERITY_ERROR_BIT_EXT
            )
        if types is None:
            types = (
                vk.VK_DEBUG_UTILS_MESSAGE_TYPE_GENERAL_BIT_EXT
                | vk.VK_DEBUG_UTILS_MESSAGE_TYPE_VALIDATION_BIT_EXT
                | vk.VK_DEBUG_UTILS_MESSAGE_TYPE_PERFORMANCE_BIT_EXT
            )
        self.instance = instance
        self.messages = []
        self._callback = callback
        self.handle = None
        info = vk.VkDebugUtilsMessengerCreateInfoEXT(
            messageSeverity=severity, messageType=types, pfnUserCallback=self._receive
        )
        # The structure holds the function pointer, which must live as long as
        # the messenger.
        self._info = info
        self.handle = vk.vkCreateDebugUtilsMessengerEXT(instance, info)

    def _receive(self, severity, types, data, _user):
        # Called from inside the driver or a layer: an exception raised here
        # would only be printed, so nothing here may fail.
        try:
            record = vk.VkDebugUtilsMessengerCallbackDataEXT.from_address(data)
            message = Message(
                severity,
                types,
                (record.pMessageIdName or b'').decode('utf-8', 'replace'),
                (record.pMessage or b'').decode('utf-8', 'replace'),
            )
            self.messages.append(message)
            if self._callback is not None:
                self._callback(message)
            elif severity & vk.VK_DEBUG_UTILS_MESSAGE_SEVERITY_ERROR_BIT_EXT:
                log.error('%s: %s', message.name, message.text)
        except Exception:
            log.exception('a Vulkan debug message could not be read')
        return vk.VK_FALSE

    @property
    def errors(self):
        """The messages of error severity received so far."""
        wanted = vk.VK_DEBUG_UTILS_MESSAGE_SEVERITY_ERROR_BIT_EXT
        return [message for message in self.messages if message.severity & wanted]

    def close(self):
        """Destroy the messenger; safe to call twice."""
        if self.handle is not None:
            vk.vkDestroyDebugUtilsMessengerEXT(self.instance, self.handle)
            self.handle = None

    def __enter__(self):
        return self

    def __exit__(self, *failure):
        self.close()
