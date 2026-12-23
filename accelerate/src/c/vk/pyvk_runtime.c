/* OpenGL_accelerate.vkdispatch: the Vulkan commands of OpenGL.vk in C.
 *
 * A command is looked up on the handle it is dispatched on.  Each instance and
 * device has a table of function pointers, filled as commands are first used:
 * instance tables through vkGetInstanceProcAddr, device tables through
 * vkGetDeviceProcAddr, which skips the loader's own dispatch.  The handles a
 * command creates or returns are recorded against their table, so a queue or a
 * command buffer reaches its device's functions.
 *
 * The semantics are those of OpenGL/_vk/ctypes_impl.py.  Numbers, handles,
 * structures, buffers and lists of them are converted here; the rest goes
 * through OpenGL/_vk/support.py, which the ctypes implementation also uses.
 */
#include "pyvk.h"
#include <limits.h>
#include <string.h>

#include "pygl_version.h"

#if PY_VERSION_HEX < 0x030A0000
static inline PyObject *Py_NewRef(PyObject *object)
{
    Py_INCREF(object);
    return object;
}
#endif

#if defined(_MSC_VER)
#include <intrin.h>
#define PYVK_TLS __declspec(thread)
#define PYVK_LOAD(p) (*(void *volatile *)(p))
#define PYVK_PUBLISH(p, value) \
    (_InterlockedCompareExchangePointer((void *volatile *)(p), (value), NULL) == NULL)
#define PYVK_LOAD_U32(p) (*(volatile uint32_t *)(p))
#define PYVK_BUMP(p) _InterlockedIncrement((volatile long *)(p))
#else
#define PYVK_TLS __thread
#define PYVK_LOAD(p) __atomic_load_n((void **)(p), __ATOMIC_ACQUIRE)
static inline int pyvk_publish(void **target, void *value)
{
    void *expected = NULL;
    return __atomic_compare_exchange_n(target, &expected, value, 0, __ATOMIC_ACQ_REL, __ATOMIC_ACQUIRE);
}
#define PYVK_PUBLISH(p, value) pyvk_publish((void **)(p), (value))
#define PYVK_LOAD_U32(p) __atomic_load_n((p), __ATOMIC_ACQUIRE)
#define PYVK_BUMP(p) __atomic_add_fetch((p), 1, __ATOMIC_ACQ_REL)
#endif

/* Before 3.10 a type with no tp_new is already not made from Python. */
#ifndef Py_TPFLAGS_DISALLOW_INSTANTIATION
#define Py_TPFLAGS_DISALLOW_INSTANTIATION 0
#endif

#define VK_RESULT_INCOMPLETE 5

/* ------------------------------------------------------------------ *
 * what configure() is given
 * ------------------------------------------------------------------ */
static PyObject *support_new_array;
static PyObject *support_elements;
static PyObject *support_strings;
static PyObject *support_pointers;
static PyObject *support_address;
static PyObject *support_struct_class;
static PyObject *support_handle_class;
static PyObject *support_loader_address;
static PyObject *support_raise_result;
static PyObject *support_missing;
static PyObject *support_unregistered;
static PyObject *support_group_handles;
static PyObject *handle_base;
static PyObject *address_types;
static PyObject *structure_types;
/* The base of every ctypes object, and the type byref() answers: nothing else
 * can stand for an address, which one test then settles for other buffers. */
static PyObject *ctypes_data;
static PyObject *ctypes_byref;
static PyObject *ctypes_array;
static PyObject *ctypes_sizeof;
static int check_sizes = 1;

/* The class of each type name, and a structure's size, resolved on first use. */
static PyObject **type_classes;
static Py_ssize_t *type_sizes;

/* ------------------------------------------------------------------ *
 * dispatch tables
 * ------------------------------------------------------------------ */
typedef void *(PYVK_API *PyVkGetProc)(void *, const char *);

typedef struct PyVkTable {
    void *handle;
    void *instance;
    PyVkGetProc get_proc;
    void **slots;
} PyVkTable;

/* A slot looked up and not provided. */
static char pyvk_absent;
#define PYVK_ABSENT ((void *)&pyvk_absent)

static PyVkTable global_table;

typedef struct {
    uintptr_t key; /* 0 empty, 1 removed */
    PyVkTable *table;
} PyVkEntry;

static PyVkEntry *entries;
static size_t entry_capacity;
static size_t entry_used; /* live and removed */
static PyThread_type_lock registry_lock;
static uint32_t registry_generation = 1;

static PYVK_TLS uintptr_t cached_handle;
static PYVK_TLS PyVkTable *cached_table;
static PYVK_TLS uint32_t cached_generation;

static size_t pyvk_hash(uintptr_t key)
{
    uint64_t mixed = (uint64_t)key * 0x9E3779B97F4A7C15ULL;
    return (size_t)(mixed >> 32);
}

/* The entry holding `key`, or NULL.  The lock is held. */
static PyVkEntry *pyvk_find(uintptr_t key)
{
    size_t mask, index;
    if (entry_capacity == 0) {
        return NULL;
    }
    mask = entry_capacity - 1;
    for (index = pyvk_hash(key) & mask;; index = (index + 1) & mask) {
        if (entries[index].key == key) {
            return &entries[index];
        }
        if (entries[index].key == 0) {
            return NULL;
        }
    }
}

/* Make room for one more entry.  The lock is held. */
static int pyvk_grow(void)
{
    size_t capacity, index, mask;
    PyVkEntry *grown;
    if ((entry_used + 1) * 3 < entry_capacity * 2) {
        return 0;
    }
    capacity = entry_capacity ? entry_capacity * 2 : 64;
    grown = PyMem_RawCalloc(capacity, sizeof(PyVkEntry));
    if (grown == NULL) {
        return -1;
    }
    mask = capacity - 1;
    entry_used = 0;
    for (index = 0; index < entry_capacity; index++) {
        if (entries[index].key > 1) {
            size_t place = pyvk_hash(entries[index].key) & mask;
            while (grown[place].key) {
                place = (place + 1) & mask;
            }
            grown[place] = entries[index];
            entry_used++;
        }
    }
    PyMem_RawFree(entries);
    entries = grown;
    entry_capacity = capacity;
    return 0;
}

static int pyvk_register(uintptr_t key, PyVkTable *table)
{
    PyVkEntry *entry;
    int status = 0;
    if (key <= 1) {
        return 0;
    }
    PyThread_acquire_lock(registry_lock, WAIT_LOCK);
    entry = pyvk_find(key);
    if (entry != NULL) {
        if (entry->table != table) {
            entry->table = table;
            PYVK_BUMP(&registry_generation);
        }
    } else if (pyvk_grow() < 0) {
        status = -1;
    } else {
        size_t mask = entry_capacity - 1;
        size_t index = pyvk_hash(key) & mask;
        while (entries[index].key > 1) {
            index = (index + 1) & mask;
        }
        if (entries[index].key == 0) {
            entry_used++;
        }
        entries[index].key = key;
        entries[index].table = table;
    }
    PyThread_release_lock(registry_lock);
    if (status < 0) {
        PyErr_NoMemory();
    }
    return status;
}

static PyVkTable *pyvk_lookup(uintptr_t key)
{
    PyVkEntry *entry;
    PyVkTable *table;
    uint32_t generation = PYVK_LOAD_U32(&registry_generation);
    if (key == cached_handle && generation == cached_generation) {
        return cached_table;
    }
    if (key <= 1) {
        return NULL;
    }
    PyThread_acquire_lock(registry_lock, WAIT_LOCK);
    entry = pyvk_find(key);
    table = entry ? entry->table : NULL;
    generation = PYVK_LOAD_U32(&registry_generation);
    PyThread_release_lock(registry_lock);
    if (table != NULL) {
        cached_handle = key;
        cached_table = table;
        cached_generation = generation;
    }
    return table;
}

static PyVkTable *pyvk_table_new(void *handle, void *instance, PyVkGetProc get_proc)
{
    PyVkTable *table = PyMem_RawCalloc(1, sizeof(PyVkTable));
    if (table != NULL) {
        table->slots = PyMem_RawCalloc((size_t)pyvk_command_count, sizeof(void *));
    }
    if (table == NULL || table->slots == NULL) {
        PyMem_RawFree(table);
        PyErr_NoMemory();
        return NULL;
    }
    table->handle = handle;
    table->instance = instance;
    table->get_proc = get_proc;
    return table;
}

/* Drop the table `key` dispatches through, and every handle recorded in it. */
static void pyvk_forget(uintptr_t key)
{
    PyVkEntry *entry;
    PyVkTable *table = NULL;
    size_t index;
    if (key <= 1) {
        return;
    }
    PyThread_acquire_lock(registry_lock, WAIT_LOCK);
    entry = pyvk_find(key);
    if (entry != NULL) {
        table = entry->table;
        for (index = 0; index < entry_capacity; index++) {
            if (entries[index].key > 1 && entries[index].table == table) {
                entries[index].key = 1;
                entries[index].table = NULL;
            }
        }
        PYVK_BUMP(&registry_generation);
    }
    PyThread_release_lock(registry_lock);
    if (table != NULL) {
        PyMem_RawFree(table->slots);
        PyMem_RawFree(table);
    }
}

static PyVkGetProc pyvk_loader(void)
{
    PyObject *result;
    void *address;
    if (global_table.get_proc != NULL) {
        return global_table.get_proc;
    }
    result = PyObject_CallNoArgs(support_loader_address);
    if (result == NULL) {
        return NULL;
    }
    address = PyLong_AsVoidPtr(result);
    Py_DECREF(result);
    if (address == NULL) {
        if (!PyErr_Occurred()) {
            PyErr_SetString(PyExc_ImportError, "the Vulkan loader has no vkGetInstanceProcAddr");
        }
        return NULL;
    }
    global_table.get_proc = (PyVkGetProc)address;
    return global_table.get_proc;
}

/* The function of the command in slot `slot`, NULL where it is not provided,
 * with an error set only where the loader could not be opened. */
static void *pyvk_function(PyVkTable *table, int slot)
{
    void *function = PYVK_LOAD(&table->slots[slot]);
    if (function == NULL) {
        PyVkGetProc get_proc = table == &global_table ? pyvk_loader() : table->get_proc;
        if (get_proc == NULL) {
            return NULL;
        }
        function = get_proc(table->handle, pyvk_commands[slot].name);
        if (function == NULL) {
            function = PYVK_ABSENT;
        }
        PYVK_PUBLISH(&table->slots[slot], function);
    }
    return function == PYVK_ABSENT ? NULL : function;
}

static int pyvk_new_instance(void *handle)
{
    PyVkGetProc get_proc = pyvk_loader();
    PyVkTable *table;
    if (get_proc == NULL) {
        return -1;
    }
    table = pyvk_table_new(handle, handle, get_proc);
    return table == NULL ? -1 : pyvk_register((uintptr_t)handle, table);
}

static int pyvk_new_device(void *handle, PyVkTable *parent)
{
    PyVkGetProc loader = pyvk_loader();
    PyVkGetProc get_proc;
    PyVkTable *table;
    if (loader == NULL) {
        return -1;
    }
    get_proc = (PyVkGetProc)loader(parent->instance, "vkGetDeviceProcAddr");
    if (get_proc == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "the instance does not provide vkGetDeviceProcAddr");
        return -1;
    }
    table = pyvk_table_new(handle, parent->instance, get_proc);
    return table == NULL ? -1 : pyvk_register((uintptr_t)handle, table);
}

/* ------------------------------------------------------------------ *
 * the resources one call holds
 * ------------------------------------------------------------------ */
#define PYVK_ARENA 512
#define PYVK_HELD (PYVK_MAX_PARAMS * 2)

typedef struct {
    const PyVkCommand *command;
    PyObject *const *args;
    Py_ssize_t nargs;
    int view_count;
    int ref_count;
    int block_count;
    size_t used;
    Py_buffer views[PYVK_HELD];
    PyObject *refs[PYVK_HELD];
    void *blocks[PYVK_HELD];
    union {
        uint64_t align;
        char bytes[PYVK_ARENA];
    } arena;
} PyVkCall;

static void pyvk_call_init(PyVkCall *call, const PyVkCommand *command, PyObject *const *args, Py_ssize_t nargs)
{
    call->command = command;
    call->args = args;
    call->nargs = nargs;
    call->view_count = call->ref_count = call->block_count = 0;
    call->used = 0;
}

static void pyvk_call_release(PyVkCall *call)
{
    while (call->view_count) {
        PyBuffer_Release(&call->views[--call->view_count]);
    }
    while (call->ref_count) {
        Py_DECREF(call->refs[--call->ref_count]);
    }
    while (call->block_count) {
        PyMem_Free(call->blocks[--call->block_count]);
    }
}

/* Keep a new reference until the call is over; steals it, NULL passes. */
static PyObject *pyvk_hold(PyVkCall *call, PyObject *object)
{
    if (object == NULL) {
        return NULL;
    }
    if (call->ref_count == PYVK_HELD) {
        Py_DECREF(object);
        PyErr_SetString(PyExc_RuntimeError, "a Vulkan call holds too many objects");
        return NULL;
    }
    call->refs[call->ref_count++] = object;
    return object;
}

/* Zeroed memory for the length of the call. */
static void *pyvk_memory(PyVkCall *call, size_t size)
{
    void *block;
    size_t rounded = (size + 15) & ~(size_t)15;
    if (rounded == 0) {
        rounded = 16;
    }
    if (rounded < size) {
        PyErr_NoMemory();
        return NULL;
    }
    if (rounded <= PYVK_ARENA - call->used) {
        block = call->arena.bytes + call->used;
        call->used += rounded;
        memset(block, 0, rounded);
        return block;
    }
    if (call->block_count == PYVK_HELD) {
        PyErr_SetString(PyExc_RuntimeError, "a Vulkan call holds too many blocks");
        return NULL;
    }
    block = PyMem_Calloc(1, rounded);
    if (block == NULL) {
        PyErr_NoMemory();
        return NULL;
    }
    call->blocks[call->block_count++] = block;
    return block;
}

static Py_buffer *pyvk_view(PyVkCall *call, PyObject *object, int flags)
{
    Py_buffer *view;
    if (call->view_count == PYVK_HELD) {
        PyErr_SetString(PyExc_RuntimeError, "a Vulkan call holds too many buffers");
        return NULL;
    }
    view = &call->views[call->view_count];
    if (PyObject_GetBuffer(object, view, flags) < 0) {
        return NULL;
    }
    call->view_count++;
    return view;
}

/* ------------------------------------------------------------------ *
 * errors
 * ------------------------------------------------------------------ */

/* Raise `kind` with the command's name in front of `format`. */
static void pyvk_fail(const PyVkCommand *command, PyObject *kind, const char *format, ...)
{
    PyObject *text;
    va_list arguments;
    va_start(arguments, format);
    text = PyUnicode_FromFormatV(format, arguments);
    va_end(arguments);
    if (text != NULL) {
        PyErr_Format(kind, "%s: %U", command->name, text);
        Py_DECREF(text);
    }
}

/* Name the command and parameter on a conversion error already set. */
static void pyvk_rename(const PyVkCommand *command, const char *name)
{
    PyObject *type, *value, *traceback;
    PyErr_Fetch(&type, &value, &traceback);
    PyErr_NormalizeException(&type, &value, &traceback);
    if (type != NULL && value != NULL) {
        PyErr_Format(type, "%s: %s: %S", command->name, name, value);
        Py_DECREF(type);
        Py_DECREF(value);
        Py_XDECREF(traceback);
    } else {
        PyErr_Restore(type, value, traceback);
    }
}

/* Call a support function that raises; returns NULL. */
static PyObject *pyvk_raise_through(PyObject *function, PyObject *arguments)
{
    PyObject *result;
    if (arguments == NULL) {
        return NULL;
    }
    result = PyObject_CallObject(function, arguments);
    Py_DECREF(arguments);
    if (result != NULL) {
        Py_DECREF(result);
        PyErr_SetString(PyExc_SystemError, "a Vulkan support function did not raise");
    }
    return NULL;
}

/* ------------------------------------------------------------------ *
 * types
 * ------------------------------------------------------------------ */
static PyObject *pyvk_class(int index, int is_handle)
{
    PyObject *found = (PyObject *)PYVK_LOAD(&type_classes[index]);
    if (found == NULL) {
        PyObject *made = PyObject_CallFunction(
            is_handle ? support_handle_class : support_struct_class, "s", pyvk_type_names[index]);
        if (made == NULL) {
            return NULL;
        }
        if (!PYVK_PUBLISH(&type_classes[index], made)) {
            Py_DECREF(made);
        }
        found = (PyObject *)PYVK_LOAD(&type_classes[index]);
    }
    return found;
}

static Py_ssize_t pyvk_struct_size(int index)
{
    Py_ssize_t size = type_sizes[index];
    if (size == 0) {
        PyObject *cls = pyvk_class(index, 0);
        PyObject *result = cls ? PyObject_CallOneArg(ctypes_sizeof, cls) : NULL;
        if (result == NULL) {
            return -1;
        }
        size = PyLong_AsSsize_t(result);
        Py_DECREF(result);
        type_sizes[index] = size;
    }
    return size;
}

static size_t pyvk_size(int type)
{
    switch (type) {
    case PYVK_T_I8:
    case PYVK_T_U8:
    case PYVK_T_CHAR:
        return 1;
    case PYVK_T_I16:
    case PYVK_T_U16:
        return 2;
    case PYVK_T_I32:
    case PYVK_T_U32:
    case PYVK_T_F32:
    case PYVK_T_INT:
        return 4;
    case PYVK_T_I64:
    case PYVK_T_U64:
    case PYVK_T_F64:
    case PYVK_T_HANDLE:
        return 8;
    case PYVK_T_SIZE:
        return sizeof(size_t);
    case PYVK_T_ULONG:
        return sizeof(unsigned long);
    case PYVK_T_PTR:
    case PYVK_T_DHANDLE:
        return sizeof(void *);
    default:
        return 1;
    }
}

static int pyvk_is_address(PyObject *object)
{
    if (!PyObject_TypeCheck(object, (PyTypeObject *)ctypes_data) && (PyObject *)Py_TYPE(object) != ctypes_byref) {
        return 0;
    }
    return PyObject_IsInstance(object, address_types);
}

static int pyvk_support_address(PyObject *object, void **out)
{
    PyObject *result = PyObject_CallOneArg(support_address, object);
    if (result == NULL) {
        return -1;
    }
    *out = PyLong_AsVoidPtr(result);
    Py_DECREF(result);
    return PyErr_Occurred() ? -1 : 0;
}

/* ------------------------------------------------------------------ *
 * numbers and handles
 * ------------------------------------------------------------------ */
static int pyvk_unsigned(PyObject *object, unsigned long long maximum, unsigned long long *out)
{
    unsigned long long value;
    if (PyLong_Check(object)) {
        value = PyLong_AsUnsignedLongLong(object);
    } else {
        PyObject *index = PyNumber_Index(object);
        if (index == NULL) {
            return -1;
        }
        value = PyLong_AsUnsignedLongLong(index);
        Py_DECREF(index);
    }
    if (value == (unsigned long long)-1 && PyErr_Occurred()) {
        return -1;
    }
    if (value > maximum) {
        PyErr_Format(PyExc_OverflowError, "%llu is outside the range of its type", value);
        return -1;
    }
    *out = value;
    return 0;
}

static int pyvk_signed(PyObject *object, long long minimum, long long maximum, long long *out)
{
    long long value = PyLong_AsLongLong(object);
    if (value == -1 && PyErr_Occurred()) {
        return -1;
    }
    if (value < minimum || value > maximum) {
        PyErr_Format(PyExc_OverflowError, "%lld is outside the range of its type", value);
        return -1;
    }
    *out = value;
    return 0;
}

/* Convert a number of `type` into `value`. */
static int pyvk_number(PyObject *object, int type, PyVkValue *value)
{
    unsigned long long u = 0;
    long long i = 0;
    switch (type) {
    case PYVK_T_U8:
        if (pyvk_unsigned(object, UINT8_MAX, &u) < 0) return -1;
        value->u8 = (uint8_t)u;
        return 0;
    case PYVK_T_U16:
        if (pyvk_unsigned(object, UINT16_MAX, &u) < 0) return -1;
        value->u16 = (uint16_t)u;
        return 0;
    case PYVK_T_U32:
        if (pyvk_unsigned(object, UINT32_MAX, &u) < 0) return -1;
        value->u32 = (uint32_t)u;
        return 0;
    case PYVK_T_U64:
        if (pyvk_unsigned(object, UINT64_MAX, &u) < 0) return -1;
        value->u64 = (uint64_t)u;
        return 0;
    case PYVK_T_SIZE:
        if (pyvk_unsigned(object, SIZE_MAX, &u) < 0) return -1;
        value->size = (size_t)u;
        return 0;
    case PYVK_T_ULONG:
        if (pyvk_unsigned(object, ULONG_MAX, &u) < 0) return -1;
        value->ulong_ = (unsigned long)u;
        return 0;
    case PYVK_T_I8:
        if (pyvk_signed(object, INT8_MIN, INT8_MAX, &i) < 0) return -1;
        value->i8 = (int8_t)i;
        return 0;
    case PYVK_T_I16:
        if (pyvk_signed(object, INT16_MIN, INT16_MAX, &i) < 0) return -1;
        value->i16 = (int16_t)i;
        return 0;
    case PYVK_T_I32:
    case PYVK_T_INT:
        if (pyvk_signed(object, INT32_MIN, INT32_MAX, &i) < 0) return -1;
        value->i32 = (int32_t)i;
        return 0;
    case PYVK_T_I64:
        if (pyvk_signed(object, INT64_MIN, INT64_MAX, &i) < 0) return -1;
        value->i64 = (int64_t)i;
        return 0;
    case PYVK_T_F32:
    case PYVK_T_F64: {
        double number = PyFloat_AsDouble(object);
        if (number == -1.0 && PyErr_Occurred()) return -1;
        if (type == PYVK_T_F32) {
            value->f32 = (float)number;
        } else {
            value->f64 = number;
        }
        return 0;
    }
    case PYVK_T_PTR:
        if (object == Py_None) {
            value->ptr = NULL;
            return 0;
        }
        if (!PyLong_Check(object)) {
            int address = pyvk_is_address(object);
            if (address < 0) return -1;
            if (address) return pyvk_support_address(object, &value->ptr);
        }
        if (pyvk_unsigned(object, UINTPTR_MAX, &u) < 0) return -1;
        value->ptr = (void *)(uintptr_t)u;
        return 0;
    default:
        PyErr_Format(PyExc_SystemError, "no number conversion for type %d", type);
        return -1;
    }
}

static PyObject *pyvk_from_number(const PyVkValue *value, int type)
{
    switch (type) {
    case PYVK_T_I8: return PyLong_FromLong(value->i8);
    case PYVK_T_U8: return PyLong_FromUnsignedLong(value->u8);
    case PYVK_T_I16: return PyLong_FromLong(value->i16);
    case PYVK_T_U16: return PyLong_FromUnsignedLong(value->u16);
    case PYVK_T_I32:
    case PYVK_T_INT: return PyLong_FromLong(value->i32);
    case PYVK_T_U32: return PyLong_FromUnsignedLong(value->u32);
    case PYVK_T_I64: return PyLong_FromLongLong(value->i64);
    case PYVK_T_U64: return PyLong_FromUnsignedLongLong(value->u64);
    case PYVK_T_SIZE: return PyLong_FromSize_t(value->size);
    case PYVK_T_ULONG: return PyLong_FromUnsignedLong(value->ulong_);
    case PYVK_T_F32: return PyFloat_FromDouble(value->f32);
    case PYVK_T_F64: return PyFloat_FromDouble(value->f64);
    default: return PyLong_FromVoidPtr(value->ptr);
    }
}

/* The value of a handle of the type `type_index` names. */
static int pyvk_handle_value(const PyVkCommand *command, const PyVkParam *param, PyObject *object,
                             int dispatchable, uint64_t *out)
{
    unsigned long long value;
    if (object == Py_None) {
        *out = 0;
        return 0;
    }
    if (!PyLong_CheckExact(object) && param->type_index >= 0 &&
        PyObject_TypeCheck(object, (PyTypeObject *)handle_base)) {
        PyObject *wanted = pyvk_class(param->type_index, 1);
        if (wanted == NULL) {
            return -1;
        }
        if (!PyObject_TypeCheck(object, (PyTypeObject *)wanted)) {
            pyvk_fail(command, PyExc_TypeError, "%s needs a %s, not a %s", param->name,
                      pyvk_type_names[param->type_index], Py_TYPE(object)->tp_name);
            return -1;
        }
    }
    if (pyvk_unsigned(object, dispatchable ? UINTPTR_MAX : UINT64_MAX, &value) < 0) {
        pyvk_rename(command, param->name);
        return -1;
    }
    *out = value;
    return 0;
}

static PyObject *pyvk_wrap(int type, int type_index, const PyVkValue *value)
{
    PyObject *cls, *number, *result;
    if ((type != PYVK_T_HANDLE && type != PYVK_T_DHANDLE) || type_index < 0) {
        return pyvk_from_number(value, type);
    }
    cls = pyvk_class(type_index, 1);
    if (cls == NULL) {
        return NULL;
    }
    number = type == PYVK_T_HANDLE ? PyLong_FromUnsignedLongLong(value->u64) : PyLong_FromVoidPtr(value->ptr);
    if (number == NULL) {
        return NULL;
    }
    result = PyObject_CallOneArg(cls, number);
    Py_DECREF(number);
    return result;
}

/* ------------------------------------------------------------------ *
 * addresses
 * ------------------------------------------------------------------ */
static int pyvk_size_check(const PyVkCommand *command, const char *name, Py_ssize_t have, unsigned long long needed)
{
    if (check_sizes && (unsigned long long)have < needed) {
        pyvk_fail(command, PyExc_ValueError, "%s holds %zd bytes and the call asks for %llu", name, have, needed);
        return -1;
    }
    return 0;
}

static int pyvk_count_check(const PyVkCommand *command, const char *name, Py_ssize_t have, int known,
                            unsigned long long needed)
{
    if (check_sizes && known && (unsigned long long)have < needed) {
        pyvk_fail(command, PyExc_ValueError, "%s holds %zd element%s and the call asks for %llu", name, have,
                  have == 1 ? "" : "s", needed);
        return -1;
    }
    return 0;
}

/* The address an int stands for.  A handle is an int too, and names an object
 * rather than memory, so it is refused. */
static int pyvk_int_address(const PyVkCommand *command, const char *name, PyObject *object, void **out)
{
    if (PyObject_TypeCheck(object, (PyTypeObject *)handle_base)) {
        pyvk_fail(command, PyExc_TypeError, "%s takes an array or memory, not a single %s", name,
                  Py_TYPE(object)->tp_name);
        return -1;
    }
    *out = PyLong_AsVoidPtr(object);
    return PyErr_Occurred() ? -1 : 0;
}

/* The address of memory the driver writes, held by `object`. */
static int pyvk_writable(PyVkCall *call, const char *name, PyObject *object, unsigned long long needed, void **out)
{
    Py_buffer *view;
    int address;
    if (object == Py_None) {
        *out = NULL;
        return 0;
    }
    if (PyLong_Check(object)) {
        return pyvk_int_address(call->command, name, object, out);
    }
    address = pyvk_is_address(object);
    if (address < 0) {
        return -1;
    }
    if (address) {
        return pyvk_support_address(object, out);
    }
    view = pyvk_view(call, object, PyBUF_C_CONTIGUOUS | PyBUF_WRITABLE);
    if (view == NULL) {
        PyErr_Clear();
        pyvk_fail(call->command, PyExc_TypeError, "%s needs writable contiguous memory, not %s", name,
                  Py_TYPE(object)->tp_name);
        return -1;
    }
    if (pyvk_size_check(call->command, name, view->len, needed) < 0) {
        return -1;
    }
    *out = view->buf;
    return 0;
}

/* A single output the driver writes through: NULL is no place to put it. */
static int pyvk_required_output(const PyVkCommand *command, const char *name, const void *address)
{
    if (address == NULL) {
        pyvk_fail(command, PyExc_ValueError,
                  "%s is a null pointer; leave it out to have the value returned, or pass ctypes.byref() of the variable",
                  name);
        return -1;
    }
    return 0;
}

/* The address of input bytes. */
static int pyvk_readable(PyVkCall *call, const char *name, PyObject *object, unsigned long long needed,
                         const void **out)
{
    Py_buffer *view;
    int address;
    if (PyLong_Check(object)) {
        void *found;
        if (pyvk_int_address(call->command, name, object, &found) < 0) {
            return -1;
        }
        *out = found;
        return 0;
    }
    address = pyvk_is_address(object);
    if (address < 0) {
        return -1;
    }
    if (address) {
        void *found;
        if (pyvk_support_address(object, &found) < 0) {
            return -1;
        }
        *out = found;
        return 0;
    }
    view = pyvk_view(call, object, PyBUF_C_CONTIGUOUS);
    if (view == NULL) {
        pyvk_rename(call->command, name);
        return -1;
    }
    if (pyvk_size_check(call->command, name, view->len, needed) < 0) {
        return -1;
    }
    *out = view->buf;
    return 0;
}

static int pyvk_absent_value(const PyVkCommand *command, const PyVkParam *param, unsigned long long needed, void **out)
{
    if (param->optional || needed == 0) {
        *out = NULL;
        return 0;
    }
    pyvk_fail(command, PyExc_ValueError, "%s may not be None", param->name);
    return -1;
}

/* How many elements or bytes the parameter's length says are touched. */
static int pyvk_length(PyVkCall *call, const PyVkParam *param, int *known, unsigned long long *out)
{
    PyObject *source;
    *known = 0;
    *out = 0;
    switch (param->length_kind) {
    case PYVK_LEN_FIXED:
        *known = 1;
        *out = param->length_fixed;
        return 0;
    case PYVK_LEN_ARG:
    case PYVK_LEN_MEMBER:
        if (param->length_arg >= call->nargs) {
            return 0;
        }
        source = call->args[param->length_arg];
        if (source == Py_None) {
            return 0;
        }
        break;
    default:
        return 0;
    }
    if (param->length_kind == PYVK_LEN_MEMBER) {
        int is_struct = PyObject_IsInstance(source, structure_types);
        PyObject *member;
        if (is_struct <= 0) {
            return is_struct;
        }
        member = PyObject_GetAttrString(source, param->member);
        if (member == NULL) {
            return -1;
        }
        if (pyvk_unsigned(member, UINT64_MAX, out) < 0) {
            Py_DECREF(member);
            return -1;
        }
        Py_DECREF(member);
    } else if (pyvk_unsigned(source, UINT64_MAX, out) < 0) {
        pyvk_rename(call->command, call->command->params[param->length_arg].name);
        return -1;
    }
    *known = 1;
    return 0;
}

static int pyvk_struct_pointer(PyVkCall *call, const PyVkParam *param, PyObject *object, void **out)
{
    PyObject *cls = NULL;
    int matches, address;
    if (object == Py_None) {
        return pyvk_absent_value(call->command, param, 1, out);
    }
    if (PyLong_Check(object)) {
        return pyvk_int_address(call->command, param->name, object, out);
    }
    if (param->type_index >= 0 && strncmp(pyvk_type_names[param->type_index], "VkBase", 6) != 0) {
        cls = pyvk_class(param->type_index, 0);
        if (cls == NULL) {
            return -1;
        }
        matches = PyObject_TypeCheck(object, (PyTypeObject *)cls);
    } else {
        matches = PyObject_IsInstance(object, structure_types);
        if (matches < 0) {
            return -1;
        }
    }
    if (matches) {
        Py_buffer *view = pyvk_view(call, object, PyBUF_SIMPLE);
        if (view == NULL) {
            return -1;
        }
        *out = view->buf;
        return 0;
    }
    address = pyvk_is_address(object);
    if (address < 0) {
        return -1;
    }
    if (address) {
        return pyvk_support_address(object, out);
    }
    pyvk_fail(call->command, PyExc_TypeError, "%s needs a %s, not a %s", param->name,
              param->type_index >= 0 ? pyvk_type_names[param->type_index] : "structure", Py_TYPE(object)->tp_name);
    return -1;
}

static int pyvk_struct_array(PyVkCall *call, const PyVkParam *param, PyObject *object, int known,
                             unsigned long long needed, void **out)
{
    PyObject *cls = pyvk_class(param->type_index, 0);
    Py_ssize_t size = pyvk_struct_size(param->type_index);
    const char *type_name = pyvk_type_names[param->type_index];
    Py_buffer *view;
    int address;
    if (cls == NULL || size <= 0) {
        return -1;
    }
    if (PyObject_TypeCheck(object, (PyTypeObject *)cls)) {
        if (pyvk_count_check(call->command, param->name, 1, known, needed) < 0) {
            return -1;
        }
        view = pyvk_view(call, object, PyBUF_SIMPLE);
        if (view == NULL) {
            return -1;
        }
        *out = view->buf;
        return 0;
    }
    if (PyList_Check(object) || PyTuple_Check(object)) {
        Py_ssize_t count = PySequence_Fast_GET_SIZE(object), index;
        char *block;
        if (pyvk_count_check(call->command, param->name, count, known, needed) < 0) {
            return -1;
        }
        block = pyvk_memory(call, (size_t)count * (size_t)size);
        if (block == NULL) {
            return -1;
        }
        /* The structures stay alive in the list, and so what they point at. */
        Py_INCREF(object);
        if (pyvk_hold(call, object) == NULL) {
            return -1;
        }
        for (index = 0; index < count; index++) {
            PyObject *item = PySequence_Fast_GET_ITEM(object, index);
            Py_buffer element;
            if (!PyObject_TypeCheck(item, (PyTypeObject *)cls)) {
                pyvk_fail(call->command, PyExc_TypeError, "%s needs %s items, not %s", param->name, type_name,
                          Py_TYPE(item)->tp_name);
                return -1;
            }
            if (PyObject_GetBuffer(item, &element, PyBUF_SIMPLE) < 0) {
                return -1;
            }
            memcpy(block + index * size, element.buf, (size_t)(element.len < size ? element.len : size));
            PyBuffer_Release(&element);
        }
        *out = block;
        return 0;
    }
    address = PyObject_IsInstance(object, ctypes_array);
    if (address < 0) {
        return -1;
    }
    if (address) {
        PyObject *element = PyObject_GetAttrString(object, "_type_");
        if (element == NULL) {
            return -1;
        }
        Py_DECREF(element);
        if (element != cls) {
            pyvk_fail(call->command, PyExc_TypeError, "%s needs an array of %s", param->name, type_name);
            return -1;
        }
    } else {
        address = pyvk_is_address(object);
        if (address < 0) {
            return -1;
        }
        if (address) {
            return pyvk_support_address(object, out);
        }
    }
    view = pyvk_view(call, object, PyBUF_C_CONTIGUOUS);
    if (view == NULL) {
        pyvk_rename(call->command, param->name);
        return -1;
    }
    if (pyvk_count_check(call->command, param->name, view->len / size, known, needed) < 0) {
        return -1;
    }
    *out = view->buf;
    return 0;
}

static int pyvk_store(PyVkCall *call, const PyVkParam *param, PyObject *item, char *where)
{
    PyVkValue value;
    if (param->type == PYVK_T_HANDLE || param->type == PYVK_T_DHANDLE) {
        uint64_t handle;
        if (pyvk_handle_value(call->command, param, item, param->type == PYVK_T_DHANDLE, &handle) < 0) {
            return -1;
        }
        if (param->type == PYVK_T_HANDLE) {
            memcpy(where, &handle, sizeof(handle));
        } else {
            void *pointer = (void *)(uintptr_t)handle;
            memcpy(where, &pointer, sizeof(pointer));
        }
        return 0;
    }
    if (pyvk_number(item, param->type, &value) < 0) {
        pyvk_rename(call->command, param->name);
        return -1;
    }
    memcpy(where, &value, pyvk_size(param->type));
    return 0;
}

static int pyvk_array(PyVkCall *call, const PyVkParam *param, PyObject *object, void **out)
{
    unsigned long long needed;
    int known, address, floating;
    size_t size;
    Py_buffer *view;
    char format;
    if (pyvk_length(call, param, &known, &needed) < 0) {
        return -1;
    }
    if (object == Py_None) {
        return pyvk_absent_value(call->command, param, needed, out);
    }
    if (PyLong_Check(object)) {
        return pyvk_int_address(call->command, param->name, object, out);
    }
    if (param->type == PYVK_T_STRUCT) {
        return pyvk_struct_array(call, param, object, known, needed, out);
    }
    size = pyvk_size(param->type);
    if (PyList_Check(object) || PyTuple_Check(object)) {
        Py_ssize_t count = PySequence_Fast_GET_SIZE(object), index;
        char *block;
        if (pyvk_count_check(call->command, param->name, count, known, needed) < 0) {
            return -1;
        }
        block = pyvk_memory(call, (size_t)count * size);
        if (block == NULL) {
            return -1;
        }
        for (index = 0; index < count; index++) {
            /* A conversion may run Python, which may shorten a list. */
            if (index >= PySequence_Fast_GET_SIZE(object)) {
                pyvk_fail(call->command, PyExc_ValueError, "%s changed while it was read", param->name);
                return -1;
            }
            if (pyvk_store(call, param, PySequence_Fast_GET_ITEM(object, index), block + index * size) < 0) {
                return -1;
            }
        }
        *out = block;
        return 0;
    }
    address = pyvk_is_address(object);
    if (address < 0) {
        return -1;
    }
    if (address) {
        return pyvk_support_address(object, out);
    }
    if (!PyObject_CheckBuffer(object)) {
        PyObject *list = pyvk_hold(call, PySequence_List(object));
        if (list == NULL) {
            pyvk_rename(call->command, param->name);
            return -1;
        }
        return pyvk_array(call, param, list, out);
    }
    view = pyvk_view(call, object, PyBUF_C_CONTIGUOUS | PyBUF_FORMAT);
    if (view == NULL) {
        pyvk_rename(call->command, param->name);
        return -1;
    }
    format = view->format && view->format[0] ? view->format[strlen(view->format) - 1] : 'B';
    floating = param->type == PYVK_T_F32 || param->type == PYVK_T_F64;
    if (view->itemsize != 1 &&
        ((size_t)view->itemsize != size || (format == 'f' || format == 'd' || format == 'e') != floating)) {
        /* Another element type: its values are converted one by one. */
        PyObject *flat, *list;
        if (PyObject_HasAttrString(object, "ravel")) {
            flat = PyObject_CallMethod(object, "ravel", NULL);
        } else {
            flat = PyMemoryView_FromObject(object);
        }
        if (flat == NULL) {
            return -1;
        }
        list = PyObject_CallMethod(flat, "tolist", NULL);
        Py_DECREF(flat);
        if (pyvk_hold(call, list) == NULL) {
            return -1;
        }
        return pyvk_array(call, param, list, out);
    }
    if (pyvk_count_check(call->command, param->name, view->len / (Py_ssize_t)size, known, needed) < 0) {
        return -1;
    }
    *out = view->buf;
    return 0;
}

static int pyvk_string_arrays(PyVkCall *call, const PyVkParam *param, PyObject *object, void **out)
{
    unsigned long long needed;
    int known, is_array;
    PyObject *built, *list;
    Py_buffer *view;
    if (pyvk_length(call, param, &known, &needed) < 0) {
        return -1;
    }
    if (object == Py_None) {
        return pyvk_absent_value(call->command, param, needed, out);
    }
    if (PyLong_Check(object)) {
        return pyvk_int_address(call->command, param->name, object, out);
    }
    is_array = PyObject_IsInstance(object, ctypes_array);
    if (is_array < 0) {
        return -1;
    }
    if (is_array) {
        if (pyvk_count_check(call->command, param->name, PyObject_Length(object), known, needed) < 0) {
            return -1;
        }
        Py_INCREF(object);
        built = pyvk_hold(call, object);
    } else {
        list = pyvk_hold(call, PySequence_List(object));
        if (list == NULL) {
            pyvk_rename(call->command, param->name);
            return -1;
        }
        if (pyvk_count_check(call->command, param->name, PyList_GET_SIZE(list), known, needed) < 0) {
            return -1;
        }
        built = pyvk_hold(call, param->op == PYVK_OP_STRINGS
                                    ? PyObject_CallOneArg(support_strings, list)
                                    : PyObject_CallFunction(support_pointers, "sO", param->member, list));
    }
    if (built == NULL) {
        return -1;
    }
    view = pyvk_view(call, built, PyBUF_C_CONTIGUOUS);
    if (view == NULL) {
        return -1;
    }
    *out = view->buf;
    return 0;
}

static int pyvk_input(PyVkCall *call, const PyVkParam *param, PyObject *object, PyVkValue *value)
{
    switch (param->op) {
    case PYVK_OP_VALUE:
        if (pyvk_number(object, param->type, value) < 0) {
            pyvk_rename(call->command, param->name);
            return -1;
        }
        return 0;
    case PYVK_OP_HANDLE: {
        uint64_t handle;
        if (pyvk_handle_value(call->command, param, object, param->type == PYVK_T_DHANDLE, &handle) < 0) {
            return -1;
        }
        if (param->type == PYVK_T_HANDLE) {
            value->u64 = handle;
        } else {
            value->ptr = (void *)(uintptr_t)handle;
        }
        return 0;
    }
    case PYVK_OP_STRUCT:
        return pyvk_struct_pointer(call, param, object, &value->ptr);
    case PYVK_OP_ARRAY:
        return pyvk_array(call, param, object, &value->ptr);
    case PYVK_OP_BYTES: {
        unsigned long long needed;
        int known;
        const void *address;
        if (pyvk_length(call, param, &known, &needed) < 0) {
            return -1;
        }
        if (object == Py_None) {
            return pyvk_absent_value(call->command, param, needed, &value->ptr);
        }
        if (pyvk_readable(call, param->name, object, needed, &address) < 0) {
            return -1;
        }
        value->ptr = (void *)address;
        return 0;
    }
    case PYVK_OP_STRING:
        if (object == Py_None) {
            return pyvk_absent_value(call->command, param, 1, &value->ptr);
        }
        if (PyUnicode_Check(object)) {
            value->ptr = (void *)PyUnicode_AsUTF8(object);
            return value->ptr ? 0 : -1;
        }
        if (PyBytes_Check(object)) {
            value->ptr = PyBytes_AS_STRING(object);
            return 0;
        }
        pyvk_fail(call->command, PyExc_TypeError, "%s needs str or bytes, not %s", param->name,
                  Py_TYPE(object)->tp_name);
        return -1;
    case PYVK_OP_STRINGS:
    case PYVK_OP_POINTERS:
        return pyvk_string_arrays(call, param, object, &value->ptr);
    default:
        return pyvk_writable(call, param->name, object, 0, &value->ptr);
    }
}

/* ------------------------------------------------------------------ *
 * outputs
 * ------------------------------------------------------------------ */
typedef struct {
    int index;
    PyObject *object; /* what the caller gave, or what was made to be filled */
    void *memory;     /* numbers and handles are read back from here */
    unsigned long long count;
    int given;
} PyVkOutput;

/* Memory for `count` elements of the output `param`, in `output`. */
static int pyvk_array_output(PyVkCall *call, const PyVkParam *param, unsigned long long count, PyVkOutput *output,
                             void **out)
{
    size_t size;
    output->count = count;
    if (param->type == PYVK_T_STRUCT) {
        Py_buffer *view;
        output->object = pyvk_hold(
            call, PyObject_CallFunction(support_new_array, "sK", pyvk_type_names[param->type_index], count));
        if (output->object == NULL) {
            return -1;
        }
        view = pyvk_view(call, output->object, PyBUF_C_CONTIGUOUS | PyBUF_WRITABLE);
        if (view == NULL) {
            return -1;
        }
        *out = view->buf;
        return 0;
    }
    size = pyvk_size(param->type);
    if (count > (unsigned long long)(PY_SSIZE_T_MAX / 16)) {
        PyErr_NoMemory();
        return -1;
    }
    output->memory = pyvk_memory(call, (size_t)count * size);
    *out = output->memory;
    return output->memory ? 0 : -1;
}

/* Set up the trailing output at `index`. */
static int pyvk_output(PyVkCall *call, int index, PyVkOutput *output, PyVkValue *value)
{
    const PyVkParam *param = &call->command->params[index];
    PyObject *given = index < call->nargs ? call->args[index] : Py_None;
    unsigned long long needed = 0;
    int known;
    output->index = index;
    output->object = NULL;
    output->memory = NULL;
    output->count = 0;
    output->given = given != Py_None;
    if (param->op == PYVK_OP_OUT_ARRAY || param->op == PYVK_OP_OUT_BYTES) {
        if (pyvk_length(call, param, &known, &needed) < 0) {
            return -1;
        }
    }
    if (output->given) {
        output->object = given;
        switch (param->op) {
        case PYVK_OP_OUT_STRUCT:
            if (pyvk_struct_pointer(call, param, given, &value->ptr) < 0) {
                return -1;
            }
            return pyvk_required_output(call->command, param->name, value->ptr);
        case PYVK_OP_OUT_BYTES:
            return pyvk_writable(call, param->name, given, needed, &value->ptr);
        case PYVK_OP_OUT_ARRAY: {
            Py_ssize_t size = param->type == PYVK_T_STRUCT ? pyvk_struct_size(param->type_index)
                                                           : (Py_ssize_t)pyvk_size(param->type);
            return size < 0 ? -1 : pyvk_writable(call, param->name, given, needed * (unsigned long long)size,
                                                 &value->ptr);
        }
        case PYVK_OP_OUT_POINTER:
            if (pyvk_writable(call, param->name, given, sizeof(void *), &value->ptr) < 0) {
                return -1;
            }
            break;
        default:
            if (pyvk_writable(call, param->name, given, pyvk_size(param->type), &value->ptr) < 0) {
                return -1;
            }
        }
        return pyvk_required_output(call->command, param->name, value->ptr);
    }
    switch (param->op) {
    case PYVK_OP_OUT_STRUCT: {
        PyObject *cls = pyvk_class(param->type_index, 0);
        Py_buffer *view;
        if (cls == NULL) {
            return -1;
        }
        output->object = pyvk_hold(call, PyObject_CallNoArgs(cls));
        if (output->object == NULL) {
            return -1;
        }
        view = pyvk_view(call, output->object, PyBUF_SIMPLE);
        if (view == NULL) {
            return -1;
        }
        value->ptr = view->buf;
        return 0;
    }
    case PYVK_OP_OUT_BYTES:
        if (needed > (unsigned long long)PY_SSIZE_T_MAX) {
            PyErr_NoMemory();
            return -1;
        }
        output->object = pyvk_hold(call, PyBytes_FromStringAndSize(NULL, (Py_ssize_t)needed));
        if (output->object == NULL) {
            return -1;
        }
        memset(PyBytes_AS_STRING(output->object), 0, (size_t)needed);
        value->ptr = PyBytes_AS_STRING(output->object);
        return 0;
    case PYVK_OP_OUT_ARRAY:
        return pyvk_array_output(call, param, needed, output, &value->ptr);
    default:
        output->memory = pyvk_memory(call, sizeof(PyVkValue));
        value->ptr = output->memory;
        return output->memory ? 0 : -1;
    }
}

/* The list of the first `total` elements of an array output. */
static PyObject *pyvk_list(const PyVkParam *param, const PyVkOutput *output, unsigned long long total)
{
    PyObject *list;
    unsigned long long index;
    size_t size;
    if (total > output->count) {
        total = output->count;
    }
    if (param->type == PYVK_T_STRUCT) {
        PyObject *all, *trimmed;
        if (output->object == NULL) {
            return PyList_New(0);
        }
        all = PyObject_CallOneArg(support_elements, output->object);
        if (all == NULL) {
            return NULL;
        }
        trimmed = PyList_GetSlice(all, 0, (Py_ssize_t)total);
        Py_DECREF(all);
        return trimmed;
    }
    size = pyvk_size(param->type);
    list = PyList_New((Py_ssize_t)total);
    if (list == NULL) {
        return NULL;
    }
    for (index = 0; index < total; index++) {
        PyVkValue value;
        PyObject *item;
        memset(&value, 0, sizeof(value));
        memcpy(&value, (const char *)output->memory + index * size, size);
        item = pyvk_wrap(param->type, param->type_index, &value);
        if (item == NULL) {
            Py_DECREF(list);
            return NULL;
        }
        PyList_SET_ITEM(list, (Py_ssize_t)index, item);
    }
    return list;
}

/* The value of the output after the call; a new reference. */
static PyObject *pyvk_output_value(const PyVkCommand *command, const PyVkOutput *output)
{
    const PyVkParam *param = &command->params[output->index];
    PyVkValue value;
    if (output->given) {
        return Py_NewRef(output->object);
    }
    switch (param->op) {
    case PYVK_OP_OUT_STRUCT:
    case PYVK_OP_OUT_BYTES:
        return Py_NewRef(output->object);
    case PYVK_OP_OUT_ARRAY:
        return pyvk_list(param, output, output->count);
    case PYVK_OP_OUT_POINTER:
        memcpy(&value, output->memory, sizeof(value));
        return PyLong_FromVoidPtr(value.ptr);
    default:
        memcpy(&value, output->memory, sizeof(value));
        return pyvk_wrap(param->type, param->type_index, &value);
    }
}

/* ------------------------------------------------------------------ *
 * after the call
 * ------------------------------------------------------------------ */

/* Record the dispatchable handles a successful call wrote. */
static int pyvk_record(const PyVkCommand *command, PyVkTable *table, const PyVkOutput *outputs, int output_count,
                       unsigned long long limit)
{
    int position;
    for (position = 0; position < output_count; position++) {
        const PyVkOutput *output = &outputs[position];
        const PyVkParam *param = &command->params[output->index];
        unsigned long long count, index;
        if (command->registers == PYVK_REG_GROUPS && param->type == PYVK_T_STRUCT && !output->given) {
            PyObject *list = pyvk_list(param, output, limit);
            PyObject *handles = list ? PyObject_CallOneArg(support_group_handles, list) : NULL;
            Py_XDECREF(list);
            if (handles == NULL) {
                return -1;
            }
            for (index = 0; index < (unsigned long long)PyList_GET_SIZE(handles); index++) {
                void *handle = PyLong_AsVoidPtr(PyList_GET_ITEM(handles, (Py_ssize_t)index));
                if (handle != NULL && pyvk_register((uintptr_t)handle, table) < 0) {
                    Py_DECREF(handles);
                    return -1;
                }
            }
            Py_DECREF(handles);
            continue;
        }
        if (param->type != PYVK_T_DHANDLE || output->given || output->memory == NULL) {
            continue;
        }
        count = param->op == PYVK_OP_OUT ? 1 : output->count;
        if (param->op == PYVK_OP_ITEMS && count > limit) {
            count = limit;
        }
        for (index = 0; index < count; index++) {
            void *handle;
            memcpy(&handle, (const char *)output->memory + index * sizeof(void *), sizeof(void *));
            if (handle == NULL) {
                continue;
            }
            if (command->registers == PYVK_REG_INSTANCE) {
                if (pyvk_new_instance(handle) < 0) return -1;
            } else if (command->registers == PYVK_REG_DEVICE) {
                if (pyvk_new_device(handle, table) < 0) return -1;
            } else if (pyvk_register((uintptr_t)handle, table) < 0) {
                return -1;
            }
        }
    }
    return 0;
}

static int pyvk_check(const PyVkCommand *command, const PyVkValue *result)
{
    if (command->result == PYVK_T_I32 && command->result_type_index == -2 && result->i32 < 0) {
        pyvk_raise_through(support_raise_result, Py_BuildValue("(is)", (int)result->i32, command->name));
        return -1;
    }
    return 0;
}

/* result_type_index is -2 for VkResult. */
static int pyvk_is_result(const PyVkCommand *command)
{
    return command->result_type_index == -2;
}

static void pyvk_invoke(const PyVkCommand *command, void *function, const PyVkValue *values, PyVkValue *result)
{
    if (command->flags & PYVK_F_RELEASE_GIL) {
        Py_BEGIN_ALLOW_THREADS
        command->thunk(function, values, result);
        Py_END_ALLOW_THREADS
    } else {
        command->thunk(function, values, result);
    }
}

static PyObject *pyvk_returned(const PyVkCommand *command, const PyVkValue *result, PyObject **produced, int count)
{
    PyObject *tuple;
    int offset, index;
    if (count == 0) {
        if (command->result == PYVK_T_VOID) {
            Py_RETURN_NONE;
        }
        if (command->result == PYVK_T_HANDLE || command->result == PYVK_T_DHANDLE) {
            return pyvk_wrap(command->result, command->result_type_index, result);
        }
        return pyvk_from_number(result, command->result);
    }
    offset = (command->flags & PYVK_F_STATUS) ? 1 : 0;
    if (!offset && count == 1) {
        return Py_NewRef(produced[0]);
    }
    tuple = PyTuple_New(count + offset);
    if (tuple == NULL) {
        return NULL;
    }
    if (offset) {
        PyObject *code = pyvk_from_number(result, command->result);
        if (code == NULL) {
            Py_DECREF(tuple);
            return NULL;
        }
        PyTuple_SET_ITEM(tuple, 0, code);
    }
    for (index = 0; index < count; index++) {
        PyTuple_SET_ITEM(tuple, index + offset, Py_NewRef(produced[index]));
    }
    return tuple;
}

/* Ask how many, then fetch them, again while the answer grows. */
static PyObject *pyvk_enumerate(PyVkCall *call, void *function, PyVkTable *table, PyVkValue *values)
{
    const PyVkCommand *command = call->command;
    PyVkOutput outputs[PYVK_MAX_PARAMS];
    PyObject *produced[PYVK_MAX_PARAMS];
    PyVkValue result, count_value;
    const PyVkParam *count_param = &command->params[command->count];
    int singles = 0, index, position, produced_count = 0, items;
    unsigned long long total = 0, allocated = 0;
    int filled = 0, attempts;
    PyObject *returned = NULL;

    for (index = 0; index < command->count; index++) {
        const PyVkParam *param = &command->params[index];
        if (param->op == PYVK_OP_DISPATCH) {
            continue;
        }
        if (param->op >= PYVK_OP_OUT) {
            if (pyvk_output(call, index, &outputs[singles], &values[index]) < 0) {
                return NULL;
            }
            singles++;
        } else if (pyvk_input(call, param, index < call->nargs ? call->args[index] : Py_None, &values[index]) < 0) {
            return NULL;
        }
    }
    items = command->param_count - command->count - 1;
    values[command->count].ptr = &count_value;
    for (attempts = 0;; attempts++) {
        int mark_views = call->view_count, mark_refs = call->ref_count, mark_blocks = call->block_count;
        size_t mark_used = call->used;
        memset(&count_value, 0, sizeof(count_value));
        memset(&result, 0, sizeof(result));
        for (position = 0; position < items; position++) {
            values[command->count + 1 + position].ptr = NULL;
        }
        pyvk_invoke(command, function, values, &result);
        if (pyvk_check(command, &result) < 0) {
            return NULL;
        }
        total = count_param->type == PYVK_T_SIZE ? count_value.size : count_value.u32;
        filled = 0;
        allocated = total;
        if (total == 0) {
            break;
        }
        for (position = 0; position < items; position++) {
            const PyVkParam *param = &command->params[command->count + 1 + position];
            PyVkOutput *output = &outputs[singles + position];
            PyVkValue *value = &values[command->count + 1 + position];
            output->index = command->count + 1 + position;
            output->object = NULL;
            output->memory = NULL;
            output->given = 0;
            output->count = total;
            if (param->op == PYVK_OP_BLOB) {
                if (total > (unsigned long long)PY_SSIZE_T_MAX) {
                    return PyErr_NoMemory();
                }
                output->object = pyvk_hold(call, PyBytes_FromStringAndSize(NULL, (Py_ssize_t)total));
                if (output->object == NULL) {
                    return NULL;
                }
                memset(PyBytes_AS_STRING(output->object), 0, (size_t)total);
                value->ptr = PyBytes_AS_STRING(output->object);
            } else if (pyvk_array_output(call, param, total, output, &value->ptr) < 0) {
                return NULL;
            }
        }
        filled = 1;
        pyvk_invoke(command, function, values, &result);
        if (pyvk_is_result(command) && result.i32 == VK_RESULT_INCOMPLETE && attempts < 100) {
            /* Release what this attempt held, and ask again. */
            while (call->view_count > mark_views) PyBuffer_Release(&call->views[--call->view_count]);
            while (call->ref_count > mark_refs) Py_DECREF(call->refs[--call->ref_count]);
            while (call->block_count > mark_blocks) PyMem_Free(call->blocks[--call->block_count]);
            call->used = mark_used;
            continue;
        }
        if (pyvk_check(command, &result) < 0) {
            return NULL;
        }
        break;
    }
    total = count_param->type == PYVK_T_SIZE ? count_value.size : count_value.u32;
    if (total > allocated) {
        total = allocated;
    }
    if (filled && command->registers != PYVK_REG_NONE &&
        pyvk_record(command, table, &outputs[singles], items, total) < 0) {
        return NULL;
    }
    for (position = 0; position < singles; position++) {
        produced[produced_count] = pyvk_output_value(command, &outputs[position]);
        if (produced[produced_count] == NULL) {
            goto done;
        }
        produced_count++;
    }
    for (position = 0; position < items; position++) {
        const PyVkParam *param = &command->params[command->count + 1 + position];
        PyObject *value;
        if (param->op == PYVK_OP_BLOB) {
            value = filled ? PyBytes_FromStringAndSize(PyBytes_AS_STRING(outputs[singles + position].object),
                                                       (Py_ssize_t)total)
                           : PyBytes_FromStringAndSize("", 0);
        } else {
            value = filled ? pyvk_list(param, &outputs[singles + position], total) : PyList_New(0);
        }
        if (value == NULL) {
            goto done;
        }
        produced[produced_count++] = value;
    }
    if (produced_count == 1) {
        returned = Py_NewRef(produced[0]);
    } else {
        returned = PyTuple_New(produced_count);
        if (returned != NULL) {
            for (index = 0; index < produced_count; index++) {
                PyTuple_SET_ITEM(returned, index, Py_NewRef(produced[index]));
            }
        }
    }
done:
    while (produced_count) {
        Py_DECREF(produced[--produced_count]);
    }
    return returned;
}

/* Everything after the arguments have been counted and the function found. */
static PyObject *pyvk_perform(PyVkCall *call, void *function, PyVkTable *table, void *dispatch)
{
    const PyVkCommand *command = call->command;
    PyVkValue values[PYVK_MAX_PARAMS];
    PyVkValue result;
    PyVkOutput outputs[PYVK_MAX_PARAMS];
    PyObject *produced[PYVK_MAX_PARAMS];
    PyObject *returned = NULL;
    int index, output_count = 0, produced_count = 0, managed;

    if (command->param_count) {
        values[0].ptr = dispatch;
    }
    if (command->count >= 0 && (call->nargs <= command->count || call->args[command->count] == Py_None)) {
        return pyvk_enumerate(call, function, table, values);
    }
    managed = command->count >= 0;
    for (index = 0; index < command->param_count; index++) {
        const PyVkParam *param = &command->params[index];
        PyObject *object = index < call->nargs ? call->args[index] : NULL;
        if (param->op == PYVK_OP_DISPATCH) {
            values[index].ptr = dispatch;
        } else if (managed && index >= command->count) {
            if (pyvk_writable(call, param->name, object ? object : Py_None, 0, &values[index].ptr) < 0) {
                return NULL;
            }
            /* The count is written even when only counting; the array may be NULL. */
            if (index == command->count && pyvk_required_output(call->command, param->name, values[index].ptr) < 0) {
                return NULL;
            }
        } else if (param->op >= PYVK_OP_OUT) {
            if (pyvk_output(call, index, &outputs[output_count], &values[index]) < 0) {
                return NULL;
            }
            output_count++;
        } else if (object == NULL) {
            memset(&values[index], 0, sizeof(values[index]));
        } else if (pyvk_input(call, param, object, &values[index]) < 0) {
            return NULL;
        }
    }
    memset(&result, 0, sizeof(result));
    pyvk_invoke(command, function, values, &result);
    if (pyvk_check(command, &result) < 0) {
        return NULL;
    }
    if (command->registers != PYVK_REG_NONE && pyvk_record(command, table, outputs, output_count, UINT64_MAX) < 0) {
        return NULL;
    }
    if (command->flags & PYVK_F_FORGETS) {
        pyvk_forget((uintptr_t)dispatch);
    }
    for (index = 0; index < output_count; index++) {
        produced[produced_count] = pyvk_output_value(command, &outputs[index]);
        if (produced[produced_count] == NULL) {
            goto done;
        }
        produced_count++;
    }
    returned = pyvk_returned(command, &result, produced, produced_count);
done:
    while (produced_count) {
        Py_DECREF(produced[--produced_count]);
    }
    return returned;
}

/* ------------------------------------------------------------------ *
 * the command object
 * ------------------------------------------------------------------ */
typedef struct {
    PyObject_HEAD
    vectorcallfunc vectorcall;
    int slot;
} PyVkProc;

/* Place keyword arguments; returns the number of arguments, or -1. */
static Py_ssize_t pyvk_merge(const PyVkCommand *command, PyObject *const *args, Py_ssize_t nargs, PyObject *kwnames,
                             PyObject **merged)
{
    Py_ssize_t named = PyTuple_GET_SIZE(kwnames), index, last = nargs;
    if (nargs > command->param_count) {
        return nargs;
    }
    for (index = 0; index < command->param_count; index++) {
        merged[index] = index < nargs ? args[index] : NULL;
    }
    for (index = 0; index < named; index++) {
        PyObject *name = PyTuple_GET_ITEM(kwnames, index);
        Py_ssize_t position;
        for (position = 0; position < command->param_count; position++) {
            if (PyUnicode_CompareWithASCIIString(name, command->params[position].name) == 0) {
                break;
            }
        }
        if (position == command->param_count) {
            pyvk_fail(command, PyExc_TypeError, "no argument %R", name);
            return -1;
        }
        if (merged[position] != NULL) {
            pyvk_fail(command, PyExc_TypeError, "got %R twice", name);
            return -1;
        }
        merged[position] = args[nargs + index];
        if (position + 1 > last) {
            last = position + 1;
        }
    }
    for (index = 0; index < last; index++) {
        if (merged[index] == NULL) {
            if (index < command->required) {
                pyvk_fail(command, PyExc_TypeError, "the argument '%s' is missing", command->params[index].name);
                return -1;
            }
            merged[index] = Py_None;
        }
    }
    return last;
}

static PyObject *PyVkProc_call(PyObject *self, PyObject *const *args, size_t nargsf, PyObject *kwnames)
{
    int slot = ((PyVkProc *)self)->slot;
    const PyVkCommand *command = &pyvk_commands[slot];
    Py_ssize_t nargs = PyVectorcall_NARGS(nargsf);
    PyObject *merged[PYVK_MAX_PARAMS];
    PyVkTable *table = &global_table;
    void *dispatch = NULL;
    void *function;
    PyVkCall call;
    PyObject *result;

    if (kwnames != NULL && PyTuple_GET_SIZE(kwnames)) {
        nargs = pyvk_merge(command, args, nargs, kwnames, merged);
        if (nargs < 0) {
            return NULL;
        }
        args = merged;
    }
    if (nargs < command->required || nargs > command->param_count) {
        if (command->required == command->param_count) {
            PyErr_Format(PyExc_TypeError, "%s expects %d arguments, got %zd", command->name, command->required, nargs);
        } else {
            PyErr_Format(PyExc_TypeError, "%s expects %d to %d arguments, got %zd", command->name, command->required,
                         command->param_count, nargs);
        }
        return NULL;
    }
    if (command->param_count && command->params[0].op == PYVK_OP_DISPATCH) {
        const PyVkParam *param = &command->params[0];
        uint64_t handle = 0;
        PyObject *object = nargs ? args[0] : Py_None;
        if (object != Py_None && pyvk_handle_value(command, param, object, 1, &handle) < 0) {
            return NULL;
        }
        if (handle == 0) {
            if (!param->optional) {
                PyErr_Format(PyExc_ValueError, "%s needs a %s, not a null handle", command->name,
                             pyvk_type_names[param->type_index]);
                return NULL;
            }
            if (command->flags & PYVK_F_FORGETS) {
                Py_RETURN_NONE;
            }
        } else {
            dispatch = (void *)(uintptr_t)handle;
            table = pyvk_lookup((uintptr_t)handle);
            if (table == NULL) {
                return pyvk_raise_through(support_unregistered,
                                          Py_BuildValue("(sK)", command->name, (unsigned long long)handle));
            }
        }
    }
    function = pyvk_function(table, slot);
    if (function == NULL) {
        if (PyErr_Occurred()) {
            return NULL;
        }
        return pyvk_raise_through(support_missing, Py_BuildValue("(ss)", command->name, command->extension));
    }
    pyvk_call_init(&call, command, args, nargs);
    result = pyvk_perform(&call, function, table, dispatch);
    pyvk_call_release(&call);
    return result;
}

/* The function of the command for `handle`, or the global one for None. */
static PyObject *pyvk_address_of(PyObject *self, PyObject *const *args, Py_ssize_t nargs)
{
    int slot = ((PyVkProc *)self)->slot;
    PyVkTable *table = &global_table;
    void *function;
    if (nargs > 1) {
        PyErr_SetString(PyExc_TypeError, "address() takes at most one handle");
        return NULL;
    }
    if (nargs == 1 && args[0] != Py_None) {
        void *handle = PyLong_AsVoidPtr(args[0]);
        if (PyErr_Occurred()) {
            return NULL;
        }
        table = pyvk_lookup((uintptr_t)handle);
        if (table == NULL) {
            return pyvk_raise_through(
                support_unregistered,
                Py_BuildValue("(sK)", pyvk_commands[slot].name, (unsigned long long)(uintptr_t)handle));
        }
    }
    function = pyvk_function(table, slot);
    if (function == NULL && PyErr_Occurred()) {
        return NULL;
    }
    return PyLong_FromVoidPtr(function);
}

static PyObject *PyVkProc_address(PyObject *self, PyObject *const *args, Py_ssize_t nargs)
{
    return pyvk_address_of(self, args, nargs);
}

static PyObject *PyVkProc_available(PyObject *self, PyObject *const *args, Py_ssize_t nargs)
{
    PyObject *address = pyvk_address_of(self, args, nargs);
    int truth;
    if (address == NULL) {
        return NULL;
    }
    truth = PyObject_IsTrue(address);
    Py_DECREF(address);
    return PyBool_FromLong(truth);
}

static PyObject *PyVkProc_name(PyObject *self, void *closure)
{
    return PyUnicode_FromString(pyvk_commands[((PyVkProc *)self)->slot].name);
}

static PyObject *PyVkProc_doc(PyObject *self, void *closure)
{
    return PyUnicode_FromString(pyvk_commands[((PyVkProc *)self)->slot].signature);
}

static PyObject *PyVkProc_extension(PyObject *self, void *closure)
{
    return PyUnicode_FromString(pyvk_commands[((PyVkProc *)self)->slot].extension);
}

static PyObject *PyVkProc_alias(PyObject *self, void *closure)
{
    return PyUnicode_FromString(pyvk_commands[((PyVkProc *)self)->slot].alias);
}

static PyObject *PyVkProc_arg_names(PyObject *self, void *closure)
{
    const PyVkCommand *command = &pyvk_commands[((PyVkProc *)self)->slot];
    PyObject *names = PyTuple_New(command->param_count);
    int index;
    for (index = 0; names != NULL && index < command->param_count; index++) {
        PyObject *name = PyUnicode_FromString(command->params[index].name);
        if (name == NULL) {
            Py_CLEAR(names);
            break;
        }
        PyTuple_SET_ITEM(names, index, name);
    }
    return names;
}

static PyObject *PyVkProc_repr(PyObject *self)
{
    return PyUnicode_FromFormat("<Vulkan command %s>", pyvk_commands[((PyVkProc *)self)->slot].name);
}

static PyGetSetDef PyVkProc_getset[] = {
    {"__name__", PyVkProc_name, NULL, NULL, NULL},
    {"__qualname__", PyVkProc_name, NULL, NULL, NULL},
    {"__doc__", PyVkProc_doc, NULL, NULL, NULL},
    {"extension", PyVkProc_extension, NULL, NULL, NULL},
    {"alias", PyVkProc_alias, NULL, NULL, NULL},
    {"argNames", PyVkProc_arg_names, NULL, NULL, NULL},
    {NULL, NULL, NULL, NULL, NULL},
};

static PyMethodDef PyVkProc_methods[] = {
    {"address", (PyCFunction)(void (*)(void))PyVkProc_address, METH_FASTCALL,
     "address(handle=None): the function's address for the handle's instance or device, 0 where not provided"},
    {"available", (PyCFunction)(void (*)(void))PyVkProc_available, METH_FASTCALL,
     "available(handle=None): whether the command can be called on the handle"},
    {NULL, NULL, 0, NULL},
};

static PyTypeObject PyVkProc_Type = {
    PyVarObject_HEAD_INIT(NULL, 0)
    .tp_name = "OpenGL_accelerate.vkdispatch.Command",
    .tp_basicsize = sizeof(PyVkProc),
    .tp_flags = Py_TPFLAGS_DEFAULT | Py_TPFLAGS_HAVE_VECTORCALL | Py_TPFLAGS_DISALLOW_INSTANTIATION,
    .tp_vectorcall_offset = offsetof(PyVkProc, vectorcall),
    .tp_call = PyVectorcall_Call,
    .tp_repr = PyVkProc_repr,
    .tp_getset = PyVkProc_getset,
    .tp_methods = PyVkProc_methods,
};

/* ------------------------------------------------------------------ *
 * the module
 * ------------------------------------------------------------------ */
static PyObject *command_cache;

static int pyvk_fetch(PyObject *support, const char *name, PyObject **target)
{
    PyObject *value = PyObject_GetAttrString(support, name);
    if (value == NULL) {
        return -1;
    }
    Py_XSETREF(*target, value);
    return 0;
}

static PyObject *pyvk_configure(PyObject *module, PyObject *args)
{
    PyObject *support, *base, *addresses, *structures, *data, *byref, *ctypes_module;
    if (!PyArg_ParseTuple(args, "OOOOOO", &support, &base, &addresses, &structures, &data, &byref)) {
        return NULL;
    }
    if (pyvk_fetch(support, "new_array", &support_new_array) < 0 ||
        pyvk_fetch(support, "elements", &support_elements) < 0 ||
        pyvk_fetch(support, "strings", &support_strings) < 0 ||
        pyvk_fetch(support, "pointers", &support_pointers) < 0 ||
        pyvk_fetch(support, "address", &support_address) < 0 ||
        pyvk_fetch(support, "struct_class", &support_struct_class) < 0 ||
        pyvk_fetch(support, "handle_class", &support_handle_class) < 0 ||
        pyvk_fetch(support, "loader_address", &support_loader_address) < 0 ||
        pyvk_fetch(support, "raise_result", &support_raise_result) < 0 ||
        pyvk_fetch(support, "missing", &support_missing) < 0 ||
        pyvk_fetch(support, "unregistered", &support_unregistered) < 0 ||
        pyvk_fetch(support, "group_handles", &support_group_handles) < 0) {
        return NULL;
    }
    Py_INCREF(base);
    Py_XSETREF(handle_base, base);
    Py_INCREF(addresses);
    Py_XSETREF(address_types, addresses);
    Py_INCREF(structures);
    Py_XSETREF(structure_types, structures);
    Py_INCREF(data);
    Py_XSETREF(ctypes_data, data);
    Py_INCREF(byref);
    Py_XSETREF(ctypes_byref, byref);
    ctypes_module = PyImport_ImportModule("ctypes");
    if (ctypes_module == NULL) {
        return NULL;
    }
    if (pyvk_fetch(ctypes_module, "Array", &ctypes_array) < 0 ||
        pyvk_fetch(ctypes_module, "sizeof", &ctypes_sizeof) < 0) {
        Py_DECREF(ctypes_module);
        return NULL;
    }
    Py_DECREF(ctypes_module);
    {
        PyObject *flags = PyImport_ImportModule("OpenGL._configflags");
        PyObject *value = flags ? PyObject_GetAttrString(flags, "ARRAY_SIZE_CHECKING") : NULL;
        Py_XDECREF(flags);
        if (value == NULL) {
            return NULL;
        }
        check_sizes = PyObject_IsTrue(value);
        Py_DECREF(value);
    }
    Py_RETURN_NONE;
}

/* The index of the command called `name`, or -1. */
static int pyvk_slot_of(const char *name)
{
    int low = 0, high = pyvk_command_count - 1;
    while (low <= high) {
        int middle = (low + high) / 2;
        int order = strcmp(name, pyvk_commands[middle].name);
        if (order == 0) {
            return middle;
        }
        if (order < 0) {
            high = middle - 1;
        } else {
            low = middle + 1;
        }
    }
    return -1;
}

static PyObject *pyvk_command(PyObject *module, PyObject *name)
{
    const char *text;
    PyObject *found;
    PyVkProc *made;
    int slot;
    if (support_missing == NULL) {
        PyErr_SetString(PyExc_RuntimeError, "vkdispatch.configure has not been called");
        return NULL;
    }
    found = PyDict_GetItemWithError(command_cache, name);
    if (found != NULL) {
        return Py_NewRef(found);
    }
    if (PyErr_Occurred()) {
        return NULL;
    }
    text = PyUnicode_AsUTF8(name);
    if (text == NULL) {
        return NULL;
    }
    slot = pyvk_slot_of(text);
    if (slot < 0) {
        PyErr_SetObject(PyExc_KeyError, name);
        return NULL;
    }
    made = PyObject_New(PyVkProc, &PyVkProc_Type);
    if (made == NULL) {
        return NULL;
    }
    made->vectorcall = PyVkProc_call;
    made->slot = slot;
    if (PyDict_SetItem(command_cache, name, (PyObject *)made) < 0) {
        Py_DECREF(made);
        return NULL;
    }
    return (PyObject *)made;
}

static PyObject *pyvk_adopt(PyObject *module, PyObject *args)
{
    unsigned long long handle, parent;
    const char *kind;
    PyVkTable *table = NULL;
    int status;
    if (!PyArg_ParseTuple(args, "KsK", &handle, &kind, &parent)) {
        return NULL;
    }
    if (strcmp(kind, "instance") == 0) {
        status = pyvk_new_instance((void *)(uintptr_t)handle);
    } else if (strcmp(kind, "device") == 0 || strcmp(kind, "child") == 0) {
        table = pyvk_lookup((uintptr_t)parent);
        if (table == NULL) {
            return pyvk_raise_through(support_unregistered, Py_BuildValue("(sK)", "adopt", parent));
        }
        status = kind[0] == 'd' ? pyvk_new_device((void *)(uintptr_t)handle, table)
                                : pyvk_register((uintptr_t)handle, table);
    } else {
        PyErr_Format(PyExc_ValueError, "kind is 'instance', 'device' or 'child', not '%s'", kind);
        return NULL;
    }
    if (status < 0) {
        return NULL;
    }
    Py_RETURN_NONE;
}

static PyObject *pyvk_forget_handle(PyObject *module, PyObject *argument)
{
    unsigned long long handle = PyLong_AsUnsignedLongLong(argument);
    if (PyErr_Occurred()) {
        return NULL;
    }
    pyvk_forget((uintptr_t)handle);
    Py_RETURN_NONE;
}

static PyObject *pyvk_registered(PyObject *module, PyObject *argument)
{
    unsigned long long handle = PyLong_AsUnsignedLongLong(argument);
    if (PyErr_Occurred()) {
        return NULL;
    }
    return PyBool_FromLong(pyvk_lookup((uintptr_t)handle) != NULL);
}

static PyMethodDef pyvk_module_methods[] = {
    {"configure", pyvk_configure, METH_VARARGS,
     "configure(support, handle_base, address_types, structure_types, ctypes_data, byref_type)"},
    {"command", pyvk_command, METH_O, "command(name): the command object; KeyError for an unknown name"},
    {"adopt", pyvk_adopt, METH_VARARGS, "adopt(handle, kind, parent): register a handle made elsewhere"},
    {"forget", pyvk_forget_handle, METH_O, "forget(handle): drop an instance or device and its handles"},
    {"registered", pyvk_registered, METH_O, "registered(handle): whether commands can be dispatched on it"},
    {NULL, NULL, 0, NULL},
};

static int pyvk_exec(PyObject *module)
{
    if (registry_lock == NULL) {
        registry_lock = PyThread_allocate_lock();
        type_classes = PyMem_RawCalloc((size_t)pyvk_type_count, sizeof(PyObject *));
        type_sizes = PyMem_RawCalloc((size_t)pyvk_type_count, sizeof(Py_ssize_t));
        command_cache = PyDict_New();
        global_table.slots = PyMem_RawCalloc((size_t)pyvk_command_count, sizeof(void *));
    }
    if (registry_lock == NULL || type_classes == NULL || type_sizes == NULL || command_cache == NULL ||
        global_table.slots == NULL) {
        PyErr_NoMemory();
        return -1;
    }
    if (PyType_Ready(&PyVkProc_Type) < 0) {
        return -1;
    }
    if (PyModule_AddStringConstant(module, "__pyopengl_version__", PYOPENGL_VERSION) < 0 ||
        PyModule_AddIntConstant(module, "command_count", pyvk_command_count) < 0) {
        return -1;
    }
    Py_INCREF(&PyVkProc_Type);
    if (PyModule_AddObject(module, "Command", (PyObject *)&PyVkProc_Type) < 0) {
        Py_DECREF(&PyVkProc_Type);
        return -1;
    }
    return 0;
}

static PyModuleDef_Slot pyvk_slots[] = {
    {Py_mod_exec, pyvk_exec},
#ifdef Py_MOD_GIL_NOT_USED
    {Py_mod_gil, Py_MOD_GIL_NOT_USED},
#endif
    {0, NULL},
};

static struct PyModuleDef pyvk_module = {
    PyModuleDef_HEAD_INIT,
    .m_name = "OpenGL_accelerate.vkdispatch",
    .m_doc = "The Vulkan commands of OpenGL.vk, generated from the Khronos registry.",
    .m_size = 0,
    .m_methods = pyvk_module_methods,
    .m_slots = pyvk_slots,
};

PyMODINIT_FUNC PyInit_vkdispatch(void)
{
    return PyModuleDef_Init(&pyvk_module);
}
