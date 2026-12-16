/* PyOpenGL Vulkan commands in C: the declarations the generated tables use.
 *
 * Each command is a row of parameter descriptions and one generated function
 * that makes the typed call.  The runtime converts the arguments from the
 * descriptions, so the semantics are written once, and match the ctypes
 * implementation in OpenGL/_vk/ctypes_impl.py.
 *
 * No Vulkan headers are included: a command takes numbers, handles and
 * addresses, and the structures behind the addresses are ctypes objects.
 */
#ifndef PYVK_H
#define PYVK_H

#define PY_SSIZE_T_CLEAN
#include <Python.h>
#include <stddef.h>
#include <stdint.h>

#if defined(_WIN32)
#define PYVK_API __stdcall
#else
#define PYVK_API
#endif

/* The most parameters any command takes; the generator checks it. */
#define PYVK_MAX_PARAMS 32

typedef union {
    int8_t i8;
    uint8_t u8;
    int16_t i16;
    uint16_t u16;
    int32_t i32;
    uint32_t u32;
    int64_t i64;
    uint64_t u64;
    float f32;
    double f64;
    size_t size;
    int int_;
    unsigned long ulong_;
    void *ptr;
} PyVkValue;

typedef void (*PyVkThunk)(void *function, const PyVkValue *v, PyVkValue *result);

/* In the order of vkdispatch.model.OPERATIONS. */
enum {
    PYVK_OP_DISPATCH,
    PYVK_OP_VALUE,
    PYVK_OP_HANDLE,
    PYVK_OP_STRUCT,
    PYVK_OP_ARRAY,
    PYVK_OP_BYTES,
    PYVK_OP_STRING,
    PYVK_OP_STRINGS,
    PYVK_OP_POINTERS,
    PYVK_OP_ADDRESS,
    PYVK_OP_OUT,
    PYVK_OP_OUT_POINTER,
    PYVK_OP_OUT_STRUCT,
    PYVK_OP_OUT_ARRAY,
    PYVK_OP_OUT_BYTES,
    PYVK_OP_COUNT,
    PYVK_OP_ITEMS,
    PYVK_OP_BLOB
};

/* The types a value, an element or a result can be. */
enum {
    PYVK_T_VOID,
    PYVK_T_I8,
    PYVK_T_U8,
    PYVK_T_I16,
    PYVK_T_U16,
    PYVK_T_I32,
    PYVK_T_U32,
    PYVK_T_I64,
    PYVK_T_U64,
    PYVK_T_F32,
    PYVK_T_F64,
    PYVK_T_SIZE,
    PYVK_T_INT,
    PYVK_T_ULONG,
    PYVK_T_PTR,
    PYVK_T_HANDLE,  /* non-dispatchable: 64 bits */
    PYVK_T_DHANDLE, /* dispatchable: a pointer */
    PYVK_T_STRUCT,
    PYVK_T_OPAQUE,
    PYVK_T_CHAR
};

enum { PYVK_LEN_NONE, PYVK_LEN_ARG, PYVK_LEN_MEMBER, PYVK_LEN_FIXED };

enum { PYVK_REG_NONE, PYVK_REG_INSTANCE, PYVK_REG_DEVICE, PYVK_REG_CHILD, PYVK_REG_GROUPS };

#define PYVK_F_RELEASE_GIL 1
#define PYVK_F_STATUS 2
#define PYVK_F_FORGETS 4

typedef struct {
    const char *name;
    uint8_t op;
    uint8_t type;
    uint8_t optional;
    uint8_t length_kind;
    int16_t length_arg;
    uint32_t length_fixed;
    /* The member a PYVK_LEN_MEMBER length reads, or the element token of a
     * PYVK_OP_POINTERS parameter. */
    const char *member;
    int16_t type_index; /* into pyvk_type_names, or -1 */
} PyVkParam;

typedef struct {
    const char *name;
    const char *signature;
    const char *extension;
    const char *alias;
    const PyVkParam *params;
    uint8_t param_count;
    uint8_t required;
    uint8_t result;
    uint8_t flags;
    uint8_t registers;
    int8_t count; /* the count of an enumeration, or -1 */
    int16_t result_type_index;
    PyVkThunk thunk;
} PyVkCommand;

/* generated: sorted by name, and a command's index is its slot */
extern const PyVkCommand pyvk_commands[];
extern const int pyvk_command_count;
extern const char *const pyvk_type_names[];
extern const int pyvk_type_count;

#endif /* PYVK_H */
