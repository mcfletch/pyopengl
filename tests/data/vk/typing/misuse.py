"""Vulkan calls the stubs refuse, each line ending with the error code expected.

``tests/vk/test_vk_stubs.py`` runs a type checker over this file and expects
the errors named here and no others.  It is never run.
"""

from OpenGL import vk

vk.vkCreateBuffer(1)  # error: [call-arg]
vk.vkCreateBuffer(1, 'info')  # error: [arg-type]
vk.VkBufferCreateInfo(sizee=4)  # error: [call-arg]
vk.vkNoSuchCommand()  # error: [attr-defined]
text: str = vk.vkCreateInstance(vk.VkInstanceCreateInfo())  # error: [assignment]
vk.vkDestroyBuffer(1, 2.5)  # error: [arg-type]
vk.VkOffset2D(x='left')  # error: [arg-type]
vk.vkCreateInstance(vk.VkBufferCreateInfo())  # error: [arg-type]
