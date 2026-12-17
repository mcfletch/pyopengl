"""The names VK_NV_cuda_kernel_launch declares -- generated; regenerate with src/regenerate_vk.py."""

from OpenGL.vk import (
    VK_DEBUG_REPORT_OBJECT_TYPE_CUDA_FUNCTION_NV_EXT as VK_DEBUG_REPORT_OBJECT_TYPE_CUDA_FUNCTION_NV_EXT,
    VK_DEBUG_REPORT_OBJECT_TYPE_CUDA_MODULE_NV_EXT as VK_DEBUG_REPORT_OBJECT_TYPE_CUDA_MODULE_NV_EXT,
    VK_NV_CUDA_KERNEL_LAUNCH_EXTENSION_NAME as VK_NV_CUDA_KERNEL_LAUNCH_EXTENSION_NAME,
    VK_NV_CUDA_KERNEL_LAUNCH_SPEC_VERSION as VK_NV_CUDA_KERNEL_LAUNCH_SPEC_VERSION,
    VK_OBJECT_TYPE_CUDA_FUNCTION_NV as VK_OBJECT_TYPE_CUDA_FUNCTION_NV,
    VK_OBJECT_TYPE_CUDA_MODULE_NV as VK_OBJECT_TYPE_CUDA_MODULE_NV,
    VK_STRUCTURE_TYPE_CUDA_FUNCTION_CREATE_INFO_NV as VK_STRUCTURE_TYPE_CUDA_FUNCTION_CREATE_INFO_NV,
    VK_STRUCTURE_TYPE_CUDA_LAUNCH_INFO_NV as VK_STRUCTURE_TYPE_CUDA_LAUNCH_INFO_NV,
    VK_STRUCTURE_TYPE_CUDA_MODULE_CREATE_INFO_NV as VK_STRUCTURE_TYPE_CUDA_MODULE_CREATE_INFO_NV,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_CUDA_KERNEL_LAUNCH_FEATURES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_CUDA_KERNEL_LAUNCH_FEATURES_NV,
    VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_CUDA_KERNEL_LAUNCH_PROPERTIES_NV as VK_STRUCTURE_TYPE_PHYSICAL_DEVICE_CUDA_KERNEL_LAUNCH_PROPERTIES_NV,
    VkCudaFunctionCreateInfoNV as VkCudaFunctionCreateInfoNV,
    VkCudaFunctionNV as VkCudaFunctionNV,
    VkCudaLaunchInfoNV as VkCudaLaunchInfoNV,
    VkCudaModuleCreateInfoNV as VkCudaModuleCreateInfoNV,
    VkCudaModuleNV as VkCudaModuleNV,
    VkPhysicalDeviceCudaKernelLaunchFeaturesNV as VkPhysicalDeviceCudaKernelLaunchFeaturesNV,
    VkPhysicalDeviceCudaKernelLaunchPropertiesNV as VkPhysicalDeviceCudaKernelLaunchPropertiesNV,
    vkCmdCudaLaunchKernelNV as vkCmdCudaLaunchKernelNV,
    vkCreateCudaFunctionNV as vkCreateCudaFunctionNV,
    vkCreateCudaModuleNV as vkCreateCudaModuleNV,
    vkDestroyCudaFunctionNV as vkDestroyCudaFunctionNV,
    vkDestroyCudaModuleNV as vkDestroyCudaModuleNV,
    vkGetCudaModuleCacheNV as vkGetCudaModuleCacheNV,
)

def vkInitCudaKernelLaunchNV(physicalDevice: int | None = None) -> bool: ...
