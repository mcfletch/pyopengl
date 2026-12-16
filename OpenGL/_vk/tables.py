"""The shipped description of the Vulkan API, ``OpenGL/raw/vk/_data/vk.dat``.

``python src/regenerate_vk.py`` writes it from the Khronos registry.  It holds
every constant, structure, handle, function pointer type and command, and which
core version or extension requires each.  Both implementations and the friendly
modules read it.
"""

import importlib.resources
import marshal

__all__ = ['data', 'FORMAT']

#: Bumped when the layout of the table changes.
FORMAT = 1

_data = None


def data():
    """The tables, read from the package on the first ask."""
    global _data
    if _data is None:
        resource = importlib.resources.files('OpenGL') / 'raw' / 'vk' / '_data' / 'vk.dat'
        try:
            loaded = marshal.loads(resource.read_bytes())
        except (OSError, EOFError, ValueError, TypeError) as error:
            raise ImportError(
                'PyOpenGL cannot read its Vulkan tables %s (%s); they are package '
                'data and something has dropped or damaged them.' % (resource, error)
            ) from error
        if loaded.get('format') != FORMAT:
            raise ImportError(
                'the Vulkan tables %s are in format %r and this PyOpenGL reads %r'
                % (resource, loaded.get('format'), FORMAT)
            )
        _data = loaded
    return _data
