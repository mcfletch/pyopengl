"""Per-context storage of values.

OpenGL needs persistent references to the objects that shadow Python
objects, so this module stores them.

For a Python GUI library, a weakref to the library's representation of the
GL context can call the cleanup function. That needs some per-GUI library
code in OpenGL or in the library.

To disable this module entirely, set:

    OpenGL.ERROR_ON_COPY = True 
    OpenGL.STORE_POINTERS = False 
        
before importing OpenGL functionality.
"""
from OpenGL import platform
import weakref
storedPointers = {
    # map from contextID: { constant: value }
}
storedWeakPointers = {
    # map from contextID: WeakValueDictionary({ constant: value })
}
STORAGES = [ storedPointers, storedWeakPointers ]

def getContext( context = None ):
    """Return ``context``, or the current context if it is None.
    
    context - the context ID, if None, the current context
    """
    if context is None:
        context = platform.GetCurrentContext()
        if not context:
            from OpenGL import error
            raise error.Error(
                """Attempt to retrieve context when no valid context"""
            )
    return context
def setValue( constant, value, context=None, weak=False ):
    """Store a value for the given context and return the previous value.
    
    constant - normally a GL constant value, but can be any hashable value
    value - the value to be stored.  If weak is true it must be
        weak-reference-able.  If None, the value is deleted from
        the storage 
    context - the context identifier for which the value is stored
    weak - if true, value is stored with a weakref.
        Pass the same "weak" for a given constant every time. A different
        value creates a second storage for the constant.
    """
    if getattr( value, '_no_cache_', False ):
        return 
    context = getContext( context )
    if weak:
        storage = storedWeakPointers
        cls = weakref.WeakValueDictionary
    else:
        storage = storedPointers
        cls = dict
    current = storage.get( context )
    if current is None:
        storage[context] = current = cls()
    previous = current.get( constant )
    if value is None:
        try:
            del current[ constant ]
        except (KeyError,TypeError,ValueError) as err:
            pass 
    else:
        # XXX potential for failure here if a non-weakref-able objects
        # is being stored with weak == True
        current[ constant ] = value 
    return previous
def delValue( constant, context=None ):
    """Delete the stored value for the given context. Return True if found.
    
    constant - normally a GL constant value, but can be any hashable value
    context - the context identifier the value is stored for
    """
    context = getContext( context )
    found = False
    for storage in STORAGES:
        contextStorage = storage.get( context  )
        if contextStorage:
            try:
                del contextStorage[ constant ]
                found = True
            except KeyError as err:
                pass
    return found

def getValue( constant, context = None ):
    """Return the stored value for the given constant, or None.
    
    constant - unique ID for the type of data being retrieved
    context - the context ID, if None, the current context
    """
    context = getContext( context )
    for storage in STORAGES:
        contextStorage = storage.get( context  )
        if contextStorage:
            value =  contextStorage.get( constant )
            if value is not None:
                return value
    return None

def cleanupContext( context=None ):
    """Release all held pointer objects for the given context.
    
    Warning: calling this before the context is destroyed releases memory
    the context still uses, and the GL faults when it renders the scene.
    
    Get the context ID explicitly, then register cleanupContext as a weakref
    callback on your GUI library's Context object, with the (now invalid)
    context ID as parameter.
    """
    if context is None:
        context = platform.GetCurrentContext()
    for _storage in STORAGES:
        try:
            del storedPointers[ context ]
        except KeyError as err:
            return False
        else:
            return True
