"""The names VK_KHR_deferred_host_operations declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_KHR_DEFERRED_HOST_OPERATIONS_EXTENSION_NAME as VK_KHR_DEFERRED_HOST_OPERATIONS_EXTENSION_NAME,
    VK_KHR_DEFERRED_HOST_OPERATIONS_SPEC_VERSION as VK_KHR_DEFERRED_HOST_OPERATIONS_SPEC_VERSION,
    VK_OBJECT_TYPE_DEFERRED_OPERATION_KHR as VK_OBJECT_TYPE_DEFERRED_OPERATION_KHR,
    VK_OPERATION_DEFERRED_KHR as VK_OPERATION_DEFERRED_KHR,
    VK_OPERATION_NOT_DEFERRED_KHR as VK_OPERATION_NOT_DEFERRED_KHR,
    VK_THREAD_DONE_KHR as VK_THREAD_DONE_KHR,
    VK_THREAD_IDLE_KHR as VK_THREAD_IDLE_KHR,
    VkDeferredOperationKHR as VkDeferredOperationKHR,
    vkCreateDeferredOperationKHR as vkCreateDeferredOperationKHR,
    vkDeferredOperationJoinKHR as vkDeferredOperationJoinKHR,
    vkDestroyDeferredOperationKHR as vkDestroyDeferredOperationKHR,
    vkGetDeferredOperationMaxConcurrencyKHR as vkGetDeferredOperationMaxConcurrencyKHR,
    vkGetDeferredOperationResultKHR as vkGetDeferredOperationResultKHR,
)

def vkInitDeferredHostOperationsKHR(physicalDevice: int | None = None) -> bool: ...
