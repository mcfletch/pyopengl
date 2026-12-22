"""The types of Vulkan: handles, structures, unions and the scalar types.

Generated; regenerate with src/regenerate_vk.py.  A scalar type name stands for
``int``: an enumeration or a flags type is a number to the commands that take
it.  A handle type is an ``int`` of its own kind; a command takes a plain
integer where it takes a handle.
"""

import ctypes
import sys
from collections.abc import Sequence
from typing import Any, ClassVar, TypeAlias

if sys.version_info >= (3, 12):
    from collections.abc import Buffer
else:  # PEP 688 arrived in 3.12.
    from typing_extensions import Buffer

class VkHandle(int):
    dispatchable: ClassVar[bool]

class VkConstant(int):
    name: str
    def __new__(cls, name: str, value: int) -> VkConstant: ...

def make_api_version(variant: int, major: int, minor: int, patch: int) -> int: ...
def make_version(major: int, minor: int, patch: int) -> int: ...
def api_version_variant(version: int) -> int: ...
def api_version_major(version: int) -> int: ...
def api_version_minor(version: int) -> int: ...
def api_version_patch(version: int) -> int: ...

VK_MAKE_VERSION = make_version
VK_MAKE_API_VERSION = make_api_version
VK_VERSION_MAJOR = api_version_major
VK_VERSION_MINOR = api_version_minor
VK_VERSION_PATCH = api_version_patch
VK_API_VERSION_VARIANT = api_version_variant
VK_API_VERSION_MAJOR = api_version_major
VK_API_VERSION_MINOR = api_version_minor
VK_API_VERSION_PATCH = api_version_patch


StdVideoAV1ChromaSamplePosition: TypeAlias = int
StdVideoAV1ColorPrimaries: TypeAlias = int
StdVideoAV1FrameRestorationType: TypeAlias = int
StdVideoAV1FrameType: TypeAlias = int
StdVideoAV1InterpolationFilter: TypeAlias = int
StdVideoAV1Level: TypeAlias = int
StdVideoAV1MatrixCoefficients: TypeAlias = int
StdVideoAV1Profile: TypeAlias = int
StdVideoAV1ReferenceName: TypeAlias = int
StdVideoAV1TransferCharacteristics: TypeAlias = int
StdVideoAV1TxMode: TypeAlias = int
StdVideoDecodeH264FieldOrderCount: TypeAlias = int
StdVideoH264AspectRatioIdc: TypeAlias = int
StdVideoH264CabacInitIdc: TypeAlias = int
StdVideoH264ChromaFormatIdc: TypeAlias = int
StdVideoH264DisableDeblockingFilterIdc: TypeAlias = int
StdVideoH264LevelIdc: TypeAlias = int
StdVideoH264MemMgmtControlOp: TypeAlias = int
StdVideoH264ModificationOfPicNumsIdc: TypeAlias = int
StdVideoH264NonVclNaluType: TypeAlias = int
StdVideoH264PictureType: TypeAlias = int
StdVideoH264PocType: TypeAlias = int
StdVideoH264ProfileIdc: TypeAlias = int
StdVideoH264SliceType: TypeAlias = int
StdVideoH264WeightedBipredIdc: TypeAlias = int
StdVideoH265AspectRatioIdc: TypeAlias = int
StdVideoH265ChromaFormatIdc: TypeAlias = int
StdVideoH265LevelIdc: TypeAlias = int
StdVideoH265PictureType: TypeAlias = int
StdVideoH265ProfileIdc: TypeAlias = int
StdVideoH265SliceType: TypeAlias = int
StdVideoVP9ColorSpace: TypeAlias = int
StdVideoVP9FrameType: TypeAlias = int
StdVideoVP9InterpolationFilter: TypeAlias = int
StdVideoVP9Level: TypeAlias = int
StdVideoVP9Profile: TypeAlias = int
StdVideoVP9ReferenceName: TypeAlias = int
VkAccelerationStructureBuildTypeKHR: TypeAlias = int
VkAccelerationStructureCompatibilityKHR: TypeAlias = int
VkAccelerationStructureCreateFlagBitsKHR: TypeAlias = int
VkAccelerationStructureCreateFlagsKHR: TypeAlias = int
VkAccelerationStructureMemoryRequirementsTypeNV: TypeAlias = int
VkAccelerationStructureMotionInfoFlagsNV: TypeAlias = int
VkAccelerationStructureMotionInstanceFlagsNV: TypeAlias = int
VkAccelerationStructureMotionInstanceTypeNV: TypeAlias = int
VkAccelerationStructureSerializedBlockTypeKHR: TypeAlias = int
VkAccelerationStructureTypeKHR: TypeAlias = int
VkAccessFlagBits: TypeAlias = int
VkAccessFlagBits2: TypeAlias = int
VkAccessFlagBits3KHR: TypeAlias = int
VkAccessFlags: TypeAlias = int
VkAccessFlags2: TypeAlias = int
VkAccessFlags3KHR: TypeAlias = int
VkAcquireProfilingLockFlagBitsKHR: TypeAlias = int
VkAcquireProfilingLockFlagsKHR: TypeAlias = int
VkAddressCommandFlagBitsKHR: TypeAlias = int
VkAddressCommandFlagsKHR: TypeAlias = int
VkAddressCopyFlagBitsKHR: TypeAlias = int
VkAddressCopyFlagsKHR: TypeAlias = int
VkAndroidSurfaceCreateFlagsKHR: TypeAlias = int
VkAntiLagModeAMD: TypeAlias = int
VkAntiLagStageAMD: TypeAlias = int
VkAttachmentDescriptionFlagBits: TypeAlias = int
VkAttachmentDescriptionFlags: TypeAlias = int
VkAttachmentLoadOp: TypeAlias = int
VkAttachmentStoreOp: TypeAlias = int
VkBlendFactor: TypeAlias = int
VkBlendOp: TypeAlias = int
VkBlendOverlapEXT: TypeAlias = int
VkBlockMatchWindowCompareModeQCOM: TypeAlias = int
VkBool32: TypeAlias = int
VkBorderColor: TypeAlias = int
VkBufferCreateFlagBits: TypeAlias = int
VkBufferCreateFlags: TypeAlias = int
VkBufferUsageFlagBits: TypeAlias = int
VkBufferUsageFlagBits2: TypeAlias = int
VkBufferUsageFlags: TypeAlias = int
VkBufferUsageFlags2: TypeAlias = int
VkBufferViewCreateFlags: TypeAlias = int
VkBuildAccelerationStructureFlagBitsKHR: TypeAlias = int
VkBuildAccelerationStructureFlagsKHR: TypeAlias = int
VkBuildAccelerationStructureModeKHR: TypeAlias = int
VkBuildMicromapFlagBitsEXT: TypeAlias = int
VkBuildMicromapFlagsEXT: TypeAlias = int
VkBuildMicromapModeEXT: TypeAlias = int
VkChromaLocation: TypeAlias = int
VkClusterAccelerationStructureAddressResolutionFlagBitsNV: TypeAlias = int
VkClusterAccelerationStructureAddressResolutionFlagsNV: TypeAlias = int
VkClusterAccelerationStructureClusterFlagBitsNV: TypeAlias = int
VkClusterAccelerationStructureClusterFlagsNV: TypeAlias = int
VkClusterAccelerationStructureGeometryFlagBitsNV: TypeAlias = int
VkClusterAccelerationStructureGeometryFlagsNV: TypeAlias = int
VkClusterAccelerationStructureIndexFormatFlagBitsNV: TypeAlias = int
VkClusterAccelerationStructureIndexFormatFlagsNV: TypeAlias = int
VkClusterAccelerationStructureOpModeNV: TypeAlias = int
VkClusterAccelerationStructureOpTypeNV: TypeAlias = int
VkClusterAccelerationStructureTypeNV: TypeAlias = int
VkCoarseSampleOrderTypeNV: TypeAlias = int
VkColorComponentFlagBits: TypeAlias = int
VkColorComponentFlags: TypeAlias = int
VkColorSpaceKHR: TypeAlias = int
VkCommandBufferLevel: TypeAlias = int
VkCommandBufferResetFlagBits: TypeAlias = int
VkCommandBufferResetFlags: TypeAlias = int
VkCommandBufferUsageFlagBits: TypeAlias = int
VkCommandBufferUsageFlags: TypeAlias = int
VkCommandPoolCreateFlagBits: TypeAlias = int
VkCommandPoolCreateFlags: TypeAlias = int
VkCommandPoolResetFlagBits: TypeAlias = int
VkCommandPoolResetFlags: TypeAlias = int
VkCommandPoolTrimFlags: TypeAlias = int
VkCompareOp: TypeAlias = int
VkComponentSwizzle: TypeAlias = int
VkComponentTypeKHR: TypeAlias = int
VkCompositeAlphaFlagBitsKHR: TypeAlias = int
VkCompositeAlphaFlagsKHR: TypeAlias = int
VkCompressedTriangleFormatAMDX: TypeAlias = int
VkConditionalRenderingFlagBitsEXT: TypeAlias = int
VkConditionalRenderingFlagsEXT: TypeAlias = int
VkConservativeRasterizationModeEXT: TypeAlias = int
VkCooperativeMatrixFlagBitsEXT: TypeAlias = int
VkCooperativeMatrixFlagsEXT: TypeAlias = int
VkCooperativeVectorMatrixLayoutEXT: TypeAlias = int
VkCopyAccelerationStructureModeKHR: TypeAlias = int
VkCopyMicromapModeEXT: TypeAlias = int
VkCoverageModulationModeNV: TypeAlias = int
VkCoverageReductionModeNV: TypeAlias = int
VkCubicFilterWeightsQCOM: TypeAlias = int
VkCullModeFlagBits: TypeAlias = int
VkCullModeFlags: TypeAlias = int
VkDataGraphModelCacheTypeQCOM: TypeAlias = int
VkDataGraphOpticalFlowCreateFlagBitsARM: TypeAlias = int
VkDataGraphOpticalFlowCreateFlagsARM: TypeAlias = int
VkDataGraphOpticalFlowExecuteFlagBitsARM: TypeAlias = int
VkDataGraphOpticalFlowExecuteFlagsARM: TypeAlias = int
VkDataGraphOpticalFlowGridSizeFlagBitsARM: TypeAlias = int
VkDataGraphOpticalFlowGridSizeFlagsARM: TypeAlias = int
VkDataGraphOpticalFlowImageUsageFlagBitsARM: TypeAlias = int
VkDataGraphOpticalFlowImageUsageFlagsARM: TypeAlias = int
VkDataGraphOpticalFlowPerformanceLevelARM: TypeAlias = int
VkDataGraphPipelineDispatchFlagBitsARM: TypeAlias = int
VkDataGraphPipelineDispatchFlagsARM: TypeAlias = int
VkDataGraphPipelineNodeConnectionTypeARM: TypeAlias = int
VkDataGraphPipelineNodeTypeARM: TypeAlias = int
VkDataGraphPipelinePropertyARM: TypeAlias = int
VkDataGraphPipelineSessionBindPointARM: TypeAlias = int
VkDataGraphPipelineSessionBindPointTypeARM: TypeAlias = int
VkDataGraphPipelineSessionCreateFlagBitsARM: TypeAlias = int
VkDataGraphPipelineSessionCreateFlagsARM: TypeAlias = int
VkDataGraphTOSALevelARM: TypeAlias = int
VkDataGraphTOSAQualityFlagBitsARM: TypeAlias = int
VkDataGraphTOSAQualityFlagsARM: TypeAlias = int
VkDebugReportFlagBitsEXT: TypeAlias = int
VkDebugReportFlagsEXT: TypeAlias = int
VkDebugReportObjectTypeEXT: TypeAlias = int
VkDebugUtilsMessageSeverityFlagBitsEXT: TypeAlias = int
VkDebugUtilsMessageSeverityFlagsEXT: TypeAlias = int
VkDebugUtilsMessageTypeFlagBitsEXT: TypeAlias = int
VkDebugUtilsMessageTypeFlagsEXT: TypeAlias = int
VkDebugUtilsMessengerCallbackDataFlagsEXT: TypeAlias = int
VkDebugUtilsMessengerCreateFlagsEXT: TypeAlias = int
VkDefaultVertexAttributeValueKHR: TypeAlias = int
VkDependencyFlagBits: TypeAlias = int
VkDependencyFlags: TypeAlias = int
VkDepthBiasRepresentationEXT: TypeAlias = int
VkDepthClampModeEXT: TypeAlias = int
VkDescriptorBindingFlagBits: TypeAlias = int
VkDescriptorBindingFlags: TypeAlias = int
VkDescriptorMappingSourceEXT: TypeAlias = int
VkDescriptorPoolCreateFlagBits: TypeAlias = int
VkDescriptorPoolCreateFlags: TypeAlias = int
VkDescriptorPoolResetFlags: TypeAlias = int
VkDescriptorSetLayoutCreateFlagBits: TypeAlias = int
VkDescriptorSetLayoutCreateFlags: TypeAlias = int
VkDescriptorType: TypeAlias = int
VkDescriptorUpdateTemplateCreateFlags: TypeAlias = int
VkDescriptorUpdateTemplateType: TypeAlias = int
VkDeviceAddress: TypeAlias = int
VkDeviceAddressBindingFlagBitsEXT: TypeAlias = int
VkDeviceAddressBindingFlagsEXT: TypeAlias = int
VkDeviceAddressBindingTypeEXT: TypeAlias = int
VkDeviceCreateFlagBits: TypeAlias = int
VkDeviceCreateFlags: TypeAlias = int
VkDeviceDiagnosticsConfigFlagBitsNV: TypeAlias = int
VkDeviceDiagnosticsConfigFlagsNV: TypeAlias = int
VkDeviceEventTypeEXT: TypeAlias = int
VkDeviceFaultAddressTypeKHR: TypeAlias = int
VkDeviceFaultFlagBitsKHR: TypeAlias = int
VkDeviceFaultFlagsKHR: TypeAlias = int
VkDeviceFaultVendorBinaryHeaderVersionKHR: TypeAlias = int
VkDeviceGroupPresentModeFlagBitsKHR: TypeAlias = int
VkDeviceGroupPresentModeFlagsKHR: TypeAlias = int
VkDeviceMemoryReportEventTypeEXT: TypeAlias = int
VkDeviceMemoryReportFlagsEXT: TypeAlias = int
VkDeviceQueueCreateFlagBits: TypeAlias = int
VkDeviceQueueCreateFlags: TypeAlias = int
VkDeviceSize: TypeAlias = int
VkDirectDriverLoadingFlagsLUNARG: TypeAlias = int
VkDirectDriverLoadingModeLUNARG: TypeAlias = int
VkDirectFBSurfaceCreateFlagsEXT: TypeAlias = int
VkDiscardRectangleModeEXT: TypeAlias = int
VkDisplacementMicromapFormatNV: TypeAlias = int
VkDisplayEventTypeEXT: TypeAlias = int
VkDisplayModeCreateFlagsKHR: TypeAlias = int
VkDisplayPlaneAlphaFlagBitsKHR: TypeAlias = int
VkDisplayPlaneAlphaFlagsKHR: TypeAlias = int
VkDisplayPowerStateEXT: TypeAlias = int
VkDisplaySurfaceCreateFlagsKHR: TypeAlias = int
VkDisplaySurfaceStereoTypeNV: TypeAlias = int
VkDriverId: TypeAlias = int
VkDynamicState: TypeAlias = int
VkEventCreateFlagBits: TypeAlias = int
VkEventCreateFlags: TypeAlias = int
VkExportMetalObjectTypeFlagBitsEXT: TypeAlias = int
VkExportMetalObjectTypeFlagsEXT: TypeAlias = int
VkExternalFenceFeatureFlagBits: TypeAlias = int
VkExternalFenceFeatureFlags: TypeAlias = int
VkExternalFenceHandleTypeFlagBits: TypeAlias = int
VkExternalFenceHandleTypeFlags: TypeAlias = int
VkExternalMemoryFeatureFlagBits: TypeAlias = int
VkExternalMemoryFeatureFlagBitsNV: TypeAlias = int
VkExternalMemoryFeatureFlags: TypeAlias = int
VkExternalMemoryFeatureFlagsNV: TypeAlias = int
VkExternalMemoryHandleTypeFlagBits: TypeAlias = int
VkExternalMemoryHandleTypeFlagBitsNV: TypeAlias = int
VkExternalMemoryHandleTypeFlags: TypeAlias = int
VkExternalMemoryHandleTypeFlagsNV: TypeAlias = int
VkExternalSemaphoreFeatureFlagBits: TypeAlias = int
VkExternalSemaphoreFeatureFlags: TypeAlias = int
VkExternalSemaphoreHandleTypeFlagBits: TypeAlias = int
VkExternalSemaphoreHandleTypeFlags: TypeAlias = int
VkFaultLevel: TypeAlias = int
VkFaultQueryBehavior: TypeAlias = int
VkFaultType: TypeAlias = int
VkFenceCreateFlagBits: TypeAlias = int
VkFenceCreateFlags: TypeAlias = int
VkFenceImportFlagBits: TypeAlias = int
VkFenceImportFlags: TypeAlias = int
VkFilter: TypeAlias = int
VkFlags: TypeAlias = int
VkFlags64: TypeAlias = int
VkFormat: TypeAlias = int
VkFormatFeatureFlagBits: TypeAlias = int
VkFormatFeatureFlagBits2: TypeAlias = int
VkFormatFeatureFlagBits4KHR: TypeAlias = int
VkFormatFeatureFlags: TypeAlias = int
VkFormatFeatureFlags2: TypeAlias = int
VkFormatFeatureFlags4KHR: TypeAlias = int
VkFragmentShadingRateCombinerOpKHR: TypeAlias = int
VkFragmentShadingRateNV: TypeAlias = int
VkFragmentShadingRateTypeNV: TypeAlias = int
VkFrameBoundaryFlagBitsEXT: TypeAlias = int
VkFrameBoundaryFlagsEXT: TypeAlias = int
VkFramebufferCreateFlagBits: TypeAlias = int
VkFramebufferCreateFlags: TypeAlias = int
VkFrontFace: TypeAlias = int
VkFullScreenExclusiveEXT: TypeAlias = int
VkGeometryFlagBitsKHR: TypeAlias = int
VkGeometryFlagsKHR: TypeAlias = int
VkGeometryInstanceFlagBitsKHR: TypeAlias = int
VkGeometryInstanceFlagsKHR: TypeAlias = int
VkGeometryTypeKHR: TypeAlias = int
VkGpaDeviceClockModeAMD: TypeAlias = int
VkGpaPerfBlockAMD: TypeAlias = int
VkGpaPerfBlockPropertiesFlagsAMD: TypeAlias = int
VkGpaSampleTypeAMD: TypeAlias = int
VkGpaSqShaderStageFlagBitsAMD: TypeAlias = int
VkGpaSqShaderStageFlagsAMD: TypeAlias = int
VkGraphicsPipelineLibraryFlagBitsEXT: TypeAlias = int
VkGraphicsPipelineLibraryFlagsEXT: TypeAlias = int
VkHdrSmpteSt209450PowerPreferenceGOOGLE: TypeAlias = int
VkHeadlessSurfaceCreateFlagsEXT: TypeAlias = int
VkHostImageCopyFlagBits: TypeAlias = int
VkHostImageCopyFlags: TypeAlias = int
VkIOSSurfaceCreateFlagsMVK: TypeAlias = int
VkImageAspectFlagBits: TypeAlias = int
VkImageAspectFlags: TypeAlias = int
VkImageCompressionFixedRateFlagBitsEXT: TypeAlias = int
VkImageCompressionFixedRateFlagsEXT: TypeAlias = int
VkImageCompressionFlagBitsEXT: TypeAlias = int
VkImageCompressionFlagsEXT: TypeAlias = int
VkImageConstraintsInfoFlagBitsFUCHSIA: TypeAlias = int
VkImageConstraintsInfoFlagsFUCHSIA: TypeAlias = int
VkImageCreateFlagBits: TypeAlias = int
VkImageCreateFlagBits2KHR: TypeAlias = int
VkImageCreateFlags: TypeAlias = int
VkImageCreateFlags2KHR: TypeAlias = int
VkImageFormatConstraintsFlagBitsFUCHSIA: TypeAlias = int
VkImageFormatConstraintsFlagsFUCHSIA: TypeAlias = int
VkImageLayout: TypeAlias = int
VkImagePipeSurfaceCreateFlagsFUCHSIA: TypeAlias = int
VkImageTiling: TypeAlias = int
VkImageTilingControlEXT: TypeAlias = int
VkImageType: TypeAlias = int
VkImageUsageFlagBits: TypeAlias = int
VkImageUsageFlagBits2KHR: TypeAlias = int
VkImageUsageFlags: TypeAlias = int
VkImageUsageFlags2KHR: TypeAlias = int
VkImageViewCreateFlagBits: TypeAlias = int
VkImageViewCreateFlags: TypeAlias = int
VkImageViewType: TypeAlias = int
VkIndexType: TypeAlias = int
VkIndirectCommandsInputModeFlagBitsEXT: TypeAlias = int
VkIndirectCommandsInputModeFlagsEXT: TypeAlias = int
VkIndirectCommandsLayoutUsageFlagBitsEXT: TypeAlias = int
VkIndirectCommandsLayoutUsageFlagBitsNV: TypeAlias = int
VkIndirectCommandsLayoutUsageFlagsEXT: TypeAlias = int
VkIndirectCommandsLayoutUsageFlagsNV: TypeAlias = int
VkIndirectCommandsTokenTypeEXT: TypeAlias = int
VkIndirectCommandsTokenTypeNV: TypeAlias = int
VkIndirectExecutionSetInfoTypeEXT: TypeAlias = int
VkIndirectStateFlagBitsNV: TypeAlias = int
VkIndirectStateFlagsNV: TypeAlias = int
VkInstanceCreateFlagBits: TypeAlias = int
VkInstanceCreateFlags: TypeAlias = int
VkInternalAllocationType: TypeAlias = int
VkLatencyMarkerNV: TypeAlias = int
VkLayerSettingTypeEXT: TypeAlias = int
VkLayeredDriverUnderlyingApiMSFT: TypeAlias = int
VkLineRasterizationMode: TypeAlias = int
VkLogicOp: TypeAlias = int
VkMacOSSurfaceCreateFlagsMVK: TypeAlias = int
VkMemoryAllocateFlagBits: TypeAlias = int
VkMemoryAllocateFlags: TypeAlias = int
VkMemoryDecompressionMethodFlagBitsEXT: TypeAlias = int
VkMemoryDecompressionMethodFlagsEXT: TypeAlias = int
VkMemoryHeapFlagBits: TypeAlias = int
VkMemoryHeapFlags: TypeAlias = int
VkMemoryMapFlagBits: TypeAlias = int
VkMemoryMapFlags: TypeAlias = int
VkMemoryOverallocationBehaviorAMD: TypeAlias = int
VkMemoryPropertyFlagBits: TypeAlias = int
VkMemoryPropertyFlags: TypeAlias = int
VkMemoryUnmapFlagBits: TypeAlias = int
VkMemoryUnmapFlags: TypeAlias = int
VkMetalSurfaceCreateFlagsEXT: TypeAlias = int
VkMicromapCreateFlagBitsEXT: TypeAlias = int
VkMicromapCreateFlagsEXT: TypeAlias = int
VkMicromapTypeEXT: TypeAlias = int
VkNeuralAcceleratorStatisticsModeARM: TypeAlias = int
VkObjectType: TypeAlias = int
VkOpacityMicromapFormatKHR: TypeAlias = int
VkOpacityMicromapSpecialIndexKHR: TypeAlias = int
VkOpticalFlowExecuteFlagBitsNV: TypeAlias = int
VkOpticalFlowExecuteFlagsNV: TypeAlias = int
VkOpticalFlowGridSizeFlagBitsNV: TypeAlias = int
VkOpticalFlowGridSizeFlagsNV: TypeAlias = int
VkOpticalFlowPerformanceLevelNV: TypeAlias = int
VkOpticalFlowSessionBindingPointNV: TypeAlias = int
VkOpticalFlowSessionCreateFlagBitsNV: TypeAlias = int
VkOpticalFlowSessionCreateFlagsNV: TypeAlias = int
VkOpticalFlowUsageFlagBitsNV: TypeAlias = int
VkOpticalFlowUsageFlagsNV: TypeAlias = int
VkOutOfBandQueueTypeNV: TypeAlias = int
VkPartitionedAccelerationStructureInstanceFlagBitsNV: TypeAlias = int
VkPartitionedAccelerationStructureInstanceFlagsNV: TypeAlias = int
VkPartitionedAccelerationStructureOpTypeNV: TypeAlias = int
VkPastPresentationTimingFlagBitsEXT: TypeAlias = int
VkPastPresentationTimingFlagsEXT: TypeAlias = int
VkPeerMemoryFeatureFlagBits: TypeAlias = int
VkPeerMemoryFeatureFlags: TypeAlias = int
VkPerfHintTypeQCOM: TypeAlias = int
VkPerformanceConfigurationTypeINTEL: TypeAlias = int
VkPerformanceCounterDescriptionFlagBitsARM: TypeAlias = int
VkPerformanceCounterDescriptionFlagBitsKHR: TypeAlias = int
VkPerformanceCounterDescriptionFlagsARM: TypeAlias = int
VkPerformanceCounterDescriptionFlagsKHR: TypeAlias = int
VkPerformanceCounterScopeKHR: TypeAlias = int
VkPerformanceCounterStorageKHR: TypeAlias = int
VkPerformanceCounterUnitKHR: TypeAlias = int
VkPerformanceOverrideTypeINTEL: TypeAlias = int
VkPerformanceParameterTypeINTEL: TypeAlias = int
VkPerformanceValueTypeINTEL: TypeAlias = int
VkPhysicalDeviceDataGraphOperationTypeARM: TypeAlias = int
VkPhysicalDeviceDataGraphProcessingEngineTypeARM: TypeAlias = int
VkPhysicalDeviceGpaPropertiesFlagsAMD: TypeAlias = int
VkPhysicalDeviceLayeredApiKHR: TypeAlias = int
VkPhysicalDeviceSchedulingControlsFlagBitsARM: TypeAlias = int
VkPhysicalDeviceSchedulingControlsFlagsARM: TypeAlias = int
VkPhysicalDeviceType: TypeAlias = int
VkPipelineBindPoint: TypeAlias = int
VkPipelineCacheCreateFlagBits: TypeAlias = int
VkPipelineCacheCreateFlags: TypeAlias = int
VkPipelineCacheHeaderVersion: TypeAlias = int
VkPipelineCacheValidationVersion: TypeAlias = int
VkPipelineColorBlendStateCreateFlagBits: TypeAlias = int
VkPipelineColorBlendStateCreateFlags: TypeAlias = int
VkPipelineCompilerControlFlagBitsAMD: TypeAlias = int
VkPipelineCompilerControlFlagsAMD: TypeAlias = int
VkPipelineCoverageModulationStateCreateFlagsNV: TypeAlias = int
VkPipelineCoverageReductionStateCreateFlagsNV: TypeAlias = int
VkPipelineCoverageToColorStateCreateFlagsNV: TypeAlias = int
VkPipelineCreateFlagBits: TypeAlias = int
VkPipelineCreateFlagBits2: TypeAlias = int
VkPipelineCreateFlags: TypeAlias = int
VkPipelineCreateFlags2: TypeAlias = int
VkPipelineCreationFeedbackFlagBits: TypeAlias = int
VkPipelineCreationFeedbackFlags: TypeAlias = int
VkPipelineDepthStencilStateCreateFlagBits: TypeAlias = int
VkPipelineDepthStencilStateCreateFlags: TypeAlias = int
VkPipelineDiscardRectangleStateCreateFlagsEXT: TypeAlias = int
VkPipelineDynamicStateCreateFlags: TypeAlias = int
VkPipelineExecutableStatisticFormatKHR: TypeAlias = int
VkPipelineInputAssemblyStateCreateFlags: TypeAlias = int
VkPipelineLayoutCreateFlagBits: TypeAlias = int
VkPipelineLayoutCreateFlags: TypeAlias = int
VkPipelineMatchControl: TypeAlias = int
VkPipelineMultisampleStateCreateFlags: TypeAlias = int
VkPipelineRasterizationConservativeStateCreateFlagsEXT: TypeAlias = int
VkPipelineRasterizationDepthClipStateCreateFlagsEXT: TypeAlias = int
VkPipelineRasterizationStateCreateFlags: TypeAlias = int
VkPipelineRasterizationStateStreamCreateFlagsEXT: TypeAlias = int
VkPipelineRobustnessBufferBehavior: TypeAlias = int
VkPipelineRobustnessImageBehavior: TypeAlias = int
VkPipelineShaderStageCreateFlagBits: TypeAlias = int
VkPipelineShaderStageCreateFlags: TypeAlias = int
VkPipelineStageFlagBits: TypeAlias = int
VkPipelineStageFlagBits2: TypeAlias = int
VkPipelineStageFlags: TypeAlias = int
VkPipelineStageFlags2: TypeAlias = int
VkPipelineTessellationStateCreateFlags: TypeAlias = int
VkPipelineVertexInputStateCreateFlags: TypeAlias = int
VkPipelineViewportStateCreateFlags: TypeAlias = int
VkPipelineViewportSwizzleStateCreateFlagsNV: TypeAlias = int
VkPointClippingBehavior: TypeAlias = int
VkPolygonMode: TypeAlias = int
VkPresentGravityFlagBitsKHR: TypeAlias = int
VkPresentGravityFlagsKHR: TypeAlias = int
VkPresentModeKHR: TypeAlias = int
VkPresentScalingFlagBitsKHR: TypeAlias = int
VkPresentScalingFlagsKHR: TypeAlias = int
VkPresentStageFlagBitsEXT: TypeAlias = int
VkPresentStageFlagsEXT: TypeAlias = int
VkPresentTimingInfoFlagBitsEXT: TypeAlias = int
VkPresentTimingInfoFlagsEXT: TypeAlias = int
VkPrimitiveTopology: TypeAlias = int
VkPrivateDataSlotCreateFlagBits: TypeAlias = int
VkPrivateDataSlotCreateFlags: TypeAlias = int
VkProvokingVertexModeEXT: TypeAlias = int
VkQueryControlFlagBits: TypeAlias = int
VkQueryControlFlags: TypeAlias = int
VkQueryPipelineStatisticFlagBits: TypeAlias = int
VkQueryPipelineStatisticFlags: TypeAlias = int
VkQueryPoolCreateFlagBits: TypeAlias = int
VkQueryPoolCreateFlags: TypeAlias = int
VkQueryPoolSamplingModeINTEL: TypeAlias = int
VkQueryResultFlagBits: TypeAlias = int
VkQueryResultFlags: TypeAlias = int
VkQueryResultStatusKHR: TypeAlias = int
VkQueryType: TypeAlias = int
VkQueueFlagBits: TypeAlias = int
VkQueueFlags: TypeAlias = int
VkQueueGlobalPriority: TypeAlias = int
VkRasterizationOrderAMD: TypeAlias = int
VkRayTracingInvocationReorderModeEXT: TypeAlias = int
VkRayTracingLssIndexingModeNV: TypeAlias = int
VkRayTracingLssPrimitiveEndCapsModeNV: TypeAlias = int
VkRayTracingShaderGroupTypeKHR: TypeAlias = int
VkRefreshObjectFlagBitsKHR: TypeAlias = int
VkRefreshObjectFlagsKHR: TypeAlias = int
VkRenderPassCreateFlagBits: TypeAlias = int
VkRenderPassCreateFlags: TypeAlias = int
VkRenderingAttachmentFlagBitsKHR: TypeAlias = int
VkRenderingAttachmentFlagsKHR: TypeAlias = int
VkRenderingFlagBits: TypeAlias = int
VkRenderingFlags: TypeAlias = int
VkResolveImageFlagBitsKHR: TypeAlias = int
VkResolveImageFlagsKHR: TypeAlias = int
VkResolveModeFlagBits: TypeAlias = int
VkResolveModeFlags: TypeAlias = int
VkResult: TypeAlias = int
VkSampleCountFlagBits: TypeAlias = int
VkSampleCountFlags: TypeAlias = int
VkSampleMask: TypeAlias = int
VkSamplerAddressMode: TypeAlias = int
VkSamplerCreateFlagBits: TypeAlias = int
VkSamplerCreateFlags: TypeAlias = int
VkSamplerMipmapMode: TypeAlias = int
VkSamplerReductionMode: TypeAlias = int
VkSamplerYcbcrModelConversion: TypeAlias = int
VkSamplerYcbcrRange: TypeAlias = int
VkSciSyncClientTypeNV: TypeAlias = int
VkSciSyncPrimitiveTypeNV: TypeAlias = int
VkScopeKHR: TypeAlias = int
VkScreenSurfaceCreateFlagsQNX: TypeAlias = int
VkSemaphoreCreateFlagBits: TypeAlias = int
VkSemaphoreCreateFlags: TypeAlias = int
VkSemaphoreImportFlagBits: TypeAlias = int
VkSemaphoreImportFlags: TypeAlias = int
VkSemaphoreType: TypeAlias = int
VkSemaphoreWaitFlagBits: TypeAlias = int
VkSemaphoreWaitFlags: TypeAlias = int
VkShaderCodeTypeEXT: TypeAlias = int
VkShaderCorePropertiesFlagBitsAMD: TypeAlias = int
VkShaderCorePropertiesFlagsAMD: TypeAlias = int
VkShaderCreateFlagBitsEXT: TypeAlias = int
VkShaderCreateFlagsEXT: TypeAlias = int
VkShaderFloatControlsIndependence: TypeAlias = int
VkShaderGroupShaderKHR: TypeAlias = int
VkShaderInfoTypeAMD: TypeAlias = int
VkShaderInstrumentationValuesFlagsARM: TypeAlias = int
VkShaderModuleCreateFlagBits: TypeAlias = int
VkShaderModuleCreateFlags: TypeAlias = int
VkShaderStageFlagBits: TypeAlias = int
VkShaderStageFlags: TypeAlias = int
VkShadingRatePaletteEntryNV: TypeAlias = int
VkSharingMode: TypeAlias = int
VkSparseImageFormatFlagBits: TypeAlias = int
VkSparseImageFormatFlags: TypeAlias = int
VkSparseMemoryBindFlagBits: TypeAlias = int
VkSparseMemoryBindFlags: TypeAlias = int
VkSpirvResourceTypeFlagBitsEXT: TypeAlias = int
VkSpirvResourceTypeFlagsEXT: TypeAlias = int
VkStencilFaceFlagBits: TypeAlias = int
VkStencilFaceFlags: TypeAlias = int
VkStencilOp: TypeAlias = int
VkStreamDescriptorSurfaceCreateFlagsGGP: TypeAlias = int
VkStructureType: TypeAlias = int
VkSubgroupFeatureFlagBits: TypeAlias = int
VkSubgroupFeatureFlags: TypeAlias = int
VkSubmitFlagBits: TypeAlias = int
VkSubmitFlags: TypeAlias = int
VkSubpassContents: TypeAlias = int
VkSubpassDescriptionFlagBits: TypeAlias = int
VkSubpassDescriptionFlags: TypeAlias = int
VkSubpassMergeStatusEXT: TypeAlias = int
VkSurfaceCounterFlagBitsEXT: TypeAlias = int
VkSurfaceCounterFlagsEXT: TypeAlias = int
VkSurfaceCreateFlagsOHOS: TypeAlias = int
VkSurfaceTransformFlagBitsKHR: TypeAlias = int
VkSurfaceTransformFlagsKHR: TypeAlias = int
VkSwapchainCreateFlagBitsKHR: TypeAlias = int
VkSwapchainCreateFlagsKHR: TypeAlias = int
VkSwapchainImageUsageFlagBitsANDROID: TypeAlias = int
VkSwapchainImageUsageFlagBitsOHOS: TypeAlias = int
VkSwapchainImageUsageFlagsANDROID: TypeAlias = int
VkSwapchainImageUsageFlagsOHOS: TypeAlias = int
VkSystemAllocationScope: TypeAlias = int
VkTensorCreateFlagBitsARM: TypeAlias = int
VkTensorCreateFlagsARM: TypeAlias = int
VkTensorTilingARM: TypeAlias = int
VkTensorUsageFlagBitsARM: TypeAlias = int
VkTensorUsageFlagsARM: TypeAlias = int
VkTensorViewCreateFlagBitsARM: TypeAlias = int
VkTensorViewCreateFlagsARM: TypeAlias = int
VkTessellationDomainOrigin: TypeAlias = int
VkThrottleHintTypeSEC: TypeAlias = int
VkTileShadingRenderPassFlagBitsQCOM: TypeAlias = int
VkTileShadingRenderPassFlagsQCOM: TypeAlias = int
VkTimeDomainKHR: TypeAlias = int
VkToolPurposeFlagBits: TypeAlias = int
VkToolPurposeFlags: TypeAlias = int
VkUbmSurfaceCreateFlagsSEC: TypeAlias = int
VkValidationCacheCreateFlagsEXT: TypeAlias = int
VkValidationCacheHeaderVersionEXT: TypeAlias = int
VkValidationCheckEXT: TypeAlias = int
VkValidationFeatureDisableEXT: TypeAlias = int
VkValidationFeatureEnableEXT: TypeAlias = int
VkVendorId: TypeAlias = int
VkVertexInputRate: TypeAlias = int
VkViSurfaceCreateFlagsNN: TypeAlias = int
VkVideoBeginCodingFlagsKHR: TypeAlias = int
VkVideoCapabilityFlagBitsKHR: TypeAlias = int
VkVideoCapabilityFlagsKHR: TypeAlias = int
VkVideoChromaSubsamplingFlagBitsKHR: TypeAlias = int
VkVideoChromaSubsamplingFlagsKHR: TypeAlias = int
VkVideoCodecOperationFlagBitsKHR: TypeAlias = int
VkVideoCodecOperationFlagsKHR: TypeAlias = int
VkVideoCodingControlFlagBitsKHR: TypeAlias = int
VkVideoCodingControlFlagsKHR: TypeAlias = int
VkVideoComponentBitDepthFlagBitsKHR: TypeAlias = int
VkVideoComponentBitDepthFlagsKHR: TypeAlias = int
VkVideoDecodeCapabilityFlagBitsKHR: TypeAlias = int
VkVideoDecodeCapabilityFlagsKHR: TypeAlias = int
VkVideoDecodeFlagsKHR: TypeAlias = int
VkVideoDecodeH264PictureLayoutFlagBitsKHR: TypeAlias = int
VkVideoDecodeH264PictureLayoutFlagsKHR: TypeAlias = int
VkVideoDecodeUsageFlagBitsKHR: TypeAlias = int
VkVideoDecodeUsageFlagsKHR: TypeAlias = int
VkVideoEncodeAV1CapabilityFlagBitsKHR: TypeAlias = int
VkVideoEncodeAV1CapabilityFlagsKHR: TypeAlias = int
VkVideoEncodeAV1PredictionModeKHR: TypeAlias = int
VkVideoEncodeAV1RateControlFlagBitsKHR: TypeAlias = int
VkVideoEncodeAV1RateControlFlagsKHR: TypeAlias = int
VkVideoEncodeAV1RateControlGroupKHR: TypeAlias = int
VkVideoEncodeAV1StdFlagBitsKHR: TypeAlias = int
VkVideoEncodeAV1StdFlagsKHR: TypeAlias = int
VkVideoEncodeAV1SuperblockSizeFlagBitsKHR: TypeAlias = int
VkVideoEncodeAV1SuperblockSizeFlagsKHR: TypeAlias = int
VkVideoEncodeCapabilityFlagBitsKHR: TypeAlias = int
VkVideoEncodeCapabilityFlagsKHR: TypeAlias = int
VkVideoEncodeContentFlagBitsKHR: TypeAlias = int
VkVideoEncodeContentFlagsKHR: TypeAlias = int
VkVideoEncodeFeedbackFlagBitsKHR: TypeAlias = int
VkVideoEncodeFeedbackFlagsKHR: TypeAlias = int
VkVideoEncodeFlagBitsKHR: TypeAlias = int
VkVideoEncodeFlagsKHR: TypeAlias = int
VkVideoEncodeH264CapabilityFlagBitsKHR: TypeAlias = int
VkVideoEncodeH264CapabilityFlagsKHR: TypeAlias = int
VkVideoEncodeH264RateControlFlagBitsKHR: TypeAlias = int
VkVideoEncodeH264RateControlFlagsKHR: TypeAlias = int
VkVideoEncodeH264StdFlagBitsKHR: TypeAlias = int
VkVideoEncodeH264StdFlagsKHR: TypeAlias = int
VkVideoEncodeH265CapabilityFlagBitsKHR: TypeAlias = int
VkVideoEncodeH265CapabilityFlagsKHR: TypeAlias = int
VkVideoEncodeH265CtbSizeFlagBitsKHR: TypeAlias = int
VkVideoEncodeH265CtbSizeFlagsKHR: TypeAlias = int
VkVideoEncodeH265RateControlFlagBitsKHR: TypeAlias = int
VkVideoEncodeH265RateControlFlagsKHR: TypeAlias = int
VkVideoEncodeH265StdFlagBitsKHR: TypeAlias = int
VkVideoEncodeH265StdFlagsKHR: TypeAlias = int
VkVideoEncodeH265TransformBlockSizeFlagBitsKHR: TypeAlias = int
VkVideoEncodeH265TransformBlockSizeFlagsKHR: TypeAlias = int
VkVideoEncodeIntraRefreshModeFlagBitsKHR: TypeAlias = int
VkVideoEncodeIntraRefreshModeFlagsKHR: TypeAlias = int
VkVideoEncodePerPartitionFeedbackFlagBitsKHR: TypeAlias = int
VkVideoEncodePerPartitionFeedbackFlagsKHR: TypeAlias = int
VkVideoEncodeRateControlFlagsKHR: TypeAlias = int
VkVideoEncodeRateControlModeFlagBitsKHR: TypeAlias = int
VkVideoEncodeRateControlModeFlagsKHR: TypeAlias = int
VkVideoEncodeRgbChromaOffsetFlagBitsVALVE: TypeAlias = int
VkVideoEncodeRgbChromaOffsetFlagsVALVE: TypeAlias = int
VkVideoEncodeRgbModelConversionFlagBitsVALVE: TypeAlias = int
VkVideoEncodeRgbModelConversionFlagsVALVE: TypeAlias = int
VkVideoEncodeRgbRangeCompressionFlagBitsVALVE: TypeAlias = int
VkVideoEncodeRgbRangeCompressionFlagsVALVE: TypeAlias = int
VkVideoEncodeTuningModeKHR: TypeAlias = int
VkVideoEncodeUsageFlagBitsKHR: TypeAlias = int
VkVideoEncodeUsageFlagsKHR: TypeAlias = int
VkVideoEndCodingFlagsKHR: TypeAlias = int
VkVideoSessionCreateFlagBitsKHR: TypeAlias = int
VkVideoSessionCreateFlagsKHR: TypeAlias = int
VkVideoSessionParametersCreateFlagBitsKHR: TypeAlias = int
VkVideoSessionParametersCreateFlagsKHR: TypeAlias = int
VkViewportCoordinateSwizzleNV: TypeAlias = int
VkWaylandSurfaceCreateFlagBitsKHR: TypeAlias = int
VkWaylandSurfaceCreateFlagsKHR: TypeAlias = int
VkWin32SurfaceCreateFlagsKHR: TypeAlias = int
VkXcbSurfaceCreateFlagsKHR: TypeAlias = int
VkXlibSurfaceCreateFlagsKHR: TypeAlias = int

class VkAccelerationStructureKHR(VkHandle): ...

class VkAccelerationStructureNV(VkHandle): ...

class VkBuffer(VkHandle): ...

class VkBufferCollectionFUCHSIA(VkHandle): ...

class VkBufferView(VkHandle): ...

class VkCommandBuffer(VkHandle): ...

class VkCommandPool(VkHandle): ...

class VkCuFunctionNVX(VkHandle): ...

class VkCuModuleNVX(VkHandle): ...

class VkCudaFunctionNV(VkHandle): ...

class VkCudaModuleNV(VkHandle): ...

class VkDataGraphPipelineSessionARM(VkHandle): ...

class VkDebugReportCallbackEXT(VkHandle): ...

class VkDebugUtilsMessengerEXT(VkHandle): ...

class VkDeferredOperationKHR(VkHandle): ...

class VkDescriptorPool(VkHandle): ...

class VkDescriptorSet(VkHandle): ...

class VkDescriptorSetLayout(VkHandle): ...

class VkDescriptorUpdateTemplate(VkHandle): ...

class VkDevice(VkHandle): ...

class VkDeviceMemory(VkHandle): ...

class VkDisplayKHR(VkHandle): ...

class VkDisplayModeKHR(VkHandle): ...

class VkEvent(VkHandle): ...

class VkExternalComputeQueueNV(VkHandle): ...

class VkFence(VkHandle): ...

class VkFramebuffer(VkHandle): ...

class VkGpaSessionAMD(VkHandle): ...

class VkImage(VkHandle): ...

class VkImageView(VkHandle): ...

class VkIndirectCommandsLayoutEXT(VkHandle): ...

class VkIndirectCommandsLayoutNV(VkHandle): ...

class VkIndirectExecutionSetEXT(VkHandle): ...

class VkInstance(VkHandle): ...

class VkMicromapEXT(VkHandle): ...

class VkOpticalFlowSessionNV(VkHandle): ...

class VkPerformanceConfigurationINTEL(VkHandle): ...

class VkPhysicalDevice(VkHandle): ...

class VkPipeline(VkHandle): ...

class VkPipelineBinaryKHR(VkHandle): ...

class VkPipelineCache(VkHandle): ...

class VkPipelineLayout(VkHandle): ...

class VkPrivateDataSlot(VkHandle): ...

class VkQueryPool(VkHandle): ...

class VkQueue(VkHandle): ...

class VkRenderPass(VkHandle): ...

class VkSampler(VkHandle): ...

class VkSamplerYcbcrConversion(VkHandle): ...

class VkSemaphore(VkHandle): ...

class VkShaderEXT(VkHandle): ...

class VkShaderInstrumentationARM(VkHandle): ...

class VkShaderModule(VkHandle): ...

class VkSurfaceKHR(VkHandle): ...

class VkSwapchainKHR(VkHandle): ...

class VkTensorARM(VkHandle): ...

class VkTensorViewARM(VkHandle): ...

class VkValidationCacheEXT(VkHandle): ...

class VkVideoSessionKHR(VkHandle): ...

class VkVideoSessionParametersKHR(VkHandle): ...

PFN_vkAllocationFunction: type[ctypes._CFunctionType]

PFN_vkDebugReportCallbackEXT: type[ctypes._CFunctionType]

PFN_vkDebugUtilsMessengerCallbackEXT: type[ctypes._CFunctionType]

PFN_vkDeviceMemoryReportCallbackEXT: type[ctypes._CFunctionType]

PFN_vkFreeFunction: type[ctypes._CFunctionType]

PFN_vkGetInstanceProcAddrLUNARG: type[ctypes._CFunctionType]

PFN_vkInternalAllocationNotification: type[ctypes._CFunctionType]

PFN_vkInternalFreeNotification: type[ctypes._CFunctionType]

PFN_vkReallocationFunction: type[ctypes._CFunctionType]

PFN_vkVoidFunction: type[ctypes._CFunctionType]

class StdVideoAV1CDEF(ctypes.Structure):
    cdef_damping_minus_3: int
    cdef_bits: int
    cdef_y_pri_strength: ctypes.Array[Any]
    cdef_y_sec_strength: ctypes.Array[Any]
    cdef_uv_pri_strength: ctypes.Array[Any]
    cdef_uv_sec_strength: ctypes.Array[Any]
    def __init__(
        self,
        cdef_damping_minus_3: int = ...,
        cdef_bits: int = ...,
        cdef_y_pri_strength: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cdef_y_sec_strength: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cdef_uv_pri_strength: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cdef_uv_sec_strength: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoAV1ColorConfig(ctypes.Structure):
    flags: StdVideoAV1ColorConfigFlags
    BitDepth: int
    subsampling_x: int
    subsampling_y: int
    reserved1: int
    color_primaries: StdVideoAV1ColorPrimaries
    transfer_characteristics: StdVideoAV1TransferCharacteristics
    matrix_coefficients: StdVideoAV1MatrixCoefficients
    chroma_sample_position: StdVideoAV1ChromaSamplePosition
    def __init__(
        self,
        flags: StdVideoAV1ColorConfigFlags = ...,
        BitDepth: int = ...,
        subsampling_x: int = ...,
        subsampling_y: int = ...,
        reserved1: int = ...,
        color_primaries: StdVideoAV1ColorPrimaries = ...,
        transfer_characteristics: StdVideoAV1TransferCharacteristics = ...,
        matrix_coefficients: StdVideoAV1MatrixCoefficients = ...,
        chroma_sample_position: StdVideoAV1ChromaSamplePosition = ...,
    ) -> None: ...

class StdVideoAV1ColorConfigFlags(ctypes.Structure):
    mono_chrome: int
    color_range: int
    separate_uv_delta_q: int
    color_description_present_flag: int
    reserved: int
    def __init__(
        self,
        mono_chrome: int = ...,
        color_range: int = ...,
        separate_uv_delta_q: int = ...,
        color_description_present_flag: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoAV1FilmGrain(ctypes.Structure):
    flags: StdVideoAV1FilmGrainFlags
    grain_scaling_minus_8: int
    ar_coeff_lag: int
    ar_coeff_shift_minus_6: int
    grain_scale_shift: int
    grain_seed: int
    film_grain_params_ref_idx: int
    num_y_points: int
    point_y_value: ctypes.Array[Any]
    point_y_scaling: ctypes.Array[Any]
    num_cb_points: int
    point_cb_value: ctypes.Array[Any]
    point_cb_scaling: ctypes.Array[Any]
    num_cr_points: int
    point_cr_value: ctypes.Array[Any]
    point_cr_scaling: ctypes.Array[Any]
    ar_coeffs_y_plus_128: ctypes.Array[Any]
    ar_coeffs_cb_plus_128: ctypes.Array[Any]
    ar_coeffs_cr_plus_128: ctypes.Array[Any]
    cb_mult: int
    cb_luma_mult: int
    cb_offset: int
    cr_mult: int
    cr_luma_mult: int
    cr_offset: int
    def __init__(
        self,
        flags: StdVideoAV1FilmGrainFlags = ...,
        grain_scaling_minus_8: int = ...,
        ar_coeff_lag: int = ...,
        ar_coeff_shift_minus_6: int = ...,
        grain_scale_shift: int = ...,
        grain_seed: int = ...,
        film_grain_params_ref_idx: int = ...,
        num_y_points: int = ...,
        point_y_value: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        point_y_scaling: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        num_cb_points: int = ...,
        point_cb_value: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        point_cb_scaling: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        num_cr_points: int = ...,
        point_cr_value: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        point_cr_scaling: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ar_coeffs_y_plus_128: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ar_coeffs_cb_plus_128: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ar_coeffs_cr_plus_128: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cb_mult: int = ...,
        cb_luma_mult: int = ...,
        cb_offset: int = ...,
        cr_mult: int = ...,
        cr_luma_mult: int = ...,
        cr_offset: int = ...,
    ) -> None: ...

class StdVideoAV1FilmGrainFlags(ctypes.Structure):
    chroma_scaling_from_luma: int
    overlap_flag: int
    clip_to_restricted_range: int
    update_grain: int
    reserved: int
    def __init__(
        self,
        chroma_scaling_from_luma: int = ...,
        overlap_flag: int = ...,
        clip_to_restricted_range: int = ...,
        update_grain: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoAV1GlobalMotion(ctypes.Structure):
    GmType: ctypes.Array[Any]
    gm_params: ctypes.Array[Any]
    def __init__(
        self,
        GmType: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        gm_params: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoAV1LoopFilter(ctypes.Structure):
    flags: StdVideoAV1LoopFilterFlags
    loop_filter_level: ctypes.Array[Any]
    loop_filter_sharpness: int
    update_ref_delta: int
    loop_filter_ref_deltas: ctypes.Array[Any]
    update_mode_delta: int
    loop_filter_mode_deltas: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoAV1LoopFilterFlags = ...,
        loop_filter_level: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        loop_filter_sharpness: int = ...,
        update_ref_delta: int = ...,
        loop_filter_ref_deltas: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        update_mode_delta: int = ...,
        loop_filter_mode_deltas: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoAV1LoopFilterFlags(ctypes.Structure):
    loop_filter_delta_enabled: int
    loop_filter_delta_update: int
    reserved: int
    def __init__(
        self,
        loop_filter_delta_enabled: int = ...,
        loop_filter_delta_update: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoAV1LoopRestoration(ctypes.Structure):
    FrameRestorationType: ctypes.Array[Any]
    LoopRestorationSize: ctypes.Array[Any]
    def __init__(
        self,
        FrameRestorationType: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        LoopRestorationSize: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoAV1Quantization(ctypes.Structure):
    flags: StdVideoAV1QuantizationFlags
    base_q_idx: int
    DeltaQYDc: int
    DeltaQUDc: int
    DeltaQUAc: int
    DeltaQVDc: int
    DeltaQVAc: int
    qm_y: int
    qm_u: int
    qm_v: int
    def __init__(
        self,
        flags: StdVideoAV1QuantizationFlags = ...,
        base_q_idx: int = ...,
        DeltaQYDc: int = ...,
        DeltaQUDc: int = ...,
        DeltaQUAc: int = ...,
        DeltaQVDc: int = ...,
        DeltaQVAc: int = ...,
        qm_y: int = ...,
        qm_u: int = ...,
        qm_v: int = ...,
    ) -> None: ...

class StdVideoAV1QuantizationFlags(ctypes.Structure):
    using_qmatrix: int
    diff_uv_delta: int
    reserved: int
    def __init__(
        self,
        using_qmatrix: int = ...,
        diff_uv_delta: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoAV1Segmentation(ctypes.Structure):
    FeatureEnabled: ctypes.Array[Any]
    FeatureData: ctypes.Array[Any]
    def __init__(
        self,
        FeatureEnabled: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        FeatureData: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoAV1SequenceHeader(ctypes.Structure):
    flags: StdVideoAV1SequenceHeaderFlags
    seq_profile: StdVideoAV1Profile
    frame_width_bits_minus_1: int
    frame_height_bits_minus_1: int
    max_frame_width_minus_1: int
    max_frame_height_minus_1: int
    delta_frame_id_length_minus_2: int
    additional_frame_id_length_minus_1: int
    order_hint_bits_minus_1: int
    seq_force_integer_mv: int
    seq_force_screen_content_tools: int
    reserved1: ctypes.Array[Any]
    pColorConfig: Any
    pTimingInfo: Any
    def __init__(
        self,
        flags: StdVideoAV1SequenceHeaderFlags = ...,
        seq_profile: StdVideoAV1Profile = ...,
        frame_width_bits_minus_1: int = ...,
        frame_height_bits_minus_1: int = ...,
        max_frame_width_minus_1: int = ...,
        max_frame_height_minus_1: int = ...,
        delta_frame_id_length_minus_2: int = ...,
        additional_frame_id_length_minus_1: int = ...,
        order_hint_bits_minus_1: int = ...,
        seq_force_integer_mv: int = ...,
        seq_force_screen_content_tools: int = ...,
        reserved1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pColorConfig: StdVideoAV1ColorConfig | Sequence[StdVideoAV1ColorConfig] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTimingInfo: StdVideoAV1TimingInfo | Sequence[StdVideoAV1TimingInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoAV1SequenceHeaderFlags(ctypes.Structure):
    still_picture: int
    reduced_still_picture_header: int
    use_128x128_superblock: int
    enable_filter_intra: int
    enable_intra_edge_filter: int
    enable_interintra_compound: int
    enable_masked_compound: int
    enable_warped_motion: int
    enable_dual_filter: int
    enable_order_hint: int
    enable_jnt_comp: int
    enable_ref_frame_mvs: int
    frame_id_numbers_present_flag: int
    enable_superres: int
    enable_cdef: int
    enable_restoration: int
    film_grain_params_present: int
    timing_info_present_flag: int
    initial_display_delay_present_flag: int
    reserved: int
    def __init__(
        self,
        still_picture: int = ...,
        reduced_still_picture_header: int = ...,
        use_128x128_superblock: int = ...,
        enable_filter_intra: int = ...,
        enable_intra_edge_filter: int = ...,
        enable_interintra_compound: int = ...,
        enable_masked_compound: int = ...,
        enable_warped_motion: int = ...,
        enable_dual_filter: int = ...,
        enable_order_hint: int = ...,
        enable_jnt_comp: int = ...,
        enable_ref_frame_mvs: int = ...,
        frame_id_numbers_present_flag: int = ...,
        enable_superres: int = ...,
        enable_cdef: int = ...,
        enable_restoration: int = ...,
        film_grain_params_present: int = ...,
        timing_info_present_flag: int = ...,
        initial_display_delay_present_flag: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoAV1TileInfo(ctypes.Structure):
    flags: StdVideoAV1TileInfoFlags
    TileCols: int
    TileRows: int
    context_update_tile_id: int
    tile_size_bytes_minus_1: int
    reserved1: ctypes.Array[Any]
    pMiColStarts: Any
    pMiRowStarts: Any
    pWidthInSbsMinus1: Any
    pHeightInSbsMinus1: Any
    def __init__(
        self,
        flags: StdVideoAV1TileInfoFlags = ...,
        TileCols: int = ...,
        TileRows: int = ...,
        context_update_tile_id: int = ...,
        tile_size_bytes_minus_1: int = ...,
        reserved1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pMiColStarts: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pMiRowStarts: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pWidthInSbsMinus1: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pHeightInSbsMinus1: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoAV1TileInfoFlags(ctypes.Structure):
    uniform_tile_spacing_flag: int
    reserved: int
    def __init__(self, uniform_tile_spacing_flag: int = ..., reserved: int = ...) -> None: ...

class StdVideoAV1TimingInfo(ctypes.Structure):
    flags: StdVideoAV1TimingInfoFlags
    num_units_in_display_tick: int
    time_scale: int
    num_ticks_per_picture_minus_1: int
    def __init__(
        self,
        flags: StdVideoAV1TimingInfoFlags = ...,
        num_units_in_display_tick: int = ...,
        time_scale: int = ...,
        num_ticks_per_picture_minus_1: int = ...,
    ) -> None: ...

class StdVideoAV1TimingInfoFlags(ctypes.Structure):
    equal_picture_interval: int
    reserved: int
    def __init__(self, equal_picture_interval: int = ..., reserved: int = ...) -> None: ...

class StdVideoDecodeAV1PictureInfo(ctypes.Structure):
    flags: StdVideoDecodeAV1PictureInfoFlags
    frame_type: StdVideoAV1FrameType
    current_frame_id: int
    OrderHint: int
    primary_ref_frame: int
    refresh_frame_flags: int
    reserved1: int
    interpolation_filter: StdVideoAV1InterpolationFilter
    TxMode: StdVideoAV1TxMode
    delta_q_res: int
    delta_lf_res: int
    SkipModeFrame: ctypes.Array[Any]
    coded_denom: int
    reserved2: ctypes.Array[Any]
    OrderHints: ctypes.Array[Any]
    expectedFrameId: ctypes.Array[Any]
    pTileInfo: Any
    pQuantization: Any
    pSegmentation: Any
    pLoopFilter: Any
    pCDEF: Any
    pLoopRestoration: Any
    pGlobalMotion: Any
    pFilmGrain: Any
    def __init__(
        self,
        flags: StdVideoDecodeAV1PictureInfoFlags = ...,
        frame_type: StdVideoAV1FrameType = ...,
        current_frame_id: int = ...,
        OrderHint: int = ...,
        primary_ref_frame: int = ...,
        refresh_frame_flags: int = ...,
        reserved1: int = ...,
        interpolation_filter: StdVideoAV1InterpolationFilter = ...,
        TxMode: StdVideoAV1TxMode = ...,
        delta_q_res: int = ...,
        delta_lf_res: int = ...,
        SkipModeFrame: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        coded_denom: int = ...,
        reserved2: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        OrderHints: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        expectedFrameId: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pTileInfo: StdVideoAV1TileInfo | Sequence[StdVideoAV1TileInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pQuantization: StdVideoAV1Quantization | Sequence[StdVideoAV1Quantization] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSegmentation: StdVideoAV1Segmentation | Sequence[StdVideoAV1Segmentation] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLoopFilter: StdVideoAV1LoopFilter | Sequence[StdVideoAV1LoopFilter] | Buffer | ctypes.Array[Any] | int | None = ...,
        pCDEF: StdVideoAV1CDEF | Sequence[StdVideoAV1CDEF] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLoopRestoration: StdVideoAV1LoopRestoration | Sequence[StdVideoAV1LoopRestoration] | Buffer | ctypes.Array[Any] | int | None = ...,
        pGlobalMotion: StdVideoAV1GlobalMotion | Sequence[StdVideoAV1GlobalMotion] | Buffer | ctypes.Array[Any] | int | None = ...,
        pFilmGrain: StdVideoAV1FilmGrain | Sequence[StdVideoAV1FilmGrain] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoDecodeAV1PictureInfoFlags(ctypes.Structure):
    error_resilient_mode: int
    disable_cdf_update: int
    use_superres: int
    render_and_frame_size_different: int
    allow_screen_content_tools: int
    is_filter_switchable: int
    force_integer_mv: int
    frame_size_override_flag: int
    buffer_removal_time_present_flag: int
    allow_intrabc: int
    frame_refs_short_signaling: int
    allow_high_precision_mv: int
    is_motion_mode_switchable: int
    use_ref_frame_mvs: int
    disable_frame_end_update_cdf: int
    allow_warped_motion: int
    reduced_tx_set: int
    reference_select: int
    skip_mode_present: int
    delta_q_present: int
    delta_lf_present: int
    delta_lf_multi: int
    segmentation_enabled: int
    segmentation_update_map: int
    segmentation_temporal_update: int
    segmentation_update_data: int
    UsesLr: int
    usesChromaLr: int
    apply_grain: int
    reserved: int
    def __init__(
        self,
        error_resilient_mode: int = ...,
        disable_cdf_update: int = ...,
        use_superres: int = ...,
        render_and_frame_size_different: int = ...,
        allow_screen_content_tools: int = ...,
        is_filter_switchable: int = ...,
        force_integer_mv: int = ...,
        frame_size_override_flag: int = ...,
        buffer_removal_time_present_flag: int = ...,
        allow_intrabc: int = ...,
        frame_refs_short_signaling: int = ...,
        allow_high_precision_mv: int = ...,
        is_motion_mode_switchable: int = ...,
        use_ref_frame_mvs: int = ...,
        disable_frame_end_update_cdf: int = ...,
        allow_warped_motion: int = ...,
        reduced_tx_set: int = ...,
        reference_select: int = ...,
        skip_mode_present: int = ...,
        delta_q_present: int = ...,
        delta_lf_present: int = ...,
        delta_lf_multi: int = ...,
        segmentation_enabled: int = ...,
        segmentation_update_map: int = ...,
        segmentation_temporal_update: int = ...,
        segmentation_update_data: int = ...,
        UsesLr: int = ...,
        usesChromaLr: int = ...,
        apply_grain: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoDecodeAV1ReferenceInfo(ctypes.Structure):
    flags: StdVideoDecodeAV1ReferenceInfoFlags
    frame_type: int
    RefFrameSignBias: int
    OrderHint: int
    SavedOrderHints: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoDecodeAV1ReferenceInfoFlags = ...,
        frame_type: int = ...,
        RefFrameSignBias: int = ...,
        OrderHint: int = ...,
        SavedOrderHints: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoDecodeAV1ReferenceInfoFlags(ctypes.Structure):
    disable_frame_end_update_cdf: int
    segmentation_enabled: int
    reserved: int
    def __init__(
        self,
        disable_frame_end_update_cdf: int = ...,
        segmentation_enabled: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoDecodeH264PictureInfo(ctypes.Structure):
    flags: StdVideoDecodeH264PictureInfoFlags
    seq_parameter_set_id: int
    pic_parameter_set_id: int
    reserved1: int
    reserved2: int
    frame_num: int
    idr_pic_id: int
    PicOrderCnt: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoDecodeH264PictureInfoFlags = ...,
        seq_parameter_set_id: int = ...,
        pic_parameter_set_id: int = ...,
        reserved1: int = ...,
        reserved2: int = ...,
        frame_num: int = ...,
        idr_pic_id: int = ...,
        PicOrderCnt: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoDecodeH264PictureInfoFlags(ctypes.Structure):
    field_pic_flag: int
    is_intra: int
    IdrPicFlag: int
    bottom_field_flag: int
    is_reference: int
    complementary_field_pair: int
    def __init__(
        self,
        field_pic_flag: int = ...,
        is_intra: int = ...,
        IdrPicFlag: int = ...,
        bottom_field_flag: int = ...,
        is_reference: int = ...,
        complementary_field_pair: int = ...,
    ) -> None: ...

class StdVideoDecodeH264ReferenceInfo(ctypes.Structure):
    flags: StdVideoDecodeH264ReferenceInfoFlags
    FrameNum: int
    reserved: int
    PicOrderCnt: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoDecodeH264ReferenceInfoFlags = ...,
        FrameNum: int = ...,
        reserved: int = ...,
        PicOrderCnt: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoDecodeH264ReferenceInfoFlags(ctypes.Structure):
    top_field_flag: int
    bottom_field_flag: int
    used_for_long_term_reference: int
    is_non_existing: int
    def __init__(
        self,
        top_field_flag: int = ...,
        bottom_field_flag: int = ...,
        used_for_long_term_reference: int = ...,
        is_non_existing: int = ...,
    ) -> None: ...

class StdVideoDecodeH265PictureInfo(ctypes.Structure):
    flags: StdVideoDecodeH265PictureInfoFlags
    sps_video_parameter_set_id: int
    pps_seq_parameter_set_id: int
    pps_pic_parameter_set_id: int
    NumDeltaPocsOfRefRpsIdx: int
    PicOrderCntVal: int
    NumBitsForSTRefPicSetInSlice: int
    reserved: int
    RefPicSetStCurrBefore: ctypes.Array[Any]
    RefPicSetStCurrAfter: ctypes.Array[Any]
    RefPicSetLtCurr: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoDecodeH265PictureInfoFlags = ...,
        sps_video_parameter_set_id: int = ...,
        pps_seq_parameter_set_id: int = ...,
        pps_pic_parameter_set_id: int = ...,
        NumDeltaPocsOfRefRpsIdx: int = ...,
        PicOrderCntVal: int = ...,
        NumBitsForSTRefPicSetInSlice: int = ...,
        reserved: int = ...,
        RefPicSetStCurrBefore: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        RefPicSetStCurrAfter: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        RefPicSetLtCurr: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoDecodeH265PictureInfoFlags(ctypes.Structure):
    IrapPicFlag: int
    IdrPicFlag: int
    IsReference: int
    short_term_ref_pic_set_sps_flag: int
    def __init__(
        self,
        IrapPicFlag: int = ...,
        IdrPicFlag: int = ...,
        IsReference: int = ...,
        short_term_ref_pic_set_sps_flag: int = ...,
    ) -> None: ...

class StdVideoDecodeH265ReferenceInfo(ctypes.Structure):
    flags: StdVideoDecodeH265ReferenceInfoFlags
    PicOrderCntVal: int
    def __init__(
        self,
        flags: StdVideoDecodeH265ReferenceInfoFlags = ...,
        PicOrderCntVal: int = ...,
    ) -> None: ...

class StdVideoDecodeH265ReferenceInfoFlags(ctypes.Structure):
    used_for_long_term_reference: int
    unused_for_reference: int
    def __init__(
        self,
        used_for_long_term_reference: int = ...,
        unused_for_reference: int = ...,
    ) -> None: ...

class StdVideoDecodeVP9PictureInfo(ctypes.Structure):
    flags: StdVideoDecodeVP9PictureInfoFlags
    profile: StdVideoVP9Profile
    frame_type: StdVideoVP9FrameType
    frame_context_idx: int
    reset_frame_context: int
    refresh_frame_flags: int
    ref_frame_sign_bias_mask: int
    interpolation_filter: StdVideoVP9InterpolationFilter
    base_q_idx: int
    delta_q_y_dc: int
    delta_q_uv_dc: int
    delta_q_uv_ac: int
    tile_cols_log2: int
    tile_rows_log2: int
    reserved1: ctypes.Array[Any]
    pColorConfig: Any
    pLoopFilter: Any
    pSegmentation: Any
    def __init__(
        self,
        flags: StdVideoDecodeVP9PictureInfoFlags = ...,
        profile: StdVideoVP9Profile = ...,
        frame_type: StdVideoVP9FrameType = ...,
        frame_context_idx: int = ...,
        reset_frame_context: int = ...,
        refresh_frame_flags: int = ...,
        ref_frame_sign_bias_mask: int = ...,
        interpolation_filter: StdVideoVP9InterpolationFilter = ...,
        base_q_idx: int = ...,
        delta_q_y_dc: int = ...,
        delta_q_uv_dc: int = ...,
        delta_q_uv_ac: int = ...,
        tile_cols_log2: int = ...,
        tile_rows_log2: int = ...,
        reserved1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pColorConfig: StdVideoVP9ColorConfig | Sequence[StdVideoVP9ColorConfig] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLoopFilter: StdVideoVP9LoopFilter | Sequence[StdVideoVP9LoopFilter] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSegmentation: StdVideoVP9Segmentation | Sequence[StdVideoVP9Segmentation] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoDecodeVP9PictureInfoFlags(ctypes.Structure):
    error_resilient_mode: int
    intra_only: int
    allow_high_precision_mv: int
    refresh_frame_context: int
    frame_parallel_decoding_mode: int
    segmentation_enabled: int
    show_frame: int
    UsePrevFrameMvs: int
    reserved: int
    def __init__(
        self,
        error_resilient_mode: int = ...,
        intra_only: int = ...,
        allow_high_precision_mv: int = ...,
        refresh_frame_context: int = ...,
        frame_parallel_decoding_mode: int = ...,
        segmentation_enabled: int = ...,
        show_frame: int = ...,
        UsePrevFrameMvs: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeAV1DecoderModelInfo(ctypes.Structure):
    buffer_delay_length_minus_1: int
    buffer_removal_time_length_minus_1: int
    frame_presentation_time_length_minus_1: int
    reserved1: int
    num_units_in_decoding_tick: int
    def __init__(
        self,
        buffer_delay_length_minus_1: int = ...,
        buffer_removal_time_length_minus_1: int = ...,
        frame_presentation_time_length_minus_1: int = ...,
        reserved1: int = ...,
        num_units_in_decoding_tick: int = ...,
    ) -> None: ...

class StdVideoEncodeAV1ExtensionHeader(ctypes.Structure):
    temporal_id: int
    spatial_id: int
    def __init__(self, temporal_id: int = ..., spatial_id: int = ...) -> None: ...

class StdVideoEncodeAV1OperatingPointInfo(ctypes.Structure):
    flags: StdVideoEncodeAV1OperatingPointInfoFlags
    operating_point_idc: int
    seq_level_idx: int
    seq_tier: int
    decoder_buffer_delay: int
    encoder_buffer_delay: int
    initial_display_delay_minus_1: int
    def __init__(
        self,
        flags: StdVideoEncodeAV1OperatingPointInfoFlags = ...,
        operating_point_idc: int = ...,
        seq_level_idx: int = ...,
        seq_tier: int = ...,
        decoder_buffer_delay: int = ...,
        encoder_buffer_delay: int = ...,
        initial_display_delay_minus_1: int = ...,
    ) -> None: ...

class StdVideoEncodeAV1OperatingPointInfoFlags(ctypes.Structure):
    decoder_model_present_for_this_op: int
    low_delay_mode_flag: int
    initial_display_delay_present_for_this_op: int
    reserved: int
    def __init__(
        self,
        decoder_model_present_for_this_op: int = ...,
        low_delay_mode_flag: int = ...,
        initial_display_delay_present_for_this_op: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeAV1PictureInfo(ctypes.Structure):
    flags: StdVideoEncodeAV1PictureInfoFlags
    frame_type: StdVideoAV1FrameType
    frame_presentation_time: int
    current_frame_id: int
    order_hint: int
    primary_ref_frame: int
    refresh_frame_flags: int
    coded_denom: int
    render_width_minus_1: int
    render_height_minus_1: int
    interpolation_filter: StdVideoAV1InterpolationFilter
    TxMode: StdVideoAV1TxMode
    delta_q_res: int
    delta_lf_res: int
    ref_order_hint: ctypes.Array[Any]
    ref_frame_idx: ctypes.Array[Any]
    reserved1: ctypes.Array[Any]
    delta_frame_id_minus_1: ctypes.Array[Any]
    pTileInfo: Any
    pQuantization: Any
    pSegmentation: Any
    pLoopFilter: Any
    pCDEF: Any
    pLoopRestoration: Any
    pGlobalMotion: Any
    pExtensionHeader: Any
    pBufferRemovalTimes: Any
    def __init__(
        self,
        flags: StdVideoEncodeAV1PictureInfoFlags = ...,
        frame_type: StdVideoAV1FrameType = ...,
        frame_presentation_time: int = ...,
        current_frame_id: int = ...,
        order_hint: int = ...,
        primary_ref_frame: int = ...,
        refresh_frame_flags: int = ...,
        coded_denom: int = ...,
        render_width_minus_1: int = ...,
        render_height_minus_1: int = ...,
        interpolation_filter: StdVideoAV1InterpolationFilter = ...,
        TxMode: StdVideoAV1TxMode = ...,
        delta_q_res: int = ...,
        delta_lf_res: int = ...,
        ref_order_hint: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ref_frame_idx: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        reserved1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        delta_frame_id_minus_1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pTileInfo: StdVideoAV1TileInfo | Sequence[StdVideoAV1TileInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pQuantization: StdVideoAV1Quantization | Sequence[StdVideoAV1Quantization] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSegmentation: StdVideoAV1Segmentation | Sequence[StdVideoAV1Segmentation] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLoopFilter: StdVideoAV1LoopFilter | Sequence[StdVideoAV1LoopFilter] | Buffer | ctypes.Array[Any] | int | None = ...,
        pCDEF: StdVideoAV1CDEF | Sequence[StdVideoAV1CDEF] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLoopRestoration: StdVideoAV1LoopRestoration | Sequence[StdVideoAV1LoopRestoration] | Buffer | ctypes.Array[Any] | int | None = ...,
        pGlobalMotion: StdVideoAV1GlobalMotion | Sequence[StdVideoAV1GlobalMotion] | Buffer | ctypes.Array[Any] | int | None = ...,
        pExtensionHeader: StdVideoEncodeAV1ExtensionHeader | Sequence[StdVideoEncodeAV1ExtensionHeader] | Buffer | ctypes.Array[Any] | int | None = ...,
        pBufferRemovalTimes: int | Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoEncodeAV1PictureInfoFlags(ctypes.Structure):
    error_resilient_mode: int
    disable_cdf_update: int
    use_superres: int
    render_and_frame_size_different: int
    allow_screen_content_tools: int
    is_filter_switchable: int
    force_integer_mv: int
    frame_size_override_flag: int
    buffer_removal_time_present_flag: int
    allow_intrabc: int
    frame_refs_short_signaling: int
    allow_high_precision_mv: int
    is_motion_mode_switchable: int
    use_ref_frame_mvs: int
    disable_frame_end_update_cdf: int
    allow_warped_motion: int
    reduced_tx_set: int
    skip_mode_present: int
    delta_q_present: int
    delta_lf_present: int
    delta_lf_multi: int
    segmentation_enabled: int
    segmentation_update_map: int
    segmentation_temporal_update: int
    segmentation_update_data: int
    UsesLr: int
    usesChromaLr: int
    show_frame: int
    showable_frame: int
    reserved: int
    def __init__(
        self,
        error_resilient_mode: int = ...,
        disable_cdf_update: int = ...,
        use_superres: int = ...,
        render_and_frame_size_different: int = ...,
        allow_screen_content_tools: int = ...,
        is_filter_switchable: int = ...,
        force_integer_mv: int = ...,
        frame_size_override_flag: int = ...,
        buffer_removal_time_present_flag: int = ...,
        allow_intrabc: int = ...,
        frame_refs_short_signaling: int = ...,
        allow_high_precision_mv: int = ...,
        is_motion_mode_switchable: int = ...,
        use_ref_frame_mvs: int = ...,
        disable_frame_end_update_cdf: int = ...,
        allow_warped_motion: int = ...,
        reduced_tx_set: int = ...,
        skip_mode_present: int = ...,
        delta_q_present: int = ...,
        delta_lf_present: int = ...,
        delta_lf_multi: int = ...,
        segmentation_enabled: int = ...,
        segmentation_update_map: int = ...,
        segmentation_temporal_update: int = ...,
        segmentation_update_data: int = ...,
        UsesLr: int = ...,
        usesChromaLr: int = ...,
        show_frame: int = ...,
        showable_frame: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeAV1ReferenceInfo(ctypes.Structure):
    flags: StdVideoEncodeAV1ReferenceInfoFlags
    RefFrameId: int
    frame_type: StdVideoAV1FrameType
    OrderHint: int
    reserved1: ctypes.Array[Any]
    pExtensionHeader: Any
    def __init__(
        self,
        flags: StdVideoEncodeAV1ReferenceInfoFlags = ...,
        RefFrameId: int = ...,
        frame_type: StdVideoAV1FrameType = ...,
        OrderHint: int = ...,
        reserved1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pExtensionHeader: StdVideoEncodeAV1ExtensionHeader | Sequence[StdVideoEncodeAV1ExtensionHeader] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoEncodeAV1ReferenceInfoFlags(ctypes.Structure):
    disable_frame_end_update_cdf: int
    segmentation_enabled: int
    reserved: int
    def __init__(
        self,
        disable_frame_end_update_cdf: int = ...,
        segmentation_enabled: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeH264PictureInfo(ctypes.Structure):
    flags: StdVideoEncodeH264PictureInfoFlags
    seq_parameter_set_id: int
    pic_parameter_set_id: int
    idr_pic_id: int
    primary_pic_type: StdVideoH264PictureType
    frame_num: int
    PicOrderCnt: int
    temporal_id: int
    reserved1: ctypes.Array[Any]
    pRefLists: Any
    def __init__(
        self,
        flags: StdVideoEncodeH264PictureInfoFlags = ...,
        seq_parameter_set_id: int = ...,
        pic_parameter_set_id: int = ...,
        idr_pic_id: int = ...,
        primary_pic_type: StdVideoH264PictureType = ...,
        frame_num: int = ...,
        PicOrderCnt: int = ...,
        temporal_id: int = ...,
        reserved1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pRefLists: StdVideoEncodeH264ReferenceListsInfo | Sequence[StdVideoEncodeH264ReferenceListsInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoEncodeH264PictureInfoFlags(ctypes.Structure):
    IdrPicFlag: int
    is_reference: int
    no_output_of_prior_pics_flag: int
    long_term_reference_flag: int
    adaptive_ref_pic_marking_mode_flag: int
    reserved: int
    def __init__(
        self,
        IdrPicFlag: int = ...,
        is_reference: int = ...,
        no_output_of_prior_pics_flag: int = ...,
        long_term_reference_flag: int = ...,
        adaptive_ref_pic_marking_mode_flag: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeH264RefListModEntry(ctypes.Structure):
    modification_of_pic_nums_idc: StdVideoH264ModificationOfPicNumsIdc
    abs_diff_pic_num_minus1: int
    long_term_pic_num: int
    def __init__(
        self,
        modification_of_pic_nums_idc: StdVideoH264ModificationOfPicNumsIdc = ...,
        abs_diff_pic_num_minus1: int = ...,
        long_term_pic_num: int = ...,
    ) -> None: ...

class StdVideoEncodeH264RefPicMarkingEntry(ctypes.Structure):
    memory_management_control_operation: StdVideoH264MemMgmtControlOp
    difference_of_pic_nums_minus1: int
    long_term_pic_num: int
    long_term_frame_idx: int
    max_long_term_frame_idx_plus1: int
    def __init__(
        self,
        memory_management_control_operation: StdVideoH264MemMgmtControlOp = ...,
        difference_of_pic_nums_minus1: int = ...,
        long_term_pic_num: int = ...,
        long_term_frame_idx: int = ...,
        max_long_term_frame_idx_plus1: int = ...,
    ) -> None: ...

class StdVideoEncodeH264ReferenceInfo(ctypes.Structure):
    flags: StdVideoEncodeH264ReferenceInfoFlags
    primary_pic_type: StdVideoH264PictureType
    FrameNum: int
    PicOrderCnt: int
    long_term_pic_num: int
    long_term_frame_idx: int
    temporal_id: int
    def __init__(
        self,
        flags: StdVideoEncodeH264ReferenceInfoFlags = ...,
        primary_pic_type: StdVideoH264PictureType = ...,
        FrameNum: int = ...,
        PicOrderCnt: int = ...,
        long_term_pic_num: int = ...,
        long_term_frame_idx: int = ...,
        temporal_id: int = ...,
    ) -> None: ...

class StdVideoEncodeH264ReferenceInfoFlags(ctypes.Structure):
    used_for_long_term_reference: int
    reserved: int
    def __init__(self, used_for_long_term_reference: int = ..., reserved: int = ...) -> None: ...

class StdVideoEncodeH264ReferenceListsInfo(ctypes.Structure):
    flags: StdVideoEncodeH264ReferenceListsInfoFlags
    num_ref_idx_l0_active_minus1: int
    num_ref_idx_l1_active_minus1: int
    RefPicList0: ctypes.Array[Any]
    RefPicList1: ctypes.Array[Any]
    refList0ModOpCount: int
    refList1ModOpCount: int
    refPicMarkingOpCount: int
    reserved1: ctypes.Array[Any]
    pRefList0ModOperations: Any
    pRefList1ModOperations: Any
    pRefPicMarkingOperations: Any
    def __init__(
        self,
        flags: StdVideoEncodeH264ReferenceListsInfoFlags = ...,
        num_ref_idx_l0_active_minus1: int = ...,
        num_ref_idx_l1_active_minus1: int = ...,
        RefPicList0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        RefPicList1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        refList0ModOpCount: int = ...,
        refList1ModOpCount: int = ...,
        refPicMarkingOpCount: int = ...,
        reserved1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pRefList0ModOperations: Sequence[StdVideoEncodeH264RefListModEntry] | Buffer | ctypes.Array[Any] | int | None = ...,
        pRefList1ModOperations: Sequence[StdVideoEncodeH264RefListModEntry] | Buffer | ctypes.Array[Any] | int | None = ...,
        pRefPicMarkingOperations: Sequence[StdVideoEncodeH264RefPicMarkingEntry] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoEncodeH264ReferenceListsInfoFlags(ctypes.Structure):
    ref_pic_list_modification_flag_l0: int
    ref_pic_list_modification_flag_l1: int
    reserved: int
    def __init__(
        self,
        ref_pic_list_modification_flag_l0: int = ...,
        ref_pic_list_modification_flag_l1: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeH264SliceHeader(ctypes.Structure):
    flags: StdVideoEncodeH264SliceHeaderFlags
    first_mb_in_slice: int
    slice_type: StdVideoH264SliceType
    slice_alpha_c0_offset_div2: int
    slice_beta_offset_div2: int
    slice_qp_delta: int
    reserved1: int
    cabac_init_idc: StdVideoH264CabacInitIdc
    disable_deblocking_filter_idc: StdVideoH264DisableDeblockingFilterIdc
    pWeightTable: Any
    def __init__(
        self,
        flags: StdVideoEncodeH264SliceHeaderFlags = ...,
        first_mb_in_slice: int = ...,
        slice_type: StdVideoH264SliceType = ...,
        slice_alpha_c0_offset_div2: int = ...,
        slice_beta_offset_div2: int = ...,
        slice_qp_delta: int = ...,
        reserved1: int = ...,
        cabac_init_idc: StdVideoH264CabacInitIdc = ...,
        disable_deblocking_filter_idc: StdVideoH264DisableDeblockingFilterIdc = ...,
        pWeightTable: StdVideoEncodeH264WeightTable | Sequence[StdVideoEncodeH264WeightTable] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoEncodeH264SliceHeaderFlags(ctypes.Structure):
    direct_spatial_mv_pred_flag: int
    num_ref_idx_active_override_flag: int
    reserved: int
    def __init__(
        self,
        direct_spatial_mv_pred_flag: int = ...,
        num_ref_idx_active_override_flag: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeH264WeightTable(ctypes.Structure):
    flags: StdVideoEncodeH264WeightTableFlags
    luma_log2_weight_denom: int
    chroma_log2_weight_denom: int
    luma_weight_l0: ctypes.Array[Any]
    luma_offset_l0: ctypes.Array[Any]
    chroma_weight_l0: ctypes.Array[Any]
    chroma_offset_l0: ctypes.Array[Any]
    luma_weight_l1: ctypes.Array[Any]
    luma_offset_l1: ctypes.Array[Any]
    chroma_weight_l1: ctypes.Array[Any]
    chroma_offset_l1: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoEncodeH264WeightTableFlags = ...,
        luma_log2_weight_denom: int = ...,
        chroma_log2_weight_denom: int = ...,
        luma_weight_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        luma_offset_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        chroma_weight_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        chroma_offset_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        luma_weight_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        luma_offset_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        chroma_weight_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        chroma_offset_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoEncodeH264WeightTableFlags(ctypes.Structure):
    luma_weight_l0_flag: int
    chroma_weight_l0_flag: int
    luma_weight_l1_flag: int
    chroma_weight_l1_flag: int
    def __init__(
        self,
        luma_weight_l0_flag: int = ...,
        chroma_weight_l0_flag: int = ...,
        luma_weight_l1_flag: int = ...,
        chroma_weight_l1_flag: int = ...,
    ) -> None: ...

class StdVideoEncodeH265LongTermRefPics(ctypes.Structure):
    num_long_term_sps: int
    num_long_term_pics: int
    lt_idx_sps: ctypes.Array[Any]
    poc_lsb_lt: ctypes.Array[Any]
    used_by_curr_pic_lt_flag: int
    delta_poc_msb_present_flag: ctypes.Array[Any]
    delta_poc_msb_cycle_lt: ctypes.Array[Any]
    def __init__(
        self,
        num_long_term_sps: int = ...,
        num_long_term_pics: int = ...,
        lt_idx_sps: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        poc_lsb_lt: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        used_by_curr_pic_lt_flag: int = ...,
        delta_poc_msb_present_flag: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        delta_poc_msb_cycle_lt: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoEncodeH265PictureInfo(ctypes.Structure):
    flags: StdVideoEncodeH265PictureInfoFlags
    pic_type: StdVideoH265PictureType
    sps_video_parameter_set_id: int
    pps_seq_parameter_set_id: int
    pps_pic_parameter_set_id: int
    short_term_ref_pic_set_idx: int
    PicOrderCntVal: int
    TemporalId: int
    reserved1: ctypes.Array[Any]
    pRefLists: Any
    pShortTermRefPicSet: Any
    pLongTermRefPics: Any
    def __init__(
        self,
        flags: StdVideoEncodeH265PictureInfoFlags = ...,
        pic_type: StdVideoH265PictureType = ...,
        sps_video_parameter_set_id: int = ...,
        pps_seq_parameter_set_id: int = ...,
        pps_pic_parameter_set_id: int = ...,
        short_term_ref_pic_set_idx: int = ...,
        PicOrderCntVal: int = ...,
        TemporalId: int = ...,
        reserved1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pRefLists: StdVideoEncodeH265ReferenceListsInfo | Sequence[StdVideoEncodeH265ReferenceListsInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pShortTermRefPicSet: StdVideoH265ShortTermRefPicSet | Sequence[StdVideoH265ShortTermRefPicSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLongTermRefPics: StdVideoEncodeH265LongTermRefPics | Sequence[StdVideoEncodeH265LongTermRefPics] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoEncodeH265PictureInfoFlags(ctypes.Structure):
    is_reference: int
    IrapPicFlag: int
    used_for_long_term_reference: int
    discardable_flag: int
    cross_layer_bla_flag: int
    pic_output_flag: int
    no_output_of_prior_pics_flag: int
    short_term_ref_pic_set_sps_flag: int
    slice_temporal_mvp_enabled_flag: int
    reserved: int
    def __init__(
        self,
        is_reference: int = ...,
        IrapPicFlag: int = ...,
        used_for_long_term_reference: int = ...,
        discardable_flag: int = ...,
        cross_layer_bla_flag: int = ...,
        pic_output_flag: int = ...,
        no_output_of_prior_pics_flag: int = ...,
        short_term_ref_pic_set_sps_flag: int = ...,
        slice_temporal_mvp_enabled_flag: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeH265ReferenceInfo(ctypes.Structure):
    flags: StdVideoEncodeH265ReferenceInfoFlags
    pic_type: StdVideoH265PictureType
    PicOrderCntVal: int
    TemporalId: int
    def __init__(
        self,
        flags: StdVideoEncodeH265ReferenceInfoFlags = ...,
        pic_type: StdVideoH265PictureType = ...,
        PicOrderCntVal: int = ...,
        TemporalId: int = ...,
    ) -> None: ...

class StdVideoEncodeH265ReferenceInfoFlags(ctypes.Structure):
    used_for_long_term_reference: int
    unused_for_reference: int
    reserved: int
    def __init__(
        self,
        used_for_long_term_reference: int = ...,
        unused_for_reference: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeH265ReferenceListsInfo(ctypes.Structure):
    flags: StdVideoEncodeH265ReferenceListsInfoFlags
    num_ref_idx_l0_active_minus1: int
    num_ref_idx_l1_active_minus1: int
    RefPicList0: ctypes.Array[Any]
    RefPicList1: ctypes.Array[Any]
    list_entry_l0: ctypes.Array[Any]
    list_entry_l1: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoEncodeH265ReferenceListsInfoFlags = ...,
        num_ref_idx_l0_active_minus1: int = ...,
        num_ref_idx_l1_active_minus1: int = ...,
        RefPicList0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        RefPicList1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        list_entry_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        list_entry_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoEncodeH265ReferenceListsInfoFlags(ctypes.Structure):
    ref_pic_list_modification_flag_l0: int
    ref_pic_list_modification_flag_l1: int
    reserved: int
    def __init__(
        self,
        ref_pic_list_modification_flag_l0: int = ...,
        ref_pic_list_modification_flag_l1: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeH265SliceSegmentHeader(ctypes.Structure):
    flags: StdVideoEncodeH265SliceSegmentHeaderFlags
    slice_type: StdVideoH265SliceType
    slice_segment_address: int
    collocated_ref_idx: int
    MaxNumMergeCand: int
    slice_cb_qp_offset: int
    slice_cr_qp_offset: int
    slice_beta_offset_div2: int
    slice_tc_offset_div2: int
    slice_act_y_qp_offset: int
    slice_act_cb_qp_offset: int
    slice_act_cr_qp_offset: int
    slice_qp_delta: int
    reserved1: int
    pWeightTable: Any
    def __init__(
        self,
        flags: StdVideoEncodeH265SliceSegmentHeaderFlags = ...,
        slice_type: StdVideoH265SliceType = ...,
        slice_segment_address: int = ...,
        collocated_ref_idx: int = ...,
        MaxNumMergeCand: int = ...,
        slice_cb_qp_offset: int = ...,
        slice_cr_qp_offset: int = ...,
        slice_beta_offset_div2: int = ...,
        slice_tc_offset_div2: int = ...,
        slice_act_y_qp_offset: int = ...,
        slice_act_cb_qp_offset: int = ...,
        slice_act_cr_qp_offset: int = ...,
        slice_qp_delta: int = ...,
        reserved1: int = ...,
        pWeightTable: StdVideoEncodeH265WeightTable | Sequence[StdVideoEncodeH265WeightTable] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoEncodeH265SliceSegmentHeaderFlags(ctypes.Structure):
    first_slice_segment_in_pic_flag: int
    dependent_slice_segment_flag: int
    slice_sao_luma_flag: int
    slice_sao_chroma_flag: int
    num_ref_idx_active_override_flag: int
    mvd_l1_zero_flag: int
    cabac_init_flag: int
    cu_chroma_qp_offset_enabled_flag: int
    deblocking_filter_override_flag: int
    slice_deblocking_filter_disabled_flag: int
    collocated_from_l0_flag: int
    slice_loop_filter_across_slices_enabled_flag: int
    reserved: int
    def __init__(
        self,
        first_slice_segment_in_pic_flag: int = ...,
        dependent_slice_segment_flag: int = ...,
        slice_sao_luma_flag: int = ...,
        slice_sao_chroma_flag: int = ...,
        num_ref_idx_active_override_flag: int = ...,
        mvd_l1_zero_flag: int = ...,
        cabac_init_flag: int = ...,
        cu_chroma_qp_offset_enabled_flag: int = ...,
        deblocking_filter_override_flag: int = ...,
        slice_deblocking_filter_disabled_flag: int = ...,
        collocated_from_l0_flag: int = ...,
        slice_loop_filter_across_slices_enabled_flag: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoEncodeH265WeightTable(ctypes.Structure):
    flags: StdVideoEncodeH265WeightTableFlags
    luma_log2_weight_denom: int
    delta_chroma_log2_weight_denom: int
    delta_luma_weight_l0: ctypes.Array[Any]
    luma_offset_l0: ctypes.Array[Any]
    delta_chroma_weight_l0: ctypes.Array[Any]
    delta_chroma_offset_l0: ctypes.Array[Any]
    delta_luma_weight_l1: ctypes.Array[Any]
    luma_offset_l1: ctypes.Array[Any]
    delta_chroma_weight_l1: ctypes.Array[Any]
    delta_chroma_offset_l1: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoEncodeH265WeightTableFlags = ...,
        luma_log2_weight_denom: int = ...,
        delta_chroma_log2_weight_denom: int = ...,
        delta_luma_weight_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        luma_offset_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        delta_chroma_weight_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        delta_chroma_offset_l0: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        delta_luma_weight_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        luma_offset_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        delta_chroma_weight_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        delta_chroma_offset_l1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoEncodeH265WeightTableFlags(ctypes.Structure):
    luma_weight_l0_flag: int
    chroma_weight_l0_flag: int
    luma_weight_l1_flag: int
    chroma_weight_l1_flag: int
    def __init__(
        self,
        luma_weight_l0_flag: int = ...,
        chroma_weight_l0_flag: int = ...,
        luma_weight_l1_flag: int = ...,
        chroma_weight_l1_flag: int = ...,
    ) -> None: ...

class StdVideoH264HrdParameters(ctypes.Structure):
    cpb_cnt_minus1: int
    bit_rate_scale: int
    cpb_size_scale: int
    reserved1: int
    bit_rate_value_minus1: ctypes.Array[Any]
    cpb_size_value_minus1: ctypes.Array[Any]
    cbr_flag: ctypes.Array[Any]
    initial_cpb_removal_delay_length_minus1: int
    cpb_removal_delay_length_minus1: int
    dpb_output_delay_length_minus1: int
    time_offset_length: int
    def __init__(
        self,
        cpb_cnt_minus1: int = ...,
        bit_rate_scale: int = ...,
        cpb_size_scale: int = ...,
        reserved1: int = ...,
        bit_rate_value_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cpb_size_value_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cbr_flag: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        initial_cpb_removal_delay_length_minus1: int = ...,
        cpb_removal_delay_length_minus1: int = ...,
        dpb_output_delay_length_minus1: int = ...,
        time_offset_length: int = ...,
    ) -> None: ...

class StdVideoH264PictureParameterSet(ctypes.Structure):
    flags: StdVideoH264PpsFlags
    seq_parameter_set_id: int
    pic_parameter_set_id: int
    num_ref_idx_l0_default_active_minus1: int
    num_ref_idx_l1_default_active_minus1: int
    weighted_bipred_idc: StdVideoH264WeightedBipredIdc
    pic_init_qp_minus26: int
    pic_init_qs_minus26: int
    chroma_qp_index_offset: int
    second_chroma_qp_index_offset: int
    pScalingLists: Any
    def __init__(
        self,
        flags: StdVideoH264PpsFlags = ...,
        seq_parameter_set_id: int = ...,
        pic_parameter_set_id: int = ...,
        num_ref_idx_l0_default_active_minus1: int = ...,
        num_ref_idx_l1_default_active_minus1: int = ...,
        weighted_bipred_idc: StdVideoH264WeightedBipredIdc = ...,
        pic_init_qp_minus26: int = ...,
        pic_init_qs_minus26: int = ...,
        chroma_qp_index_offset: int = ...,
        second_chroma_qp_index_offset: int = ...,
        pScalingLists: StdVideoH264ScalingLists | Sequence[StdVideoH264ScalingLists] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoH264PpsFlags(ctypes.Structure):
    transform_8x8_mode_flag: int
    redundant_pic_cnt_present_flag: int
    constrained_intra_pred_flag: int
    deblocking_filter_control_present_flag: int
    weighted_pred_flag: int
    bottom_field_pic_order_in_frame_present_flag: int
    entropy_coding_mode_flag: int
    pic_scaling_matrix_present_flag: int
    def __init__(
        self,
        transform_8x8_mode_flag: int = ...,
        redundant_pic_cnt_present_flag: int = ...,
        constrained_intra_pred_flag: int = ...,
        deblocking_filter_control_present_flag: int = ...,
        weighted_pred_flag: int = ...,
        bottom_field_pic_order_in_frame_present_flag: int = ...,
        entropy_coding_mode_flag: int = ...,
        pic_scaling_matrix_present_flag: int = ...,
    ) -> None: ...

class StdVideoH264ScalingLists(ctypes.Structure):
    scaling_list_present_mask: int
    use_default_scaling_matrix_mask: int
    ScalingList4x4: ctypes.Array[Any]
    ScalingList8x8: ctypes.Array[Any]
    def __init__(
        self,
        scaling_list_present_mask: int = ...,
        use_default_scaling_matrix_mask: int = ...,
        ScalingList4x4: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ScalingList8x8: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoH264SequenceParameterSet(ctypes.Structure):
    flags: StdVideoH264SpsFlags
    profile_idc: StdVideoH264ProfileIdc
    level_idc: StdVideoH264LevelIdc
    chroma_format_idc: StdVideoH264ChromaFormatIdc
    seq_parameter_set_id: int
    bit_depth_luma_minus8: int
    bit_depth_chroma_minus8: int
    log2_max_frame_num_minus4: int
    pic_order_cnt_type: StdVideoH264PocType
    offset_for_non_ref_pic: int
    offset_for_top_to_bottom_field: int
    log2_max_pic_order_cnt_lsb_minus4: int
    num_ref_frames_in_pic_order_cnt_cycle: int
    max_num_ref_frames: int
    reserved1: int
    pic_width_in_mbs_minus1: int
    pic_height_in_map_units_minus1: int
    frame_crop_left_offset: int
    frame_crop_right_offset: int
    frame_crop_top_offset: int
    frame_crop_bottom_offset: int
    reserved2: int
    pOffsetForRefFrame: Any
    pScalingLists: Any
    pSequenceParameterSetVui: Any
    def __init__(
        self,
        flags: StdVideoH264SpsFlags = ...,
        profile_idc: StdVideoH264ProfileIdc = ...,
        level_idc: StdVideoH264LevelIdc = ...,
        chroma_format_idc: StdVideoH264ChromaFormatIdc = ...,
        seq_parameter_set_id: int = ...,
        bit_depth_luma_minus8: int = ...,
        bit_depth_chroma_minus8: int = ...,
        log2_max_frame_num_minus4: int = ...,
        pic_order_cnt_type: StdVideoH264PocType = ...,
        offset_for_non_ref_pic: int = ...,
        offset_for_top_to_bottom_field: int = ...,
        log2_max_pic_order_cnt_lsb_minus4: int = ...,
        num_ref_frames_in_pic_order_cnt_cycle: int = ...,
        max_num_ref_frames: int = ...,
        reserved1: int = ...,
        pic_width_in_mbs_minus1: int = ...,
        pic_height_in_map_units_minus1: int = ...,
        frame_crop_left_offset: int = ...,
        frame_crop_right_offset: int = ...,
        frame_crop_top_offset: int = ...,
        frame_crop_bottom_offset: int = ...,
        reserved2: int = ...,
        pOffsetForRefFrame: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pScalingLists: StdVideoH264ScalingLists | Sequence[StdVideoH264ScalingLists] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSequenceParameterSetVui: StdVideoH264SequenceParameterSetVui | Sequence[StdVideoH264SequenceParameterSetVui] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoH264SequenceParameterSetVui(ctypes.Structure):
    flags: StdVideoH264SpsVuiFlags
    aspect_ratio_idc: StdVideoH264AspectRatioIdc
    sar_width: int
    sar_height: int
    video_format: int
    colour_primaries: int
    transfer_characteristics: int
    matrix_coefficients: int
    num_units_in_tick: int
    time_scale: int
    max_num_reorder_frames: int
    max_dec_frame_buffering: int
    chroma_sample_loc_type_top_field: int
    chroma_sample_loc_type_bottom_field: int
    reserved1: int
    pHrdParameters: Any
    def __init__(
        self,
        flags: StdVideoH264SpsVuiFlags = ...,
        aspect_ratio_idc: StdVideoH264AspectRatioIdc = ...,
        sar_width: int = ...,
        sar_height: int = ...,
        video_format: int = ...,
        colour_primaries: int = ...,
        transfer_characteristics: int = ...,
        matrix_coefficients: int = ...,
        num_units_in_tick: int = ...,
        time_scale: int = ...,
        max_num_reorder_frames: int = ...,
        max_dec_frame_buffering: int = ...,
        chroma_sample_loc_type_top_field: int = ...,
        chroma_sample_loc_type_bottom_field: int = ...,
        reserved1: int = ...,
        pHrdParameters: StdVideoH264HrdParameters | Sequence[StdVideoH264HrdParameters] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoH264SpsFlags(ctypes.Structure):
    constraint_set0_flag: int
    constraint_set1_flag: int
    constraint_set2_flag: int
    constraint_set3_flag: int
    constraint_set4_flag: int
    constraint_set5_flag: int
    direct_8x8_inference_flag: int
    mb_adaptive_frame_field_flag: int
    frame_mbs_only_flag: int
    delta_pic_order_always_zero_flag: int
    separate_colour_plane_flag: int
    gaps_in_frame_num_value_allowed_flag: int
    qpprime_y_zero_transform_bypass_flag: int
    frame_cropping_flag: int
    seq_scaling_matrix_present_flag: int
    vui_parameters_present_flag: int
    def __init__(
        self,
        constraint_set0_flag: int = ...,
        constraint_set1_flag: int = ...,
        constraint_set2_flag: int = ...,
        constraint_set3_flag: int = ...,
        constraint_set4_flag: int = ...,
        constraint_set5_flag: int = ...,
        direct_8x8_inference_flag: int = ...,
        mb_adaptive_frame_field_flag: int = ...,
        frame_mbs_only_flag: int = ...,
        delta_pic_order_always_zero_flag: int = ...,
        separate_colour_plane_flag: int = ...,
        gaps_in_frame_num_value_allowed_flag: int = ...,
        qpprime_y_zero_transform_bypass_flag: int = ...,
        frame_cropping_flag: int = ...,
        seq_scaling_matrix_present_flag: int = ...,
        vui_parameters_present_flag: int = ...,
    ) -> None: ...

class StdVideoH264SpsVuiFlags(ctypes.Structure):
    aspect_ratio_info_present_flag: int
    overscan_info_present_flag: int
    overscan_appropriate_flag: int
    video_signal_type_present_flag: int
    video_full_range_flag: int
    color_description_present_flag: int
    chroma_loc_info_present_flag: int
    timing_info_present_flag: int
    fixed_frame_rate_flag: int
    bitstream_restriction_flag: int
    nal_hrd_parameters_present_flag: int
    vcl_hrd_parameters_present_flag: int
    def __init__(
        self,
        aspect_ratio_info_present_flag: int = ...,
        overscan_info_present_flag: int = ...,
        overscan_appropriate_flag: int = ...,
        video_signal_type_present_flag: int = ...,
        video_full_range_flag: int = ...,
        color_description_present_flag: int = ...,
        chroma_loc_info_present_flag: int = ...,
        timing_info_present_flag: int = ...,
        fixed_frame_rate_flag: int = ...,
        bitstream_restriction_flag: int = ...,
        nal_hrd_parameters_present_flag: int = ...,
        vcl_hrd_parameters_present_flag: int = ...,
    ) -> None: ...

class StdVideoH265DecPicBufMgr(ctypes.Structure):
    max_latency_increase_plus1: ctypes.Array[Any]
    max_dec_pic_buffering_minus1: ctypes.Array[Any]
    max_num_reorder_pics: ctypes.Array[Any]
    def __init__(
        self,
        max_latency_increase_plus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        max_dec_pic_buffering_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        max_num_reorder_pics: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoH265HrdFlags(ctypes.Structure):
    nal_hrd_parameters_present_flag: int
    vcl_hrd_parameters_present_flag: int
    sub_pic_hrd_params_present_flag: int
    sub_pic_cpb_params_in_pic_timing_sei_flag: int
    fixed_pic_rate_general_flag: int
    fixed_pic_rate_within_cvs_flag: int
    low_delay_hrd_flag: int
    def __init__(
        self,
        nal_hrd_parameters_present_flag: int = ...,
        vcl_hrd_parameters_present_flag: int = ...,
        sub_pic_hrd_params_present_flag: int = ...,
        sub_pic_cpb_params_in_pic_timing_sei_flag: int = ...,
        fixed_pic_rate_general_flag: int = ...,
        fixed_pic_rate_within_cvs_flag: int = ...,
        low_delay_hrd_flag: int = ...,
    ) -> None: ...

class StdVideoH265HrdParameters(ctypes.Structure):
    flags: StdVideoH265HrdFlags
    tick_divisor_minus2: int
    du_cpb_removal_delay_increment_length_minus1: int
    dpb_output_delay_du_length_minus1: int
    bit_rate_scale: int
    cpb_size_scale: int
    cpb_size_du_scale: int
    initial_cpb_removal_delay_length_minus1: int
    au_cpb_removal_delay_length_minus1: int
    dpb_output_delay_length_minus1: int
    cpb_cnt_minus1: ctypes.Array[Any]
    elemental_duration_in_tc_minus1: ctypes.Array[Any]
    reserved: ctypes.Array[Any]
    pSubLayerHrdParametersNal: Any
    pSubLayerHrdParametersVcl: Any
    def __init__(
        self,
        flags: StdVideoH265HrdFlags = ...,
        tick_divisor_minus2: int = ...,
        du_cpb_removal_delay_increment_length_minus1: int = ...,
        dpb_output_delay_du_length_minus1: int = ...,
        bit_rate_scale: int = ...,
        cpb_size_scale: int = ...,
        cpb_size_du_scale: int = ...,
        initial_cpb_removal_delay_length_minus1: int = ...,
        au_cpb_removal_delay_length_minus1: int = ...,
        dpb_output_delay_length_minus1: int = ...,
        cpb_cnt_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        elemental_duration_in_tc_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        reserved: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pSubLayerHrdParametersNal: Sequence[StdVideoH265SubLayerHrdParameters] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSubLayerHrdParametersVcl: Sequence[StdVideoH265SubLayerHrdParameters] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoH265LongTermRefPicsSps(ctypes.Structure):
    used_by_curr_pic_lt_sps_flag: int
    lt_ref_pic_poc_lsb_sps: ctypes.Array[Any]
    def __init__(
        self,
        used_by_curr_pic_lt_sps_flag: int = ...,
        lt_ref_pic_poc_lsb_sps: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoH265PictureParameterSet(ctypes.Structure):
    flags: StdVideoH265PpsFlags
    pps_pic_parameter_set_id: int
    pps_seq_parameter_set_id: int
    sps_video_parameter_set_id: int
    num_extra_slice_header_bits: int
    num_ref_idx_l0_default_active_minus1: int
    num_ref_idx_l1_default_active_minus1: int
    init_qp_minus26: int
    diff_cu_qp_delta_depth: int
    pps_cb_qp_offset: int
    pps_cr_qp_offset: int
    pps_beta_offset_div2: int
    pps_tc_offset_div2: int
    log2_parallel_merge_level_minus2: int
    log2_max_transform_skip_block_size_minus2: int
    diff_cu_chroma_qp_offset_depth: int
    chroma_qp_offset_list_len_minus1: int
    cb_qp_offset_list: ctypes.Array[Any]
    cr_qp_offset_list: ctypes.Array[Any]
    log2_sao_offset_scale_luma: int
    log2_sao_offset_scale_chroma: int
    pps_act_y_qp_offset_plus5: int
    pps_act_cb_qp_offset_plus5: int
    pps_act_cr_qp_offset_plus3: int
    pps_num_palette_predictor_initializers: int
    luma_bit_depth_entry_minus8: int
    chroma_bit_depth_entry_minus8: int
    num_tile_columns_minus1: int
    num_tile_rows_minus1: int
    reserved1: int
    reserved2: int
    column_width_minus1: ctypes.Array[Any]
    row_height_minus1: ctypes.Array[Any]
    reserved3: int
    pScalingLists: Any
    pPredictorPaletteEntries: Any
    def __init__(
        self,
        flags: StdVideoH265PpsFlags = ...,
        pps_pic_parameter_set_id: int = ...,
        pps_seq_parameter_set_id: int = ...,
        sps_video_parameter_set_id: int = ...,
        num_extra_slice_header_bits: int = ...,
        num_ref_idx_l0_default_active_minus1: int = ...,
        num_ref_idx_l1_default_active_minus1: int = ...,
        init_qp_minus26: int = ...,
        diff_cu_qp_delta_depth: int = ...,
        pps_cb_qp_offset: int = ...,
        pps_cr_qp_offset: int = ...,
        pps_beta_offset_div2: int = ...,
        pps_tc_offset_div2: int = ...,
        log2_parallel_merge_level_minus2: int = ...,
        log2_max_transform_skip_block_size_minus2: int = ...,
        diff_cu_chroma_qp_offset_depth: int = ...,
        chroma_qp_offset_list_len_minus1: int = ...,
        cb_qp_offset_list: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cr_qp_offset_list: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        log2_sao_offset_scale_luma: int = ...,
        log2_sao_offset_scale_chroma: int = ...,
        pps_act_y_qp_offset_plus5: int = ...,
        pps_act_cb_qp_offset_plus5: int = ...,
        pps_act_cr_qp_offset_plus3: int = ...,
        pps_num_palette_predictor_initializers: int = ...,
        luma_bit_depth_entry_minus8: int = ...,
        chroma_bit_depth_entry_minus8: int = ...,
        num_tile_columns_minus1: int = ...,
        num_tile_rows_minus1: int = ...,
        reserved1: int = ...,
        reserved2: int = ...,
        column_width_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        row_height_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        reserved3: int = ...,
        pScalingLists: StdVideoH265ScalingLists | Sequence[StdVideoH265ScalingLists] | Buffer | ctypes.Array[Any] | int | None = ...,
        pPredictorPaletteEntries: StdVideoH265PredictorPaletteEntries | Sequence[StdVideoH265PredictorPaletteEntries] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoH265PpsFlags(ctypes.Structure):
    dependent_slice_segments_enabled_flag: int
    output_flag_present_flag: int
    sign_data_hiding_enabled_flag: int
    cabac_init_present_flag: int
    constrained_intra_pred_flag: int
    transform_skip_enabled_flag: int
    cu_qp_delta_enabled_flag: int
    pps_slice_chroma_qp_offsets_present_flag: int
    weighted_pred_flag: int
    weighted_bipred_flag: int
    transquant_bypass_enabled_flag: int
    tiles_enabled_flag: int
    entropy_coding_sync_enabled_flag: int
    uniform_spacing_flag: int
    loop_filter_across_tiles_enabled_flag: int
    pps_loop_filter_across_slices_enabled_flag: int
    deblocking_filter_control_present_flag: int
    deblocking_filter_override_enabled_flag: int
    pps_deblocking_filter_disabled_flag: int
    pps_scaling_list_data_present_flag: int
    lists_modification_present_flag: int
    slice_segment_header_extension_present_flag: int
    pps_extension_present_flag: int
    cross_component_prediction_enabled_flag: int
    chroma_qp_offset_list_enabled_flag: int
    pps_curr_pic_ref_enabled_flag: int
    residual_adaptive_colour_transform_enabled_flag: int
    pps_slice_act_qp_offsets_present_flag: int
    pps_palette_predictor_initializers_present_flag: int
    monochrome_palette_flag: int
    pps_range_extension_flag: int
    def __init__(
        self,
        dependent_slice_segments_enabled_flag: int = ...,
        output_flag_present_flag: int = ...,
        sign_data_hiding_enabled_flag: int = ...,
        cabac_init_present_flag: int = ...,
        constrained_intra_pred_flag: int = ...,
        transform_skip_enabled_flag: int = ...,
        cu_qp_delta_enabled_flag: int = ...,
        pps_slice_chroma_qp_offsets_present_flag: int = ...,
        weighted_pred_flag: int = ...,
        weighted_bipred_flag: int = ...,
        transquant_bypass_enabled_flag: int = ...,
        tiles_enabled_flag: int = ...,
        entropy_coding_sync_enabled_flag: int = ...,
        uniform_spacing_flag: int = ...,
        loop_filter_across_tiles_enabled_flag: int = ...,
        pps_loop_filter_across_slices_enabled_flag: int = ...,
        deblocking_filter_control_present_flag: int = ...,
        deblocking_filter_override_enabled_flag: int = ...,
        pps_deblocking_filter_disabled_flag: int = ...,
        pps_scaling_list_data_present_flag: int = ...,
        lists_modification_present_flag: int = ...,
        slice_segment_header_extension_present_flag: int = ...,
        pps_extension_present_flag: int = ...,
        cross_component_prediction_enabled_flag: int = ...,
        chroma_qp_offset_list_enabled_flag: int = ...,
        pps_curr_pic_ref_enabled_flag: int = ...,
        residual_adaptive_colour_transform_enabled_flag: int = ...,
        pps_slice_act_qp_offsets_present_flag: int = ...,
        pps_palette_predictor_initializers_present_flag: int = ...,
        monochrome_palette_flag: int = ...,
        pps_range_extension_flag: int = ...,
    ) -> None: ...

class StdVideoH265PredictorPaletteEntries(ctypes.Structure):
    PredictorPaletteEntries: ctypes.Array[Any]
    def __init__(
        self,
        PredictorPaletteEntries: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoH265ProfileTierLevel(ctypes.Structure):
    flags: StdVideoH265ProfileTierLevelFlags
    general_profile_idc: StdVideoH265ProfileIdc
    general_level_idc: StdVideoH265LevelIdc
    def __init__(
        self,
        flags: StdVideoH265ProfileTierLevelFlags = ...,
        general_profile_idc: StdVideoH265ProfileIdc = ...,
        general_level_idc: StdVideoH265LevelIdc = ...,
    ) -> None: ...

class StdVideoH265ProfileTierLevelFlags(ctypes.Structure):
    general_tier_flag: int
    general_progressive_source_flag: int
    general_interlaced_source_flag: int
    general_non_packed_constraint_flag: int
    general_frame_only_constraint_flag: int
    def __init__(
        self,
        general_tier_flag: int = ...,
        general_progressive_source_flag: int = ...,
        general_interlaced_source_flag: int = ...,
        general_non_packed_constraint_flag: int = ...,
        general_frame_only_constraint_flag: int = ...,
    ) -> None: ...

class StdVideoH265ScalingLists(ctypes.Structure):
    ScalingList4x4: ctypes.Array[Any]
    ScalingList8x8: ctypes.Array[Any]
    ScalingList16x16: ctypes.Array[Any]
    ScalingList32x32: ctypes.Array[Any]
    ScalingListDCCoef16x16: ctypes.Array[Any]
    ScalingListDCCoef32x32: ctypes.Array[Any]
    def __init__(
        self,
        ScalingList4x4: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ScalingList8x8: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ScalingList16x16: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ScalingList32x32: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ScalingListDCCoef16x16: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        ScalingListDCCoef32x32: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoH265SequenceParameterSet(ctypes.Structure):
    flags: StdVideoH265SpsFlags
    chroma_format_idc: StdVideoH265ChromaFormatIdc
    pic_width_in_luma_samples: int
    pic_height_in_luma_samples: int
    sps_video_parameter_set_id: int
    sps_max_sub_layers_minus1: int
    sps_seq_parameter_set_id: int
    bit_depth_luma_minus8: int
    bit_depth_chroma_minus8: int
    log2_max_pic_order_cnt_lsb_minus4: int
    log2_min_luma_coding_block_size_minus3: int
    log2_diff_max_min_luma_coding_block_size: int
    log2_min_luma_transform_block_size_minus2: int
    log2_diff_max_min_luma_transform_block_size: int
    max_transform_hierarchy_depth_inter: int
    max_transform_hierarchy_depth_intra: int
    num_short_term_ref_pic_sets: int
    num_long_term_ref_pics_sps: int
    pcm_sample_bit_depth_luma_minus1: int
    pcm_sample_bit_depth_chroma_minus1: int
    log2_min_pcm_luma_coding_block_size_minus3: int
    log2_diff_max_min_pcm_luma_coding_block_size: int
    reserved1: int
    reserved2: int
    palette_max_size: int
    delta_palette_max_predictor_size: int
    motion_vector_resolution_control_idc: int
    sps_num_palette_predictor_initializers_minus1: int
    conf_win_left_offset: int
    conf_win_right_offset: int
    conf_win_top_offset: int
    conf_win_bottom_offset: int
    pProfileTierLevel: Any
    pDecPicBufMgr: Any
    pScalingLists: Any
    pShortTermRefPicSet: Any
    pLongTermRefPicsSps: Any
    pSequenceParameterSetVui: Any
    pPredictorPaletteEntries: Any
    def __init__(
        self,
        flags: StdVideoH265SpsFlags = ...,
        chroma_format_idc: StdVideoH265ChromaFormatIdc = ...,
        pic_width_in_luma_samples: int = ...,
        pic_height_in_luma_samples: int = ...,
        sps_video_parameter_set_id: int = ...,
        sps_max_sub_layers_minus1: int = ...,
        sps_seq_parameter_set_id: int = ...,
        bit_depth_luma_minus8: int = ...,
        bit_depth_chroma_minus8: int = ...,
        log2_max_pic_order_cnt_lsb_minus4: int = ...,
        log2_min_luma_coding_block_size_minus3: int = ...,
        log2_diff_max_min_luma_coding_block_size: int = ...,
        log2_min_luma_transform_block_size_minus2: int = ...,
        log2_diff_max_min_luma_transform_block_size: int = ...,
        max_transform_hierarchy_depth_inter: int = ...,
        max_transform_hierarchy_depth_intra: int = ...,
        num_short_term_ref_pic_sets: int = ...,
        num_long_term_ref_pics_sps: int = ...,
        pcm_sample_bit_depth_luma_minus1: int = ...,
        pcm_sample_bit_depth_chroma_minus1: int = ...,
        log2_min_pcm_luma_coding_block_size_minus3: int = ...,
        log2_diff_max_min_pcm_luma_coding_block_size: int = ...,
        reserved1: int = ...,
        reserved2: int = ...,
        palette_max_size: int = ...,
        delta_palette_max_predictor_size: int = ...,
        motion_vector_resolution_control_idc: int = ...,
        sps_num_palette_predictor_initializers_minus1: int = ...,
        conf_win_left_offset: int = ...,
        conf_win_right_offset: int = ...,
        conf_win_top_offset: int = ...,
        conf_win_bottom_offset: int = ...,
        pProfileTierLevel: StdVideoH265ProfileTierLevel | Sequence[StdVideoH265ProfileTierLevel] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDecPicBufMgr: StdVideoH265DecPicBufMgr | Sequence[StdVideoH265DecPicBufMgr] | Buffer | ctypes.Array[Any] | int | None = ...,
        pScalingLists: StdVideoH265ScalingLists | Sequence[StdVideoH265ScalingLists] | Buffer | ctypes.Array[Any] | int | None = ...,
        pShortTermRefPicSet: Sequence[StdVideoH265ShortTermRefPicSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLongTermRefPicsSps: StdVideoH265LongTermRefPicsSps | Sequence[StdVideoH265LongTermRefPicsSps] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSequenceParameterSetVui: StdVideoH265SequenceParameterSetVui | Sequence[StdVideoH265SequenceParameterSetVui] | Buffer | ctypes.Array[Any] | int | None = ...,
        pPredictorPaletteEntries: StdVideoH265PredictorPaletteEntries | Sequence[StdVideoH265PredictorPaletteEntries] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoH265SequenceParameterSetVui(ctypes.Structure):
    flags: StdVideoH265SpsVuiFlags
    aspect_ratio_idc: StdVideoH265AspectRatioIdc
    sar_width: int
    sar_height: int
    video_format: int
    colour_primaries: int
    transfer_characteristics: int
    matrix_coeffs: int
    chroma_sample_loc_type_top_field: int
    chroma_sample_loc_type_bottom_field: int
    reserved1: int
    reserved2: int
    def_disp_win_left_offset: int
    def_disp_win_right_offset: int
    def_disp_win_top_offset: int
    def_disp_win_bottom_offset: int
    vui_num_units_in_tick: int
    vui_time_scale: int
    vui_num_ticks_poc_diff_one_minus1: int
    min_spatial_segmentation_idc: int
    reserved3: int
    max_bytes_per_pic_denom: int
    max_bits_per_min_cu_denom: int
    log2_max_mv_length_horizontal: int
    log2_max_mv_length_vertical: int
    pHrdParameters: Any
    def __init__(
        self,
        flags: StdVideoH265SpsVuiFlags = ...,
        aspect_ratio_idc: StdVideoH265AspectRatioIdc = ...,
        sar_width: int = ...,
        sar_height: int = ...,
        video_format: int = ...,
        colour_primaries: int = ...,
        transfer_characteristics: int = ...,
        matrix_coeffs: int = ...,
        chroma_sample_loc_type_top_field: int = ...,
        chroma_sample_loc_type_bottom_field: int = ...,
        reserved1: int = ...,
        reserved2: int = ...,
        def_disp_win_left_offset: int = ...,
        def_disp_win_right_offset: int = ...,
        def_disp_win_top_offset: int = ...,
        def_disp_win_bottom_offset: int = ...,
        vui_num_units_in_tick: int = ...,
        vui_time_scale: int = ...,
        vui_num_ticks_poc_diff_one_minus1: int = ...,
        min_spatial_segmentation_idc: int = ...,
        reserved3: int = ...,
        max_bytes_per_pic_denom: int = ...,
        max_bits_per_min_cu_denom: int = ...,
        log2_max_mv_length_horizontal: int = ...,
        log2_max_mv_length_vertical: int = ...,
        pHrdParameters: StdVideoH265HrdParameters | Sequence[StdVideoH265HrdParameters] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoH265ShortTermRefPicSet(ctypes.Structure):
    flags: StdVideoH265ShortTermRefPicSetFlags
    delta_idx_minus1: int
    use_delta_flag: int
    abs_delta_rps_minus1: int
    used_by_curr_pic_flag: int
    used_by_curr_pic_s0_flag: int
    used_by_curr_pic_s1_flag: int
    reserved1: int
    reserved2: int
    reserved3: int
    num_negative_pics: int
    num_positive_pics: int
    delta_poc_s0_minus1: ctypes.Array[Any]
    delta_poc_s1_minus1: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoH265ShortTermRefPicSetFlags = ...,
        delta_idx_minus1: int = ...,
        use_delta_flag: int = ...,
        abs_delta_rps_minus1: int = ...,
        used_by_curr_pic_flag: int = ...,
        used_by_curr_pic_s0_flag: int = ...,
        used_by_curr_pic_s1_flag: int = ...,
        reserved1: int = ...,
        reserved2: int = ...,
        reserved3: int = ...,
        num_negative_pics: int = ...,
        num_positive_pics: int = ...,
        delta_poc_s0_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        delta_poc_s1_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoH265ShortTermRefPicSetFlags(ctypes.Structure):
    inter_ref_pic_set_prediction_flag: int
    delta_rps_sign: int
    def __init__(
        self,
        inter_ref_pic_set_prediction_flag: int = ...,
        delta_rps_sign: int = ...,
    ) -> None: ...

class StdVideoH265SpsFlags(ctypes.Structure):
    sps_temporal_id_nesting_flag: int
    separate_colour_plane_flag: int
    conformance_window_flag: int
    sps_sub_layer_ordering_info_present_flag: int
    scaling_list_enabled_flag: int
    sps_scaling_list_data_present_flag: int
    amp_enabled_flag: int
    sample_adaptive_offset_enabled_flag: int
    pcm_enabled_flag: int
    pcm_loop_filter_disabled_flag: int
    long_term_ref_pics_present_flag: int
    sps_temporal_mvp_enabled_flag: int
    strong_intra_smoothing_enabled_flag: int
    vui_parameters_present_flag: int
    sps_extension_present_flag: int
    sps_range_extension_flag: int
    transform_skip_rotation_enabled_flag: int
    transform_skip_context_enabled_flag: int
    implicit_rdpcm_enabled_flag: int
    explicit_rdpcm_enabled_flag: int
    extended_precision_processing_flag: int
    intra_smoothing_disabled_flag: int
    high_precision_offsets_enabled_flag: int
    persistent_rice_adaptation_enabled_flag: int
    cabac_bypass_alignment_enabled_flag: int
    sps_scc_extension_flag: int
    sps_curr_pic_ref_enabled_flag: int
    palette_mode_enabled_flag: int
    sps_palette_predictor_initializers_present_flag: int
    intra_boundary_filtering_disabled_flag: int
    def __init__(
        self,
        sps_temporal_id_nesting_flag: int = ...,
        separate_colour_plane_flag: int = ...,
        conformance_window_flag: int = ...,
        sps_sub_layer_ordering_info_present_flag: int = ...,
        scaling_list_enabled_flag: int = ...,
        sps_scaling_list_data_present_flag: int = ...,
        amp_enabled_flag: int = ...,
        sample_adaptive_offset_enabled_flag: int = ...,
        pcm_enabled_flag: int = ...,
        pcm_loop_filter_disabled_flag: int = ...,
        long_term_ref_pics_present_flag: int = ...,
        sps_temporal_mvp_enabled_flag: int = ...,
        strong_intra_smoothing_enabled_flag: int = ...,
        vui_parameters_present_flag: int = ...,
        sps_extension_present_flag: int = ...,
        sps_range_extension_flag: int = ...,
        transform_skip_rotation_enabled_flag: int = ...,
        transform_skip_context_enabled_flag: int = ...,
        implicit_rdpcm_enabled_flag: int = ...,
        explicit_rdpcm_enabled_flag: int = ...,
        extended_precision_processing_flag: int = ...,
        intra_smoothing_disabled_flag: int = ...,
        high_precision_offsets_enabled_flag: int = ...,
        persistent_rice_adaptation_enabled_flag: int = ...,
        cabac_bypass_alignment_enabled_flag: int = ...,
        sps_scc_extension_flag: int = ...,
        sps_curr_pic_ref_enabled_flag: int = ...,
        palette_mode_enabled_flag: int = ...,
        sps_palette_predictor_initializers_present_flag: int = ...,
        intra_boundary_filtering_disabled_flag: int = ...,
    ) -> None: ...

class StdVideoH265SpsVuiFlags(ctypes.Structure):
    aspect_ratio_info_present_flag: int
    overscan_info_present_flag: int
    overscan_appropriate_flag: int
    video_signal_type_present_flag: int
    video_full_range_flag: int
    colour_description_present_flag: int
    chroma_loc_info_present_flag: int
    neutral_chroma_indication_flag: int
    field_seq_flag: int
    frame_field_info_present_flag: int
    default_display_window_flag: int
    vui_timing_info_present_flag: int
    vui_poc_proportional_to_timing_flag: int
    vui_hrd_parameters_present_flag: int
    bitstream_restriction_flag: int
    tiles_fixed_structure_flag: int
    motion_vectors_over_pic_boundaries_flag: int
    restricted_ref_pic_lists_flag: int
    def __init__(
        self,
        aspect_ratio_info_present_flag: int = ...,
        overscan_info_present_flag: int = ...,
        overscan_appropriate_flag: int = ...,
        video_signal_type_present_flag: int = ...,
        video_full_range_flag: int = ...,
        colour_description_present_flag: int = ...,
        chroma_loc_info_present_flag: int = ...,
        neutral_chroma_indication_flag: int = ...,
        field_seq_flag: int = ...,
        frame_field_info_present_flag: int = ...,
        default_display_window_flag: int = ...,
        vui_timing_info_present_flag: int = ...,
        vui_poc_proportional_to_timing_flag: int = ...,
        vui_hrd_parameters_present_flag: int = ...,
        bitstream_restriction_flag: int = ...,
        tiles_fixed_structure_flag: int = ...,
        motion_vectors_over_pic_boundaries_flag: int = ...,
        restricted_ref_pic_lists_flag: int = ...,
    ) -> None: ...

class StdVideoH265SubLayerHrdParameters(ctypes.Structure):
    bit_rate_value_minus1: ctypes.Array[Any]
    cpb_size_value_minus1: ctypes.Array[Any]
    cpb_size_du_value_minus1: ctypes.Array[Any]
    bit_rate_du_value_minus1: ctypes.Array[Any]
    cbr_flag: int
    def __init__(
        self,
        bit_rate_value_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cpb_size_value_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cpb_size_du_value_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        bit_rate_du_value_minus1: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        cbr_flag: int = ...,
    ) -> None: ...

class StdVideoH265VideoParameterSet(ctypes.Structure):
    flags: StdVideoH265VpsFlags
    vps_video_parameter_set_id: int
    vps_max_sub_layers_minus1: int
    reserved1: int
    reserved2: int
    vps_num_units_in_tick: int
    vps_time_scale: int
    vps_num_ticks_poc_diff_one_minus1: int
    reserved3: int
    pDecPicBufMgr: Any
    pHrdParameters: Any
    pProfileTierLevel: Any
    def __init__(
        self,
        flags: StdVideoH265VpsFlags = ...,
        vps_video_parameter_set_id: int = ...,
        vps_max_sub_layers_minus1: int = ...,
        reserved1: int = ...,
        reserved2: int = ...,
        vps_num_units_in_tick: int = ...,
        vps_time_scale: int = ...,
        vps_num_ticks_poc_diff_one_minus1: int = ...,
        reserved3: int = ...,
        pDecPicBufMgr: StdVideoH265DecPicBufMgr | Sequence[StdVideoH265DecPicBufMgr] | Buffer | ctypes.Array[Any] | int | None = ...,
        pHrdParameters: StdVideoH265HrdParameters | Sequence[StdVideoH265HrdParameters] | Buffer | ctypes.Array[Any] | int | None = ...,
        pProfileTierLevel: StdVideoH265ProfileTierLevel | Sequence[StdVideoH265ProfileTierLevel] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class StdVideoH265VpsFlags(ctypes.Structure):
    vps_temporal_id_nesting_flag: int
    vps_sub_layer_ordering_info_present_flag: int
    vps_timing_info_present_flag: int
    vps_poc_proportional_to_timing_flag: int
    def __init__(
        self,
        vps_temporal_id_nesting_flag: int = ...,
        vps_sub_layer_ordering_info_present_flag: int = ...,
        vps_timing_info_present_flag: int = ...,
        vps_poc_proportional_to_timing_flag: int = ...,
    ) -> None: ...

class StdVideoVP9ColorConfig(ctypes.Structure):
    flags: StdVideoVP9ColorConfigFlags
    BitDepth: int
    subsampling_x: int
    subsampling_y: int
    reserved1: int
    color_space: StdVideoVP9ColorSpace
    def __init__(
        self,
        flags: StdVideoVP9ColorConfigFlags = ...,
        BitDepth: int = ...,
        subsampling_x: int = ...,
        subsampling_y: int = ...,
        reserved1: int = ...,
        color_space: StdVideoVP9ColorSpace = ...,
    ) -> None: ...

class StdVideoVP9ColorConfigFlags(ctypes.Structure):
    color_range: int
    reserved: int
    def __init__(self, color_range: int = ..., reserved: int = ...) -> None: ...

class StdVideoVP9LoopFilter(ctypes.Structure):
    flags: StdVideoVP9LoopFilterFlags
    loop_filter_level: int
    loop_filter_sharpness: int
    update_ref_delta: int
    loop_filter_ref_deltas: ctypes.Array[Any]
    update_mode_delta: int
    loop_filter_mode_deltas: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoVP9LoopFilterFlags = ...,
        loop_filter_level: int = ...,
        loop_filter_sharpness: int = ...,
        update_ref_delta: int = ...,
        loop_filter_ref_deltas: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        update_mode_delta: int = ...,
        loop_filter_mode_deltas: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoVP9LoopFilterFlags(ctypes.Structure):
    loop_filter_delta_enabled: int
    loop_filter_delta_update: int
    reserved: int
    def __init__(
        self,
        loop_filter_delta_enabled: int = ...,
        loop_filter_delta_update: int = ...,
        reserved: int = ...,
    ) -> None: ...

class StdVideoVP9Segmentation(ctypes.Structure):
    flags: StdVideoVP9SegmentationFlags
    segmentation_tree_probs: ctypes.Array[Any]
    segmentation_pred_prob: ctypes.Array[Any]
    FeatureEnabled: ctypes.Array[Any]
    FeatureData: ctypes.Array[Any]
    def __init__(
        self,
        flags: StdVideoVP9SegmentationFlags = ...,
        segmentation_tree_probs: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        segmentation_pred_prob: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        FeatureEnabled: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        FeatureData: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class StdVideoVP9SegmentationFlags(ctypes.Structure):
    segmentation_update_map: int
    segmentation_temporal_update: int
    segmentation_update_data: int
    segmentation_abs_or_delta_update: int
    reserved: int
    def __init__(
        self,
        segmentation_update_map: int = ...,
        segmentation_temporal_update: int = ...,
        segmentation_update_data: int = ...,
        segmentation_abs_or_delta_update: int = ...,
        reserved: int = ...,
    ) -> None: ...

class VkAabbPositionsKHR(ctypes.Structure):
    minX: float
    minY: float
    minZ: float
    maxX: float
    maxY: float
    maxZ: float
    def __init__(
        self,
        minX: float = ...,
        minY: float = ...,
        minZ: float = ...,
        maxX: float = ...,
        maxY: float = ...,
        maxZ: float = ...,
    ) -> None: ...

class VkAccelerationStructureBuildGeometryInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkAccelerationStructureTypeKHR
    flags: VkBuildAccelerationStructureFlagsKHR
    mode: VkBuildAccelerationStructureModeKHR
    srcAccelerationStructure: int
    dstAccelerationStructure: int
    geometryCount: int
    pGeometries: Any
    ppGeometries: Any
    scratchData: VkDeviceOrHostAddressKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkAccelerationStructureTypeKHR = ...,
        flags: VkBuildAccelerationStructureFlagsKHR = ...,
        mode: VkBuildAccelerationStructureModeKHR = ...,
        srcAccelerationStructure: VkAccelerationStructureKHR | int = ...,
        dstAccelerationStructure: VkAccelerationStructureKHR | int = ...,
        geometryCount: int = ...,
        pGeometries: Sequence[VkAccelerationStructureGeometryKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        ppGeometries: Any = ...,
        scratchData: VkDeviceOrHostAddressKHR = ...,
    ) -> None: ...

class VkAccelerationStructureBuildRangeInfoKHR(ctypes.Structure):
    primitiveCount: int
    primitiveOffset: int
    firstVertex: int
    transformOffset: int
    def __init__(
        self,
        primitiveCount: int = ...,
        primitiveOffset: int = ...,
        firstVertex: int = ...,
        transformOffset: int = ...,
    ) -> None: ...

class VkAccelerationStructureBuildSizesInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    accelerationStructureSize: int
    updateScratchSize: int
    buildScratchSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        accelerationStructureSize: int = ...,
        updateScratchSize: int = ...,
        buildScratchSize: int = ...,
    ) -> None: ...

class VkAccelerationStructureCaptureDescriptorDataInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    accelerationStructure: int
    accelerationStructureNV: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        accelerationStructure: VkAccelerationStructureKHR | int = ...,
        accelerationStructureNV: VkAccelerationStructureNV | int = ...,
    ) -> None: ...

class VkAccelerationStructureCreateInfo2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    createFlags: VkAccelerationStructureCreateFlagsKHR
    addressRange: VkDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    type: VkAccelerationStructureTypeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        createFlags: VkAccelerationStructureCreateFlagsKHR = ...,
        addressRange: VkDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
        type: VkAccelerationStructureTypeKHR = ...,
    ) -> None: ...

class VkAccelerationStructureCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    createFlags: VkAccelerationStructureCreateFlagsKHR
    buffer: int
    offset: int
    size: int
    type: VkAccelerationStructureTypeKHR
    deviceAddress: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        createFlags: VkAccelerationStructureCreateFlagsKHR = ...,
        buffer: VkBuffer | int = ...,
        offset: int = ...,
        size: int = ...,
        type: VkAccelerationStructureTypeKHR = ...,
        deviceAddress: int = ...,
    ) -> None: ...

class VkAccelerationStructureCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    compactedSize: int
    info: VkAccelerationStructureInfoNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        compactedSize: int = ...,
        info: VkAccelerationStructureInfoNV = ...,
    ) -> None: ...

class VkAccelerationStructureDenseGeometryFormatTrianglesDataAMDX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    compressedData: VkDeviceOrHostAddressConstKHR
    dataSize: int
    numTriangles: int
    numVertices: int
    maxPrimitiveIndex: int
    maxGeometryIndex: int
    format: VkCompressedTriangleFormatAMDX
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        compressedData: VkDeviceOrHostAddressConstKHR = ...,
        dataSize: int = ...,
        numTriangles: int = ...,
        numVertices: int = ...,
        maxPrimitiveIndex: int = ...,
        maxGeometryIndex: int = ...,
        format: VkCompressedTriangleFormatAMDX = ...,
    ) -> None: ...

class VkAccelerationStructureDeviceAddressInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    accelerationStructure: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        accelerationStructure: VkAccelerationStructureKHR | int = ...,
    ) -> None: ...

class VkAccelerationStructureGeometryAabbsDataKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    data: VkDeviceOrHostAddressConstKHR
    stride: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        data: VkDeviceOrHostAddressConstKHR = ...,
        stride: int = ...,
    ) -> None: ...

class VkAccelerationStructureGeometryDataKHR(ctypes.Union):
    triangles: VkAccelerationStructureGeometryTrianglesDataKHR
    aabbs: VkAccelerationStructureGeometryAabbsDataKHR
    instances: VkAccelerationStructureGeometryInstancesDataKHR
    def __init__(
        self,
        triangles: VkAccelerationStructureGeometryTrianglesDataKHR = ...,
        aabbs: VkAccelerationStructureGeometryAabbsDataKHR = ...,
        instances: VkAccelerationStructureGeometryInstancesDataKHR = ...,
    ) -> None: ...

class VkAccelerationStructureGeometryInstancesDataKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    arrayOfPointers: int
    data: VkDeviceOrHostAddressConstKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        arrayOfPointers: int = ...,
        data: VkDeviceOrHostAddressConstKHR = ...,
    ) -> None: ...

class VkAccelerationStructureGeometryKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    geometryType: VkGeometryTypeKHR
    geometry: VkAccelerationStructureGeometryDataKHR
    flags: VkGeometryFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        geometryType: VkGeometryTypeKHR = ...,
        geometry: VkAccelerationStructureGeometryDataKHR = ...,
        flags: VkGeometryFlagsKHR = ...,
    ) -> None: ...

class VkAccelerationStructureGeometryLinearSweptSpheresDataNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexFormat: VkFormat
    vertexData: VkDeviceOrHostAddressConstKHR
    vertexStride: int
    radiusFormat: VkFormat
    radiusData: VkDeviceOrHostAddressConstKHR
    radiusStride: int
    indexType: VkIndexType
    indexData: VkDeviceOrHostAddressConstKHR
    indexStride: int
    indexingMode: VkRayTracingLssIndexingModeNV
    endCapsMode: VkRayTracingLssPrimitiveEndCapsModeNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexFormat: VkFormat = ...,
        vertexData: VkDeviceOrHostAddressConstKHR = ...,
        vertexStride: int = ...,
        radiusFormat: VkFormat = ...,
        radiusData: VkDeviceOrHostAddressConstKHR = ...,
        radiusStride: int = ...,
        indexType: VkIndexType = ...,
        indexData: VkDeviceOrHostAddressConstKHR = ...,
        indexStride: int = ...,
        indexingMode: VkRayTracingLssIndexingModeNV = ...,
        endCapsMode: VkRayTracingLssPrimitiveEndCapsModeNV = ...,
    ) -> None: ...

class VkAccelerationStructureGeometryMicromapDataKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    usageCountsCount: int
    pUsageCounts: Any
    ppUsageCounts: Any
    data: int
    triangleArray: int
    triangleArrayStride: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        usageCountsCount: int = ...,
        pUsageCounts: Sequence[VkMicromapUsageKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        ppUsageCounts: Any = ...,
        data: int = ...,
        triangleArray: int = ...,
        triangleArrayStride: int = ...,
    ) -> None: ...

class VkAccelerationStructureGeometryMotionTrianglesDataNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexData: VkDeviceOrHostAddressConstKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexData: VkDeviceOrHostAddressConstKHR = ...,
    ) -> None: ...

class VkAccelerationStructureGeometrySpheresDataNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexFormat: VkFormat
    vertexData: VkDeviceOrHostAddressConstKHR
    vertexStride: int
    radiusFormat: VkFormat
    radiusData: VkDeviceOrHostAddressConstKHR
    radiusStride: int
    indexType: VkIndexType
    indexData: VkDeviceOrHostAddressConstKHR
    indexStride: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexFormat: VkFormat = ...,
        vertexData: VkDeviceOrHostAddressConstKHR = ...,
        vertexStride: int = ...,
        radiusFormat: VkFormat = ...,
        radiusData: VkDeviceOrHostAddressConstKHR = ...,
        radiusStride: int = ...,
        indexType: VkIndexType = ...,
        indexData: VkDeviceOrHostAddressConstKHR = ...,
        indexStride: int = ...,
    ) -> None: ...

class VkAccelerationStructureGeometryTrianglesDataKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexFormat: VkFormat
    vertexData: VkDeviceOrHostAddressConstKHR
    vertexStride: int
    maxVertex: int
    indexType: VkIndexType
    indexData: VkDeviceOrHostAddressConstKHR
    transformData: VkDeviceOrHostAddressConstKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexFormat: VkFormat = ...,
        vertexData: VkDeviceOrHostAddressConstKHR = ...,
        vertexStride: int = ...,
        maxVertex: int = ...,
        indexType: VkIndexType = ...,
        indexData: VkDeviceOrHostAddressConstKHR = ...,
        transformData: VkDeviceOrHostAddressConstKHR = ...,
    ) -> None: ...

class VkAccelerationStructureInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkAccelerationStructureTypeKHR
    flags: VkBuildAccelerationStructureFlagsKHR
    instanceCount: int
    geometryCount: int
    pGeometries: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkAccelerationStructureTypeKHR = ...,
        flags: VkBuildAccelerationStructureFlagsKHR = ...,
        instanceCount: int = ...,
        geometryCount: int = ...,
        pGeometries: Sequence[VkGeometryNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkAccelerationStructureInstanceKHR(ctypes.Structure):
    transform: VkTransformMatrixKHR
    instanceCustomIndex: int
    mask: int
    instanceShaderBindingTableRecordOffset: int
    flags: VkGeometryInstanceFlagsKHR
    accelerationStructureReference: int
    def __init__(
        self,
        transform: VkTransformMatrixKHR = ...,
        instanceCustomIndex: int = ...,
        mask: int = ...,
        instanceShaderBindingTableRecordOffset: int = ...,
        flags: VkGeometryInstanceFlagsKHR = ...,
        accelerationStructureReference: int = ...,
    ) -> None: ...

class VkAccelerationStructureMatrixMotionInstanceNV(ctypes.Structure):
    transformT0: VkTransformMatrixKHR
    transformT1: VkTransformMatrixKHR
    instanceCustomIndex: int
    mask: int
    instanceShaderBindingTableRecordOffset: int
    flags: VkGeometryInstanceFlagsKHR
    accelerationStructureReference: int
    def __init__(
        self,
        transformT0: VkTransformMatrixKHR = ...,
        transformT1: VkTransformMatrixKHR = ...,
        instanceCustomIndex: int = ...,
        mask: int = ...,
        instanceShaderBindingTableRecordOffset: int = ...,
        flags: VkGeometryInstanceFlagsKHR = ...,
        accelerationStructureReference: int = ...,
    ) -> None: ...

class VkAccelerationStructureMemoryRequirementsInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkAccelerationStructureMemoryRequirementsTypeNV
    accelerationStructure: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkAccelerationStructureMemoryRequirementsTypeNV = ...,
        accelerationStructure: VkAccelerationStructureNV | int = ...,
    ) -> None: ...

class VkAccelerationStructureMotionInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxInstances: int
    flags: VkAccelerationStructureMotionInfoFlagsNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxInstances: int = ...,
        flags: VkAccelerationStructureMotionInfoFlagsNV = ...,
    ) -> None: ...

class VkAccelerationStructureMotionInstanceDataNV(ctypes.Union):
    staticInstance: VkAccelerationStructureInstanceKHR
    matrixMotionInstance: VkAccelerationStructureMatrixMotionInstanceNV
    srtMotionInstance: VkAccelerationStructureSRTMotionInstanceNV
    def __init__(
        self,
        staticInstance: VkAccelerationStructureInstanceKHR = ...,
        matrixMotionInstance: VkAccelerationStructureMatrixMotionInstanceNV = ...,
        srtMotionInstance: VkAccelerationStructureSRTMotionInstanceNV = ...,
    ) -> None: ...

class VkAccelerationStructureMotionInstanceNV(ctypes.Structure):
    type: VkAccelerationStructureMotionInstanceTypeNV
    flags: VkAccelerationStructureMotionInstanceFlagsNV
    data: VkAccelerationStructureMotionInstanceDataNV
    def __init__(
        self,
        type: VkAccelerationStructureMotionInstanceTypeNV = ...,
        flags: VkAccelerationStructureMotionInstanceFlagsNV = ...,
        data: VkAccelerationStructureMotionInstanceDataNV = ...,
    ) -> None: ...

class VkAccelerationStructureSRTMotionInstanceNV(ctypes.Structure):
    transformT0: VkSRTDataNV
    transformT1: VkSRTDataNV
    instanceCustomIndex: int
    mask: int
    instanceShaderBindingTableRecordOffset: int
    flags: VkGeometryInstanceFlagsKHR
    accelerationStructureReference: int
    def __init__(
        self,
        transformT0: VkSRTDataNV = ...,
        transformT1: VkSRTDataNV = ...,
        instanceCustomIndex: int = ...,
        mask: int = ...,
        instanceShaderBindingTableRecordOffset: int = ...,
        flags: VkGeometryInstanceFlagsKHR = ...,
        accelerationStructureReference: int = ...,
    ) -> None: ...

class VkAccelerationStructureTrianglesDisplacementMicromapNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    displacementBiasAndScaleFormat: VkFormat
    displacementVectorFormat: VkFormat
    displacementBiasAndScaleBuffer: VkDeviceOrHostAddressConstKHR
    displacementBiasAndScaleStride: int
    displacementVectorBuffer: VkDeviceOrHostAddressConstKHR
    displacementVectorStride: int
    displacedMicromapPrimitiveFlags: VkDeviceOrHostAddressConstKHR
    displacedMicromapPrimitiveFlagsStride: int
    indexType: VkIndexType
    indexBuffer: VkDeviceOrHostAddressConstKHR
    indexStride: int
    baseTriangle: int
    usageCountsCount: int
    pUsageCounts: Any
    ppUsageCounts: Any
    micromap: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        displacementBiasAndScaleFormat: VkFormat = ...,
        displacementVectorFormat: VkFormat = ...,
        displacementBiasAndScaleBuffer: VkDeviceOrHostAddressConstKHR = ...,
        displacementBiasAndScaleStride: int = ...,
        displacementVectorBuffer: VkDeviceOrHostAddressConstKHR = ...,
        displacementVectorStride: int = ...,
        displacedMicromapPrimitiveFlags: VkDeviceOrHostAddressConstKHR = ...,
        displacedMicromapPrimitiveFlagsStride: int = ...,
        indexType: VkIndexType = ...,
        indexBuffer: VkDeviceOrHostAddressConstKHR = ...,
        indexStride: int = ...,
        baseTriangle: int = ...,
        usageCountsCount: int = ...,
        pUsageCounts: Sequence[VkMicromapUsageEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        ppUsageCounts: Any = ...,
        micromap: VkMicromapEXT | int = ...,
    ) -> None: ...

class VkAccelerationStructureTrianglesOpacityMicromapEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    indexType: VkIndexType
    indexBuffer: VkDeviceOrHostAddressConstKHR
    indexStride: int
    baseTriangle: int
    usageCountsCount: int
    pUsageCounts: Any
    ppUsageCounts: Any
    micromap: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        indexType: VkIndexType = ...,
        indexBuffer: VkDeviceOrHostAddressConstKHR = ...,
        indexStride: int = ...,
        baseTriangle: int = ...,
        usageCountsCount: int = ...,
        pUsageCounts: Sequence[VkMicromapUsageEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        ppUsageCounts: Any = ...,
        micromap: VkMicromapEXT | int = ...,
    ) -> None: ...

class VkAccelerationStructureTrianglesOpacityMicromapKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    indexType: VkIndexType
    indexBuffer: int
    indexStride: int
    baseTriangle: int
    micromap: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        indexType: VkIndexType = ...,
        indexBuffer: int = ...,
        indexStride: int = ...,
        baseTriangle: int = ...,
        micromap: VkAccelerationStructureKHR | int = ...,
    ) -> None: ...

class VkAccelerationStructureVersionInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pVersionData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pVersionData: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkAcquireNextImageInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchain: int
    timeout: int
    semaphore: int
    fence: int
    deviceMask: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchain: VkSwapchainKHR | int = ...,
        timeout: int = ...,
        semaphore: VkSemaphore | int = ...,
        fence: VkFence | int = ...,
        deviceMask: int = ...,
    ) -> None: ...

class VkAcquireProfilingLockInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkAcquireProfilingLockFlagsKHR
    timeout: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkAcquireProfilingLockFlagsKHR = ...,
        timeout: int = ...,
    ) -> None: ...

class VkAllocationCallbacks(ctypes.Structure):
    pUserData: Any
    pfnAllocation: Any
    pfnReallocation: Any
    pfnFree: Any
    pfnInternalAllocation: Any
    pfnInternalFree: Any
    def __init__(
        self,
        pUserData: Any = ...,
        pfnAllocation: Any = ...,
        pfnReallocation: Any = ...,
        pfnFree: Any = ...,
        pfnInternalAllocation: Any = ...,
        pfnInternalFree: Any = ...,
    ) -> None: ...

class VkAmigoProfilingSubmitInfoSEC(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    firstDrawTimestamp: int
    swapBufferTimestamp: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        firstDrawTimestamp: int = ...,
        swapBufferTimestamp: int = ...,
    ) -> None: ...

class VkAndroidHardwareBufferFormatProperties2ANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    externalFormat: int
    formatFeatures: VkFormatFeatureFlags2
    samplerYcbcrConversionComponents: VkComponentMapping
    suggestedYcbcrModel: VkSamplerYcbcrModelConversion
    suggestedYcbcrRange: VkSamplerYcbcrRange
    suggestedXChromaOffset: VkChromaLocation
    suggestedYChromaOffset: VkChromaLocation
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        externalFormat: int = ...,
        formatFeatures: VkFormatFeatureFlags2 = ...,
        samplerYcbcrConversionComponents: VkComponentMapping = ...,
        suggestedYcbcrModel: VkSamplerYcbcrModelConversion = ...,
        suggestedYcbcrRange: VkSamplerYcbcrRange = ...,
        suggestedXChromaOffset: VkChromaLocation = ...,
        suggestedYChromaOffset: VkChromaLocation = ...,
    ) -> None: ...

class VkAndroidHardwareBufferFormatPropertiesANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    externalFormat: int
    formatFeatures: VkFormatFeatureFlags
    samplerYcbcrConversionComponents: VkComponentMapping
    suggestedYcbcrModel: VkSamplerYcbcrModelConversion
    suggestedYcbcrRange: VkSamplerYcbcrRange
    suggestedXChromaOffset: VkChromaLocation
    suggestedYChromaOffset: VkChromaLocation
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        externalFormat: int = ...,
        formatFeatures: VkFormatFeatureFlags = ...,
        samplerYcbcrConversionComponents: VkComponentMapping = ...,
        suggestedYcbcrModel: VkSamplerYcbcrModelConversion = ...,
        suggestedYcbcrRange: VkSamplerYcbcrRange = ...,
        suggestedXChromaOffset: VkChromaLocation = ...,
        suggestedYChromaOffset: VkChromaLocation = ...,
    ) -> None: ...

class VkAndroidHardwareBufferFormatResolvePropertiesANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    colorAttachmentFormat: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        colorAttachmentFormat: VkFormat = ...,
    ) -> None: ...

class VkAndroidHardwareBufferPropertiesANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    allocationSize: int
    memoryTypeBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        allocationSize: int = ...,
        memoryTypeBits: int = ...,
    ) -> None: ...

class VkAndroidHardwareBufferUsageANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    androidHardwareBufferUsage: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        androidHardwareBufferUsage: int = ...,
    ) -> None: ...

class VkAndroidSurfaceCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkAndroidSurfaceCreateFlagsKHR
    window: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkAndroidSurfaceCreateFlagsKHR = ...,
        window: Any = ...,
    ) -> None: ...

class VkAntiLagDataAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mode: VkAntiLagModeAMD
    maxFPS: int
    pPresentationInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mode: VkAntiLagModeAMD = ...,
        maxFPS: int = ...,
        pPresentationInfo: VkAntiLagPresentationInfoAMD | Sequence[VkAntiLagPresentationInfoAMD] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkAntiLagPresentationInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stage: VkAntiLagStageAMD
    frameIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stage: VkAntiLagStageAMD = ...,
        frameIndex: int = ...,
    ) -> None: ...

class VkApplicationInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pApplicationName: Any
    applicationVersion: int
    pEngineName: Any
    engineVersion: int
    apiVersion: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pApplicationName: str | bytes | int | None = ...,
        applicationVersion: int = ...,
        pEngineName: str | bytes | int | None = ...,
        engineVersion: int = ...,
        apiVersion: int = ...,
    ) -> None: ...

class VkAttachmentDescription(ctypes.Structure):
    flags: VkAttachmentDescriptionFlags
    format: VkFormat
    samples: VkSampleCountFlagBits
    loadOp: VkAttachmentLoadOp
    storeOp: VkAttachmentStoreOp
    stencilLoadOp: VkAttachmentLoadOp
    stencilStoreOp: VkAttachmentStoreOp
    initialLayout: VkImageLayout
    finalLayout: VkImageLayout
    def __init__(
        self,
        flags: VkAttachmentDescriptionFlags = ...,
        format: VkFormat = ...,
        samples: VkSampleCountFlagBits = ...,
        loadOp: VkAttachmentLoadOp = ...,
        storeOp: VkAttachmentStoreOp = ...,
        stencilLoadOp: VkAttachmentLoadOp = ...,
        stencilStoreOp: VkAttachmentStoreOp = ...,
        initialLayout: VkImageLayout = ...,
        finalLayout: VkImageLayout = ...,
    ) -> None: ...

class VkAttachmentDescription2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkAttachmentDescriptionFlags
    format: VkFormat
    samples: VkSampleCountFlagBits
    loadOp: VkAttachmentLoadOp
    storeOp: VkAttachmentStoreOp
    stencilLoadOp: VkAttachmentLoadOp
    stencilStoreOp: VkAttachmentStoreOp
    initialLayout: VkImageLayout
    finalLayout: VkImageLayout
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkAttachmentDescriptionFlags = ...,
        format: VkFormat = ...,
        samples: VkSampleCountFlagBits = ...,
        loadOp: VkAttachmentLoadOp = ...,
        storeOp: VkAttachmentStoreOp = ...,
        stencilLoadOp: VkAttachmentLoadOp = ...,
        stencilStoreOp: VkAttachmentStoreOp = ...,
        initialLayout: VkImageLayout = ...,
        finalLayout: VkImageLayout = ...,
    ) -> None: ...

class VkAttachmentDescriptionStencilLayout(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stencilInitialLayout: VkImageLayout
    stencilFinalLayout: VkImageLayout
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stencilInitialLayout: VkImageLayout = ...,
        stencilFinalLayout: VkImageLayout = ...,
    ) -> None: ...

class VkAttachmentFeedbackLoopInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    feedbackLoopEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        feedbackLoopEnable: int = ...,
    ) -> None: ...

class VkAttachmentReference(ctypes.Structure):
    attachment: int
    layout: VkImageLayout
    def __init__(self, attachment: int = ..., layout: VkImageLayout = ...) -> None: ...

class VkAttachmentReference2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    attachment: int
    layout: VkImageLayout
    aspectMask: VkImageAspectFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        attachment: int = ...,
        layout: VkImageLayout = ...,
        aspectMask: VkImageAspectFlags = ...,
    ) -> None: ...

class VkAttachmentReferenceStencilLayout(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stencilLayout: VkImageLayout
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stencilLayout: VkImageLayout = ...,
    ) -> None: ...

class VkAttachmentSampleCountInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    colorAttachmentCount: int
    pColorAttachmentSamples: Any
    depthStencilAttachmentSamples: VkSampleCountFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        colorAttachmentCount: int = ...,
        pColorAttachmentSamples: Sequence[VkSampleCountFlagBits] | Buffer | ctypes.Array[Any] | int | None = ...,
        depthStencilAttachmentSamples: VkSampleCountFlagBits = ...,
    ) -> None: ...

class VkAttachmentSampleLocationsEXT(ctypes.Structure):
    attachmentIndex: int
    sampleLocationsInfo: VkSampleLocationsInfoEXT
    def __init__(
        self,
        attachmentIndex: int = ...,
        sampleLocationsInfo: VkSampleLocationsInfoEXT = ...,
    ) -> None: ...

class VkBaseInStructure(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: VkBaseInStructure | Sequence[VkBaseInStructure] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBaseOutStructure(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: VkBaseOutStructure | Sequence[VkBaseOutStructure] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBeginCustomResolveInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkBindAccelerationStructureMemoryInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    accelerationStructure: int
    memory: int
    memoryOffset: int
    deviceIndexCount: int
    pDeviceIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        accelerationStructure: VkAccelerationStructureNV | int = ...,
        memory: VkDeviceMemory | int = ...,
        memoryOffset: int = ...,
        deviceIndexCount: int = ...,
        pDeviceIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBindBufferMemoryDeviceGroupInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceIndexCount: int
    pDeviceIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceIndexCount: int = ...,
        pDeviceIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBindBufferMemoryInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: int
    memory: int
    memoryOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        buffer: VkBuffer | int = ...,
        memory: VkDeviceMemory | int = ...,
        memoryOffset: int = ...,
    ) -> None: ...

class VkBindDataGraphPipelineSessionMemoryInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    session: int
    bindPoint: VkDataGraphPipelineSessionBindPointARM
    objectIndex: int
    memory: int
    memoryOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        session: VkDataGraphPipelineSessionARM | int = ...,
        bindPoint: VkDataGraphPipelineSessionBindPointARM = ...,
        objectIndex: int = ...,
        memory: VkDeviceMemory | int = ...,
        memoryOffset: int = ...,
    ) -> None: ...

class VkBindDescriptorBufferEmbeddedSamplersInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stageFlags: VkShaderStageFlags
    layout: int
    set: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stageFlags: VkShaderStageFlags = ...,
        layout: VkPipelineLayout | int = ...,
        set: int = ...,
    ) -> None: ...

class VkBindDescriptorSetsInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stageFlags: VkShaderStageFlags
    layout: int
    firstSet: int
    descriptorSetCount: int
    pDescriptorSets: Any
    dynamicOffsetCount: int
    pDynamicOffsets: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stageFlags: VkShaderStageFlags = ...,
        layout: VkPipelineLayout | int = ...,
        firstSet: int = ...,
        descriptorSetCount: int = ...,
        pDescriptorSets: Sequence[VkDescriptorSet | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        dynamicOffsetCount: int = ...,
        pDynamicOffsets: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBindHeapInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    heapRange: VkDeviceAddressRangeKHR
    reservedRangeOffset: int
    reservedRangeSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        heapRange: VkDeviceAddressRangeKHR = ...,
        reservedRangeOffset: int = ...,
        reservedRangeSize: int = ...,
    ) -> None: ...

class VkBindImageMemoryDeviceGroupInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceIndexCount: int
    pDeviceIndices: Any
    splitInstanceBindRegionCount: int
    pSplitInstanceBindRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceIndexCount: int = ...,
        pDeviceIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        splitInstanceBindRegionCount: int = ...,
        pSplitInstanceBindRegions: Sequence[VkRect2D] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBindImageMemoryInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    memory: int
    memoryOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
        memory: VkDeviceMemory | int = ...,
        memoryOffset: int = ...,
    ) -> None: ...

class VkBindImageMemorySwapchainInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchain: int
    imageIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchain: VkSwapchainKHR | int = ...,
        imageIndex: int = ...,
    ) -> None: ...

class VkBindImagePlaneMemoryInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    planeAspect: VkImageAspectFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        planeAspect: VkImageAspectFlagBits = ...,
    ) -> None: ...

class VkBindIndexBuffer3InfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    addressRange: VkDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    indexType: VkIndexType
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        addressRange: VkDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
        indexType: VkIndexType = ...,
    ) -> None: ...

class VkBindIndexBufferIndirectCommandEXT(ctypes.Structure):
    bufferAddress: int
    size: int
    indexType: VkIndexType
    def __init__(
        self,
        bufferAddress: int = ...,
        size: int = ...,
        indexType: VkIndexType = ...,
    ) -> None: ...

class VkBindIndexBufferIndirectCommandNV(ctypes.Structure):
    bufferAddress: int
    size: int
    indexType: VkIndexType
    def __init__(
        self,
        bufferAddress: int = ...,
        size: int = ...,
        indexType: VkIndexType = ...,
    ) -> None: ...

class VkBindMemoryStatus(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pResult: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pResult: VkResult | Sequence[VkResult] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBindPipelineIndirectCommandNV(ctypes.Structure):
    pipelineAddress: int
    def __init__(self, pipelineAddress: int = ...) -> None: ...

class VkBindShaderGroupIndirectCommandNV(ctypes.Structure):
    groupIndex: int
    def __init__(self, groupIndex: int = ...) -> None: ...

class VkBindSparseInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    waitSemaphoreCount: int
    pWaitSemaphores: Any
    bufferBindCount: int
    pBufferBinds: Any
    imageOpaqueBindCount: int
    pImageOpaqueBinds: Any
    imageBindCount: int
    pImageBinds: Any
    signalSemaphoreCount: int
    pSignalSemaphores: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        waitSemaphoreCount: int = ...,
        pWaitSemaphores: Sequence[VkSemaphore | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        bufferBindCount: int = ...,
        pBufferBinds: Sequence[VkSparseBufferMemoryBindInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        imageOpaqueBindCount: int = ...,
        pImageOpaqueBinds: Sequence[VkSparseImageOpaqueMemoryBindInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        imageBindCount: int = ...,
        pImageBinds: Sequence[VkSparseImageMemoryBindInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        signalSemaphoreCount: int = ...,
        pSignalSemaphores: Sequence[VkSemaphore | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBindTensorMemoryInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensor: int
    memory: int
    memoryOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensor: VkTensorARM | int = ...,
        memory: VkDeviceMemory | int = ...,
        memoryOffset: int = ...,
    ) -> None: ...

class VkBindTransformFeedbackBuffer2InfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    addressRange: VkDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        addressRange: VkDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
    ) -> None: ...

class VkBindVertexBuffer3InfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    setStride: int
    addressRange: VkStridedDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        setStride: int = ...,
        addressRange: VkStridedDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
    ) -> None: ...

class VkBindVertexBufferIndirectCommandEXT(ctypes.Structure):
    bufferAddress: int
    size: int
    stride: int
    def __init__(self, bufferAddress: int = ..., size: int = ..., stride: int = ...) -> None: ...

class VkBindVertexBufferIndirectCommandNV(ctypes.Structure):
    bufferAddress: int
    size: int
    stride: int
    def __init__(self, bufferAddress: int = ..., size: int = ..., stride: int = ...) -> None: ...

class VkBindVideoSessionMemoryInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryBindIndex: int
    memory: int
    memoryOffset: int
    memorySize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryBindIndex: int = ...,
        memory: VkDeviceMemory | int = ...,
        memoryOffset: int = ...,
        memorySize: int = ...,
    ) -> None: ...

class VkBlitImageCubicWeightsInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cubicWeights: VkCubicFilterWeightsQCOM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cubicWeights: VkCubicFilterWeightsQCOM = ...,
    ) -> None: ...

class VkBlitImageInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcImage: int
    srcImageLayout: VkImageLayout
    dstImage: int
    dstImageLayout: VkImageLayout
    regionCount: int
    pRegions: Any
    filter: VkFilter
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcImage: VkImage | int = ...,
        srcImageLayout: VkImageLayout = ...,
        dstImage: VkImage | int = ...,
        dstImageLayout: VkImageLayout = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkImageBlit2] | Buffer | ctypes.Array[Any] | int | None = ...,
        filter: VkFilter = ...,
    ) -> None: ...

class VkBufferCaptureDescriptorDataInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        buffer: VkBuffer | int = ...,
    ) -> None: ...

class VkBufferCollectionBufferCreateInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    collection: int
    index: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        collection: VkBufferCollectionFUCHSIA | int = ...,
        index: int = ...,
    ) -> None: ...

class VkBufferCollectionConstraintsInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minBufferCount: int
    maxBufferCount: int
    minBufferCountForCamping: int
    minBufferCountForDedicatedSlack: int
    minBufferCountForSharedSlack: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minBufferCount: int = ...,
        maxBufferCount: int = ...,
        minBufferCountForCamping: int = ...,
        minBufferCountForDedicatedSlack: int = ...,
        minBufferCountForSharedSlack: int = ...,
    ) -> None: ...

class VkBufferCollectionCreateInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    collectionToken: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        collectionToken: int = ...,
    ) -> None: ...

class VkBufferCollectionImageCreateInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    collection: int
    index: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        collection: VkBufferCollectionFUCHSIA | int = ...,
        index: int = ...,
    ) -> None: ...

class VkBufferCollectionPropertiesFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryTypeBits: int
    bufferCount: int
    createInfoIndex: int
    sysmemPixelFormat: int
    formatFeatures: VkFormatFeatureFlags
    sysmemColorSpaceIndex: VkSysmemColorSpaceFUCHSIA
    samplerYcbcrConversionComponents: VkComponentMapping
    suggestedYcbcrModel: VkSamplerYcbcrModelConversion
    suggestedYcbcrRange: VkSamplerYcbcrRange
    suggestedXChromaOffset: VkChromaLocation
    suggestedYChromaOffset: VkChromaLocation
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryTypeBits: int = ...,
        bufferCount: int = ...,
        createInfoIndex: int = ...,
        sysmemPixelFormat: int = ...,
        formatFeatures: VkFormatFeatureFlags = ...,
        sysmemColorSpaceIndex: VkSysmemColorSpaceFUCHSIA = ...,
        samplerYcbcrConversionComponents: VkComponentMapping = ...,
        suggestedYcbcrModel: VkSamplerYcbcrModelConversion = ...,
        suggestedYcbcrRange: VkSamplerYcbcrRange = ...,
        suggestedXChromaOffset: VkChromaLocation = ...,
        suggestedYChromaOffset: VkChromaLocation = ...,
    ) -> None: ...

class VkBufferConstraintsInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    createInfo: VkBufferCreateInfo
    requiredFormatFeatures: VkFormatFeatureFlags
    bufferCollectionConstraints: VkBufferCollectionConstraintsInfoFUCHSIA
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        createInfo: VkBufferCreateInfo = ...,
        requiredFormatFeatures: VkFormatFeatureFlags = ...,
        bufferCollectionConstraints: VkBufferCollectionConstraintsInfoFUCHSIA = ...,
    ) -> None: ...

class VkBufferCopy(ctypes.Structure):
    srcOffset: int
    dstOffset: int
    size: int
    def __init__(self, srcOffset: int = ..., dstOffset: int = ..., size: int = ...) -> None: ...

class VkBufferCopy2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcOffset: int
    dstOffset: int
    size: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcOffset: int = ...,
        dstOffset: int = ...,
        size: int = ...,
    ) -> None: ...

class VkBufferCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkBufferCreateFlags
    size: int
    usage: VkBufferUsageFlags
    sharingMode: VkSharingMode
    queueFamilyIndexCount: int
    pQueueFamilyIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkBufferCreateFlags = ...,
        size: int = ...,
        usage: VkBufferUsageFlags = ...,
        sharingMode: VkSharingMode = ...,
        queueFamilyIndexCount: int = ...,
        pQueueFamilyIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkBufferDeviceAddressAlignmentAllocateInfoVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    alignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        alignment: int = ...,
    ) -> None: ...

class VkBufferDeviceAddressCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceAddress: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceAddress: int = ...,
    ) -> None: ...

class VkBufferDeviceAddressInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        buffer: VkBuffer | int = ...,
    ) -> None: ...

class VkBufferImageCopy(ctypes.Structure):
    bufferOffset: int
    bufferRowLength: int
    bufferImageHeight: int
    imageSubresource: VkImageSubresourceLayers
    imageOffset: VkOffset3D
    imageExtent: VkExtent3D
    def __init__(
        self,
        bufferOffset: int = ...,
        bufferRowLength: int = ...,
        bufferImageHeight: int = ...,
        imageSubresource: VkImageSubresourceLayers = ...,
        imageOffset: VkOffset3D = ...,
        imageExtent: VkExtent3D = ...,
    ) -> None: ...

class VkBufferImageCopy2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    bufferOffset: int
    bufferRowLength: int
    bufferImageHeight: int
    imageSubresource: VkImageSubresourceLayers
    imageOffset: VkOffset3D
    imageExtent: VkExtent3D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        bufferOffset: int = ...,
        bufferRowLength: int = ...,
        bufferImageHeight: int = ...,
        imageSubresource: VkImageSubresourceLayers = ...,
        imageOffset: VkOffset3D = ...,
        imageExtent: VkExtent3D = ...,
    ) -> None: ...

class VkBufferMemoryBarrier(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcAccessMask: VkAccessFlags
    dstAccessMask: VkAccessFlags
    srcQueueFamilyIndex: int
    dstQueueFamilyIndex: int
    buffer: int
    offset: int
    size: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcAccessMask: VkAccessFlags = ...,
        dstAccessMask: VkAccessFlags = ...,
        srcQueueFamilyIndex: int = ...,
        dstQueueFamilyIndex: int = ...,
        buffer: VkBuffer | int = ...,
        offset: int = ...,
        size: int = ...,
    ) -> None: ...

class VkBufferMemoryBarrier2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcStageMask: VkPipelineStageFlags2
    srcAccessMask: VkAccessFlags2
    dstStageMask: VkPipelineStageFlags2
    dstAccessMask: VkAccessFlags2
    srcQueueFamilyIndex: int
    dstQueueFamilyIndex: int
    buffer: int
    offset: int
    size: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcStageMask: VkPipelineStageFlags2 = ...,
        srcAccessMask: VkAccessFlags2 = ...,
        dstStageMask: VkPipelineStageFlags2 = ...,
        dstAccessMask: VkAccessFlags2 = ...,
        srcQueueFamilyIndex: int = ...,
        dstQueueFamilyIndex: int = ...,
        buffer: VkBuffer | int = ...,
        offset: int = ...,
        size: int = ...,
    ) -> None: ...

class VkBufferMemoryRequirementsInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        buffer: VkBuffer | int = ...,
    ) -> None: ...

class VkBufferOpaqueCaptureAddressCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    opaqueCaptureAddress: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        opaqueCaptureAddress: int = ...,
    ) -> None: ...

class VkBufferUsageFlags2CreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    usage: VkBufferUsageFlags2
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        usage: VkBufferUsageFlags2 = ...,
    ) -> None: ...

class VkBufferViewCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkBufferViewCreateFlags
    buffer: int
    format: VkFormat
    offset: int
    range: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkBufferViewCreateFlags = ...,
        buffer: VkBuffer | int = ...,
        format: VkFormat = ...,
        offset: int = ...,
        range: int = ...,
    ) -> None: ...

class VkBuildPartitionedAccelerationStructureIndirectCommandNV(ctypes.Structure):
    opType: VkPartitionedAccelerationStructureOpTypeNV
    argCount: int
    argData: VkStridedDeviceAddressNV
    def __init__(
        self,
        opType: VkPartitionedAccelerationStructureOpTypeNV = ...,
        argCount: int = ...,
        argData: VkStridedDeviceAddressNV = ...,
    ) -> None: ...

class VkBuildPartitionedAccelerationStructureInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    input: VkPartitionedAccelerationStructureInstancesInputNV
    srcAccelerationStructureData: int
    dstAccelerationStructureData: int
    scratchData: int
    srcInfos: int
    srcInfosCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        input: VkPartitionedAccelerationStructureInstancesInputNV = ...,
        srcAccelerationStructureData: int = ...,
        dstAccelerationStructureData: int = ...,
        scratchData: int = ...,
        srcInfos: int = ...,
        srcInfosCount: int = ...,
    ) -> None: ...

class VkCalibratedTimestampInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    timeDomain: VkTimeDomainKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        timeDomain: VkTimeDomainKHR = ...,
    ) -> None: ...

class VkCheckpointData2NV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stage: VkPipelineStageFlags2
    pCheckpointMarker: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stage: VkPipelineStageFlags2 = ...,
        pCheckpointMarker: Any = ...,
    ) -> None: ...

class VkCheckpointDataNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stage: VkPipelineStageFlagBits
    pCheckpointMarker: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stage: VkPipelineStageFlagBits = ...,
        pCheckpointMarker: Any = ...,
    ) -> None: ...

class VkClearAttachment(ctypes.Structure):
    aspectMask: VkImageAspectFlags
    colorAttachment: int
    clearValue: VkClearValue
    def __init__(
        self,
        aspectMask: VkImageAspectFlags = ...,
        colorAttachment: int = ...,
        clearValue: VkClearValue = ...,
    ) -> None: ...

class VkClearColorValue(ctypes.Union):
    float32: ctypes.Array[Any]
    int32: ctypes.Array[Any]
    uint32: ctypes.Array[Any]
    def __init__(
        self,
        float32: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        int32: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        uint32: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkClearDepthStencilValue(ctypes.Structure):
    depth: float
    stencil: int
    def __init__(self, depth: float = ..., stencil: int = ...) -> None: ...

class VkClearRect(ctypes.Structure):
    rect: VkRect2D
    baseArrayLayer: int
    layerCount: int
    def __init__(
        self,
        rect: VkRect2D = ...,
        baseArrayLayer: int = ...,
        layerCount: int = ...,
    ) -> None: ...

class VkClearValue(ctypes.Union):
    color: VkClearColorValue
    depthStencil: VkClearDepthStencilValue
    def __init__(
        self,
        color: VkClearColorValue = ...,
        depthStencil: VkClearDepthStencilValue = ...,
    ) -> None: ...

class VkClusterAccelerationStructureBuildClustersBottomLevelInfoNV(ctypes.Structure):
    clusterReferencesCount: int
    clusterReferencesStride: int
    clusterReferences: int
    def __init__(
        self,
        clusterReferencesCount: int = ...,
        clusterReferencesStride: int = ...,
        clusterReferences: int = ...,
    ) -> None: ...

class VkClusterAccelerationStructureBuildTriangleClusterInfoNV(ctypes.Structure):
    clusterID: int
    clusterFlags: VkClusterAccelerationStructureClusterFlagsNV
    triangleCount: int
    vertexCount: int
    positionTruncateBitCount: int
    indexType: int
    opacityMicromapIndexType: int
    baseGeometryIndexAndGeometryFlags: VkClusterAccelerationStructureGeometryIndexAndGeometryFlagsNV
    indexBufferStride: int
    vertexBufferStride: int
    geometryIndexAndFlagsBufferStride: int
    opacityMicromapIndexBufferStride: int
    indexBuffer: int
    vertexBuffer: int
    geometryIndexAndFlagsBuffer: int
    opacityMicromapArray: int
    opacityMicromapIndexBuffer: int
    def __init__(
        self,
        clusterID: int = ...,
        clusterFlags: VkClusterAccelerationStructureClusterFlagsNV = ...,
        triangleCount: int = ...,
        vertexCount: int = ...,
        positionTruncateBitCount: int = ...,
        indexType: int = ...,
        opacityMicromapIndexType: int = ...,
        baseGeometryIndexAndGeometryFlags: VkClusterAccelerationStructureGeometryIndexAndGeometryFlagsNV = ...,
        indexBufferStride: int = ...,
        vertexBufferStride: int = ...,
        geometryIndexAndFlagsBufferStride: int = ...,
        opacityMicromapIndexBufferStride: int = ...,
        indexBuffer: int = ...,
        vertexBuffer: int = ...,
        geometryIndexAndFlagsBuffer: int = ...,
        opacityMicromapArray: int = ...,
        opacityMicromapIndexBuffer: int = ...,
    ) -> None: ...

class VkClusterAccelerationStructureBuildTriangleClusterTemplateInfoNV(ctypes.Structure):
    clusterID: int
    clusterFlags: VkClusterAccelerationStructureClusterFlagsNV
    triangleCount: int
    vertexCount: int
    positionTruncateBitCount: int
    indexType: int
    opacityMicromapIndexType: int
    baseGeometryIndexAndGeometryFlags: VkClusterAccelerationStructureGeometryIndexAndGeometryFlagsNV
    indexBufferStride: int
    vertexBufferStride: int
    geometryIndexAndFlagsBufferStride: int
    opacityMicromapIndexBufferStride: int
    indexBuffer: int
    vertexBuffer: int
    geometryIndexAndFlagsBuffer: int
    opacityMicromapArray: int
    opacityMicromapIndexBuffer: int
    instantiationBoundingBoxLimit: int
    def __init__(
        self,
        clusterID: int = ...,
        clusterFlags: VkClusterAccelerationStructureClusterFlagsNV = ...,
        triangleCount: int = ...,
        vertexCount: int = ...,
        positionTruncateBitCount: int = ...,
        indexType: int = ...,
        opacityMicromapIndexType: int = ...,
        baseGeometryIndexAndGeometryFlags: VkClusterAccelerationStructureGeometryIndexAndGeometryFlagsNV = ...,
        indexBufferStride: int = ...,
        vertexBufferStride: int = ...,
        geometryIndexAndFlagsBufferStride: int = ...,
        opacityMicromapIndexBufferStride: int = ...,
        indexBuffer: int = ...,
        vertexBuffer: int = ...,
        geometryIndexAndFlagsBuffer: int = ...,
        opacityMicromapArray: int = ...,
        opacityMicromapIndexBuffer: int = ...,
        instantiationBoundingBoxLimit: int = ...,
    ) -> None: ...

class VkClusterAccelerationStructureClustersBottomLevelInputNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxTotalClusterCount: int
    maxClusterCountPerAccelerationStructure: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxTotalClusterCount: int = ...,
        maxClusterCountPerAccelerationStructure: int = ...,
    ) -> None: ...

class VkClusterAccelerationStructureCommandsInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    input: VkClusterAccelerationStructureInputInfoNV
    dstImplicitData: int
    scratchData: int
    dstAddressesArray: VkStridedDeviceAddressRegionKHR
    dstSizesArray: VkStridedDeviceAddressRegionKHR
    srcInfosArray: VkStridedDeviceAddressRegionKHR
    srcInfosCount: int
    addressResolutionFlags: VkClusterAccelerationStructureAddressResolutionFlagsNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        input: VkClusterAccelerationStructureInputInfoNV = ...,
        dstImplicitData: int = ...,
        scratchData: int = ...,
        dstAddressesArray: VkStridedDeviceAddressRegionKHR = ...,
        dstSizesArray: VkStridedDeviceAddressRegionKHR = ...,
        srcInfosArray: VkStridedDeviceAddressRegionKHR = ...,
        srcInfosCount: int = ...,
        addressResolutionFlags: VkClusterAccelerationStructureAddressResolutionFlagsNV = ...,
    ) -> None: ...

class VkClusterAccelerationStructureGeometryIndexAndGeometryFlagsNV(ctypes.Structure):
    geometryIndex: int
    reserved: int
    geometryFlags: int
    def __init__(
        self,
        geometryIndex: int = ...,
        reserved: int = ...,
        geometryFlags: int = ...,
    ) -> None: ...

class VkClusterAccelerationStructureGetTemplateIndicesInfoNV(ctypes.Structure):
    clusterTemplateAddress: int
    def __init__(self, clusterTemplateAddress: int = ...) -> None: ...

class VkClusterAccelerationStructureInputInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxAccelerationStructureCount: int
    flags: VkBuildAccelerationStructureFlagsKHR
    opType: VkClusterAccelerationStructureOpTypeNV
    opMode: VkClusterAccelerationStructureOpModeNV
    opInput: VkClusterAccelerationStructureOpInputNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxAccelerationStructureCount: int = ...,
        flags: VkBuildAccelerationStructureFlagsKHR = ...,
        opType: VkClusterAccelerationStructureOpTypeNV = ...,
        opMode: VkClusterAccelerationStructureOpModeNV = ...,
        opInput: VkClusterAccelerationStructureOpInputNV = ...,
    ) -> None: ...

class VkClusterAccelerationStructureInstantiateClusterInfoNV(ctypes.Structure):
    clusterIdOffset: int
    geometryIndexOffset: int
    reserved: int
    clusterTemplateAddress: int
    vertexBuffer: VkStridedDeviceAddressNV
    def __init__(
        self,
        clusterIdOffset: int = ...,
        geometryIndexOffset: int = ...,
        reserved: int = ...,
        clusterTemplateAddress: int = ...,
        vertexBuffer: VkStridedDeviceAddressNV = ...,
    ) -> None: ...

class VkClusterAccelerationStructureMoveObjectsInfoNV(ctypes.Structure):
    srcAccelerationStructure: int
    def __init__(self, srcAccelerationStructure: int = ...) -> None: ...

class VkClusterAccelerationStructureMoveObjectsInputNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkClusterAccelerationStructureTypeNV
    noMoveOverlap: int
    maxMovedBytes: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkClusterAccelerationStructureTypeNV = ...,
        noMoveOverlap: int = ...,
        maxMovedBytes: int = ...,
    ) -> None: ...

class VkClusterAccelerationStructureOpInputNV(ctypes.Union):
    pClustersBottomLevel: Any
    pTriangleClusters: Any
    pMoveObjects: Any
    def __init__(
        self,
        pClustersBottomLevel: VkClusterAccelerationStructureClustersBottomLevelInputNV | Sequence[VkClusterAccelerationStructureClustersBottomLevelInputNV] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTriangleClusters: VkClusterAccelerationStructureTriangleClusterInputNV | Sequence[VkClusterAccelerationStructureTriangleClusterInputNV] | Buffer | ctypes.Array[Any] | int | None = ...,
        pMoveObjects: VkClusterAccelerationStructureMoveObjectsInputNV | Sequence[VkClusterAccelerationStructureMoveObjectsInputNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkClusterAccelerationStructureTriangleClusterInputNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexFormat: VkFormat
    maxGeometryIndexValue: int
    maxClusterUniqueGeometryCount: int
    maxClusterTriangleCount: int
    maxClusterVertexCount: int
    maxTotalTriangleCount: int
    maxTotalVertexCount: int
    minPositionTruncateBitCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexFormat: VkFormat = ...,
        maxGeometryIndexValue: int = ...,
        maxClusterUniqueGeometryCount: int = ...,
        maxClusterTriangleCount: int = ...,
        maxClusterVertexCount: int = ...,
        maxTotalTriangleCount: int = ...,
        maxTotalVertexCount: int = ...,
        minPositionTruncateBitCount: int = ...,
    ) -> None: ...

class VkCoarseSampleLocationNV(ctypes.Structure):
    pixelX: int
    pixelY: int
    sample: int
    def __init__(self, pixelX: int = ..., pixelY: int = ..., sample: int = ...) -> None: ...

class VkCoarseSampleOrderCustomNV(ctypes.Structure):
    shadingRate: VkShadingRatePaletteEntryNV
    sampleCount: int
    sampleLocationCount: int
    pSampleLocations: Any
    def __init__(
        self,
        shadingRate: VkShadingRatePaletteEntryNV = ...,
        sampleCount: int = ...,
        sampleLocationCount: int = ...,
        pSampleLocations: Sequence[VkCoarseSampleLocationNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkColorBlendAdvancedEXT(ctypes.Structure):
    advancedBlendOp: VkBlendOp
    srcPremultiplied: int
    dstPremultiplied: int
    blendOverlap: VkBlendOverlapEXT
    clampResults: int
    def __init__(
        self,
        advancedBlendOp: VkBlendOp = ...,
        srcPremultiplied: int = ...,
        dstPremultiplied: int = ...,
        blendOverlap: VkBlendOverlapEXT = ...,
        clampResults: int = ...,
    ) -> None: ...

class VkColorBlendEquationEXT(ctypes.Structure):
    srcColorBlendFactor: VkBlendFactor
    dstColorBlendFactor: VkBlendFactor
    colorBlendOp: VkBlendOp
    srcAlphaBlendFactor: VkBlendFactor
    dstAlphaBlendFactor: VkBlendFactor
    alphaBlendOp: VkBlendOp
    def __init__(
        self,
        srcColorBlendFactor: VkBlendFactor = ...,
        dstColorBlendFactor: VkBlendFactor = ...,
        colorBlendOp: VkBlendOp = ...,
        srcAlphaBlendFactor: VkBlendFactor = ...,
        dstAlphaBlendFactor: VkBlendFactor = ...,
        alphaBlendOp: VkBlendOp = ...,
    ) -> None: ...

class VkCommandBufferAllocateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    commandPool: int
    level: VkCommandBufferLevel
    commandBufferCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        commandPool: VkCommandPool | int = ...,
        level: VkCommandBufferLevel = ...,
        commandBufferCount: int = ...,
    ) -> None: ...

class VkCommandBufferBeginInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkCommandBufferUsageFlags
    pInheritanceInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkCommandBufferUsageFlags = ...,
        pInheritanceInfo: VkCommandBufferInheritanceInfo | Sequence[VkCommandBufferInheritanceInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCommandBufferInheritanceConditionalRenderingInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    conditionalRenderingEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        conditionalRenderingEnable: int = ...,
    ) -> None: ...

class VkCommandBufferInheritanceDescriptorHeapInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pSamplerHeapBindInfo: Any
    pResourceHeapBindInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pSamplerHeapBindInfo: VkBindHeapInfoEXT | Sequence[VkBindHeapInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pResourceHeapBindInfo: VkBindHeapInfoEXT | Sequence[VkBindHeapInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCommandBufferInheritanceInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    renderPass: int
    subpass: int
    framebuffer: int
    occlusionQueryEnable: int
    queryFlags: VkQueryControlFlags
    pipelineStatistics: VkQueryPipelineStatisticFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        renderPass: VkRenderPass | int = ...,
        subpass: int = ...,
        framebuffer: VkFramebuffer | int = ...,
        occlusionQueryEnable: int = ...,
        queryFlags: VkQueryControlFlags = ...,
        pipelineStatistics: VkQueryPipelineStatisticFlags = ...,
    ) -> None: ...

class VkCommandBufferInheritanceRenderPassTransformInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    transform: VkSurfaceTransformFlagBitsKHR
    renderArea: VkRect2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        transform: VkSurfaceTransformFlagBitsKHR = ...,
        renderArea: VkRect2D = ...,
    ) -> None: ...

class VkCommandBufferInheritanceRenderingInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkRenderingFlags
    viewMask: int
    colorAttachmentCount: int
    pColorAttachmentFormats: Any
    depthAttachmentFormat: VkFormat
    stencilAttachmentFormat: VkFormat
    rasterizationSamples: VkSampleCountFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkRenderingFlags = ...,
        viewMask: int = ...,
        colorAttachmentCount: int = ...,
        pColorAttachmentFormats: Sequence[VkFormat] | Buffer | ctypes.Array[Any] | int | None = ...,
        depthAttachmentFormat: VkFormat = ...,
        stencilAttachmentFormat: VkFormat = ...,
        rasterizationSamples: VkSampleCountFlagBits = ...,
    ) -> None: ...

class VkCommandBufferInheritanceViewportScissorInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    viewportScissor2D: int
    viewportDepthCount: int
    pViewportDepths: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        viewportScissor2D: int = ...,
        viewportDepthCount: int = ...,
        pViewportDepths: VkViewport | Sequence[VkViewport] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCommandBufferSubmitInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    commandBuffer: int
    deviceMask: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        commandBuffer: VkCommandBuffer | int = ...,
        deviceMask: int = ...,
    ) -> None: ...

class VkCommandPoolCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkCommandPoolCreateFlags
    queueFamilyIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkCommandPoolCreateFlags = ...,
        queueFamilyIndex: int = ...,
    ) -> None: ...

class VkComponentMapping(ctypes.Structure):
    r: VkComponentSwizzle
    g: VkComponentSwizzle
    b: VkComponentSwizzle
    a: VkComponentSwizzle
    def __init__(
        self,
        r: VkComponentSwizzle = ...,
        g: VkComponentSwizzle = ...,
        b: VkComponentSwizzle = ...,
        a: VkComponentSwizzle = ...,
    ) -> None: ...

class VkComputeOccupancyPriorityParametersNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    occupancyPriority: float
    occupancyThrottling: float
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        occupancyPriority: float = ...,
        occupancyThrottling: float = ...,
    ) -> None: ...

class VkComputePipelineCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCreateFlags
    stage: VkPipelineShaderStageCreateInfo
    layout: int
    basePipelineHandle: int
    basePipelineIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCreateFlags = ...,
        stage: VkPipelineShaderStageCreateInfo = ...,
        layout: VkPipelineLayout | int = ...,
        basePipelineHandle: VkPipeline | int = ...,
        basePipelineIndex: int = ...,
    ) -> None: ...

class VkComputePipelineIndirectBufferInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceAddress: int
    size: int
    pipelineDeviceAddressCaptureReplay: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceAddress: int = ...,
        size: int = ...,
        pipelineDeviceAddressCaptureReplay: int = ...,
    ) -> None: ...

class VkConditionalRenderingBeginInfo2EXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    addressRange: VkDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    flags: VkConditionalRenderingFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        addressRange: VkDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
        flags: VkConditionalRenderingFlagsEXT = ...,
    ) -> None: ...

class VkConditionalRenderingBeginInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: int
    offset: int
    flags: VkConditionalRenderingFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        buffer: VkBuffer | int = ...,
        offset: int = ...,
        flags: VkConditionalRenderingFlagsEXT = ...,
    ) -> None: ...

class VkConformanceVersion(ctypes.Structure):
    major: int
    minor: int
    subminor: int
    patch: int
    def __init__(
        self,
        major: int = ...,
        minor: int = ...,
        subminor: int = ...,
        patch: int = ...,
    ) -> None: ...

class VkConvertCooperativeVectorMatrixInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcSize: int
    srcData: VkDeviceOrHostAddressConstKHR
    pDstSize: Any
    dstData: VkDeviceOrHostAddressKHR
    srcComponentType: VkComponentTypeKHR
    dstComponentType: VkComponentTypeKHR
    numRows: int
    numColumns: int
    srcLayout: VkCooperativeVectorMatrixLayoutEXT
    srcStride: int
    dstLayout: VkCooperativeVectorMatrixLayoutEXT
    dstStride: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcSize: int = ...,
        srcData: VkDeviceOrHostAddressConstKHR = ...,
        pDstSize: int | Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        dstData: VkDeviceOrHostAddressKHR = ...,
        srcComponentType: VkComponentTypeKHR = ...,
        dstComponentType: VkComponentTypeKHR = ...,
        numRows: int = ...,
        numColumns: int = ...,
        srcLayout: VkCooperativeVectorMatrixLayoutEXT = ...,
        srcStride: int = ...,
        dstLayout: VkCooperativeVectorMatrixLayoutEXT = ...,
        dstStride: int = ...,
    ) -> None: ...

class VkCooperativeMatrixFlexibleDimensionsPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    MGranularity: int
    NGranularity: int
    KGranularity: int
    AType: VkComponentTypeKHR
    BType: VkComponentTypeKHR
    CType: VkComponentTypeKHR
    ResultType: VkComponentTypeKHR
    saturatingAccumulation: int
    scope: VkScopeKHR
    workgroupInvocations: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        MGranularity: int = ...,
        NGranularity: int = ...,
        KGranularity: int = ...,
        AType: VkComponentTypeKHR = ...,
        BType: VkComponentTypeKHR = ...,
        CType: VkComponentTypeKHR = ...,
        ResultType: VkComponentTypeKHR = ...,
        saturatingAccumulation: int = ...,
        scope: VkScopeKHR = ...,
        workgroupInvocations: int = ...,
    ) -> None: ...

class VkCooperativeMatrixProperties2EXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    MGranularity: int
    NGranularity: int
    KGranularity: int
    AType: VkComponentTypeKHR
    BType: VkComponentTypeKHR
    CType: VkComponentTypeKHR
    ResultType: VkComponentTypeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        MGranularity: int = ...,
        NGranularity: int = ...,
        KGranularity: int = ...,
        AType: VkComponentTypeKHR = ...,
        BType: VkComponentTypeKHR = ...,
        CType: VkComponentTypeKHR = ...,
        ResultType: VkComponentTypeKHR = ...,
    ) -> None: ...

class VkCooperativeMatrixPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    MSize: int
    NSize: int
    KSize: int
    AType: VkComponentTypeKHR
    BType: VkComponentTypeKHR
    CType: VkComponentTypeKHR
    ResultType: VkComponentTypeKHR
    saturatingAccumulation: int
    scope: VkScopeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        MSize: int = ...,
        NSize: int = ...,
        KSize: int = ...,
        AType: VkComponentTypeKHR = ...,
        BType: VkComponentTypeKHR = ...,
        CType: VkComponentTypeKHR = ...,
        ResultType: VkComponentTypeKHR = ...,
        saturatingAccumulation: int = ...,
        scope: VkScopeKHR = ...,
    ) -> None: ...

class VkCooperativeMatrixPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    MSize: int
    NSize: int
    KSize: int
    AType: VkComponentTypeKHR
    BType: VkComponentTypeKHR
    CType: VkComponentTypeKHR
    DType: VkComponentTypeKHR
    scope: VkScopeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        MSize: int = ...,
        NSize: int = ...,
        KSize: int = ...,
        AType: VkComponentTypeKHR = ...,
        BType: VkComponentTypeKHR = ...,
        CType: VkComponentTypeKHR = ...,
        DType: VkComponentTypeKHR = ...,
        scope: VkScopeKHR = ...,
    ) -> None: ...

class VkCooperativeVectorPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    inputType: VkComponentTypeKHR
    inputInterpretation: VkComponentTypeKHR
    matrixInterpretation: VkComponentTypeKHR
    biasInterpretation: VkComponentTypeKHR
    resultType: VkComponentTypeKHR
    transpose: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        inputType: VkComponentTypeKHR = ...,
        inputInterpretation: VkComponentTypeKHR = ...,
        matrixInterpretation: VkComponentTypeKHR = ...,
        biasInterpretation: VkComponentTypeKHR = ...,
        resultType: VkComponentTypeKHR = ...,
        transpose: int = ...,
    ) -> None: ...

class VkCopyAccelerationStructureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    src: int
    dst: int
    mode: VkCopyAccelerationStructureModeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        src: VkAccelerationStructureKHR | int = ...,
        dst: VkAccelerationStructureKHR | int = ...,
        mode: VkCopyAccelerationStructureModeKHR = ...,
    ) -> None: ...

class VkCopyAccelerationStructureToMemoryInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    src: int
    dst: VkDeviceOrHostAddressKHR
    mode: VkCopyAccelerationStructureModeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        src: VkAccelerationStructureKHR | int = ...,
        dst: VkDeviceOrHostAddressKHR = ...,
        mode: VkCopyAccelerationStructureModeKHR = ...,
    ) -> None: ...

class VkCopyBufferInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcBuffer: int
    dstBuffer: int
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcBuffer: VkBuffer | int = ...,
        dstBuffer: VkBuffer | int = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkBufferCopy2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyBufferToImageInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcBuffer: int
    dstImage: int
    dstImageLayout: VkImageLayout
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcBuffer: VkBuffer | int = ...,
        dstImage: VkImage | int = ...,
        dstImageLayout: VkImageLayout = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkBufferImageCopy2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyCommandTransformInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    transform: VkSurfaceTransformFlagBitsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        transform: VkSurfaceTransformFlagBitsKHR = ...,
    ) -> None: ...

class VkCopyDescriptorSet(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcSet: int
    srcBinding: int
    srcArrayElement: int
    dstSet: int
    dstBinding: int
    dstArrayElement: int
    descriptorCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcSet: VkDescriptorSet | int = ...,
        srcBinding: int = ...,
        srcArrayElement: int = ...,
        dstSet: VkDescriptorSet | int = ...,
        dstBinding: int = ...,
        dstArrayElement: int = ...,
        descriptorCount: int = ...,
    ) -> None: ...

class VkCopyDeviceMemoryImageInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkDeviceMemoryImageCopyKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyDeviceMemoryInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkDeviceMemoryCopyKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyImageInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcImage: int
    srcImageLayout: VkImageLayout
    dstImage: int
    dstImageLayout: VkImageLayout
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcImage: VkImage | int = ...,
        srcImageLayout: VkImageLayout = ...,
        dstImage: VkImage | int = ...,
        dstImageLayout: VkImageLayout = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkImageCopy2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyImageToBufferInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcImage: int
    srcImageLayout: VkImageLayout
    dstBuffer: int
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcImage: VkImage | int = ...,
        srcImageLayout: VkImageLayout = ...,
        dstBuffer: VkBuffer | int = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkBufferImageCopy2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyImageToImageInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkHostImageCopyFlags
    srcImage: int
    srcImageLayout: VkImageLayout
    dstImage: int
    dstImageLayout: VkImageLayout
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkHostImageCopyFlags = ...,
        srcImage: VkImage | int = ...,
        srcImageLayout: VkImageLayout = ...,
        dstImage: VkImage | int = ...,
        dstImageLayout: VkImageLayout = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkImageCopy2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyImageToMemoryInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkHostImageCopyFlags
    srcImage: int
    srcImageLayout: VkImageLayout
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkHostImageCopyFlags = ...,
        srcImage: VkImage | int = ...,
        srcImageLayout: VkImageLayout = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkImageToMemoryCopy] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyMemoryIndirectCommandKHR(ctypes.Structure):
    srcAddress: int
    dstAddress: int
    size: int
    def __init__(self, srcAddress: int = ..., dstAddress: int = ..., size: int = ...) -> None: ...

class VkCopyMemoryIndirectInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcCopyFlags: VkAddressCopyFlagsKHR
    dstCopyFlags: VkAddressCopyFlagsKHR
    copyCount: int
    copyAddressRange: VkStridedDeviceAddressRangeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcCopyFlags: VkAddressCopyFlagsKHR = ...,
        dstCopyFlags: VkAddressCopyFlagsKHR = ...,
        copyCount: int = ...,
        copyAddressRange: VkStridedDeviceAddressRangeKHR = ...,
    ) -> None: ...

class VkCopyMemoryToAccelerationStructureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    src: VkDeviceOrHostAddressConstKHR
    dst: int
    mode: VkCopyAccelerationStructureModeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        src: VkDeviceOrHostAddressConstKHR = ...,
        dst: VkAccelerationStructureKHR | int = ...,
        mode: VkCopyAccelerationStructureModeKHR = ...,
    ) -> None: ...

class VkCopyMemoryToImageIndirectCommandKHR(ctypes.Structure):
    srcAddress: int
    bufferRowLength: int
    bufferImageHeight: int
    imageSubresource: VkImageSubresourceLayers
    imageOffset: VkOffset3D
    imageExtent: VkExtent3D
    def __init__(
        self,
        srcAddress: int = ...,
        bufferRowLength: int = ...,
        bufferImageHeight: int = ...,
        imageSubresource: VkImageSubresourceLayers = ...,
        imageOffset: VkOffset3D = ...,
        imageExtent: VkExtent3D = ...,
    ) -> None: ...

class VkCopyMemoryToImageIndirectInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcCopyFlags: VkAddressCopyFlagsKHR
    copyCount: int
    copyAddressRange: VkStridedDeviceAddressRangeKHR
    dstImage: int
    dstImageLayout: VkImageLayout
    pImageSubresources: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcCopyFlags: VkAddressCopyFlagsKHR = ...,
        copyCount: int = ...,
        copyAddressRange: VkStridedDeviceAddressRangeKHR = ...,
        dstImage: VkImage | int = ...,
        dstImageLayout: VkImageLayout = ...,
        pImageSubresources: Sequence[VkImageSubresourceLayers] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyMemoryToImageInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkHostImageCopyFlags
    dstImage: int
    dstImageLayout: VkImageLayout
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkHostImageCopyFlags = ...,
        dstImage: VkImage | int = ...,
        dstImageLayout: VkImageLayout = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkMemoryToImageCopy] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCopyMemoryToMicromapInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    src: VkDeviceOrHostAddressConstKHR
    dst: int
    mode: VkCopyMicromapModeEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        src: VkDeviceOrHostAddressConstKHR = ...,
        dst: VkMicromapEXT | int = ...,
        mode: VkCopyMicromapModeEXT = ...,
    ) -> None: ...

class VkCopyMicromapInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    src: int
    dst: int
    mode: VkCopyMicromapModeEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        src: VkMicromapEXT | int = ...,
        dst: VkMicromapEXT | int = ...,
        mode: VkCopyMicromapModeEXT = ...,
    ) -> None: ...

class VkCopyMicromapToMemoryInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    src: int
    dst: VkDeviceOrHostAddressKHR
    mode: VkCopyMicromapModeEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        src: VkMicromapEXT | int = ...,
        dst: VkDeviceOrHostAddressKHR = ...,
        mode: VkCopyMicromapModeEXT = ...,
    ) -> None: ...

class VkCopyTensorInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcTensor: int
    dstTensor: int
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcTensor: VkTensorARM | int = ...,
        dstTensor: VkTensorARM | int = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkTensorCopyARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkCuFunctionCreateInfoNVX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    module: int
    pName: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        module: VkCuModuleNVX | int = ...,
        pName: str | bytes | int | None = ...,
    ) -> None: ...

class VkCuLaunchInfoNVX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    function: int
    gridDimX: int
    gridDimY: int
    gridDimZ: int
    blockDimX: int
    blockDimY: int
    blockDimZ: int
    sharedMemBytes: int
    paramCount: int
    pParams: Any
    extraCount: int
    pExtras: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        function: VkCuFunctionNVX | int = ...,
        gridDimX: int = ...,
        gridDimY: int = ...,
        gridDimZ: int = ...,
        blockDimX: int = ...,
        blockDimY: int = ...,
        blockDimZ: int = ...,
        sharedMemBytes: int = ...,
        paramCount: int = ...,
        pParams: Any = ...,
        extraCount: int = ...,
        pExtras: Any = ...,
    ) -> None: ...

class VkCuModuleCreateInfoNVX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dataSize: int
    pData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dataSize: int = ...,
        pData: Any = ...,
    ) -> None: ...

class VkCuModuleTexturingModeCreateInfoNVX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    use64bitTexturing: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        use64bitTexturing: int = ...,
    ) -> None: ...

class VkCudaFunctionCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    module: int
    pName: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        module: VkCudaModuleNV | int = ...,
        pName: str | bytes | int | None = ...,
    ) -> None: ...

class VkCudaLaunchInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    function: int
    gridDimX: int
    gridDimY: int
    gridDimZ: int
    blockDimX: int
    blockDimY: int
    blockDimZ: int
    sharedMemBytes: int
    paramCount: int
    pParams: Any
    extraCount: int
    pExtras: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        function: VkCudaFunctionNV | int = ...,
        gridDimX: int = ...,
        gridDimY: int = ...,
        gridDimZ: int = ...,
        blockDimX: int = ...,
        blockDimY: int = ...,
        blockDimZ: int = ...,
        sharedMemBytes: int = ...,
        paramCount: int = ...,
        pParams: Any = ...,
        extraCount: int = ...,
        pExtras: Any = ...,
    ) -> None: ...

class VkCudaModuleCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dataSize: int
    pData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dataSize: int = ...,
        pData: Any = ...,
    ) -> None: ...

class VkCustomResolveCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    customResolve: int
    colorAttachmentCount: int
    pColorAttachmentFormats: Any
    depthAttachmentFormat: VkFormat
    stencilAttachmentFormat: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        customResolve: int = ...,
        colorAttachmentCount: int = ...,
        pColorAttachmentFormats: Sequence[VkFormat] | Buffer | ctypes.Array[Any] | int | None = ...,
        depthAttachmentFormat: VkFormat = ...,
        stencilAttachmentFormat: VkFormat = ...,
    ) -> None: ...

class VkD3D12FenceSubmitInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    waitSemaphoreValuesCount: int
    pWaitSemaphoreValues: Any
    signalSemaphoreValuesCount: int
    pSignalSemaphoreValues: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        waitSemaphoreValuesCount: int = ...,
        pWaitSemaphoreValues: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        signalSemaphoreValuesCount: int = ...,
        pSignalSemaphoreValues: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDataGraphOpticalFlowImageFormatInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    usage: VkDataGraphOpticalFlowImageUsageFlagsARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        usage: VkDataGraphOpticalFlowImageUsageFlagsARM = ...,
    ) -> None: ...

class VkDataGraphOpticalFlowImageFormatPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
    ) -> None: ...

class VkDataGraphPipelineBuiltinModelCreateInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pOperation: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pOperation: VkPhysicalDeviceDataGraphOperationSupportARM | Sequence[VkPhysicalDeviceDataGraphOperationSupportARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDataGraphPipelineCompilerControlCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pVendorOptions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pVendorOptions: str | bytes | int | None = ...,
    ) -> None: ...

class VkDataGraphPipelineConstantARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    id: int
    pConstantData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        id: int = ...,
        pConstantData: Any = ...,
    ) -> None: ...

class VkDataGraphPipelineConstantTensorSemiStructuredSparsityInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dimension: int
    zeroCount: int
    groupSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dimension: int = ...,
        zeroCount: int = ...,
        groupSize: int = ...,
    ) -> None: ...

class VkDataGraphPipelineCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCreateFlags2
    layout: int
    resourceInfoCount: int
    pResourceInfos: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCreateFlags2 = ...,
        layout: VkPipelineLayout | int = ...,
        resourceInfoCount: int = ...,
        pResourceInfos: Sequence[VkDataGraphPipelineResourceInfoARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDataGraphPipelineDispatchInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDataGraphPipelineDispatchFlagsARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDataGraphPipelineDispatchFlagsARM = ...,
    ) -> None: ...

class VkDataGraphPipelineIdentifierCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    identifierSize: int
    pIdentifier: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        identifierSize: int = ...,
        pIdentifier: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDataGraphPipelineInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dataGraphPipeline: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dataGraphPipeline: VkPipeline | int = ...,
    ) -> None: ...

class VkDataGraphPipelineNeuralStatisticsCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    allowNeuralStatistics: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        allowNeuralStatistics: int = ...,
    ) -> None: ...

class VkDataGraphPipelineOpticalFlowCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    width: int
    height: int
    imageFormat: VkFormat
    flowVectorFormat: VkFormat
    costFormat: VkFormat
    outputGridSize: VkDataGraphOpticalFlowGridSizeFlagsARM
    hintGridSize: VkDataGraphOpticalFlowGridSizeFlagsARM
    performanceLevel: VkDataGraphOpticalFlowPerformanceLevelARM
    flags: VkDataGraphOpticalFlowCreateFlagsARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        width: int = ...,
        height: int = ...,
        imageFormat: VkFormat = ...,
        flowVectorFormat: VkFormat = ...,
        costFormat: VkFormat = ...,
        outputGridSize: VkDataGraphOpticalFlowGridSizeFlagsARM = ...,
        hintGridSize: VkDataGraphOpticalFlowGridSizeFlagsARM = ...,
        performanceLevel: VkDataGraphOpticalFlowPerformanceLevelARM = ...,
        flags: VkDataGraphOpticalFlowCreateFlagsARM = ...,
    ) -> None: ...

class VkDataGraphPipelineOpticalFlowDispatchInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDataGraphOpticalFlowExecuteFlagsARM
    meanFlowL1NormHint: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDataGraphOpticalFlowExecuteFlagsARM = ...,
        meanFlowL1NormHint: int = ...,
    ) -> None: ...

class VkDataGraphPipelinePropertyQueryResultARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    property: VkDataGraphPipelinePropertyARM
    isText: int
    dataSize: int
    pData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        property: VkDataGraphPipelinePropertyARM = ...,
        isText: int = ...,
        dataSize: int = ...,
        pData: Any = ...,
    ) -> None: ...

class VkDataGraphPipelineResourceInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorSet: int
    binding: int
    arrayElement: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorSet: int = ...,
        binding: int = ...,
        arrayElement: int = ...,
    ) -> None: ...

class VkDataGraphPipelineResourceInfoImageLayoutARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    layout: VkImageLayout
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        layout: VkImageLayout = ...,
    ) -> None: ...

class VkDataGraphPipelineSessionBindPointRequirementARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    bindPoint: VkDataGraphPipelineSessionBindPointARM
    bindPointType: VkDataGraphPipelineSessionBindPointTypeARM
    numObjects: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        bindPoint: VkDataGraphPipelineSessionBindPointARM = ...,
        bindPointType: VkDataGraphPipelineSessionBindPointTypeARM = ...,
        numObjects: int = ...,
    ) -> None: ...

class VkDataGraphPipelineSessionBindPointRequirementsInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    session: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        session: VkDataGraphPipelineSessionARM | int = ...,
    ) -> None: ...

class VkDataGraphPipelineSessionCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDataGraphPipelineSessionCreateFlagsARM
    dataGraphPipeline: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDataGraphPipelineSessionCreateFlagsARM = ...,
        dataGraphPipeline: VkPipeline | int = ...,
    ) -> None: ...

class VkDataGraphPipelineSessionMemoryRequirementsInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    session: int
    bindPoint: VkDataGraphPipelineSessionBindPointARM
    objectIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        session: VkDataGraphPipelineSessionARM | int = ...,
        bindPoint: VkDataGraphPipelineSessionBindPointARM = ...,
        objectIndex: int = ...,
    ) -> None: ...

class VkDataGraphPipelineSessionNeuralStatisticsCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mode: VkNeuralAcceleratorStatisticsModeARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mode: VkNeuralAcceleratorStatisticsModeARM = ...,
    ) -> None: ...

class VkDataGraphPipelineShaderModuleCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    module: int
    pName: Any
    pSpecializationInfo: Any
    constantCount: int
    pConstants: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        module: VkShaderModule | int = ...,
        pName: str | bytes | int | None = ...,
        pSpecializationInfo: VkSpecializationInfo | Sequence[VkSpecializationInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        constantCount: int = ...,
        pConstants: Sequence[VkDataGraphPipelineConstantARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDataGraphPipelineSingleNodeConnectionARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    set: int
    binding: int
    connection: VkDataGraphPipelineNodeConnectionTypeARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        set: int = ...,
        binding: int = ...,
        connection: VkDataGraphPipelineNodeConnectionTypeARM = ...,
    ) -> None: ...

class VkDataGraphPipelineSingleNodeCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    nodeType: VkDataGraphPipelineNodeTypeARM
    connectionCount: int
    pConnections: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        nodeType: VkDataGraphPipelineNodeTypeARM = ...,
        connectionCount: int = ...,
        pConnections: Sequence[VkDataGraphPipelineSingleNodeConnectionARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDataGraphProcessingEngineCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    processingEngineCount: int
    pProcessingEngines: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        processingEngineCount: int = ...,
        pProcessingEngines: Sequence[VkPhysicalDeviceDataGraphProcessingEngineARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDataGraphTOSANameQualityARM(ctypes.Structure):
    name: bytes
    qualityFlags: VkDataGraphTOSAQualityFlagsARM
    def __init__(
        self,
        name: bytes | str = ...,
        qualityFlags: VkDataGraphTOSAQualityFlagsARM = ...,
    ) -> None: ...

class VkDebugMarkerMarkerInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pMarkerName: Any
    color: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pMarkerName: str | bytes | int | None = ...,
        color: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkDebugMarkerObjectNameInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    objectType: VkDebugReportObjectTypeEXT
    object: int
    pObjectName: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        objectType: VkDebugReportObjectTypeEXT = ...,
        object: int = ...,
        pObjectName: str | bytes | int | None = ...,
    ) -> None: ...

class VkDebugMarkerObjectTagInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    objectType: VkDebugReportObjectTypeEXT
    object: int
    tagName: int
    tagSize: int
    pTag: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        objectType: VkDebugReportObjectTypeEXT = ...,
        object: int = ...,
        tagName: int = ...,
        tagSize: int = ...,
        pTag: Any = ...,
    ) -> None: ...

class VkDebugReportCallbackCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDebugReportFlagsEXT
    pfnCallback: Any
    pUserData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDebugReportFlagsEXT = ...,
        pfnCallback: Any = ...,
        pUserData: Any = ...,
    ) -> None: ...

class VkDebugUtilsLabelEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pLabelName: Any
    color: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pLabelName: str | bytes | int | None = ...,
        color: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkDebugUtilsMessengerCallbackDataEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDebugUtilsMessengerCallbackDataFlagsEXT
    pMessageIdName: Any
    messageIdNumber: int
    pMessage: Any
    queueLabelCount: int
    pQueueLabels: Any
    cmdBufLabelCount: int
    pCmdBufLabels: Any
    objectCount: int
    pObjects: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDebugUtilsMessengerCallbackDataFlagsEXT = ...,
        pMessageIdName: str | bytes | int | None = ...,
        messageIdNumber: int = ...,
        pMessage: str | bytes | int | None = ...,
        queueLabelCount: int = ...,
        pQueueLabels: Sequence[VkDebugUtilsLabelEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        cmdBufLabelCount: int = ...,
        pCmdBufLabels: Sequence[VkDebugUtilsLabelEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        objectCount: int = ...,
        pObjects: Sequence[VkDebugUtilsObjectNameInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDebugUtilsMessengerCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDebugUtilsMessengerCreateFlagsEXT
    messageSeverity: VkDebugUtilsMessageSeverityFlagsEXT
    messageType: VkDebugUtilsMessageTypeFlagsEXT
    pfnUserCallback: Any
    pUserData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDebugUtilsMessengerCreateFlagsEXT = ...,
        messageSeverity: VkDebugUtilsMessageSeverityFlagsEXT = ...,
        messageType: VkDebugUtilsMessageTypeFlagsEXT = ...,
        pfnUserCallback: Any = ...,
        pUserData: Any = ...,
    ) -> None: ...

class VkDebugUtilsObjectNameInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    objectType: VkObjectType
    objectHandle: int
    pObjectName: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        objectType: VkObjectType = ...,
        objectHandle: int = ...,
        pObjectName: str | bytes | int | None = ...,
    ) -> None: ...

class VkDebugUtilsObjectTagInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    objectType: VkObjectType
    objectHandle: int
    tagName: int
    tagSize: int
    pTag: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        objectType: VkObjectType = ...,
        objectHandle: int = ...,
        tagName: int = ...,
        tagSize: int = ...,
        pTag: Any = ...,
    ) -> None: ...

class VkDecompressMemoryInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    decompressionMethod: VkMemoryDecompressionMethodFlagsEXT
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        decompressionMethod: VkMemoryDecompressionMethodFlagsEXT = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkDecompressMemoryRegionEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDecompressMemoryRegionEXT(ctypes.Structure):
    srcAddress: int
    dstAddress: int
    compressedSize: int
    decompressedSize: int
    def __init__(
        self,
        srcAddress: int = ...,
        dstAddress: int = ...,
        compressedSize: int = ...,
        decompressedSize: int = ...,
    ) -> None: ...

class VkDecompressMemoryRegionNV(ctypes.Structure):
    srcAddress: int
    dstAddress: int
    compressedSize: int
    decompressedSize: int
    decompressionMethod: VkMemoryDecompressionMethodFlagsEXT
    def __init__(
        self,
        srcAddress: int = ...,
        dstAddress: int = ...,
        compressedSize: int = ...,
        decompressedSize: int = ...,
        decompressionMethod: VkMemoryDecompressionMethodFlagsEXT = ...,
    ) -> None: ...

class VkDedicatedAllocationBufferCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dedicatedAllocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dedicatedAllocation: int = ...,
    ) -> None: ...

class VkDedicatedAllocationImageCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dedicatedAllocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dedicatedAllocation: int = ...,
    ) -> None: ...

class VkDedicatedAllocationMemoryAllocateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    buffer: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
        buffer: VkBuffer | int = ...,
    ) -> None: ...

class VkDependencyInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dependencyFlags: VkDependencyFlags
    memoryBarrierCount: int
    pMemoryBarriers: Any
    bufferMemoryBarrierCount: int
    pBufferMemoryBarriers: Any
    imageMemoryBarrierCount: int
    pImageMemoryBarriers: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dependencyFlags: VkDependencyFlags = ...,
        memoryBarrierCount: int = ...,
        pMemoryBarriers: Sequence[VkMemoryBarrier2] | Buffer | ctypes.Array[Any] | int | None = ...,
        bufferMemoryBarrierCount: int = ...,
        pBufferMemoryBarriers: Sequence[VkBufferMemoryBarrier2] | Buffer | ctypes.Array[Any] | int | None = ...,
        imageMemoryBarrierCount: int = ...,
        pImageMemoryBarriers: Sequence[VkImageMemoryBarrier2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDepthBiasInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthBiasConstantFactor: float
    depthBiasClamp: float
    depthBiasSlopeFactor: float
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthBiasConstantFactor: float = ...,
        depthBiasClamp: float = ...,
        depthBiasSlopeFactor: float = ...,
    ) -> None: ...

class VkDepthBiasRepresentationInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthBiasRepresentation: VkDepthBiasRepresentationEXT
    depthBiasExact: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthBiasRepresentation: VkDepthBiasRepresentationEXT = ...,
        depthBiasExact: int = ...,
    ) -> None: ...

class VkDepthClampRangeEXT(ctypes.Structure):
    minDepthClamp: float
    maxDepthClamp: float
    def __init__(self, minDepthClamp: float = ..., maxDepthClamp: float = ...) -> None: ...

class VkDescriptorAddressInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    address: int
    range: int
    format: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        address: int = ...,
        range: int = ...,
        format: VkFormat = ...,
    ) -> None: ...

class VkDescriptorBufferBindingInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    address: int
    usage: VkBufferUsageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        address: int = ...,
        usage: VkBufferUsageFlags = ...,
    ) -> None: ...

class VkDescriptorBufferBindingPushDescriptorBufferHandleEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        buffer: VkBuffer | int = ...,
    ) -> None: ...

class VkDescriptorBufferInfo(ctypes.Structure):
    buffer: int
    offset: int
    range: int
    def __init__(self, buffer: VkBuffer | int = ..., offset: int = ..., range: int = ...) -> None: ...

class VkDescriptorDataEXT(ctypes.Union):
    pSampler: Any
    pCombinedImageSampler: Any
    pInputAttachmentImage: Any
    pSampledImage: Any
    pStorageImage: Any
    pUniformTexelBuffer: Any
    pStorageTexelBuffer: Any
    pUniformBuffer: Any
    pStorageBuffer: Any
    accelerationStructure: int
    def __init__(
        self,
        pSampler: VkSampler | int | Sequence[VkSampler | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pCombinedImageSampler: VkDescriptorImageInfo | Sequence[VkDescriptorImageInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pInputAttachmentImage: VkDescriptorImageInfo | Sequence[VkDescriptorImageInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSampledImage: VkDescriptorImageInfo | Sequence[VkDescriptorImageInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStorageImage: VkDescriptorImageInfo | Sequence[VkDescriptorImageInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pUniformTexelBuffer: VkDescriptorAddressInfoEXT | Sequence[VkDescriptorAddressInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStorageTexelBuffer: VkDescriptorAddressInfoEXT | Sequence[VkDescriptorAddressInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pUniformBuffer: VkDescriptorAddressInfoEXT | Sequence[VkDescriptorAddressInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStorageBuffer: VkDescriptorAddressInfoEXT | Sequence[VkDescriptorAddressInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        accelerationStructure: int = ...,
    ) -> None: ...

class VkDescriptorGetInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkDescriptorType
    data: VkDescriptorDataEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkDescriptorType = ...,
        data: VkDescriptorDataEXT = ...,
    ) -> None: ...

class VkDescriptorGetTensorInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensorView: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensorView: VkTensorViewARM | int = ...,
    ) -> None: ...

class VkDescriptorImageInfo(ctypes.Structure):
    sampler: int
    imageView: int
    imageLayout: VkImageLayout
    def __init__(
        self,
        sampler: VkSampler | int = ...,
        imageView: VkImageView | int = ...,
        imageLayout: VkImageLayout = ...,
    ) -> None: ...

class VkDescriptorMappingSourceConstantOffsetEXT(ctypes.Structure):
    heapOffset: int
    heapArrayStride: int
    pEmbeddedSampler: Any
    samplerHeapOffset: int
    samplerHeapArrayStride: int
    def __init__(
        self,
        heapOffset: int = ...,
        heapArrayStride: int = ...,
        pEmbeddedSampler: VkSamplerCreateInfo | Sequence[VkSamplerCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        samplerHeapOffset: int = ...,
        samplerHeapArrayStride: int = ...,
    ) -> None: ...

class VkDescriptorMappingSourceDataEXT(ctypes.Union):
    constantOffset: VkDescriptorMappingSourceConstantOffsetEXT
    pushIndex: VkDescriptorMappingSourcePushIndexEXT
    indirectIndex: VkDescriptorMappingSourceIndirectIndexEXT
    indirectIndexArray: VkDescriptorMappingSourceIndirectIndexArrayEXT
    heapData: VkDescriptorMappingSourceHeapDataEXT
    pushDataOffset: int
    pushAddressOffset: int
    indirectAddress: VkDescriptorMappingSourceIndirectAddressEXT
    shaderRecordIndex: VkDescriptorMappingSourceShaderRecordIndexEXT
    shaderRecordDataOffset: int
    shaderRecordAddressOffset: int
    def __init__(
        self,
        constantOffset: VkDescriptorMappingSourceConstantOffsetEXT = ...,
        pushIndex: VkDescriptorMappingSourcePushIndexEXT = ...,
        indirectIndex: VkDescriptorMappingSourceIndirectIndexEXT = ...,
        indirectIndexArray: VkDescriptorMappingSourceIndirectIndexArrayEXT = ...,
        heapData: VkDescriptorMappingSourceHeapDataEXT = ...,
        pushDataOffset: int = ...,
        pushAddressOffset: int = ...,
        indirectAddress: VkDescriptorMappingSourceIndirectAddressEXT = ...,
        shaderRecordIndex: VkDescriptorMappingSourceShaderRecordIndexEXT = ...,
        shaderRecordDataOffset: int = ...,
        shaderRecordAddressOffset: int = ...,
    ) -> None: ...

class VkDescriptorMappingSourceHeapDataEXT(ctypes.Structure):
    heapOffset: int
    pushOffset: int
    def __init__(self, heapOffset: int = ..., pushOffset: int = ...) -> None: ...

class VkDescriptorMappingSourceIndirectAddressEXT(ctypes.Structure):
    pushOffset: int
    addressOffset: int
    def __init__(self, pushOffset: int = ..., addressOffset: int = ...) -> None: ...

class VkDescriptorMappingSourceIndirectIndexArrayEXT(ctypes.Structure):
    heapOffset: int
    pushOffset: int
    addressOffset: int
    heapIndexStride: int
    pEmbeddedSampler: Any
    useCombinedImageSamplerIndex: int
    samplerHeapOffset: int
    samplerPushOffset: int
    samplerAddressOffset: int
    samplerHeapIndexStride: int
    def __init__(
        self,
        heapOffset: int = ...,
        pushOffset: int = ...,
        addressOffset: int = ...,
        heapIndexStride: int = ...,
        pEmbeddedSampler: VkSamplerCreateInfo | Sequence[VkSamplerCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        useCombinedImageSamplerIndex: int = ...,
        samplerHeapOffset: int = ...,
        samplerPushOffset: int = ...,
        samplerAddressOffset: int = ...,
        samplerHeapIndexStride: int = ...,
    ) -> None: ...

class VkDescriptorMappingSourceIndirectIndexEXT(ctypes.Structure):
    heapOffset: int
    pushOffset: int
    addressOffset: int
    heapIndexStride: int
    heapArrayStride: int
    pEmbeddedSampler: Any
    useCombinedImageSamplerIndex: int
    samplerHeapOffset: int
    samplerPushOffset: int
    samplerAddressOffset: int
    samplerHeapIndexStride: int
    samplerHeapArrayStride: int
    def __init__(
        self,
        heapOffset: int = ...,
        pushOffset: int = ...,
        addressOffset: int = ...,
        heapIndexStride: int = ...,
        heapArrayStride: int = ...,
        pEmbeddedSampler: VkSamplerCreateInfo | Sequence[VkSamplerCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        useCombinedImageSamplerIndex: int = ...,
        samplerHeapOffset: int = ...,
        samplerPushOffset: int = ...,
        samplerAddressOffset: int = ...,
        samplerHeapIndexStride: int = ...,
        samplerHeapArrayStride: int = ...,
    ) -> None: ...

class VkDescriptorMappingSourcePushIndexEXT(ctypes.Structure):
    heapOffset: int
    pushOffset: int
    heapIndexStride: int
    heapArrayStride: int
    pEmbeddedSampler: Any
    useCombinedImageSamplerIndex: int
    samplerHeapOffset: int
    samplerPushOffset: int
    samplerHeapIndexStride: int
    samplerHeapArrayStride: int
    def __init__(
        self,
        heapOffset: int = ...,
        pushOffset: int = ...,
        heapIndexStride: int = ...,
        heapArrayStride: int = ...,
        pEmbeddedSampler: VkSamplerCreateInfo | Sequence[VkSamplerCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        useCombinedImageSamplerIndex: int = ...,
        samplerHeapOffset: int = ...,
        samplerPushOffset: int = ...,
        samplerHeapIndexStride: int = ...,
        samplerHeapArrayStride: int = ...,
    ) -> None: ...

class VkDescriptorMappingSourceShaderRecordIndexEXT(ctypes.Structure):
    heapOffset: int
    shaderRecordOffset: int
    heapIndexStride: int
    heapArrayStride: int
    pEmbeddedSampler: Any
    useCombinedImageSamplerIndex: int
    samplerHeapOffset: int
    samplerShaderRecordOffset: int
    samplerHeapIndexStride: int
    samplerHeapArrayStride: int
    def __init__(
        self,
        heapOffset: int = ...,
        shaderRecordOffset: int = ...,
        heapIndexStride: int = ...,
        heapArrayStride: int = ...,
        pEmbeddedSampler: VkSamplerCreateInfo | Sequence[VkSamplerCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        useCombinedImageSamplerIndex: int = ...,
        samplerHeapOffset: int = ...,
        samplerShaderRecordOffset: int = ...,
        samplerHeapIndexStride: int = ...,
        samplerHeapArrayStride: int = ...,
    ) -> None: ...

class VkDescriptorPoolCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDescriptorPoolCreateFlags
    maxSets: int
    poolSizeCount: int
    pPoolSizes: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDescriptorPoolCreateFlags = ...,
        maxSets: int = ...,
        poolSizeCount: int = ...,
        pPoolSizes: Sequence[VkDescriptorPoolSize] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDescriptorPoolInlineUniformBlockCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxInlineUniformBlockBindings: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxInlineUniformBlockBindings: int = ...,
    ) -> None: ...

class VkDescriptorPoolSize(ctypes.Structure):
    type: VkDescriptorType
    descriptorCount: int
    def __init__(self, type: VkDescriptorType = ..., descriptorCount: int = ...) -> None: ...

class VkDescriptorSetAllocateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorPool: int
    descriptorSetCount: int
    pSetLayouts: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorPool: VkDescriptorPool | int = ...,
        descriptorSetCount: int = ...,
        pSetLayouts: Sequence[VkDescriptorSetLayout | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDescriptorSetAndBindingMappingEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorSet: int
    firstBinding: int
    bindingCount: int
    resourceMask: VkSpirvResourceTypeFlagsEXT
    source: VkDescriptorMappingSourceEXT
    sourceData: VkDescriptorMappingSourceDataEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorSet: int = ...,
        firstBinding: int = ...,
        bindingCount: int = ...,
        resourceMask: VkSpirvResourceTypeFlagsEXT = ...,
        source: VkDescriptorMappingSourceEXT = ...,
        sourceData: VkDescriptorMappingSourceDataEXT = ...,
    ) -> None: ...

class VkDescriptorSetBindingReferenceVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorSetLayout: int
    binding: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorSetLayout: VkDescriptorSetLayout | int = ...,
        binding: int = ...,
    ) -> None: ...

class VkDescriptorSetLayoutBinding(ctypes.Structure):
    binding: int
    descriptorType: VkDescriptorType
    descriptorCount: int
    stageFlags: VkShaderStageFlags
    pImmutableSamplers: Any
    def __init__(
        self,
        binding: int = ...,
        descriptorType: VkDescriptorType = ...,
        descriptorCount: int = ...,
        stageFlags: VkShaderStageFlags = ...,
        pImmutableSamplers: Sequence[VkSampler | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDescriptorSetLayoutBindingFlagsCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    bindingCount: int
    pBindingFlags: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        bindingCount: int = ...,
        pBindingFlags: Sequence[VkDescriptorBindingFlags] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDescriptorSetLayoutCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDescriptorSetLayoutCreateFlags
    bindingCount: int
    pBindings: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDescriptorSetLayoutCreateFlags = ...,
        bindingCount: int = ...,
        pBindings: Sequence[VkDescriptorSetLayoutBinding] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDescriptorSetLayoutHostMappingInfoVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorOffset: int
    descriptorSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorOffset: int = ...,
        descriptorSize: int = ...,
    ) -> None: ...

class VkDescriptorSetLayoutSupport(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supported: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supported: int = ...,
    ) -> None: ...

class VkDescriptorSetVariableDescriptorCountAllocateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorSetCount: int
    pDescriptorCounts: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorSetCount: int = ...,
        pDescriptorCounts: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDescriptorSetVariableDescriptorCountLayoutSupport(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxVariableDescriptorCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxVariableDescriptorCount: int = ...,
    ) -> None: ...

class VkDescriptorUpdateTemplateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDescriptorUpdateTemplateCreateFlags
    descriptorUpdateEntryCount: int
    pDescriptorUpdateEntries: Any
    templateType: VkDescriptorUpdateTemplateType
    descriptorSetLayout: int
    pipelineBindPoint: VkPipelineBindPoint
    pipelineLayout: int
    set: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDescriptorUpdateTemplateCreateFlags = ...,
        descriptorUpdateEntryCount: int = ...,
        pDescriptorUpdateEntries: Sequence[VkDescriptorUpdateTemplateEntry] | Buffer | ctypes.Array[Any] | int | None = ...,
        templateType: VkDescriptorUpdateTemplateType = ...,
        descriptorSetLayout: VkDescriptorSetLayout | int = ...,
        pipelineBindPoint: VkPipelineBindPoint = ...,
        pipelineLayout: VkPipelineLayout | int = ...,
        set: int = ...,
    ) -> None: ...

class VkDescriptorUpdateTemplateEntry(ctypes.Structure):
    dstBinding: int
    dstArrayElement: int
    descriptorCount: int
    descriptorType: VkDescriptorType
    offset: int
    stride: int
    def __init__(
        self,
        dstBinding: int = ...,
        dstArrayElement: int = ...,
        descriptorCount: int = ...,
        descriptorType: VkDescriptorType = ...,
        offset: int = ...,
        stride: int = ...,
    ) -> None: ...

class VkDeviceAddressBindingCallbackDataEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDeviceAddressBindingFlagsEXT
    baseAddress: int
    size: int
    bindingType: VkDeviceAddressBindingTypeEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDeviceAddressBindingFlagsEXT = ...,
        baseAddress: int = ...,
        size: int = ...,
        bindingType: VkDeviceAddressBindingTypeEXT = ...,
    ) -> None: ...

class VkDeviceAddressRangeKHR(ctypes.Structure):
    address: int
    size: int
    def __init__(self, address: int = ..., size: int = ...) -> None: ...

class VkDeviceBufferMemoryRequirements(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pCreateInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pCreateInfo: VkBufferCreateInfo | Sequence[VkBufferCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDeviceCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDeviceCreateFlags
    queueCreateInfoCount: int
    pQueueCreateInfos: Any
    enabledLayerCount: int
    ppEnabledLayerNames: Any
    enabledExtensionCount: int
    ppEnabledExtensionNames: Any
    pEnabledFeatures: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDeviceCreateFlags = ...,
        queueCreateInfoCount: int = ...,
        pQueueCreateInfos: Sequence[VkDeviceQueueCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        enabledLayerCount: int = ...,
        ppEnabledLayerNames: Sequence[str | bytes] | int | None = ...,
        enabledExtensionCount: int = ...,
        ppEnabledExtensionNames: Sequence[str | bytes] | int | None = ...,
        pEnabledFeatures: VkPhysicalDeviceFeatures | Sequence[VkPhysicalDeviceFeatures] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDeviceDeviceMemoryReportCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDeviceMemoryReportFlagsEXT
    pfnUserCallback: Any
    pUserData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDeviceMemoryReportFlagsEXT = ...,
        pfnUserCallback: Any = ...,
        pUserData: Any = ...,
    ) -> None: ...

class VkDeviceDiagnosticsConfigCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDeviceDiagnosticsConfigFlagsNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDeviceDiagnosticsConfigFlagsNV = ...,
    ) -> None: ...

class VkDeviceEventInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceEvent: VkDeviceEventTypeEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceEvent: VkDeviceEventTypeEXT = ...,
    ) -> None: ...

class VkDeviceFaultAddressInfoKHR(ctypes.Structure):
    addressType: VkDeviceFaultAddressTypeKHR
    reportedAddress: int
    addressPrecision: int
    def __init__(
        self,
        addressType: VkDeviceFaultAddressTypeKHR = ...,
        reportedAddress: int = ...,
        addressPrecision: int = ...,
    ) -> None: ...

class VkDeviceFaultCountsEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    addressInfoCount: int
    vendorInfoCount: int
    vendorBinarySize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        addressInfoCount: int = ...,
        vendorInfoCount: int = ...,
        vendorBinarySize: int = ...,
    ) -> None: ...

class VkDeviceFaultDebugInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vendorBinarySize: int
    pVendorBinaryData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vendorBinarySize: int = ...,
        pVendorBinaryData: Any = ...,
    ) -> None: ...

class VkDeviceFaultInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    description: bytes
    pAddressInfos: Any
    pVendorInfos: Any
    pVendorBinaryData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        description: bytes | str = ...,
        pAddressInfos: VkDeviceFaultAddressInfoKHR | Sequence[VkDeviceFaultAddressInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pVendorInfos: VkDeviceFaultVendorInfoKHR | Sequence[VkDeviceFaultVendorInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pVendorBinaryData: Any = ...,
    ) -> None: ...

class VkDeviceFaultInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDeviceFaultFlagsKHR
    groupId: int
    description: bytes
    faultAddressInfo: VkDeviceFaultAddressInfoKHR
    instructionAddressInfo: VkDeviceFaultAddressInfoKHR
    vendorInfo: VkDeviceFaultVendorInfoKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDeviceFaultFlagsKHR = ...,
        groupId: int = ...,
        description: bytes | str = ...,
        faultAddressInfo: VkDeviceFaultAddressInfoKHR = ...,
        instructionAddressInfo: VkDeviceFaultAddressInfoKHR = ...,
        vendorInfo: VkDeviceFaultVendorInfoKHR = ...,
    ) -> None: ...

class VkDeviceFaultShaderAbortMessageInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    messageDataSize: int
    pMessageData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        messageDataSize: int = ...,
        pMessageData: Any = ...,
    ) -> None: ...

class VkDeviceFaultVendorBinaryHeaderVersionOneKHR(ctypes.Structure):
    headerSize: int
    headerVersion: VkDeviceFaultVendorBinaryHeaderVersionKHR
    vendorID: int
    deviceID: int
    driverVersion: int
    pipelineCacheUUID: ctypes.Array[Any]
    applicationNameOffset: int
    applicationVersion: int
    engineNameOffset: int
    engineVersion: int
    apiVersion: int
    def __init__(
        self,
        headerSize: int = ...,
        headerVersion: VkDeviceFaultVendorBinaryHeaderVersionKHR = ...,
        vendorID: int = ...,
        deviceID: int = ...,
        driverVersion: int = ...,
        pipelineCacheUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        applicationNameOffset: int = ...,
        applicationVersion: int = ...,
        engineNameOffset: int = ...,
        engineVersion: int = ...,
        apiVersion: int = ...,
    ) -> None: ...

class VkDeviceFaultVendorInfoKHR(ctypes.Structure):
    description: bytes
    vendorFaultCode: int
    vendorFaultData: int
    def __init__(
        self,
        description: bytes | str = ...,
        vendorFaultCode: int = ...,
        vendorFaultData: int = ...,
    ) -> None: ...

class VkDeviceGroupBindSparseInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    resourceDeviceIndex: int
    memoryDeviceIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        resourceDeviceIndex: int = ...,
        memoryDeviceIndex: int = ...,
    ) -> None: ...

class VkDeviceGroupCommandBufferBeginInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceMask: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceMask: int = ...,
    ) -> None: ...

class VkDeviceGroupDeviceCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    physicalDeviceCount: int
    pPhysicalDevices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        physicalDeviceCount: int = ...,
        pPhysicalDevices: Sequence[VkPhysicalDevice | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDeviceGroupPresentCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentMask: ctypes.Array[Any]
    modes: VkDeviceGroupPresentModeFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentMask: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        modes: VkDeviceGroupPresentModeFlagsKHR = ...,
    ) -> None: ...

class VkDeviceGroupPresentInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainCount: int
    pDeviceMasks: Any
    mode: VkDeviceGroupPresentModeFlagBitsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainCount: int = ...,
        pDeviceMasks: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        mode: VkDeviceGroupPresentModeFlagBitsKHR = ...,
    ) -> None: ...

class VkDeviceGroupRenderPassBeginInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceMask: int
    deviceRenderAreaCount: int
    pDeviceRenderAreas: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceMask: int = ...,
        deviceRenderAreaCount: int = ...,
        pDeviceRenderAreas: Sequence[VkRect2D] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDeviceGroupSubmitInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    waitSemaphoreCount: int
    pWaitSemaphoreDeviceIndices: Any
    commandBufferCount: int
    pCommandBufferDeviceMasks: Any
    signalSemaphoreCount: int
    pSignalSemaphoreDeviceIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        waitSemaphoreCount: int = ...,
        pWaitSemaphoreDeviceIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        commandBufferCount: int = ...,
        pCommandBufferDeviceMasks: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        signalSemaphoreCount: int = ...,
        pSignalSemaphoreDeviceIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDeviceGroupSwapchainCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    modes: VkDeviceGroupPresentModeFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        modes: VkDeviceGroupPresentModeFlagsKHR = ...,
    ) -> None: ...

class VkDeviceImageMemoryRequirements(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pCreateInfo: Any
    planeAspect: VkImageAspectFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pCreateInfo: VkImageCreateInfo | Sequence[VkImageCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        planeAspect: VkImageAspectFlagBits = ...,
    ) -> None: ...

class VkDeviceImageSubresourceInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pCreateInfo: Any
    pSubresource: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pCreateInfo: VkImageCreateInfo | Sequence[VkImageCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSubresource: VkImageSubresource2 | Sequence[VkImageSubresource2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDeviceMemoryCopyKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcRange: VkDeviceAddressRangeKHR
    srcFlags: VkAddressCommandFlagsKHR
    dstRange: VkDeviceAddressRangeKHR
    dstFlags: VkAddressCommandFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcRange: VkDeviceAddressRangeKHR = ...,
        srcFlags: VkAddressCommandFlagsKHR = ...,
        dstRange: VkDeviceAddressRangeKHR = ...,
        dstFlags: VkAddressCommandFlagsKHR = ...,
    ) -> None: ...

class VkDeviceMemoryImageCopyKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    addressRange: VkDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    addressRowLength: int
    addressImageHeight: int
    imageSubresource: VkImageSubresourceLayers
    imageLayout: VkImageLayout
    imageOffset: VkOffset3D
    imageExtent: VkExtent3D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        addressRange: VkDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
        addressRowLength: int = ...,
        addressImageHeight: int = ...,
        imageSubresource: VkImageSubresourceLayers = ...,
        imageLayout: VkImageLayout = ...,
        imageOffset: VkOffset3D = ...,
        imageExtent: VkExtent3D = ...,
    ) -> None: ...

class VkDeviceMemoryOpaqueCaptureAddressInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
    ) -> None: ...

class VkDeviceMemoryOverallocationCreateInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    overallocationBehavior: VkMemoryOverallocationBehaviorAMD
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        overallocationBehavior: VkMemoryOverallocationBehaviorAMD = ...,
    ) -> None: ...

class VkDeviceMemoryReportCallbackDataEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDeviceMemoryReportFlagsEXT
    type: VkDeviceMemoryReportEventTypeEXT
    memoryObjectId: int
    size: int
    objectType: VkObjectType
    objectHandle: int
    heapIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDeviceMemoryReportFlagsEXT = ...,
        type: VkDeviceMemoryReportEventTypeEXT = ...,
        memoryObjectId: int = ...,
        size: int = ...,
        objectType: VkObjectType = ...,
        objectHandle: int = ...,
        heapIndex: int = ...,
    ) -> None: ...

class VkDeviceOrHostAddressConstAMDX(ctypes.Union):
    deviceAddress: int
    hostAddress: Any
    def __init__(self, deviceAddress: int = ..., hostAddress: Any = ...) -> None: ...

class VkDeviceOrHostAddressConstKHR(ctypes.Union):
    deviceAddress: int
    hostAddress: Any
    def __init__(self, deviceAddress: int = ..., hostAddress: Any = ...) -> None: ...

class VkDeviceOrHostAddressKHR(ctypes.Union):
    deviceAddress: int
    hostAddress: Any
    def __init__(self, deviceAddress: int = ..., hostAddress: Any = ...) -> None: ...

class VkDevicePipelineBinaryInternalCacheControlKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    disableInternalCache: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        disableInternalCache: int = ...,
    ) -> None: ...

class VkDevicePrivateDataCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    privateDataSlotRequestCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        privateDataSlotRequestCount: int = ...,
    ) -> None: ...

class VkDeviceQueueCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDeviceQueueCreateFlags
    queueFamilyIndex: int
    queueCount: int
    pQueuePriorities: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDeviceQueueCreateFlags = ...,
        queueFamilyIndex: int = ...,
        queueCount: int = ...,
        pQueuePriorities: Sequence[float] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDeviceQueueGlobalPriorityCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    globalPriority: VkQueueGlobalPriority
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        globalPriority: VkQueueGlobalPriority = ...,
    ) -> None: ...

class VkDeviceQueueInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDeviceQueueCreateFlags
    queueFamilyIndex: int
    queueIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDeviceQueueCreateFlags = ...,
        queueFamilyIndex: int = ...,
        queueIndex: int = ...,
    ) -> None: ...

class VkDeviceQueueShaderCoreControlCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderCoreCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderCoreCount: int = ...,
    ) -> None: ...

class VkDeviceTensorMemoryRequirementsARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pCreateInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pCreateInfo: VkTensorCreateInfoARM | Sequence[VkTensorCreateInfoARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDirectDriverLoadingInfoLUNARG(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDirectDriverLoadingFlagsLUNARG
    pfnGetInstanceProcAddr: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDirectDriverLoadingFlagsLUNARG = ...,
        pfnGetInstanceProcAddr: Any = ...,
    ) -> None: ...

class VkDirectDriverLoadingListLUNARG(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mode: VkDirectDriverLoadingModeLUNARG
    driverCount: int
    pDrivers: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mode: VkDirectDriverLoadingModeLUNARG = ...,
        driverCount: int = ...,
        pDrivers: Sequence[VkDirectDriverLoadingInfoLUNARG] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDirectFBSurfaceCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDirectFBSurfaceCreateFlagsEXT
    dfb: Any
    surface: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDirectFBSurfaceCreateFlagsEXT = ...,
        dfb: Any = ...,
        surface: Any = ...,
    ) -> None: ...

class VkDispatchGraphCountInfoAMDX(ctypes.Structure):
    count: int
    infos: VkDeviceOrHostAddressConstAMDX
    stride: int
    def __init__(
        self,
        count: int = ...,
        infos: VkDeviceOrHostAddressConstAMDX = ...,
        stride: int = ...,
    ) -> None: ...

class VkDispatchGraphInfoAMDX(ctypes.Structure):
    nodeIndex: int
    payloadCount: int
    payloads: VkDeviceOrHostAddressConstAMDX
    payloadStride: int
    def __init__(
        self,
        nodeIndex: int = ...,
        payloadCount: int = ...,
        payloads: VkDeviceOrHostAddressConstAMDX = ...,
        payloadStride: int = ...,
    ) -> None: ...

class VkDispatchIndirect2InfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    addressRange: VkDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        addressRange: VkDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
    ) -> None: ...

class VkDispatchIndirectCommand(ctypes.Structure):
    x: int
    y: int
    z: int
    def __init__(self, x: int = ..., y: int = ..., z: int = ...) -> None: ...

class VkDispatchParametersARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    workGroupBatchSize: int
    maxQueuedWorkGroupBatches: int
    maxWarpsPerShaderCore: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        workGroupBatchSize: int = ...,
        maxQueuedWorkGroupBatches: int = ...,
        maxWarpsPerShaderCore: int = ...,
    ) -> None: ...

class VkDispatchTileInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkDisplayEventInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    displayEvent: VkDisplayEventTypeEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        displayEvent: VkDisplayEventTypeEXT = ...,
    ) -> None: ...

class VkDisplayModeCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDisplayModeCreateFlagsKHR
    parameters: VkDisplayModeParametersKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDisplayModeCreateFlagsKHR = ...,
        parameters: VkDisplayModeParametersKHR = ...,
    ) -> None: ...

class VkDisplayModeParametersKHR(ctypes.Structure):
    visibleRegion: VkExtent2D
    refreshRate: int
    def __init__(self, visibleRegion: VkExtent2D = ..., refreshRate: int = ...) -> None: ...

class VkDisplayModeProperties2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    displayModeProperties: VkDisplayModePropertiesKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        displayModeProperties: VkDisplayModePropertiesKHR = ...,
    ) -> None: ...

class VkDisplayModePropertiesKHR(ctypes.Structure):
    displayMode: int
    parameters: VkDisplayModeParametersKHR
    def __init__(
        self,
        displayMode: VkDisplayModeKHR | int = ...,
        parameters: VkDisplayModeParametersKHR = ...,
    ) -> None: ...

class VkDisplayModeStereoPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hdmi3DSupported: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hdmi3DSupported: int = ...,
    ) -> None: ...

class VkDisplayNativeHdrSurfaceCapabilitiesAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    localDimmingSupport: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        localDimmingSupport: int = ...,
    ) -> None: ...

class VkDisplayPlaneCapabilities2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    capabilities: VkDisplayPlaneCapabilitiesKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        capabilities: VkDisplayPlaneCapabilitiesKHR = ...,
    ) -> None: ...

class VkDisplayPlaneCapabilitiesKHR(ctypes.Structure):
    supportedAlpha: VkDisplayPlaneAlphaFlagsKHR
    minSrcPosition: VkOffset2D
    maxSrcPosition: VkOffset2D
    minSrcExtent: VkExtent2D
    maxSrcExtent: VkExtent2D
    minDstPosition: VkOffset2D
    maxDstPosition: VkOffset2D
    minDstExtent: VkExtent2D
    maxDstExtent: VkExtent2D
    def __init__(
        self,
        supportedAlpha: VkDisplayPlaneAlphaFlagsKHR = ...,
        minSrcPosition: VkOffset2D = ...,
        maxSrcPosition: VkOffset2D = ...,
        minSrcExtent: VkExtent2D = ...,
        maxSrcExtent: VkExtent2D = ...,
        minDstPosition: VkOffset2D = ...,
        maxDstPosition: VkOffset2D = ...,
        minDstExtent: VkExtent2D = ...,
        maxDstExtent: VkExtent2D = ...,
    ) -> None: ...

class VkDisplayPlaneInfo2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mode: int
    planeIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mode: VkDisplayModeKHR | int = ...,
        planeIndex: int = ...,
    ) -> None: ...

class VkDisplayPlaneProperties2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    displayPlaneProperties: VkDisplayPlanePropertiesKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        displayPlaneProperties: VkDisplayPlanePropertiesKHR = ...,
    ) -> None: ...

class VkDisplayPlanePropertiesKHR(ctypes.Structure):
    currentDisplay: int
    currentStackIndex: int
    def __init__(
        self,
        currentDisplay: VkDisplayKHR | int = ...,
        currentStackIndex: int = ...,
    ) -> None: ...

class VkDisplayPowerInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    powerState: VkDisplayPowerStateEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        powerState: VkDisplayPowerStateEXT = ...,
    ) -> None: ...

class VkDisplayPresentInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcRect: VkRect2D
    dstRect: VkRect2D
    persistent: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcRect: VkRect2D = ...,
        dstRect: VkRect2D = ...,
        persistent: int = ...,
    ) -> None: ...

class VkDisplayProperties2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    displayProperties: VkDisplayPropertiesKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        displayProperties: VkDisplayPropertiesKHR = ...,
    ) -> None: ...

class VkDisplayPropertiesKHR(ctypes.Structure):
    display: int
    displayName: Any
    physicalDimensions: VkExtent2D
    physicalResolution: VkExtent2D
    supportedTransforms: VkSurfaceTransformFlagsKHR
    planeReorderPossible: int
    persistentContent: int
    def __init__(
        self,
        display: VkDisplayKHR | int = ...,
        displayName: str | bytes | int | None = ...,
        physicalDimensions: VkExtent2D = ...,
        physicalResolution: VkExtent2D = ...,
        supportedTransforms: VkSurfaceTransformFlagsKHR = ...,
        planeReorderPossible: int = ...,
        persistentContent: int = ...,
    ) -> None: ...

class VkDisplaySurfaceCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkDisplaySurfaceCreateFlagsKHR
    displayMode: int
    planeIndex: int
    planeStackIndex: int
    transform: VkSurfaceTransformFlagBitsKHR
    globalAlpha: float
    alphaMode: VkDisplayPlaneAlphaFlagBitsKHR
    imageExtent: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkDisplaySurfaceCreateFlagsKHR = ...,
        displayMode: VkDisplayModeKHR | int = ...,
        planeIndex: int = ...,
        planeStackIndex: int = ...,
        transform: VkSurfaceTransformFlagBitsKHR = ...,
        globalAlpha: float = ...,
        alphaMode: VkDisplayPlaneAlphaFlagBitsKHR = ...,
        imageExtent: VkExtent2D = ...,
    ) -> None: ...

class VkDisplaySurfaceStereoCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stereoType: VkDisplaySurfaceStereoTypeNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stereoType: VkDisplaySurfaceStereoTypeNV = ...,
    ) -> None: ...

class VkDrawIndexedIndirectCommand(ctypes.Structure):
    indexCount: int
    instanceCount: int
    firstIndex: int
    vertexOffset: int
    firstInstance: int
    def __init__(
        self,
        indexCount: int = ...,
        instanceCount: int = ...,
        firstIndex: int = ...,
        vertexOffset: int = ...,
        firstInstance: int = ...,
    ) -> None: ...

class VkDrawIndirect2InfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    addressRange: VkStridedDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    drawCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        addressRange: VkStridedDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
        drawCount: int = ...,
    ) -> None: ...

class VkDrawIndirectCommand(ctypes.Structure):
    vertexCount: int
    instanceCount: int
    firstVertex: int
    firstInstance: int
    def __init__(
        self,
        vertexCount: int = ...,
        instanceCount: int = ...,
        firstVertex: int = ...,
        firstInstance: int = ...,
    ) -> None: ...

class VkDrawIndirectCount2InfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    addressRange: VkStridedDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    countAddressRange: VkDeviceAddressRangeKHR
    countAddressFlags: VkAddressCommandFlagsKHR
    maxDrawCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        addressRange: VkStridedDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
        countAddressRange: VkDeviceAddressRangeKHR = ...,
        countAddressFlags: VkAddressCommandFlagsKHR = ...,
        maxDrawCount: int = ...,
    ) -> None: ...

class VkDrawIndirectCountIndirectCommandEXT(ctypes.Structure):
    bufferAddress: int
    stride: int
    commandCount: int
    def __init__(
        self,
        bufferAddress: int = ...,
        stride: int = ...,
        commandCount: int = ...,
    ) -> None: ...

class VkDrawMeshTasksIndirectCommandEXT(ctypes.Structure):
    groupCountX: int
    groupCountY: int
    groupCountZ: int
    def __init__(
        self,
        groupCountX: int = ...,
        groupCountY: int = ...,
        groupCountZ: int = ...,
    ) -> None: ...

class VkDrawMeshTasksIndirectCommandNV(ctypes.Structure):
    taskCount: int
    firstTask: int
    def __init__(self, taskCount: int = ..., firstTask: int = ...) -> None: ...

class VkDrmFormatModifierProperties2EXT(ctypes.Structure):
    drmFormatModifier: int
    drmFormatModifierPlaneCount: int
    drmFormatModifierTilingFeatures: VkFormatFeatureFlags2
    def __init__(
        self,
        drmFormatModifier: int = ...,
        drmFormatModifierPlaneCount: int = ...,
        drmFormatModifierTilingFeatures: VkFormatFeatureFlags2 = ...,
    ) -> None: ...

class VkDrmFormatModifierPropertiesEXT(ctypes.Structure):
    drmFormatModifier: int
    drmFormatModifierPlaneCount: int
    drmFormatModifierTilingFeatures: VkFormatFeatureFlags
    def __init__(
        self,
        drmFormatModifier: int = ...,
        drmFormatModifierPlaneCount: int = ...,
        drmFormatModifierTilingFeatures: VkFormatFeatureFlags = ...,
    ) -> None: ...

class VkDrmFormatModifierPropertiesList2EXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    drmFormatModifierCount: int
    pDrmFormatModifierProperties: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        drmFormatModifierCount: int = ...,
        pDrmFormatModifierProperties: Sequence[VkDrmFormatModifierProperties2EXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkDrmFormatModifierPropertiesListEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    drmFormatModifierCount: int
    pDrmFormatModifierProperties: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        drmFormatModifierCount: int = ...,
        pDrmFormatModifierProperties: Sequence[VkDrmFormatModifierPropertiesEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkEventCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkEventCreateFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkEventCreateFlags = ...,
    ) -> None: ...

class VkExecutionGraphPipelineCreateInfoAMDX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCreateFlags
    stageCount: int
    pStages: Any
    pLibraryInfo: Any
    layout: int
    basePipelineHandle: int
    basePipelineIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCreateFlags = ...,
        stageCount: int = ...,
        pStages: Sequence[VkPipelineShaderStageCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLibraryInfo: VkPipelineLibraryCreateInfoKHR | Sequence[VkPipelineLibraryCreateInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        layout: VkPipelineLayout | int = ...,
        basePipelineHandle: VkPipeline | int = ...,
        basePipelineIndex: int = ...,
    ) -> None: ...

class VkExecutionGraphPipelineScratchSizeAMDX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minSize: int
    maxSize: int
    sizeGranularity: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minSize: int = ...,
        maxSize: int = ...,
        sizeGranularity: int = ...,
    ) -> None: ...

class VkExportFenceCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleTypes: VkExternalFenceHandleTypeFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleTypes: VkExternalFenceHandleTypeFlags = ...,
    ) -> None: ...

class VkExportFenceWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pAttributes: Any
    dwAccess: int
    name: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pAttributes: Any = ...,
        dwAccess: int = ...,
        name: str | Sequence[str] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkExportMemoryAllocateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleTypes: VkExternalMemoryHandleTypeFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleTypes: VkExternalMemoryHandleTypeFlags = ...,
    ) -> None: ...

class VkExportMemoryAllocateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleTypes: VkExternalMemoryHandleTypeFlagsNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleTypes: VkExternalMemoryHandleTypeFlagsNV = ...,
    ) -> None: ...

class VkExportMemoryWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pAttributes: Any
    dwAccess: int
    name: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pAttributes: Any = ...,
        dwAccess: int = ...,
        name: str | Sequence[str] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkExportMemoryWin32HandleInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pAttributes: Any
    dwAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pAttributes: Any = ...,
        dwAccess: int = ...,
    ) -> None: ...

class VkExportMetalBufferInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    mtlBuffer: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
        mtlBuffer: int | None = ...,
    ) -> None: ...

class VkExportMetalCommandQueueInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queue: int
    mtlCommandQueue: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queue: VkQueue | int = ...,
        mtlCommandQueue: int | None = ...,
    ) -> None: ...

class VkExportMetalDeviceInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mtlDevice: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mtlDevice: int | None = ...,
    ) -> None: ...

class VkExportMetalIOSurfaceInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    ioSurface: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
        ioSurface: int | None = ...,
    ) -> None: ...

class VkExportMetalObjectCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    exportObjectType: VkExportMetalObjectTypeFlagBitsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        exportObjectType: VkExportMetalObjectTypeFlagBitsEXT = ...,
    ) -> None: ...

class VkExportMetalObjectsInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkExportMetalSharedEventInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    event: int
    mtlSharedEvent: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        event: VkEvent | int = ...,
        mtlSharedEvent: int | None = ...,
    ) -> None: ...

class VkExportMetalTextureInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    imageView: int
    bufferView: int
    plane: VkImageAspectFlagBits
    mtlTexture: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
        imageView: VkImageView | int = ...,
        bufferView: VkBufferView | int = ...,
        plane: VkImageAspectFlagBits = ...,
        mtlTexture: int | None = ...,
    ) -> None: ...

class VkExportSemaphoreCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleTypes: VkExternalSemaphoreHandleTypeFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleTypes: VkExternalSemaphoreHandleTypeFlags = ...,
    ) -> None: ...

class VkExportSemaphoreWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pAttributes: Any
    dwAccess: int
    name: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pAttributes: Any = ...,
        dwAccess: int = ...,
        name: str | Sequence[str] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkExtensionProperties(ctypes.Structure):
    extensionName: bytes
    specVersion: int
    def __init__(self, extensionName: bytes | str = ..., specVersion: int = ...) -> None: ...

class VkExtent2D(ctypes.Structure):
    width: int
    height: int
    def __init__(self, width: int = ..., height: int = ...) -> None: ...

class VkExtent3D(ctypes.Structure):
    width: int
    height: int
    depth: int
    def __init__(self, width: int = ..., height: int = ..., depth: int = ...) -> None: ...

class VkExternalBufferProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalMemoryProperties: VkExternalMemoryProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalMemoryProperties: VkExternalMemoryProperties = ...,
    ) -> None: ...

class VkExternalComputeQueueCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    preferredQueue: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        preferredQueue: VkQueue | int = ...,
    ) -> None: ...

class VkExternalComputeQueueDataParamsNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceIndex: int = ...,
    ) -> None: ...

class VkExternalComputeQueueDeviceCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    reservedExternalQueues: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        reservedExternalQueues: int = ...,
    ) -> None: ...

class VkExternalFenceProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    exportFromImportedHandleTypes: VkExternalFenceHandleTypeFlags
    compatibleHandleTypes: VkExternalFenceHandleTypeFlags
    externalFenceFeatures: VkExternalFenceFeatureFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        exportFromImportedHandleTypes: VkExternalFenceHandleTypeFlags = ...,
        compatibleHandleTypes: VkExternalFenceHandleTypeFlags = ...,
        externalFenceFeatures: VkExternalFenceFeatureFlags = ...,
    ) -> None: ...

class VkExternalFormatANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalFormat: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalFormat: int = ...,
    ) -> None: ...

class VkExternalFormatOHOS(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalFormat: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalFormat: int = ...,
    ) -> None: ...

class VkExternalFormatQNX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalFormat: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalFormat: int = ...,
    ) -> None: ...

class VkExternalImageFormatProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalMemoryProperties: VkExternalMemoryProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalMemoryProperties: VkExternalMemoryProperties = ...,
    ) -> None: ...

class VkExternalImageFormatPropertiesNV(ctypes.Structure):
    imageFormatProperties: VkImageFormatProperties
    externalMemoryFeatures: VkExternalMemoryFeatureFlagsNV
    exportFromImportedHandleTypes: VkExternalMemoryHandleTypeFlagsNV
    compatibleHandleTypes: VkExternalMemoryHandleTypeFlagsNV
    def __init__(
        self,
        imageFormatProperties: VkImageFormatProperties = ...,
        externalMemoryFeatures: VkExternalMemoryFeatureFlagsNV = ...,
        exportFromImportedHandleTypes: VkExternalMemoryHandleTypeFlagsNV = ...,
        compatibleHandleTypes: VkExternalMemoryHandleTypeFlagsNV = ...,
    ) -> None: ...

class VkExternalMemoryAcquireUnmodifiedEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    acquireUnmodifiedMemory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        acquireUnmodifiedMemory: int = ...,
    ) -> None: ...

class VkExternalMemoryBufferCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleTypes: VkExternalMemoryHandleTypeFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleTypes: VkExternalMemoryHandleTypeFlags = ...,
    ) -> None: ...

class VkExternalMemoryImageCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleTypes: VkExternalMemoryHandleTypeFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleTypes: VkExternalMemoryHandleTypeFlags = ...,
    ) -> None: ...

class VkExternalMemoryImageCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleTypes: VkExternalMemoryHandleTypeFlagsNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleTypes: VkExternalMemoryHandleTypeFlagsNV = ...,
    ) -> None: ...

class VkExternalMemoryProperties(ctypes.Structure):
    externalMemoryFeatures: VkExternalMemoryFeatureFlags
    exportFromImportedHandleTypes: VkExternalMemoryHandleTypeFlags
    compatibleHandleTypes: VkExternalMemoryHandleTypeFlags
    def __init__(
        self,
        externalMemoryFeatures: VkExternalMemoryFeatureFlags = ...,
        exportFromImportedHandleTypes: VkExternalMemoryHandleTypeFlags = ...,
        compatibleHandleTypes: VkExternalMemoryHandleTypeFlags = ...,
    ) -> None: ...

class VkExternalMemoryTensorCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleTypes: VkExternalMemoryHandleTypeFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleTypes: VkExternalMemoryHandleTypeFlags = ...,
    ) -> None: ...

class VkExternalSemaphoreProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    exportFromImportedHandleTypes: VkExternalSemaphoreHandleTypeFlags
    compatibleHandleTypes: VkExternalSemaphoreHandleTypeFlags
    externalSemaphoreFeatures: VkExternalSemaphoreFeatureFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        exportFromImportedHandleTypes: VkExternalSemaphoreHandleTypeFlags = ...,
        compatibleHandleTypes: VkExternalSemaphoreHandleTypeFlags = ...,
        externalSemaphoreFeatures: VkExternalSemaphoreFeatureFlags = ...,
    ) -> None: ...

class VkExternalTensorPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalMemoryProperties: VkExternalMemoryProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalMemoryProperties: VkExternalMemoryProperties = ...,
    ) -> None: ...

class VkFenceCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkFenceCreateFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkFenceCreateFlags = ...,
    ) -> None: ...

class VkFenceGetFdInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fence: int
    handleType: VkExternalFenceHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fence: VkFence | int = ...,
        handleType: VkExternalFenceHandleTypeFlagBits = ...,
    ) -> None: ...

class VkFenceGetWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fence: int
    handleType: VkExternalFenceHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fence: VkFence | int = ...,
        handleType: VkExternalFenceHandleTypeFlagBits = ...,
    ) -> None: ...

class VkFilterCubicImageViewImageFormatPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    filterCubic: int
    filterCubicMinmax: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        filterCubic: int = ...,
        filterCubicMinmax: int = ...,
    ) -> None: ...

class VkFormatProperties(ctypes.Structure):
    linearTilingFeatures: VkFormatFeatureFlags
    optimalTilingFeatures: VkFormatFeatureFlags
    bufferFeatures: VkFormatFeatureFlags
    def __init__(
        self,
        linearTilingFeatures: VkFormatFeatureFlags = ...,
        optimalTilingFeatures: VkFormatFeatureFlags = ...,
        bufferFeatures: VkFormatFeatureFlags = ...,
    ) -> None: ...

class VkFormatProperties2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    formatProperties: VkFormatProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        formatProperties: VkFormatProperties = ...,
    ) -> None: ...

class VkFormatProperties3(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    linearTilingFeatures: VkFormatFeatureFlags2
    optimalTilingFeatures: VkFormatFeatureFlags2
    bufferFeatures: VkFormatFeatureFlags2
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        linearTilingFeatures: VkFormatFeatureFlags2 = ...,
        optimalTilingFeatures: VkFormatFeatureFlags2 = ...,
        bufferFeatures: VkFormatFeatureFlags2 = ...,
    ) -> None: ...

class VkFormatProperties4KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    linearTilingFeatures: VkFormatFeatureFlags4KHR
    optimalTilingFeatures: VkFormatFeatureFlags4KHR
    bufferFeatures: VkFormatFeatureFlags4KHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        linearTilingFeatures: VkFormatFeatureFlags4KHR = ...,
        optimalTilingFeatures: VkFormatFeatureFlags4KHR = ...,
        bufferFeatures: VkFormatFeatureFlags4KHR = ...,
    ) -> None: ...

class VkFragmentShadingRateAttachmentInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pFragmentShadingRateAttachment: Any
    shadingRateAttachmentTexelSize: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pFragmentShadingRateAttachment: VkAttachmentReference2 | Sequence[VkAttachmentReference2] | Buffer | ctypes.Array[Any] | int | None = ...,
        shadingRateAttachmentTexelSize: VkExtent2D = ...,
    ) -> None: ...

class VkFrameBoundaryEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkFrameBoundaryFlagsEXT
    frameID: int
    imageCount: int
    pImages: Any
    bufferCount: int
    pBuffers: Any
    tagName: int
    tagSize: int
    pTag: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkFrameBoundaryFlagsEXT = ...,
        frameID: int = ...,
        imageCount: int = ...,
        pImages: Sequence[VkImage | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        bufferCount: int = ...,
        pBuffers: Sequence[VkBuffer | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        tagName: int = ...,
        tagSize: int = ...,
        pTag: Any = ...,
    ) -> None: ...

class VkFrameBoundaryTensorsARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensorCount: int
    pTensors: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensorCount: int = ...,
        pTensors: Sequence[VkTensorARM | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkFramebufferAttachmentImageInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkImageCreateFlags
    usage: VkImageUsageFlags
    width: int
    height: int
    layerCount: int
    viewFormatCount: int
    pViewFormats: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkImageCreateFlags = ...,
        usage: VkImageUsageFlags = ...,
        width: int = ...,
        height: int = ...,
        layerCount: int = ...,
        viewFormatCount: int = ...,
        pViewFormats: Sequence[VkFormat] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkFramebufferAttachmentsCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    attachmentImageInfoCount: int
    pAttachmentImageInfos: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        attachmentImageInfoCount: int = ...,
        pAttachmentImageInfos: Sequence[VkFramebufferAttachmentImageInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkFramebufferCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkFramebufferCreateFlags
    renderPass: int
    attachmentCount: int
    pAttachments: Any
    width: int
    height: int
    layers: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkFramebufferCreateFlags = ...,
        renderPass: VkRenderPass | int = ...,
        attachmentCount: int = ...,
        pAttachments: Sequence[VkImageView | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        width: int = ...,
        height: int = ...,
        layers: int = ...,
    ) -> None: ...

class VkFramebufferMixedSamplesCombinationNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    coverageReductionMode: VkCoverageReductionModeNV
    rasterizationSamples: VkSampleCountFlagBits
    depthStencilSamples: VkSampleCountFlags
    colorSamples: VkSampleCountFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        coverageReductionMode: VkCoverageReductionModeNV = ...,
        rasterizationSamples: VkSampleCountFlagBits = ...,
        depthStencilSamples: VkSampleCountFlags = ...,
        colorSamples: VkSampleCountFlags = ...,
    ) -> None: ...

class VkGeneratedCommandsInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderStages: VkShaderStageFlags
    indirectExecutionSet: int
    indirectCommandsLayout: int
    indirectAddress: int
    indirectAddressSize: int
    preprocessAddress: int
    preprocessSize: int
    maxSequenceCount: int
    sequenceCountAddress: int
    maxDrawCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderStages: VkShaderStageFlags = ...,
        indirectExecutionSet: VkIndirectExecutionSetEXT | int = ...,
        indirectCommandsLayout: VkIndirectCommandsLayoutEXT | int = ...,
        indirectAddress: int = ...,
        indirectAddressSize: int = ...,
        preprocessAddress: int = ...,
        preprocessSize: int = ...,
        maxSequenceCount: int = ...,
        sequenceCountAddress: int = ...,
        maxDrawCount: int = ...,
    ) -> None: ...

class VkGeneratedCommandsInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineBindPoint: VkPipelineBindPoint
    pipeline: int
    indirectCommandsLayout: int
    streamCount: int
    pStreams: Any
    sequencesCount: int
    preprocessBuffer: int
    preprocessOffset: int
    preprocessSize: int
    sequencesCountBuffer: int
    sequencesCountOffset: int
    sequencesIndexBuffer: int
    sequencesIndexOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineBindPoint: VkPipelineBindPoint = ...,
        pipeline: VkPipeline | int = ...,
        indirectCommandsLayout: VkIndirectCommandsLayoutNV | int = ...,
        streamCount: int = ...,
        pStreams: Sequence[VkIndirectCommandsStreamNV] | Buffer | ctypes.Array[Any] | int | None = ...,
        sequencesCount: int = ...,
        preprocessBuffer: VkBuffer | int = ...,
        preprocessOffset: int = ...,
        preprocessSize: int = ...,
        sequencesCountBuffer: VkBuffer | int = ...,
        sequencesCountOffset: int = ...,
        sequencesIndexBuffer: VkBuffer | int = ...,
        sequencesIndexOffset: int = ...,
    ) -> None: ...

class VkGeneratedCommandsMemoryRequirementsInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    indirectExecutionSet: int
    indirectCommandsLayout: int
    maxSequenceCount: int
    maxDrawCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        indirectExecutionSet: VkIndirectExecutionSetEXT | int = ...,
        indirectCommandsLayout: VkIndirectCommandsLayoutEXT | int = ...,
        maxSequenceCount: int = ...,
        maxDrawCount: int = ...,
    ) -> None: ...

class VkGeneratedCommandsMemoryRequirementsInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineBindPoint: VkPipelineBindPoint
    pipeline: int
    indirectCommandsLayout: int
    maxSequencesCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineBindPoint: VkPipelineBindPoint = ...,
        pipeline: VkPipeline | int = ...,
        indirectCommandsLayout: VkIndirectCommandsLayoutNV | int = ...,
        maxSequencesCount: int = ...,
    ) -> None: ...

class VkGeneratedCommandsPipelineInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipeline: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipeline: VkPipeline | int = ...,
    ) -> None: ...

class VkGeneratedCommandsShaderInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderCount: int
    pShaders: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderCount: int = ...,
        pShaders: Sequence[VkShaderEXT | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkGeometryAABBNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    aabbData: int
    numAABBs: int
    stride: int
    offset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        aabbData: VkBuffer | int = ...,
        numAABBs: int = ...,
        stride: int = ...,
        offset: int = ...,
    ) -> None: ...

class VkGeometryDataNV(ctypes.Structure):
    triangles: VkGeometryTrianglesNV
    aabbs: VkGeometryAABBNV
    def __init__(
        self,
        triangles: VkGeometryTrianglesNV = ...,
        aabbs: VkGeometryAABBNV = ...,
    ) -> None: ...

class VkGeometryNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    geometryType: VkGeometryTypeKHR
    geometry: VkGeometryDataNV
    flags: VkGeometryFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        geometryType: VkGeometryTypeKHR = ...,
        geometry: VkGeometryDataNV = ...,
        flags: VkGeometryFlagsKHR = ...,
    ) -> None: ...

class VkGeometryTrianglesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexData: int
    vertexOffset: int
    vertexCount: int
    vertexStride: int
    vertexFormat: VkFormat
    indexData: int
    indexOffset: int
    indexCount: int
    indexType: VkIndexType
    transformData: int
    transformOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexData: VkBuffer | int = ...,
        vertexOffset: int = ...,
        vertexCount: int = ...,
        vertexStride: int = ...,
        vertexFormat: VkFormat = ...,
        indexData: VkBuffer | int = ...,
        indexOffset: int = ...,
        indexCount: int = ...,
        indexType: VkIndexType = ...,
        transformData: VkBuffer | int = ...,
        transformOffset: int = ...,
    ) -> None: ...

class VkGetLatencyMarkerInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    timingCount: int
    pTimings: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        timingCount: int = ...,
        pTimings: Sequence[VkLatencyTimingsFrameReportNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkGpaDeviceClockModeInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    clockMode: VkGpaDeviceClockModeAMD
    memoryClockRatioToPeak: float
    engineClockRatioToPeak: float
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        clockMode: VkGpaDeviceClockModeAMD = ...,
        memoryClockRatioToPeak: float = ...,
        engineClockRatioToPeak: float = ...,
    ) -> None: ...

class VkGpaDeviceGetClockInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryClockRatioToPeak: float
    engineClockRatioToPeak: float
    memoryClockFrequency: int
    engineClockFrequency: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryClockRatioToPeak: float = ...,
        engineClockRatioToPeak: float = ...,
        memoryClockFrequency: int = ...,
        engineClockFrequency: int = ...,
    ) -> None: ...

class VkGpaPerfBlockPropertiesAMD(ctypes.Structure):
    blockType: VkGpaPerfBlockAMD
    flags: VkGpaPerfBlockPropertiesFlagsAMD
    instanceCount: int
    maxEventID: int
    maxGlobalOnlyCounters: int
    maxGlobalSharedCounters: int
    maxStreamingCounters: int
    def __init__(
        self,
        blockType: VkGpaPerfBlockAMD = ...,
        flags: VkGpaPerfBlockPropertiesFlagsAMD = ...,
        instanceCount: int = ...,
        maxEventID: int = ...,
        maxGlobalOnlyCounters: int = ...,
        maxGlobalSharedCounters: int = ...,
        maxStreamingCounters: int = ...,
    ) -> None: ...

class VkGpaPerfCounterAMD(ctypes.Structure):
    blockType: VkGpaPerfBlockAMD
    blockInstance: int
    eventID: int
    def __init__(
        self,
        blockType: VkGpaPerfBlockAMD = ...,
        blockInstance: int = ...,
        eventID: int = ...,
    ) -> None: ...

class VkGpaSampleBeginInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sampleType: VkGpaSampleTypeAMD
    sampleInternalOperations: int
    cacheFlushOnCounterCollection: int
    sqShaderMaskEnable: int
    sqShaderMask: VkGpaSqShaderStageFlagsAMD
    perfCounterCount: int
    pPerfCounters: Any
    streamingPerfTraceSampleInterval: int
    perfCounterDeviceMemoryLimit: int
    sqThreadTraceEnable: int
    sqThreadTraceSuppressInstructionTokens: int
    sqThreadTraceDeviceMemoryLimit: int
    timingPreSample: VkPipelineStageFlags
    timingPostSample: VkPipelineStageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sampleType: VkGpaSampleTypeAMD = ...,
        sampleInternalOperations: int = ...,
        cacheFlushOnCounterCollection: int = ...,
        sqShaderMaskEnable: int = ...,
        sqShaderMask: VkGpaSqShaderStageFlagsAMD = ...,
        perfCounterCount: int = ...,
        pPerfCounters: Sequence[VkGpaPerfCounterAMD] | Buffer | ctypes.Array[Any] | int | None = ...,
        streamingPerfTraceSampleInterval: int = ...,
        perfCounterDeviceMemoryLimit: int = ...,
        sqThreadTraceEnable: int = ...,
        sqThreadTraceSuppressInstructionTokens: int = ...,
        sqThreadTraceDeviceMemoryLimit: int = ...,
        timingPreSample: VkPipelineStageFlags = ...,
        timingPostSample: VkPipelineStageFlags = ...,
    ) -> None: ...

class VkGpaSessionCreateInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    secondaryCopySource: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        secondaryCopySource: VkGpaSessionAMD | int = ...,
    ) -> None: ...

class VkGraphicsPipelineCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCreateFlags
    stageCount: int
    pStages: Any
    pVertexInputState: Any
    pInputAssemblyState: Any
    pTessellationState: Any
    pViewportState: Any
    pRasterizationState: Any
    pMultisampleState: Any
    pDepthStencilState: Any
    pColorBlendState: Any
    pDynamicState: Any
    layout: int
    renderPass: int
    subpass: int
    basePipelineHandle: int
    basePipelineIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCreateFlags = ...,
        stageCount: int = ...,
        pStages: Sequence[VkPipelineShaderStageCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pVertexInputState: VkPipelineVertexInputStateCreateInfo | Sequence[VkPipelineVertexInputStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pInputAssemblyState: VkPipelineInputAssemblyStateCreateInfo | Sequence[VkPipelineInputAssemblyStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTessellationState: VkPipelineTessellationStateCreateInfo | Sequence[VkPipelineTessellationStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pViewportState: VkPipelineViewportStateCreateInfo | Sequence[VkPipelineViewportStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pRasterizationState: VkPipelineRasterizationStateCreateInfo | Sequence[VkPipelineRasterizationStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pMultisampleState: VkPipelineMultisampleStateCreateInfo | Sequence[VkPipelineMultisampleStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDepthStencilState: VkPipelineDepthStencilStateCreateInfo | Sequence[VkPipelineDepthStencilStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pColorBlendState: VkPipelineColorBlendStateCreateInfo | Sequence[VkPipelineColorBlendStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDynamicState: VkPipelineDynamicStateCreateInfo | Sequence[VkPipelineDynamicStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        layout: VkPipelineLayout | int = ...,
        renderPass: VkRenderPass | int = ...,
        subpass: int = ...,
        basePipelineHandle: VkPipeline | int = ...,
        basePipelineIndex: int = ...,
    ) -> None: ...

class VkGraphicsPipelineLibraryCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkGraphicsPipelineLibraryFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkGraphicsPipelineLibraryFlagsEXT = ...,
    ) -> None: ...

class VkGraphicsPipelineShaderGroupsCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    groupCount: int
    pGroups: Any
    pipelineCount: int
    pPipelines: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        groupCount: int = ...,
        pGroups: Sequence[VkGraphicsShaderGroupCreateInfoNV] | Buffer | ctypes.Array[Any] | int | None = ...,
        pipelineCount: int = ...,
        pPipelines: Sequence[VkPipeline | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkGraphicsShaderGroupCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stageCount: int
    pStages: Any
    pVertexInputState: Any
    pTessellationState: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stageCount: int = ...,
        pStages: Sequence[VkPipelineShaderStageCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pVertexInputState: VkPipelineVertexInputStateCreateInfo | Sequence[VkPipelineVertexInputStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTessellationState: VkPipelineTessellationStateCreateInfo | Sequence[VkPipelineTessellationStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkHdrMetadataEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    displayPrimaryRed: VkXYColorEXT
    displayPrimaryGreen: VkXYColorEXT
    displayPrimaryBlue: VkXYColorEXT
    whitePoint: VkXYColorEXT
    maxLuminance: float
    minLuminance: float
    maxContentLightLevel: float
    maxFrameAverageLightLevel: float
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        displayPrimaryRed: VkXYColorEXT = ...,
        displayPrimaryGreen: VkXYColorEXT = ...,
        displayPrimaryBlue: VkXYColorEXT = ...,
        whitePoint: VkXYColorEXT = ...,
        maxLuminance: float = ...,
        minLuminance: float = ...,
        maxContentLightLevel: float = ...,
        maxFrameAverageLightLevel: float = ...,
    ) -> None: ...

class VkHdrSmpteSt209450GOOGLE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    metadataSize: int
    pMetadata: Any
    powerPreference: VkHdrSmpteSt209450PowerPreferenceGOOGLE
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        metadataSize: int = ...,
        pMetadata: Any = ...,
        powerPreference: VkHdrSmpteSt209450PowerPreferenceGOOGLE = ...,
    ) -> None: ...

class VkHdrVividDynamicMetadataHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dynamicMetadataSize: int
    pDynamicMetadata: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dynamicMetadataSize: int = ...,
        pDynamicMetadata: Any = ...,
    ) -> None: ...

class VkHeadlessSurfaceCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkHeadlessSurfaceCreateFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkHeadlessSurfaceCreateFlagsEXT = ...,
    ) -> None: ...

class VkHostAddressRangeConstEXT(ctypes.Structure):
    address: Any
    size: int
    def __init__(self, address: Any = ..., size: int = ...) -> None: ...

class VkHostAddressRangeEXT(ctypes.Structure):
    address: Any
    size: int
    def __init__(self, address: Any = ..., size: int = ...) -> None: ...

class VkHostImageCopyDevicePerformanceQuery(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    optimalDeviceAccess: int
    identicalMemoryLayout: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        optimalDeviceAccess: int = ...,
        identicalMemoryLayout: int = ...,
    ) -> None: ...

class VkHostImageLayoutTransitionInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    oldLayout: VkImageLayout
    newLayout: VkImageLayout
    subresourceRange: VkImageSubresourceRange
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
        oldLayout: VkImageLayout = ...,
        newLayout: VkImageLayout = ...,
        subresourceRange: VkImageSubresourceRange = ...,
    ) -> None: ...

class VkIOSSurfaceCreateInfoMVK(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkIOSSurfaceCreateFlagsMVK
    pView: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkIOSSurfaceCreateFlagsMVK = ...,
        pView: Any = ...,
    ) -> None: ...

class VkImageAlignmentControlCreateInfoMESA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maximumRequestedAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maximumRequestedAlignment: int = ...,
    ) -> None: ...

class VkImageBlit(ctypes.Structure):
    srcSubresource: VkImageSubresourceLayers
    srcOffsets: ctypes.Array[Any]
    dstSubresource: VkImageSubresourceLayers
    dstOffsets: ctypes.Array[Any]
    def __init__(
        self,
        srcSubresource: VkImageSubresourceLayers = ...,
        srcOffsets: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        dstSubresource: VkImageSubresourceLayers = ...,
        dstOffsets: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkImageBlit2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcSubresource: VkImageSubresourceLayers
    srcOffsets: ctypes.Array[Any]
    dstSubresource: VkImageSubresourceLayers
    dstOffsets: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcSubresource: VkImageSubresourceLayers = ...,
        srcOffsets: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        dstSubresource: VkImageSubresourceLayers = ...,
        dstOffsets: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkImageCaptureDescriptorDataInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
    ) -> None: ...

class VkImageCompressionControlEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkImageCompressionFlagsEXT
    compressionControlPlaneCount: int
    pFixedRateFlags: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkImageCompressionFlagsEXT = ...,
        compressionControlPlaneCount: int = ...,
        pFixedRateFlags: Sequence[VkImageCompressionFixedRateFlagsEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkImageCompressionPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageCompressionFlags: VkImageCompressionFlagsEXT
    imageCompressionFixedRateFlags: VkImageCompressionFixedRateFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageCompressionFlags: VkImageCompressionFlagsEXT = ...,
        imageCompressionFixedRateFlags: VkImageCompressionFixedRateFlagsEXT = ...,
    ) -> None: ...

class VkImageConstraintsInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    formatConstraintsCount: int
    pFormatConstraints: Any
    bufferCollectionConstraints: VkBufferCollectionConstraintsInfoFUCHSIA
    flags: VkImageConstraintsInfoFlagsFUCHSIA
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        formatConstraintsCount: int = ...,
        pFormatConstraints: Sequence[VkImageFormatConstraintsInfoFUCHSIA] | Buffer | ctypes.Array[Any] | int | None = ...,
        bufferCollectionConstraints: VkBufferCollectionConstraintsInfoFUCHSIA = ...,
        flags: VkImageConstraintsInfoFlagsFUCHSIA = ...,
    ) -> None: ...

class VkImageCopy(ctypes.Structure):
    srcSubresource: VkImageSubresourceLayers
    srcOffset: VkOffset3D
    dstSubresource: VkImageSubresourceLayers
    dstOffset: VkOffset3D
    extent: VkExtent3D
    def __init__(
        self,
        srcSubresource: VkImageSubresourceLayers = ...,
        srcOffset: VkOffset3D = ...,
        dstSubresource: VkImageSubresourceLayers = ...,
        dstOffset: VkOffset3D = ...,
        extent: VkExtent3D = ...,
    ) -> None: ...

class VkImageCopy2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcSubresource: VkImageSubresourceLayers
    srcOffset: VkOffset3D
    dstSubresource: VkImageSubresourceLayers
    dstOffset: VkOffset3D
    extent: VkExtent3D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcSubresource: VkImageSubresourceLayers = ...,
        srcOffset: VkOffset3D = ...,
        dstSubresource: VkImageSubresourceLayers = ...,
        dstOffset: VkOffset3D = ...,
        extent: VkExtent3D = ...,
    ) -> None: ...

class VkImageCreateFlags2CreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkImageCreateFlags2KHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkImageCreateFlags2KHR = ...,
    ) -> None: ...

class VkImageCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkImageCreateFlags
    imageType: VkImageType
    format: VkFormat
    extent: VkExtent3D
    mipLevels: int
    arrayLayers: int
    samples: VkSampleCountFlagBits
    tiling: VkImageTiling
    usage: VkImageUsageFlags
    sharingMode: VkSharingMode
    queueFamilyIndexCount: int
    pQueueFamilyIndices: Any
    initialLayout: VkImageLayout
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkImageCreateFlags = ...,
        imageType: VkImageType = ...,
        format: VkFormat = ...,
        extent: VkExtent3D = ...,
        mipLevels: int = ...,
        arrayLayers: int = ...,
        samples: VkSampleCountFlagBits = ...,
        tiling: VkImageTiling = ...,
        usage: VkImageUsageFlags = ...,
        sharingMode: VkSharingMode = ...,
        queueFamilyIndexCount: int = ...,
        pQueueFamilyIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        initialLayout: VkImageLayout = ...,
    ) -> None: ...

class VkImageDescriptorInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pView: Any
    layout: VkImageLayout
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pView: VkImageViewCreateInfo | Sequence[VkImageViewCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        layout: VkImageLayout = ...,
    ) -> None: ...

class VkImageDrmFormatModifierExplicitCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    drmFormatModifier: int
    drmFormatModifierPlaneCount: int
    pPlaneLayouts: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        drmFormatModifier: int = ...,
        drmFormatModifierPlaneCount: int = ...,
        pPlaneLayouts: Sequence[VkSubresourceLayout] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkImageDrmFormatModifierListCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    drmFormatModifierCount: int
    pDrmFormatModifiers: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        drmFormatModifierCount: int = ...,
        pDrmFormatModifiers: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkImageDrmFormatModifierPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    drmFormatModifier: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        drmFormatModifier: int = ...,
    ) -> None: ...

class VkImageFormatConstraintsInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageCreateInfo: VkImageCreateInfo
    requiredFormatFeatures: VkFormatFeatureFlags
    flags: VkImageFormatConstraintsFlagsFUCHSIA
    sysmemPixelFormat: int
    colorSpaceCount: int
    pColorSpaces: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageCreateInfo: VkImageCreateInfo = ...,
        requiredFormatFeatures: VkFormatFeatureFlags = ...,
        flags: VkImageFormatConstraintsFlagsFUCHSIA = ...,
        sysmemPixelFormat: int = ...,
        colorSpaceCount: int = ...,
        pColorSpaces: Sequence[VkSysmemColorSpaceFUCHSIA] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkImageFormatListCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    viewFormatCount: int
    pViewFormats: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        viewFormatCount: int = ...,
        pViewFormats: Sequence[VkFormat] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkImageFormatProperties(ctypes.Structure):
    maxExtent: VkExtent3D
    maxMipLevels: int
    maxArrayLayers: int
    sampleCounts: VkSampleCountFlags
    maxResourceSize: int
    def __init__(
        self,
        maxExtent: VkExtent3D = ...,
        maxMipLevels: int = ...,
        maxArrayLayers: int = ...,
        sampleCounts: VkSampleCountFlags = ...,
        maxResourceSize: int = ...,
    ) -> None: ...

class VkImageFormatProperties2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageFormatProperties: VkImageFormatProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageFormatProperties: VkImageFormatProperties = ...,
    ) -> None: ...

class VkImageMemoryBarrier(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcAccessMask: VkAccessFlags
    dstAccessMask: VkAccessFlags
    oldLayout: VkImageLayout
    newLayout: VkImageLayout
    srcQueueFamilyIndex: int
    dstQueueFamilyIndex: int
    image: int
    subresourceRange: VkImageSubresourceRange
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcAccessMask: VkAccessFlags = ...,
        dstAccessMask: VkAccessFlags = ...,
        oldLayout: VkImageLayout = ...,
        newLayout: VkImageLayout = ...,
        srcQueueFamilyIndex: int = ...,
        dstQueueFamilyIndex: int = ...,
        image: VkImage | int = ...,
        subresourceRange: VkImageSubresourceRange = ...,
    ) -> None: ...

class VkImageMemoryBarrier2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcStageMask: VkPipelineStageFlags2
    srcAccessMask: VkAccessFlags2
    dstStageMask: VkPipelineStageFlags2
    dstAccessMask: VkAccessFlags2
    oldLayout: VkImageLayout
    newLayout: VkImageLayout
    srcQueueFamilyIndex: int
    dstQueueFamilyIndex: int
    image: int
    subresourceRange: VkImageSubresourceRange
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcStageMask: VkPipelineStageFlags2 = ...,
        srcAccessMask: VkAccessFlags2 = ...,
        dstStageMask: VkPipelineStageFlags2 = ...,
        dstAccessMask: VkAccessFlags2 = ...,
        oldLayout: VkImageLayout = ...,
        newLayout: VkImageLayout = ...,
        srcQueueFamilyIndex: int = ...,
        dstQueueFamilyIndex: int = ...,
        image: VkImage | int = ...,
        subresourceRange: VkImageSubresourceRange = ...,
    ) -> None: ...

class VkImageMemoryRequirementsInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
    ) -> None: ...

class VkImagePipeSurfaceCreateInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkImagePipeSurfaceCreateFlagsFUCHSIA
    imagePipeHandle: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkImagePipeSurfaceCreateFlagsFUCHSIA = ...,
        imagePipeHandle: int = ...,
    ) -> None: ...

class VkImagePlaneMemoryRequirementsInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    planeAspect: VkImageAspectFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        planeAspect: VkImageAspectFlagBits = ...,
    ) -> None: ...

class VkImageResolve(ctypes.Structure):
    srcSubresource: VkImageSubresourceLayers
    srcOffset: VkOffset3D
    dstSubresource: VkImageSubresourceLayers
    dstOffset: VkOffset3D
    extent: VkExtent3D
    def __init__(
        self,
        srcSubresource: VkImageSubresourceLayers = ...,
        srcOffset: VkOffset3D = ...,
        dstSubresource: VkImageSubresourceLayers = ...,
        dstOffset: VkOffset3D = ...,
        extent: VkExtent3D = ...,
    ) -> None: ...

class VkImageResolve2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcSubresource: VkImageSubresourceLayers
    srcOffset: VkOffset3D
    dstSubresource: VkImageSubresourceLayers
    dstOffset: VkOffset3D
    extent: VkExtent3D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcSubresource: VkImageSubresourceLayers = ...,
        srcOffset: VkOffset3D = ...,
        dstSubresource: VkImageSubresourceLayers = ...,
        dstOffset: VkOffset3D = ...,
        extent: VkExtent3D = ...,
    ) -> None: ...

class VkImageSparseMemoryRequirementsInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
    ) -> None: ...

class VkImageStencilUsage2CreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stencilUsage: VkImageUsageFlags2KHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stencilUsage: VkImageUsageFlags2KHR = ...,
    ) -> None: ...

class VkImageStencilUsageCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stencilUsage: VkImageUsageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stencilUsage: VkImageUsageFlags = ...,
    ) -> None: ...

class VkImageSubresource(ctypes.Structure):
    aspectMask: VkImageAspectFlags
    mipLevel: int
    arrayLayer: int
    def __init__(
        self,
        aspectMask: VkImageAspectFlags = ...,
        mipLevel: int = ...,
        arrayLayer: int = ...,
    ) -> None: ...

class VkImageSubresource2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageSubresource: VkImageSubresource
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageSubresource: VkImageSubresource = ...,
    ) -> None: ...

class VkImageSubresourceLayers(ctypes.Structure):
    aspectMask: VkImageAspectFlags
    mipLevel: int
    baseArrayLayer: int
    layerCount: int
    def __init__(
        self,
        aspectMask: VkImageAspectFlags = ...,
        mipLevel: int = ...,
        baseArrayLayer: int = ...,
        layerCount: int = ...,
    ) -> None: ...

class VkImageSubresourceRange(ctypes.Structure):
    aspectMask: VkImageAspectFlags
    baseMipLevel: int
    levelCount: int
    baseArrayLayer: int
    layerCount: int
    def __init__(
        self,
        aspectMask: VkImageAspectFlags = ...,
        baseMipLevel: int = ...,
        levelCount: int = ...,
        baseArrayLayer: int = ...,
        layerCount: int = ...,
    ) -> None: ...

class VkImageSwapchainCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchain: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchain: VkSwapchainKHR | int = ...,
    ) -> None: ...

class VkImageTilingControlCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tilingControl: VkImageTilingControlEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tilingControl: VkImageTilingControlEXT = ...,
    ) -> None: ...

class VkImageToMemoryCopy(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pHostPointer: Any
    memoryRowLength: int
    memoryImageHeight: int
    imageSubresource: VkImageSubresourceLayers
    imageOffset: VkOffset3D
    imageExtent: VkExtent3D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pHostPointer: Any = ...,
        memoryRowLength: int = ...,
        memoryImageHeight: int = ...,
        imageSubresource: VkImageSubresourceLayers = ...,
        imageOffset: VkOffset3D = ...,
        imageExtent: VkExtent3D = ...,
    ) -> None: ...

class VkImageUsageFlags2CreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    usage: VkImageUsageFlags2KHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        usage: VkImageUsageFlags2KHR = ...,
    ) -> None: ...

class VkImageViewASTCDecodeModeEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    decodeMode: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        decodeMode: VkFormat = ...,
    ) -> None: ...

class VkImageViewAddressPropertiesNVX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceAddress: int
    size: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceAddress: int = ...,
        size: int = ...,
    ) -> None: ...

class VkImageViewCaptureDescriptorDataInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageView: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageView: VkImageView | int = ...,
    ) -> None: ...

class VkImageViewCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkImageViewCreateFlags
    image: int
    viewType: VkImageViewType
    format: VkFormat
    components: VkComponentMapping
    subresourceRange: VkImageSubresourceRange
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkImageViewCreateFlags = ...,
        image: VkImage | int = ...,
        viewType: VkImageViewType = ...,
        format: VkFormat = ...,
        components: VkComponentMapping = ...,
        subresourceRange: VkImageSubresourceRange = ...,
    ) -> None: ...

class VkImageViewHandleInfoNVX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageView: int
    descriptorType: VkDescriptorType
    sampler: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageView: VkImageView | int = ...,
        descriptorType: VkDescriptorType = ...,
        sampler: VkSampler | int = ...,
    ) -> None: ...

class VkImageViewMinLodCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minLod: float
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., minLod: float = ...) -> None: ...

class VkImageViewSampleWeightCreateInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    filterCenter: VkOffset2D
    filterSize: VkExtent2D
    numPhases: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        filterCenter: VkOffset2D = ...,
        filterSize: VkExtent2D = ...,
        numPhases: int = ...,
    ) -> None: ...

class VkImageViewSlicedCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sliceOffset: int
    sliceCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sliceOffset: int = ...,
        sliceCount: int = ...,
    ) -> None: ...

class VkImageViewUsage2CreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    usage: VkImageUsageFlags2KHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        usage: VkImageUsageFlags2KHR = ...,
    ) -> None: ...

class VkImageViewUsageCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    usage: VkImageUsageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        usage: VkImageUsageFlags = ...,
    ) -> None: ...

class VkImportAndroidHardwareBufferInfoANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., buffer: Any = ...) -> None: ...

class VkImportFenceFdInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fence: int
    flags: VkFenceImportFlags
    handleType: VkExternalFenceHandleTypeFlagBits
    fd: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fence: VkFence | int = ...,
        flags: VkFenceImportFlags = ...,
        handleType: VkExternalFenceHandleTypeFlagBits = ...,
        fd: int = ...,
    ) -> None: ...

class VkImportFenceWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fence: int
    flags: VkFenceImportFlags
    handleType: VkExternalFenceHandleTypeFlagBits
    handle: int | None
    name: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fence: VkFence | int = ...,
        flags: VkFenceImportFlags = ...,
        handleType: VkExternalFenceHandleTypeFlagBits = ...,
        handle: int | None = ...,
        name: str | Sequence[str] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkImportMemoryBufferCollectionFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    collection: int
    index: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        collection: VkBufferCollectionFUCHSIA | int = ...,
        index: int = ...,
    ) -> None: ...

class VkImportMemoryFdInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalMemoryHandleTypeFlagBits
    fd: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
        fd: int = ...,
    ) -> None: ...

class VkImportMemoryHostPointerInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalMemoryHandleTypeFlagBits
    pHostPointer: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
        pHostPointer: Any = ...,
    ) -> None: ...

class VkImportMemoryMetalHandleInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalMemoryHandleTypeFlagBits
    handle: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
        handle: Any = ...,
    ) -> None: ...

class VkImportMemoryWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalMemoryHandleTypeFlagBits
    handle: int | None
    name: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
        handle: int | None = ...,
        name: str | Sequence[str] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkImportMemoryWin32HandleInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalMemoryHandleTypeFlagsNV
    handle: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalMemoryHandleTypeFlagsNV = ...,
        handle: int | None = ...,
    ) -> None: ...

class VkImportMemoryZirconHandleInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalMemoryHandleTypeFlagBits
    handle: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
        handle: int = ...,
    ) -> None: ...

class VkImportMetalBufferInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mtlBuffer: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mtlBuffer: int | None = ...,
    ) -> None: ...

class VkImportMetalIOSurfaceInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    ioSurface: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        ioSurface: int | None = ...,
    ) -> None: ...

class VkImportMetalSharedEventInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mtlSharedEvent: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mtlSharedEvent: int | None = ...,
    ) -> None: ...

class VkImportMetalTextureInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    plane: VkImageAspectFlagBits
    mtlTexture: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        plane: VkImageAspectFlagBits = ...,
        mtlTexture: int | None = ...,
    ) -> None: ...

class VkImportNativeBufferInfoOHOS(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., buffer: Any = ...) -> None: ...

class VkImportScreenBufferInfoQNX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    buffer: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., buffer: Any = ...) -> None: ...

class VkImportSemaphoreFdInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    flags: VkSemaphoreImportFlags
    handleType: VkExternalSemaphoreHandleTypeFlagBits
    fd: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        flags: VkSemaphoreImportFlags = ...,
        handleType: VkExternalSemaphoreHandleTypeFlagBits = ...,
        fd: int = ...,
    ) -> None: ...

class VkImportSemaphoreWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    flags: VkSemaphoreImportFlags
    handleType: VkExternalSemaphoreHandleTypeFlagBits
    handle: int | None
    name: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        flags: VkSemaphoreImportFlags = ...,
        handleType: VkExternalSemaphoreHandleTypeFlagBits = ...,
        handle: int | None = ...,
        name: str | Sequence[str] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkImportSemaphoreZirconHandleInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    flags: VkSemaphoreImportFlags
    handleType: VkExternalSemaphoreHandleTypeFlagBits
    zirconHandle: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        flags: VkSemaphoreImportFlags = ...,
        handleType: VkExternalSemaphoreHandleTypeFlagBits = ...,
        zirconHandle: int = ...,
    ) -> None: ...

class VkIndirectCommandsExecutionSetTokenEXT(ctypes.Structure):
    type: VkIndirectExecutionSetInfoTypeEXT
    shaderStages: VkShaderStageFlags
    def __init__(
        self,
        type: VkIndirectExecutionSetInfoTypeEXT = ...,
        shaderStages: VkShaderStageFlags = ...,
    ) -> None: ...

class VkIndirectCommandsIndexBufferTokenEXT(ctypes.Structure):
    mode: VkIndirectCommandsInputModeFlagBitsEXT
    def __init__(self, mode: VkIndirectCommandsInputModeFlagBitsEXT = ...) -> None: ...

class VkIndirectCommandsLayoutCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkIndirectCommandsLayoutUsageFlagsEXT
    shaderStages: VkShaderStageFlags
    indirectStride: int
    pipelineLayout: int
    tokenCount: int
    pTokens: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkIndirectCommandsLayoutUsageFlagsEXT = ...,
        shaderStages: VkShaderStageFlags = ...,
        indirectStride: int = ...,
        pipelineLayout: VkPipelineLayout | int = ...,
        tokenCount: int = ...,
        pTokens: Sequence[VkIndirectCommandsLayoutTokenEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkIndirectCommandsLayoutCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkIndirectCommandsLayoutUsageFlagsNV
    pipelineBindPoint: VkPipelineBindPoint
    tokenCount: int
    pTokens: Any
    streamCount: int
    pStreamStrides: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkIndirectCommandsLayoutUsageFlagsNV = ...,
        pipelineBindPoint: VkPipelineBindPoint = ...,
        tokenCount: int = ...,
        pTokens: Sequence[VkIndirectCommandsLayoutTokenNV] | Buffer | ctypes.Array[Any] | int | None = ...,
        streamCount: int = ...,
        pStreamStrides: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkIndirectCommandsLayoutPushDataTokenNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pushDataOffset: int
    pushDataSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pushDataOffset: int = ...,
        pushDataSize: int = ...,
    ) -> None: ...

class VkIndirectCommandsLayoutTokenEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkIndirectCommandsTokenTypeEXT
    data: VkIndirectCommandsTokenDataEXT
    offset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkIndirectCommandsTokenTypeEXT = ...,
        data: VkIndirectCommandsTokenDataEXT = ...,
        offset: int = ...,
    ) -> None: ...

class VkIndirectCommandsLayoutTokenNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tokenType: VkIndirectCommandsTokenTypeNV
    stream: int
    offset: int
    vertexBindingUnit: int
    vertexDynamicStride: int
    pushconstantPipelineLayout: int
    pushconstantShaderStageFlags: VkShaderStageFlags
    pushconstantOffset: int
    pushconstantSize: int
    indirectStateFlags: VkIndirectStateFlagsNV
    indexTypeCount: int
    pIndexTypes: Any
    pIndexTypeValues: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tokenType: VkIndirectCommandsTokenTypeNV = ...,
        stream: int = ...,
        offset: int = ...,
        vertexBindingUnit: int = ...,
        vertexDynamicStride: int = ...,
        pushconstantPipelineLayout: VkPipelineLayout | int = ...,
        pushconstantShaderStageFlags: VkShaderStageFlags = ...,
        pushconstantOffset: int = ...,
        pushconstantSize: int = ...,
        indirectStateFlags: VkIndirectStateFlagsNV = ...,
        indexTypeCount: int = ...,
        pIndexTypes: Sequence[VkIndexType] | Buffer | ctypes.Array[Any] | int | None = ...,
        pIndexTypeValues: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkIndirectCommandsPushConstantTokenEXT(ctypes.Structure):
    updateRange: VkPushConstantRange
    def __init__(self, updateRange: VkPushConstantRange = ...) -> None: ...

class VkIndirectCommandsStreamNV(ctypes.Structure):
    buffer: int
    offset: int
    def __init__(self, buffer: VkBuffer | int = ..., offset: int = ...) -> None: ...

class VkIndirectCommandsTokenDataEXT(ctypes.Union):
    pPushConstant: Any
    pVertexBuffer: Any
    pIndexBuffer: Any
    pExecutionSet: Any
    def __init__(
        self,
        pPushConstant: VkIndirectCommandsPushConstantTokenEXT | Sequence[VkIndirectCommandsPushConstantTokenEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pVertexBuffer: VkIndirectCommandsVertexBufferTokenEXT | Sequence[VkIndirectCommandsVertexBufferTokenEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pIndexBuffer: VkIndirectCommandsIndexBufferTokenEXT | Sequence[VkIndirectCommandsIndexBufferTokenEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pExecutionSet: VkIndirectCommandsExecutionSetTokenEXT | Sequence[VkIndirectCommandsExecutionSetTokenEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkIndirectCommandsVertexBufferTokenEXT(ctypes.Structure):
    vertexBindingUnit: int
    def __init__(self, vertexBindingUnit: int = ...) -> None: ...

class VkIndirectExecutionSetCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkIndirectExecutionSetInfoTypeEXT
    info: VkIndirectExecutionSetInfoEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkIndirectExecutionSetInfoTypeEXT = ...,
        info: VkIndirectExecutionSetInfoEXT = ...,
    ) -> None: ...

class VkIndirectExecutionSetInfoEXT(ctypes.Union):
    pPipelineInfo: Any
    pShaderInfo: Any
    def __init__(
        self,
        pPipelineInfo: VkIndirectExecutionSetPipelineInfoEXT | Sequence[VkIndirectExecutionSetPipelineInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pShaderInfo: VkIndirectExecutionSetShaderInfoEXT | Sequence[VkIndirectExecutionSetShaderInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkIndirectExecutionSetPipelineInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    initialPipeline: int
    maxPipelineCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        initialPipeline: VkPipeline | int = ...,
        maxPipelineCount: int = ...,
    ) -> None: ...

class VkIndirectExecutionSetShaderInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderCount: int
    pInitialShaders: Any
    pSetLayoutInfos: Any
    maxShaderCount: int
    pushConstantRangeCount: int
    pPushConstantRanges: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderCount: int = ...,
        pInitialShaders: Sequence[VkShaderEXT | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSetLayoutInfos: Sequence[VkIndirectExecutionSetShaderLayoutInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        maxShaderCount: int = ...,
        pushConstantRangeCount: int = ...,
        pPushConstantRanges: Sequence[VkPushConstantRange] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkIndirectExecutionSetShaderLayoutInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    setLayoutCount: int
    pSetLayouts: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        setLayoutCount: int = ...,
        pSetLayouts: Sequence[VkDescriptorSetLayout | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkInitializePerformanceApiInfoINTEL(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pUserData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pUserData: Any = ...,
    ) -> None: ...

class VkInputAttachmentAspectReference(ctypes.Structure):
    subpass: int
    inputAttachmentIndex: int
    aspectMask: VkImageAspectFlags
    def __init__(
        self,
        subpass: int = ...,
        inputAttachmentIndex: int = ...,
        aspectMask: VkImageAspectFlags = ...,
    ) -> None: ...

class VkInstanceCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkInstanceCreateFlags
    pApplicationInfo: Any
    enabledLayerCount: int
    ppEnabledLayerNames: Any
    enabledExtensionCount: int
    ppEnabledExtensionNames: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkInstanceCreateFlags = ...,
        pApplicationInfo: VkApplicationInfo | Sequence[VkApplicationInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        enabledLayerCount: int = ...,
        ppEnabledLayerNames: Sequence[str | bytes] | int | None = ...,
        enabledExtensionCount: int = ...,
        ppEnabledExtensionNames: Sequence[str | bytes] | int | None = ...,
    ) -> None: ...

class VkLatencySleepInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    signalSemaphore: int
    value: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        signalSemaphore: VkSemaphore | int = ...,
        value: int = ...,
    ) -> None: ...

class VkLatencySleepModeInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    lowLatencyMode: int
    lowLatencyBoost: int
    minimumIntervalUs: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        lowLatencyMode: int = ...,
        lowLatencyBoost: int = ...,
        minimumIntervalUs: int = ...,
    ) -> None: ...

class VkLatencySubmissionPresentIdNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentID: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentID: int = ...,
    ) -> None: ...

class VkLatencySurfaceCapabilitiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentModeCount: int
    pPresentModes: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentModeCount: int = ...,
        pPresentModes: Sequence[VkPresentModeKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkLatencyTimingsFrameReportNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentID: int
    inputSampleTimeUs: int
    simStartTimeUs: int
    simEndTimeUs: int
    renderSubmitStartTimeUs: int
    renderSubmitEndTimeUs: int
    presentStartTimeUs: int
    presentEndTimeUs: int
    driverStartTimeUs: int
    driverEndTimeUs: int
    osRenderQueueStartTimeUs: int
    osRenderQueueEndTimeUs: int
    gpuRenderStartTimeUs: int
    gpuRenderEndTimeUs: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentID: int = ...,
        inputSampleTimeUs: int = ...,
        simStartTimeUs: int = ...,
        simEndTimeUs: int = ...,
        renderSubmitStartTimeUs: int = ...,
        renderSubmitEndTimeUs: int = ...,
        presentStartTimeUs: int = ...,
        presentEndTimeUs: int = ...,
        driverStartTimeUs: int = ...,
        driverEndTimeUs: int = ...,
        osRenderQueueStartTimeUs: int = ...,
        osRenderQueueEndTimeUs: int = ...,
        gpuRenderStartTimeUs: int = ...,
        gpuRenderEndTimeUs: int = ...,
    ) -> None: ...

class VkLayerProperties(ctypes.Structure):
    layerName: bytes
    specVersion: int
    implementationVersion: int
    description: bytes
    def __init__(
        self,
        layerName: bytes | str = ...,
        specVersion: int = ...,
        implementationVersion: int = ...,
        description: bytes | str = ...,
    ) -> None: ...

class VkLayerSettingEXT(ctypes.Structure):
    pLayerName: Any
    pSettingName: Any
    type: VkLayerSettingTypeEXT
    valueCount: int
    pValues: Any
    def __init__(
        self,
        pLayerName: str | bytes | int | None = ...,
        pSettingName: str | bytes | int | None = ...,
        type: VkLayerSettingTypeEXT = ...,
        valueCount: int = ...,
        pValues: Any = ...,
    ) -> None: ...

class VkLayerSettingsCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    settingCount: int
    pSettings: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        settingCount: int = ...,
        pSettings: Sequence[VkLayerSettingEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkMacOSSurfaceCreateInfoMVK(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkMacOSSurfaceCreateFlagsMVK
    pView: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkMacOSSurfaceCreateFlagsMVK = ...,
        pView: Any = ...,
    ) -> None: ...

class VkMappedMemoryRange(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    offset: int
    size: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
        offset: int = ...,
        size: int = ...,
    ) -> None: ...

class VkMemoryAllocateFlagsInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkMemoryAllocateFlags
    deviceMask: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkMemoryAllocateFlags = ...,
        deviceMask: int = ...,
    ) -> None: ...

class VkMemoryAllocateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    allocationSize: int
    memoryTypeIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        allocationSize: int = ...,
        memoryTypeIndex: int = ...,
    ) -> None: ...

class VkMemoryBarrier(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcAccessMask: VkAccessFlags
    dstAccessMask: VkAccessFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcAccessMask: VkAccessFlags = ...,
        dstAccessMask: VkAccessFlags = ...,
    ) -> None: ...

class VkMemoryBarrier2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcStageMask: VkPipelineStageFlags2
    srcAccessMask: VkAccessFlags2
    dstStageMask: VkPipelineStageFlags2
    dstAccessMask: VkAccessFlags2
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcStageMask: VkPipelineStageFlags2 = ...,
        srcAccessMask: VkAccessFlags2 = ...,
        dstStageMask: VkPipelineStageFlags2 = ...,
        dstAccessMask: VkAccessFlags2 = ...,
    ) -> None: ...

class VkMemoryBarrierAccessFlags3KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcAccessMask3: VkAccessFlags3KHR
    dstAccessMask3: VkAccessFlags3KHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcAccessMask3: VkAccessFlags3KHR = ...,
        dstAccessMask3: VkAccessFlags3KHR = ...,
    ) -> None: ...

class VkMemoryDedicatedAllocateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image: int
    buffer: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image: VkImage | int = ...,
        buffer: VkBuffer | int = ...,
    ) -> None: ...

class VkMemoryDedicatedAllocateInfoTensorARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensor: VkTensorARM | int = ...,
    ) -> None: ...

class VkMemoryDedicatedRequirements(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    prefersDedicatedAllocation: int
    requiresDedicatedAllocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        prefersDedicatedAllocation: int = ...,
        requiresDedicatedAllocation: int = ...,
    ) -> None: ...

class VkMemoryFdPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryTypeBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryTypeBits: int = ...,
    ) -> None: ...

class VkMemoryGetAndroidHardwareBufferInfoANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
    ) -> None: ...

class VkMemoryGetFdInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    handleType: VkExternalMemoryHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
    ) -> None: ...

class VkMemoryGetMetalHandleInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    handleType: VkExternalMemoryHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
    ) -> None: ...

class VkMemoryGetNativeBufferInfoOHOS(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
    ) -> None: ...

class VkMemoryGetRemoteAddressInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    handleType: VkExternalMemoryHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
    ) -> None: ...

class VkMemoryGetWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    handleType: VkExternalMemoryHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
    ) -> None: ...

class VkMemoryGetZirconHandleInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    handleType: VkExternalMemoryHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
    ) -> None: ...

class VkMemoryHeap(ctypes.Structure):
    size: int
    flags: VkMemoryHeapFlags
    def __init__(self, size: int = ..., flags: VkMemoryHeapFlags = ...) -> None: ...

class VkMemoryHostPointerPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryTypeBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryTypeBits: int = ...,
    ) -> None: ...

class VkMemoryMapInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkMemoryMapFlags
    memory: int
    offset: int
    size: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkMemoryMapFlags = ...,
        memory: VkDeviceMemory | int = ...,
        offset: int = ...,
        size: int = ...,
    ) -> None: ...

class VkMemoryMapPlacedInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pPlacedAddress: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pPlacedAddress: Any = ...,
    ) -> None: ...

class VkMemoryMarkerInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stage: VkPipelineStageFlags2
    dstRange: VkDeviceAddressRangeKHR
    dstFlags: VkAddressCommandFlagsKHR
    marker: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stage: VkPipelineStageFlags2 = ...,
        dstRange: VkDeviceAddressRangeKHR = ...,
        dstFlags: VkAddressCommandFlagsKHR = ...,
        marker: int = ...,
    ) -> None: ...

class VkMemoryMetalHandlePropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryTypeBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryTypeBits: int = ...,
    ) -> None: ...

class VkMemoryOpaqueCaptureAddressAllocateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    opaqueCaptureAddress: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        opaqueCaptureAddress: int = ...,
    ) -> None: ...

class VkMemoryPriorityAllocateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    priority: float
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        priority: float = ...,
    ) -> None: ...

class VkMemoryRangeBarrierKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcStageMask: VkPipelineStageFlags2
    srcAccessMask: VkAccessFlags2
    dstStageMask: VkPipelineStageFlags2
    dstAccessMask: VkAccessFlags2
    srcQueueFamilyIndex: int
    dstQueueFamilyIndex: int
    addressRange: VkDeviceAddressRangeKHR
    addressFlags: VkAddressCommandFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcStageMask: VkPipelineStageFlags2 = ...,
        srcAccessMask: VkAccessFlags2 = ...,
        dstStageMask: VkPipelineStageFlags2 = ...,
        dstAccessMask: VkAccessFlags2 = ...,
        srcQueueFamilyIndex: int = ...,
        dstQueueFamilyIndex: int = ...,
        addressRange: VkDeviceAddressRangeKHR = ...,
        addressFlags: VkAddressCommandFlagsKHR = ...,
    ) -> None: ...

class VkMemoryRangeBarriersInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryRangeBarrierCount: int
    pMemoryRangeBarriers: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryRangeBarrierCount: int = ...,
        pMemoryRangeBarriers: Sequence[VkMemoryRangeBarrierKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkMemoryRequirements(ctypes.Structure):
    size: int
    alignment: int
    memoryTypeBits: int
    def __init__(self, size: int = ..., alignment: int = ..., memoryTypeBits: int = ...) -> None: ...

class VkMemoryRequirements2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryRequirements: VkMemoryRequirements
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryRequirements: VkMemoryRequirements = ...,
    ) -> None: ...

class VkMemoryToImageCopy(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pHostPointer: Any
    memoryRowLength: int
    memoryImageHeight: int
    imageSubresource: VkImageSubresourceLayers
    imageOffset: VkOffset3D
    imageExtent: VkExtent3D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pHostPointer: Any = ...,
        memoryRowLength: int = ...,
        memoryImageHeight: int = ...,
        imageSubresource: VkImageSubresourceLayers = ...,
        imageOffset: VkOffset3D = ...,
        imageExtent: VkExtent3D = ...,
    ) -> None: ...

class VkMemoryType(ctypes.Structure):
    propertyFlags: VkMemoryPropertyFlags
    heapIndex: int
    def __init__(self, propertyFlags: VkMemoryPropertyFlags = ..., heapIndex: int = ...) -> None: ...

class VkMemoryUnmapInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkMemoryUnmapFlags
    memory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkMemoryUnmapFlags = ...,
        memory: VkDeviceMemory | int = ...,
    ) -> None: ...

class VkMemoryWin32HandlePropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryTypeBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryTypeBits: int = ...,
    ) -> None: ...

class VkMemoryZirconHandlePropertiesFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryTypeBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryTypeBits: int = ...,
    ) -> None: ...

class VkMetalSurfaceCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkMetalSurfaceCreateFlagsEXT
    pLayer: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkMetalSurfaceCreateFlagsEXT = ...,
        pLayer: Any = ...,
    ) -> None: ...

class VkMicromapBuildInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkMicromapTypeEXT
    flags: VkBuildMicromapFlagsEXT
    mode: VkBuildMicromapModeEXT
    dstMicromap: int
    usageCountsCount: int
    pUsageCounts: Any
    ppUsageCounts: Any
    data: VkDeviceOrHostAddressConstKHR
    scratchData: VkDeviceOrHostAddressKHR
    triangleArray: VkDeviceOrHostAddressConstKHR
    triangleArrayStride: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkMicromapTypeEXT = ...,
        flags: VkBuildMicromapFlagsEXT = ...,
        mode: VkBuildMicromapModeEXT = ...,
        dstMicromap: VkMicromapEXT | int = ...,
        usageCountsCount: int = ...,
        pUsageCounts: Sequence[VkMicromapUsageEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        ppUsageCounts: Any = ...,
        data: VkDeviceOrHostAddressConstKHR = ...,
        scratchData: VkDeviceOrHostAddressKHR = ...,
        triangleArray: VkDeviceOrHostAddressConstKHR = ...,
        triangleArrayStride: int = ...,
    ) -> None: ...

class VkMicromapBuildSizesInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    micromapSize: int
    buildScratchSize: int
    discardable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        micromapSize: int = ...,
        buildScratchSize: int = ...,
        discardable: int = ...,
    ) -> None: ...

class VkMicromapCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    createFlags: VkMicromapCreateFlagsEXT
    buffer: int
    offset: int
    size: int
    type: VkMicromapTypeEXT
    deviceAddress: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        createFlags: VkMicromapCreateFlagsEXT = ...,
        buffer: VkBuffer | int = ...,
        offset: int = ...,
        size: int = ...,
        type: VkMicromapTypeEXT = ...,
        deviceAddress: int = ...,
    ) -> None: ...

class VkMicromapTriangleKHR(ctypes.Structure):
    dataOffset: int
    subdivisionLevel: int
    format: int
    def __init__(
        self,
        dataOffset: int = ...,
        subdivisionLevel: int = ...,
        format: int = ...,
    ) -> None: ...

class VkMicromapUsageEXT(ctypes.Structure):
    count: int
    subdivisionLevel: int
    format: int
    def __init__(self, count: int = ..., subdivisionLevel: int = ..., format: int = ...) -> None: ...

class VkMicromapUsageKHR(ctypes.Structure):
    count: int
    subdivisionLevel: int
    format: VkOpacityMicromapFormatKHR
    def __init__(
        self,
        count: int = ...,
        subdivisionLevel: int = ...,
        format: VkOpacityMicromapFormatKHR = ...,
    ) -> None: ...

class VkMicromapVersionInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pVersionData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pVersionData: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkMultiDrawIndexedInfoEXT(ctypes.Structure):
    firstIndex: int
    indexCount: int
    vertexOffset: int
    def __init__(
        self,
        firstIndex: int = ...,
        indexCount: int = ...,
        vertexOffset: int = ...,
    ) -> None: ...

class VkMultiDrawInfoEXT(ctypes.Structure):
    firstVertex: int
    vertexCount: int
    def __init__(self, firstVertex: int = ..., vertexCount: int = ...) -> None: ...

class VkMultisamplePropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxSampleLocationGridSize: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxSampleLocationGridSize: VkExtent2D = ...,
    ) -> None: ...

class VkMultisampledRenderToSingleSampledInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multisampledRenderToSingleSampledEnable: int
    rasterizationSamples: VkSampleCountFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multisampledRenderToSingleSampledEnable: int = ...,
        rasterizationSamples: VkSampleCountFlagBits = ...,
    ) -> None: ...

class VkMultiviewPerViewAttributesInfoNVX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    perViewAttributes: int
    perViewAttributesPositionXOnly: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        perViewAttributes: int = ...,
        perViewAttributesPositionXOnly: int = ...,
    ) -> None: ...

class VkMultiviewPerViewRenderAreasRenderPassBeginInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    perViewRenderAreaCount: int
    pPerViewRenderAreas: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        perViewRenderAreaCount: int = ...,
        pPerViewRenderAreas: Sequence[VkRect2D] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkMutableDescriptorTypeCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mutableDescriptorTypeListCount: int
    pMutableDescriptorTypeLists: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mutableDescriptorTypeListCount: int = ...,
        pMutableDescriptorTypeLists: Sequence[VkMutableDescriptorTypeListEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkMutableDescriptorTypeListEXT(ctypes.Structure):
    descriptorTypeCount: int
    pDescriptorTypes: Any
    def __init__(
        self,
        descriptorTypeCount: int = ...,
        pDescriptorTypes: Sequence[VkDescriptorType] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkNativeBufferFormatPropertiesOHOS(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    externalFormat: int
    formatFeatures: VkFormatFeatureFlags
    samplerYcbcrConversionComponents: VkComponentMapping
    suggestedYcbcrModel: VkSamplerYcbcrModelConversion
    suggestedYcbcrRange: VkSamplerYcbcrRange
    suggestedXChromaOffset: VkChromaLocation
    suggestedYChromaOffset: VkChromaLocation
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        externalFormat: int = ...,
        formatFeatures: VkFormatFeatureFlags = ...,
        samplerYcbcrConversionComponents: VkComponentMapping = ...,
        suggestedYcbcrModel: VkSamplerYcbcrModelConversion = ...,
        suggestedYcbcrRange: VkSamplerYcbcrRange = ...,
        suggestedXChromaOffset: VkChromaLocation = ...,
        suggestedYChromaOffset: VkChromaLocation = ...,
    ) -> None: ...

class VkNativeBufferPropertiesOHOS(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    allocationSize: int
    memoryTypeBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        allocationSize: int = ...,
        memoryTypeBits: int = ...,
    ) -> None: ...

class VkNativeBufferUsageOHOS(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    OHOSNativeBufferUsage: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        OHOSNativeBufferUsage: int = ...,
    ) -> None: ...

class VkOffset2D(ctypes.Structure):
    x: int
    y: int
    def __init__(self, x: int = ..., y: int = ...) -> None: ...

class VkOffset3D(ctypes.Structure):
    x: int
    y: int
    z: int
    def __init__(self, x: int = ..., y: int = ..., z: int = ...) -> None: ...

class VkOpaqueCaptureDataCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pData: VkHostAddressRangeConstEXT | Sequence[VkHostAddressRangeConstEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkOpaqueCaptureDescriptorDataCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    opaqueCaptureDescriptorData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        opaqueCaptureDescriptorData: Any = ...,
    ) -> None: ...

class VkOpticalFlowExecuteInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkOpticalFlowExecuteFlagsNV
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkOpticalFlowExecuteFlagsNV = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkRect2D] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkOpticalFlowImageFormatInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    usage: VkOpticalFlowUsageFlagsNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        usage: VkOpticalFlowUsageFlagsNV = ...,
    ) -> None: ...

class VkOpticalFlowImageFormatPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
    ) -> None: ...

class VkOpticalFlowSessionCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    width: int
    height: int
    imageFormat: VkFormat
    flowVectorFormat: VkFormat
    costFormat: VkFormat
    outputGridSize: VkOpticalFlowGridSizeFlagsNV
    hintGridSize: VkOpticalFlowGridSizeFlagsNV
    performanceLevel: VkOpticalFlowPerformanceLevelNV
    flags: VkOpticalFlowSessionCreateFlagsNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        width: int = ...,
        height: int = ...,
        imageFormat: VkFormat = ...,
        flowVectorFormat: VkFormat = ...,
        costFormat: VkFormat = ...,
        outputGridSize: VkOpticalFlowGridSizeFlagsNV = ...,
        hintGridSize: VkOpticalFlowGridSizeFlagsNV = ...,
        performanceLevel: VkOpticalFlowPerformanceLevelNV = ...,
        flags: VkOpticalFlowSessionCreateFlagsNV = ...,
    ) -> None: ...

class VkOpticalFlowSessionCreatePrivateDataInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    id: int
    size: int
    pPrivateData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        id: int = ...,
        size: int = ...,
        pPrivateData: Any = ...,
    ) -> None: ...

class VkOutOfBandQueueTypeInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queueType: VkOutOfBandQueueTypeNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queueType: VkOutOfBandQueueTypeNV = ...,
    ) -> None: ...

class VkPartitionedAccelerationStructureFlagsNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    enablePartitionTranslation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        enablePartitionTranslation: int = ...,
    ) -> None: ...

class VkPartitionedAccelerationStructureInstancesInputNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkBuildAccelerationStructureFlagsKHR
    instanceCount: int
    maxInstancePerPartitionCount: int
    partitionCount: int
    maxInstanceInGlobalPartitionCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkBuildAccelerationStructureFlagsKHR = ...,
        instanceCount: int = ...,
        maxInstancePerPartitionCount: int = ...,
        partitionCount: int = ...,
        maxInstanceInGlobalPartitionCount: int = ...,
    ) -> None: ...

class VkPartitionedAccelerationStructureUpdateInstanceDataNV(ctypes.Structure):
    instanceIndex: int
    instanceContributionToHitGroupIndex: int
    accelerationStructure: int
    def __init__(
        self,
        instanceIndex: int = ...,
        instanceContributionToHitGroupIndex: int = ...,
        accelerationStructure: int = ...,
    ) -> None: ...

class VkPartitionedAccelerationStructureWriteInstanceDataNV(ctypes.Structure):
    transform: VkTransformMatrixKHR
    explicitAABB: ctypes.Array[Any]
    instanceID: int
    instanceMask: int
    instanceContributionToHitGroupIndex: int
    instanceFlags: VkPartitionedAccelerationStructureInstanceFlagsNV
    instanceIndex: int
    partitionIndex: int
    accelerationStructure: int
    def __init__(
        self,
        transform: VkTransformMatrixKHR = ...,
        explicitAABB: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        instanceID: int = ...,
        instanceMask: int = ...,
        instanceContributionToHitGroupIndex: int = ...,
        instanceFlags: VkPartitionedAccelerationStructureInstanceFlagsNV = ...,
        instanceIndex: int = ...,
        partitionIndex: int = ...,
        accelerationStructure: int = ...,
    ) -> None: ...

class VkPartitionedAccelerationStructureWritePartitionTranslationDataNV(ctypes.Structure):
    partitionIndex: int
    partitionTranslation: ctypes.Array[Any]
    def __init__(
        self,
        partitionIndex: int = ...,
        partitionTranslation: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPastPresentationTimingEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentId: int
    targetTime: int
    presentStageCount: int
    pPresentStages: Any
    timeDomain: VkTimeDomainKHR
    timeDomainId: int
    reportComplete: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentId: int = ...,
        targetTime: int = ...,
        presentStageCount: int = ...,
        pPresentStages: Sequence[VkPresentStageTimeEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        timeDomain: VkTimeDomainKHR = ...,
        timeDomainId: int = ...,
        reportComplete: int = ...,
    ) -> None: ...

class VkPastPresentationTimingGOOGLE(ctypes.Structure):
    presentID: int
    desiredPresentTime: int
    actualPresentTime: int
    earliestPresentTime: int
    presentMargin: int
    def __init__(
        self,
        presentID: int = ...,
        desiredPresentTime: int = ...,
        actualPresentTime: int = ...,
        earliestPresentTime: int = ...,
        presentMargin: int = ...,
    ) -> None: ...

class VkPastPresentationTimingInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPastPresentationTimingFlagsEXT
    swapchain: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPastPresentationTimingFlagsEXT = ...,
        swapchain: VkSwapchainKHR | int = ...,
    ) -> None: ...

class VkPastPresentationTimingPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    timingPropertiesCounter: int
    timeDomainsCounter: int
    presentationTimingCount: int
    pPresentationTimings: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        timingPropertiesCounter: int = ...,
        timeDomainsCounter: int = ...,
        presentationTimingCount: int = ...,
        pPresentationTimings: Sequence[VkPastPresentationTimingEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPerTileBeginInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkPerTileEndInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkPerfHintInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkPerfHintTypeQCOM
    scale: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkPerfHintTypeQCOM = ...,
        scale: int = ...,
    ) -> None: ...

class VkPerformanceConfigurationAcquireInfoINTEL(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkPerformanceConfigurationTypeINTEL
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkPerformanceConfigurationTypeINTEL = ...,
    ) -> None: ...

class VkPerformanceCounterARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    counterID: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        counterID: int = ...,
    ) -> None: ...

class VkPerformanceCounterDescriptionARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPerformanceCounterDescriptionFlagsARM
    name: bytes
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPerformanceCounterDescriptionFlagsARM = ...,
        name: bytes | str = ...,
    ) -> None: ...

class VkPerformanceCounterDescriptionKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPerformanceCounterDescriptionFlagsKHR
    name: bytes
    category: bytes
    description: bytes
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPerformanceCounterDescriptionFlagsKHR = ...,
        name: bytes | str = ...,
        category: bytes | str = ...,
        description: bytes | str = ...,
    ) -> None: ...

class VkPerformanceCounterKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    unit: VkPerformanceCounterUnitKHR
    scope: VkPerformanceCounterScopeKHR
    storage: VkPerformanceCounterStorageKHR
    uuid: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        unit: VkPerformanceCounterUnitKHR = ...,
        scope: VkPerformanceCounterScopeKHR = ...,
        storage: VkPerformanceCounterStorageKHR = ...,
        uuid: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPerformanceCounterResultKHR(ctypes.Union):
    int32: int
    int64: int
    uint32: int
    uint64: int
    float32: float
    float64: float
    def __init__(
        self,
        int32: int = ...,
        int64: int = ...,
        uint32: int = ...,
        uint64: int = ...,
        float32: float = ...,
        float64: float = ...,
    ) -> None: ...

class VkPerformanceMarkerInfoINTEL(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    marker: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., marker: int = ...) -> None: ...

class VkPerformanceOverrideInfoINTEL(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkPerformanceOverrideTypeINTEL
    enable: int
    parameter: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkPerformanceOverrideTypeINTEL = ...,
        enable: int = ...,
        parameter: int = ...,
    ) -> None: ...

class VkPerformanceQuerySubmitInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    counterPassIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        counterPassIndex: int = ...,
    ) -> None: ...

class VkPerformanceStreamMarkerInfoINTEL(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    marker: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., marker: int = ...) -> None: ...

class VkPerformanceValueDataINTEL(ctypes.Union):
    value32: int
    value64: int
    valueFloat: float
    valueBool: int
    valueString: Any
    def __init__(
        self,
        value32: int = ...,
        value64: int = ...,
        valueFloat: float = ...,
        valueBool: int = ...,
        valueString: str | bytes | int | None = ...,
    ) -> None: ...

class VkPerformanceValueINTEL(ctypes.Structure):
    type: VkPerformanceValueTypeINTEL
    data: VkPerformanceValueDataINTEL
    def __init__(
        self,
        type: VkPerformanceValueTypeINTEL = ...,
        data: VkPerformanceValueDataINTEL = ...,
    ) -> None: ...

class VkPhysicalDevice16BitStorageFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    storageBuffer16BitAccess: int
    uniformAndStorageBuffer16BitAccess: int
    storagePushConstant16: int
    storageInputOutput16: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        storageBuffer16BitAccess: int = ...,
        uniformAndStorageBuffer16BitAccess: int = ...,
        storagePushConstant16: int = ...,
        storageInputOutput16: int = ...,
    ) -> None: ...

class VkPhysicalDevice4444FormatsFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    formatA4R4G4B4: int
    formatA4B4G4R4: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        formatA4R4G4B4: int = ...,
        formatA4B4G4R4: int = ...,
    ) -> None: ...

class VkPhysicalDevice8BitStorageFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    storageBuffer8BitAccess: int
    uniformAndStorageBuffer8BitAccess: int
    storagePushConstant8: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        storageBuffer8BitAccess: int = ...,
        uniformAndStorageBuffer8BitAccess: int = ...,
        storagePushConstant8: int = ...,
    ) -> None: ...

class VkPhysicalDeviceASTCDecodeFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    decodeModeSharedExponent: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        decodeModeSharedExponent: int = ...,
    ) -> None: ...

class VkPhysicalDeviceAccelerationStructureFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    accelerationStructure: int
    accelerationStructureCaptureReplay: int
    accelerationStructureIndirectBuild: int
    accelerationStructureHostCommands: int
    descriptorBindingAccelerationStructureUpdateAfterBind: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        accelerationStructure: int = ...,
        accelerationStructureCaptureReplay: int = ...,
        accelerationStructureIndirectBuild: int = ...,
        accelerationStructureHostCommands: int = ...,
        descriptorBindingAccelerationStructureUpdateAfterBind: int = ...,
    ) -> None: ...

class VkPhysicalDeviceAccelerationStructurePropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxGeometryCount: int
    maxInstanceCount: int
    maxPrimitiveCount: int
    maxPerStageDescriptorAccelerationStructures: int
    maxPerStageDescriptorUpdateAfterBindAccelerationStructures: int
    maxDescriptorSetAccelerationStructures: int
    maxDescriptorSetUpdateAfterBindAccelerationStructures: int
    minAccelerationStructureScratchOffsetAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxGeometryCount: int = ...,
        maxInstanceCount: int = ...,
        maxPrimitiveCount: int = ...,
        maxPerStageDescriptorAccelerationStructures: int = ...,
        maxPerStageDescriptorUpdateAfterBindAccelerationStructures: int = ...,
        maxDescriptorSetAccelerationStructures: int = ...,
        maxDescriptorSetUpdateAfterBindAccelerationStructures: int = ...,
        minAccelerationStructureScratchOffsetAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceAddressBindingReportFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    reportAddressBinding: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        reportAddressBinding: int = ...,
    ) -> None: ...

class VkPhysicalDeviceAmigoProfilingFeaturesSEC(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    amigoProfiling: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        amigoProfiling: int = ...,
    ) -> None: ...

class VkPhysicalDeviceAntiLagFeaturesAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    antiLag: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., antiLag: int = ...) -> None: ...

class VkPhysicalDeviceAttachmentFeedbackLoopDynamicStateFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    attachmentFeedbackLoopDynamicState: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        attachmentFeedbackLoopDynamicState: int = ...,
    ) -> None: ...

class VkPhysicalDeviceAttachmentFeedbackLoopLayoutFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    attachmentFeedbackLoopLayout: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        attachmentFeedbackLoopLayout: int = ...,
    ) -> None: ...

class VkPhysicalDeviceBlendOperationAdvancedFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    advancedBlendCoherentOperations: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        advancedBlendCoherentOperations: int = ...,
    ) -> None: ...

class VkPhysicalDeviceBlendOperationAdvancedPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    advancedBlendMaxColorAttachments: int
    advancedBlendIndependentBlend: int
    advancedBlendNonPremultipliedSrcColor: int
    advancedBlendNonPremultipliedDstColor: int
    advancedBlendCorrelatedOverlap: int
    advancedBlendAllOperations: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        advancedBlendMaxColorAttachments: int = ...,
        advancedBlendIndependentBlend: int = ...,
        advancedBlendNonPremultipliedSrcColor: int = ...,
        advancedBlendNonPremultipliedDstColor: int = ...,
        advancedBlendCorrelatedOverlap: int = ...,
        advancedBlendAllOperations: int = ...,
    ) -> None: ...

class VkPhysicalDeviceBorderColorSwizzleFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    borderColorSwizzle: int
    borderColorSwizzleFromImage: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        borderColorSwizzle: int = ...,
        borderColorSwizzleFromImage: int = ...,
    ) -> None: ...

class VkPhysicalDeviceBufferDeviceAddressAllocationAlignmentFeaturesVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    bufferDeviceAddressAllocationAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        bufferDeviceAddressAllocationAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceBufferDeviceAddressAllocationAlignmentPropertiesVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxBufferDeviceAddressAllocationAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxBufferDeviceAddressAllocationAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceBufferDeviceAddressFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    bufferDeviceAddress: int
    bufferDeviceAddressCaptureReplay: int
    bufferDeviceAddressMultiDevice: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        bufferDeviceAddress: int = ...,
        bufferDeviceAddressCaptureReplay: int = ...,
        bufferDeviceAddressMultiDevice: int = ...,
    ) -> None: ...

class VkPhysicalDeviceBufferDeviceAddressFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    bufferDeviceAddress: int
    bufferDeviceAddressCaptureReplay: int
    bufferDeviceAddressMultiDevice: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        bufferDeviceAddress: int = ...,
        bufferDeviceAddressCaptureReplay: int = ...,
        bufferDeviceAddressMultiDevice: int = ...,
    ) -> None: ...

class VkPhysicalDeviceClusterAccelerationStructureFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    clusterAccelerationStructure: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        clusterAccelerationStructure: int = ...,
    ) -> None: ...

class VkPhysicalDeviceClusterAccelerationStructurePropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxVerticesPerCluster: int
    maxTrianglesPerCluster: int
    clusterScratchByteAlignment: int
    clusterByteAlignment: int
    clusterTemplateByteAlignment: int
    clusterBottomLevelByteAlignment: int
    clusterTemplateBoundsByteAlignment: int
    maxClusterGeometryIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxVerticesPerCluster: int = ...,
        maxTrianglesPerCluster: int = ...,
        clusterScratchByteAlignment: int = ...,
        clusterByteAlignment: int = ...,
        clusterTemplateByteAlignment: int = ...,
        clusterBottomLevelByteAlignment: int = ...,
        clusterTemplateBoundsByteAlignment: int = ...,
        maxClusterGeometryIndex: int = ...,
    ) -> None: ...

class VkPhysicalDeviceClusterCullingShaderFeaturesHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    clustercullingShader: int
    multiviewClusterCullingShader: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        clustercullingShader: int = ...,
        multiviewClusterCullingShader: int = ...,
    ) -> None: ...

class VkPhysicalDeviceClusterCullingShaderPropertiesHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxWorkGroupCount: ctypes.Array[Any]
    maxWorkGroupSize: ctypes.Array[Any]
    maxOutputClusterCount: int
    indirectBufferOffsetAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxWorkGroupCount: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxWorkGroupSize: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxOutputClusterCount: int = ...,
        indirectBufferOffsetAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceClusterCullingShaderVrsFeaturesHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    clusterShadingRate: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        clusterShadingRate: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCoherentMemoryFeaturesAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceCoherentMemory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceCoherentMemory: int = ...,
    ) -> None: ...

class VkPhysicalDeviceColorWriteEnableFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    colorWriteEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        colorWriteEnable: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCommandBufferInheritanceFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    commandBufferInheritance: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        commandBufferInheritance: int = ...,
    ) -> None: ...

class VkPhysicalDeviceComputeOccupancyPriorityFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    computeOccupancyPriority: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        computeOccupancyPriority: int = ...,
    ) -> None: ...

class VkPhysicalDeviceComputeShaderDerivativesFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    computeDerivativeGroupQuads: int
    computeDerivativeGroupLinear: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        computeDerivativeGroupQuads: int = ...,
        computeDerivativeGroupLinear: int = ...,
    ) -> None: ...

class VkPhysicalDeviceComputeShaderDerivativesPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    meshAndTaskShaderDerivatives: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        meshAndTaskShaderDerivatives: int = ...,
    ) -> None: ...

class VkPhysicalDeviceConditionalRenderingFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    conditionalRendering: int
    inheritedConditionalRendering: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        conditionalRendering: int = ...,
        inheritedConditionalRendering: int = ...,
    ) -> None: ...

class VkPhysicalDeviceConservativeRasterizationPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    primitiveOverestimationSize: float
    maxExtraPrimitiveOverestimationSize: float
    extraPrimitiveOverestimationSizeGranularity: float
    primitiveUnderestimation: int
    conservativePointAndLineRasterization: int
    degenerateTrianglesRasterized: int
    degenerateLinesRasterized: int
    fullyCoveredFragmentShaderInputVariable: int
    conservativeRasterizationPostDepthCoverage: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        primitiveOverestimationSize: float = ...,
        maxExtraPrimitiveOverestimationSize: float = ...,
        extraPrimitiveOverestimationSizeGranularity: float = ...,
        primitiveUnderestimation: int = ...,
        conservativePointAndLineRasterization: int = ...,
        degenerateTrianglesRasterized: int = ...,
        degenerateLinesRasterized: int = ...,
        fullyCoveredFragmentShaderInputVariable: int = ...,
        conservativeRasterizationPostDepthCoverage: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrix2FeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrixWorkgroupScope: int
    cooperativeMatrixFlexibleDimensions: int
    cooperativeMatrixReductions: int
    cooperativeMatrixConversions: int
    cooperativeMatrixPerElementOperations: int
    cooperativeMatrixTensorAddressing: int
    cooperativeMatrixBlockLoads: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrixWorkgroupScope: int = ...,
        cooperativeMatrixFlexibleDimensions: int = ...,
        cooperativeMatrixReductions: int = ...,
        cooperativeMatrixConversions: int = ...,
        cooperativeMatrixPerElementOperations: int = ...,
        cooperativeMatrixTensorAddressing: int = ...,
        cooperativeMatrixBlockLoads: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrix2PropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrixWorkgroupScopeMaxWorkgroupSize: int
    cooperativeMatrixFlexibleDimensionsMaxDimension: int
    cooperativeMatrixWorkgroupScopeReservedSharedMemory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrixWorkgroupScopeMaxWorkgroupSize: int = ...,
        cooperativeMatrixFlexibleDimensionsMaxDimension: int = ...,
        cooperativeMatrixWorkgroupScopeReservedSharedMemory: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixConversionFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrixConversion: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrixConversion: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixDecodeVectorFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrixDecodeVector: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrixDecodeVector: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrix: int
    cooperativeMatrixRobustBufferAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrix: int = ...,
        cooperativeMatrixRobustBufferAccess: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrix: int
    cooperativeMatrixRobustBufferAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrix: int = ...,
        cooperativeMatrixRobustBufferAccess: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixInfo2EXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    scope: VkScopeKHR
    invocations: int
    subgroupSize: int
    flags: VkCooperativeMatrixFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        scope: VkScopeKHR = ...,
        invocations: int = ...,
        subgroupSize: int = ...,
        flags: VkCooperativeMatrixFlagsEXT = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixLayoutsFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrixArmLayouts: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrixArmLayouts: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixMaintenance1FeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrixProperties2: int
    cooperativeMatrixReductions: int
    cooperativeMatrixConversions: int
    cooperativeMatrixPerElementOperations: int
    cooperativeMatrixGetCoordinate: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrixProperties2: int = ...,
        cooperativeMatrixReductions: int = ...,
        cooperativeMatrixConversions: int = ...,
        cooperativeMatrixPerElementOperations: int = ...,
        cooperativeMatrixGetCoordinate: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrixSupportedStages: VkShaderStageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrixSupportedStages: VkShaderStageFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeMatrixPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeMatrixSupportedStages: VkShaderStageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeMatrixSupportedStages: VkShaderStageFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeVectorFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeVector: int
    cooperativeVectorTraining: int
    cooperativeVectorRobustBufferAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeVector: int = ...,
        cooperativeVectorTraining: int = ...,
        cooperativeVectorRobustBufferAccess: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeVectorFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeVector: int
    cooperativeVectorTraining: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeVector: int = ...,
        cooperativeVectorTraining: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCooperativeVectorPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cooperativeVectorSupportedStages: VkShaderStageFlags
    cooperativeVectorTrainingFloat16Accumulation: int
    cooperativeVectorTrainingFloat32Accumulation: int
    maxCooperativeVectorComponents: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cooperativeVectorSupportedStages: VkShaderStageFlags = ...,
        cooperativeVectorTrainingFloat16Accumulation: int = ...,
        cooperativeVectorTrainingFloat32Accumulation: int = ...,
        maxCooperativeVectorComponents: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCopyMemoryIndirectFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    indirectMemoryCopy: int
    indirectMemoryToImageCopy: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        indirectMemoryCopy: int = ...,
        indirectMemoryToImageCopy: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCopyMemoryIndirectFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    indirectCopy: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        indirectCopy: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCopyMemoryIndirectPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportedQueues: VkQueueFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportedQueues: VkQueueFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceCornerSampledImageFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cornerSampledImage: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cornerSampledImage: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCoverageReductionModeFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    coverageReductionMode: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        coverageReductionMode: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCubicClampFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cubicRangeClamp: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cubicRangeClamp: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCubicWeightsFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    selectableCubicWeights: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        selectableCubicWeights: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCudaKernelLaunchFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cudaKernelLaunchFeatures: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cudaKernelLaunchFeatures: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCudaKernelLaunchPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    computeCapabilityMinor: int
    computeCapabilityMajor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        computeCapabilityMinor: int = ...,
        computeCapabilityMajor: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCustomBorderColorFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    customBorderColors: int
    customBorderColorWithoutFormat: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        customBorderColors: int = ...,
        customBorderColorWithoutFormat: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCustomBorderColorPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxCustomBorderColorSamplers: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxCustomBorderColorSamplers: int = ...,
    ) -> None: ...

class VkPhysicalDeviceCustomResolveFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    customResolve: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        customResolve: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDataGraphFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dataGraph: int
    dataGraphUpdateAfterBind: int
    dataGraphSpecializationConstants: int
    dataGraphDescriptorBuffer: int
    dataGraphShaderModule: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dataGraph: int = ...,
        dataGraphUpdateAfterBind: int = ...,
        dataGraphSpecializationConstants: int = ...,
        dataGraphDescriptorBuffer: int = ...,
        dataGraphShaderModule: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDataGraphModelFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dataGraphModel: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dataGraphModel: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDataGraphNeuralAcceleratorStatisticsFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dataGraphNeuralAcceleratorStatistics: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dataGraphNeuralAcceleratorStatistics: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDataGraphOperationSupportARM(ctypes.Structure):
    operationType: VkPhysicalDeviceDataGraphOperationTypeARM
    name: bytes
    version: int
    def __init__(
        self,
        operationType: VkPhysicalDeviceDataGraphOperationTypeARM = ...,
        name: bytes | str = ...,
        version: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDataGraphOpticalFlowFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dataGraphOpticalFlow: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dataGraphOpticalFlow: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDataGraphProcessingEngineARM(ctypes.Structure):
    type: VkPhysicalDeviceDataGraphProcessingEngineTypeARM
    isForeign: int
    def __init__(
        self,
        type: VkPhysicalDeviceDataGraphProcessingEngineTypeARM = ...,
        isForeign: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDedicatedAllocationImageAliasingFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dedicatedAllocationImageAliasing: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dedicatedAllocationImageAliasing: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDenseGeometryFormatFeaturesAMDX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    denseGeometryFormat: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        denseGeometryFormat: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDepthBiasControlFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthBiasControl: int
    leastRepresentableValueForceUnormRepresentation: int
    floatRepresentation: int
    depthBiasExact: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthBiasControl: int = ...,
        leastRepresentableValueForceUnormRepresentation: int = ...,
        floatRepresentation: int = ...,
        depthBiasExact: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDepthClampControlFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthClampControl: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthClampControl: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDepthClampZeroOneFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthClampZeroOne: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthClampZeroOne: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDepthClipControlFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthClipControl: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthClipControl: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDepthClipEnableFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthClipEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthClipEnable: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDepthStencilResolveProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportedDepthResolveModes: VkResolveModeFlags
    supportedStencilResolveModes: VkResolveModeFlags
    independentResolveNone: int
    independentResolve: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportedDepthResolveModes: VkResolveModeFlags = ...,
        supportedStencilResolveModes: VkResolveModeFlags = ...,
        independentResolveNone: int = ...,
        independentResolve: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorBufferDensityMapPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    combinedImageSamplerDensityMapDescriptorSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        combinedImageSamplerDensityMapDescriptorSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorBufferFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorBuffer: int
    descriptorBufferCaptureReplay: int
    descriptorBufferImageLayoutIgnored: int
    descriptorBufferPushDescriptors: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorBuffer: int = ...,
        descriptorBufferCaptureReplay: int = ...,
        descriptorBufferImageLayoutIgnored: int = ...,
        descriptorBufferPushDescriptors: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorBufferPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    combinedImageSamplerDescriptorSingleArray: int
    bufferlessPushDescriptors: int
    allowSamplerImageViewPostSubmitCreation: int
    descriptorBufferOffsetAlignment: int
    maxDescriptorBufferBindings: int
    maxResourceDescriptorBufferBindings: int
    maxSamplerDescriptorBufferBindings: int
    maxEmbeddedImmutableSamplerBindings: int
    maxEmbeddedImmutableSamplers: int
    bufferCaptureReplayDescriptorDataSize: int
    imageCaptureReplayDescriptorDataSize: int
    imageViewCaptureReplayDescriptorDataSize: int
    samplerCaptureReplayDescriptorDataSize: int
    accelerationStructureCaptureReplayDescriptorDataSize: int
    samplerDescriptorSize: int
    combinedImageSamplerDescriptorSize: int
    sampledImageDescriptorSize: int
    storageImageDescriptorSize: int
    uniformTexelBufferDescriptorSize: int
    robustUniformTexelBufferDescriptorSize: int
    storageTexelBufferDescriptorSize: int
    robustStorageTexelBufferDescriptorSize: int
    uniformBufferDescriptorSize: int
    robustUniformBufferDescriptorSize: int
    storageBufferDescriptorSize: int
    robustStorageBufferDescriptorSize: int
    inputAttachmentDescriptorSize: int
    accelerationStructureDescriptorSize: int
    maxSamplerDescriptorBufferRange: int
    maxResourceDescriptorBufferRange: int
    samplerDescriptorBufferAddressSpaceSize: int
    resourceDescriptorBufferAddressSpaceSize: int
    descriptorBufferAddressSpaceSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        combinedImageSamplerDescriptorSingleArray: int = ...,
        bufferlessPushDescriptors: int = ...,
        allowSamplerImageViewPostSubmitCreation: int = ...,
        descriptorBufferOffsetAlignment: int = ...,
        maxDescriptorBufferBindings: int = ...,
        maxResourceDescriptorBufferBindings: int = ...,
        maxSamplerDescriptorBufferBindings: int = ...,
        maxEmbeddedImmutableSamplerBindings: int = ...,
        maxEmbeddedImmutableSamplers: int = ...,
        bufferCaptureReplayDescriptorDataSize: int = ...,
        imageCaptureReplayDescriptorDataSize: int = ...,
        imageViewCaptureReplayDescriptorDataSize: int = ...,
        samplerCaptureReplayDescriptorDataSize: int = ...,
        accelerationStructureCaptureReplayDescriptorDataSize: int = ...,
        samplerDescriptorSize: int = ...,
        combinedImageSamplerDescriptorSize: int = ...,
        sampledImageDescriptorSize: int = ...,
        storageImageDescriptorSize: int = ...,
        uniformTexelBufferDescriptorSize: int = ...,
        robustUniformTexelBufferDescriptorSize: int = ...,
        storageTexelBufferDescriptorSize: int = ...,
        robustStorageTexelBufferDescriptorSize: int = ...,
        uniformBufferDescriptorSize: int = ...,
        robustUniformBufferDescriptorSize: int = ...,
        storageBufferDescriptorSize: int = ...,
        robustStorageBufferDescriptorSize: int = ...,
        inputAttachmentDescriptorSize: int = ...,
        accelerationStructureDescriptorSize: int = ...,
        maxSamplerDescriptorBufferRange: int = ...,
        maxResourceDescriptorBufferRange: int = ...,
        samplerDescriptorBufferAddressSpaceSize: int = ...,
        resourceDescriptorBufferAddressSpaceSize: int = ...,
        descriptorBufferAddressSpaceSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorBufferTensorFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorBufferTensorDescriptors: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorBufferTensorDescriptors: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorBufferTensorPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensorCaptureReplayDescriptorDataSize: int
    tensorViewCaptureReplayDescriptorDataSize: int
    tensorDescriptorSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensorCaptureReplayDescriptorDataSize: int = ...,
        tensorViewCaptureReplayDescriptorDataSize: int = ...,
        tensorDescriptorSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorHeapFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorHeap: int
    descriptorHeapCaptureReplay: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorHeap: int = ...,
        descriptorHeapCaptureReplay: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorHeapPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    samplerHeapAlignment: int
    resourceHeapAlignment: int
    maxSamplerHeapSize: int
    maxResourceHeapSize: int
    minSamplerHeapReservedRange: int
    minSamplerHeapReservedRangeWithEmbedded: int
    minResourceHeapReservedRange: int
    samplerDescriptorSize: int
    imageDescriptorSize: int
    bufferDescriptorSize: int
    samplerDescriptorAlignment: int
    imageDescriptorAlignment: int
    bufferDescriptorAlignment: int
    maxPushDataSize: int
    imageCaptureReplayOpaqueDataSize: int
    maxDescriptorHeapEmbeddedSamplers: int
    samplerYcbcrConversionCount: int
    sparseDescriptorHeaps: int
    protectedDescriptorHeaps: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        samplerHeapAlignment: int = ...,
        resourceHeapAlignment: int = ...,
        maxSamplerHeapSize: int = ...,
        maxResourceHeapSize: int = ...,
        minSamplerHeapReservedRange: int = ...,
        minSamplerHeapReservedRangeWithEmbedded: int = ...,
        minResourceHeapReservedRange: int = ...,
        samplerDescriptorSize: int = ...,
        imageDescriptorSize: int = ...,
        bufferDescriptorSize: int = ...,
        samplerDescriptorAlignment: int = ...,
        imageDescriptorAlignment: int = ...,
        bufferDescriptorAlignment: int = ...,
        maxPushDataSize: int = ...,
        imageCaptureReplayOpaqueDataSize: int = ...,
        maxDescriptorHeapEmbeddedSamplers: int = ...,
        samplerYcbcrConversionCount: int = ...,
        sparseDescriptorHeaps: int = ...,
        protectedDescriptorHeaps: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorHeapTensorPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensorDescriptorSize: int
    tensorDescriptorAlignment: int
    tensorCaptureReplayOpaqueDataSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensorDescriptorSize: int = ...,
        tensorDescriptorAlignment: int = ...,
        tensorCaptureReplayOpaqueDataSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorIndexingFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderInputAttachmentArrayDynamicIndexing: int
    shaderUniformTexelBufferArrayDynamicIndexing: int
    shaderStorageTexelBufferArrayDynamicIndexing: int
    shaderUniformBufferArrayNonUniformIndexing: int
    shaderSampledImageArrayNonUniformIndexing: int
    shaderStorageBufferArrayNonUniformIndexing: int
    shaderStorageImageArrayNonUniformIndexing: int
    shaderInputAttachmentArrayNonUniformIndexing: int
    shaderUniformTexelBufferArrayNonUniformIndexing: int
    shaderStorageTexelBufferArrayNonUniformIndexing: int
    descriptorBindingUniformBufferUpdateAfterBind: int
    descriptorBindingSampledImageUpdateAfterBind: int
    descriptorBindingStorageImageUpdateAfterBind: int
    descriptorBindingStorageBufferUpdateAfterBind: int
    descriptorBindingUniformTexelBufferUpdateAfterBind: int
    descriptorBindingStorageTexelBufferUpdateAfterBind: int
    descriptorBindingUpdateUnusedWhilePending: int
    descriptorBindingPartiallyBound: int
    descriptorBindingVariableDescriptorCount: int
    runtimeDescriptorArray: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderInputAttachmentArrayDynamicIndexing: int = ...,
        shaderUniformTexelBufferArrayDynamicIndexing: int = ...,
        shaderStorageTexelBufferArrayDynamicIndexing: int = ...,
        shaderUniformBufferArrayNonUniformIndexing: int = ...,
        shaderSampledImageArrayNonUniformIndexing: int = ...,
        shaderStorageBufferArrayNonUniformIndexing: int = ...,
        shaderStorageImageArrayNonUniformIndexing: int = ...,
        shaderInputAttachmentArrayNonUniformIndexing: int = ...,
        shaderUniformTexelBufferArrayNonUniformIndexing: int = ...,
        shaderStorageTexelBufferArrayNonUniformIndexing: int = ...,
        descriptorBindingUniformBufferUpdateAfterBind: int = ...,
        descriptorBindingSampledImageUpdateAfterBind: int = ...,
        descriptorBindingStorageImageUpdateAfterBind: int = ...,
        descriptorBindingStorageBufferUpdateAfterBind: int = ...,
        descriptorBindingUniformTexelBufferUpdateAfterBind: int = ...,
        descriptorBindingStorageTexelBufferUpdateAfterBind: int = ...,
        descriptorBindingUpdateUnusedWhilePending: int = ...,
        descriptorBindingPartiallyBound: int = ...,
        descriptorBindingVariableDescriptorCount: int = ...,
        runtimeDescriptorArray: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorIndexingProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxUpdateAfterBindDescriptorsInAllPools: int
    shaderUniformBufferArrayNonUniformIndexingNative: int
    shaderSampledImageArrayNonUniformIndexingNative: int
    shaderStorageBufferArrayNonUniformIndexingNative: int
    shaderStorageImageArrayNonUniformIndexingNative: int
    shaderInputAttachmentArrayNonUniformIndexingNative: int
    robustBufferAccessUpdateAfterBind: int
    quadDivergentImplicitLod: int
    maxPerStageDescriptorUpdateAfterBindSamplers: int
    maxPerStageDescriptorUpdateAfterBindUniformBuffers: int
    maxPerStageDescriptorUpdateAfterBindStorageBuffers: int
    maxPerStageDescriptorUpdateAfterBindSampledImages: int
    maxPerStageDescriptorUpdateAfterBindStorageImages: int
    maxPerStageDescriptorUpdateAfterBindInputAttachments: int
    maxPerStageUpdateAfterBindResources: int
    maxDescriptorSetUpdateAfterBindSamplers: int
    maxDescriptorSetUpdateAfterBindUniformBuffers: int
    maxDescriptorSetUpdateAfterBindUniformBuffersDynamic: int
    maxDescriptorSetUpdateAfterBindStorageBuffers: int
    maxDescriptorSetUpdateAfterBindStorageBuffersDynamic: int
    maxDescriptorSetUpdateAfterBindSampledImages: int
    maxDescriptorSetUpdateAfterBindStorageImages: int
    maxDescriptorSetUpdateAfterBindInputAttachments: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxUpdateAfterBindDescriptorsInAllPools: int = ...,
        shaderUniformBufferArrayNonUniformIndexingNative: int = ...,
        shaderSampledImageArrayNonUniformIndexingNative: int = ...,
        shaderStorageBufferArrayNonUniformIndexingNative: int = ...,
        shaderStorageImageArrayNonUniformIndexingNative: int = ...,
        shaderInputAttachmentArrayNonUniformIndexingNative: int = ...,
        robustBufferAccessUpdateAfterBind: int = ...,
        quadDivergentImplicitLod: int = ...,
        maxPerStageDescriptorUpdateAfterBindSamplers: int = ...,
        maxPerStageDescriptorUpdateAfterBindUniformBuffers: int = ...,
        maxPerStageDescriptorUpdateAfterBindStorageBuffers: int = ...,
        maxPerStageDescriptorUpdateAfterBindSampledImages: int = ...,
        maxPerStageDescriptorUpdateAfterBindStorageImages: int = ...,
        maxPerStageDescriptorUpdateAfterBindInputAttachments: int = ...,
        maxPerStageUpdateAfterBindResources: int = ...,
        maxDescriptorSetUpdateAfterBindSamplers: int = ...,
        maxDescriptorSetUpdateAfterBindUniformBuffers: int = ...,
        maxDescriptorSetUpdateAfterBindUniformBuffersDynamic: int = ...,
        maxDescriptorSetUpdateAfterBindStorageBuffers: int = ...,
        maxDescriptorSetUpdateAfterBindStorageBuffersDynamic: int = ...,
        maxDescriptorSetUpdateAfterBindSampledImages: int = ...,
        maxDescriptorSetUpdateAfterBindStorageImages: int = ...,
        maxDescriptorSetUpdateAfterBindInputAttachments: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorPoolOverallocationFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorPoolOverallocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorPoolOverallocation: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDescriptorSetHostMappingFeaturesVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorSetHostMapping: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorSetHostMapping: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDeviceAddressCommandsFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceAddressCommands: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceAddressCommands: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDeviceGeneratedCommandsComputeFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceGeneratedCompute: int
    deviceGeneratedComputePipelines: int
    deviceGeneratedComputeCaptureReplay: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceGeneratedCompute: int = ...,
        deviceGeneratedComputePipelines: int = ...,
        deviceGeneratedComputeCaptureReplay: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDeviceGeneratedCommandsFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceGeneratedCommands: int
    dynamicGeneratedPipelineLayout: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceGeneratedCommands: int = ...,
        dynamicGeneratedPipelineLayout: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDeviceGeneratedCommandsFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceGeneratedCommands: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceGeneratedCommands: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDeviceGeneratedCommandsPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxIndirectPipelineCount: int
    maxIndirectShaderObjectCount: int
    maxIndirectSequenceCount: int
    maxIndirectCommandsTokenCount: int
    maxIndirectCommandsTokenOffset: int
    maxIndirectCommandsIndirectStride: int
    supportedIndirectCommandsInputModes: VkIndirectCommandsInputModeFlagsEXT
    supportedIndirectCommandsShaderStages: VkShaderStageFlags
    supportedIndirectCommandsShaderStagesPipelineBinding: VkShaderStageFlags
    supportedIndirectCommandsShaderStagesShaderBinding: VkShaderStageFlags
    deviceGeneratedCommandsTransformFeedback: int
    deviceGeneratedCommandsMultiDrawIndirectCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxIndirectPipelineCount: int = ...,
        maxIndirectShaderObjectCount: int = ...,
        maxIndirectSequenceCount: int = ...,
        maxIndirectCommandsTokenCount: int = ...,
        maxIndirectCommandsTokenOffset: int = ...,
        maxIndirectCommandsIndirectStride: int = ...,
        supportedIndirectCommandsInputModes: VkIndirectCommandsInputModeFlagsEXT = ...,
        supportedIndirectCommandsShaderStages: VkShaderStageFlags = ...,
        supportedIndirectCommandsShaderStagesPipelineBinding: VkShaderStageFlags = ...,
        supportedIndirectCommandsShaderStagesShaderBinding: VkShaderStageFlags = ...,
        deviceGeneratedCommandsTransformFeedback: int = ...,
        deviceGeneratedCommandsMultiDrawIndirectCount: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDeviceGeneratedCommandsPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxGraphicsShaderGroupCount: int
    maxIndirectSequenceCount: int
    maxIndirectCommandsTokenCount: int
    maxIndirectCommandsStreamCount: int
    maxIndirectCommandsTokenOffset: int
    maxIndirectCommandsStreamStride: int
    minSequencesCountBufferOffsetAlignment: int
    minSequencesIndexBufferOffsetAlignment: int
    minIndirectCommandsBufferOffsetAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxGraphicsShaderGroupCount: int = ...,
        maxIndirectSequenceCount: int = ...,
        maxIndirectCommandsTokenCount: int = ...,
        maxIndirectCommandsStreamCount: int = ...,
        maxIndirectCommandsTokenOffset: int = ...,
        maxIndirectCommandsStreamStride: int = ...,
        minSequencesCountBufferOffsetAlignment: int = ...,
        minSequencesIndexBufferOffsetAlignment: int = ...,
        minIndirectCommandsBufferOffsetAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDeviceMemoryReportFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceMemoryReport: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceMemoryReport: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDiagnosticsConfigFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    diagnosticsConfig: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        diagnosticsConfig: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDiscardRectanglePropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxDiscardRectangles: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxDiscardRectangles: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDisplacementMicromapFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    displacementMicromap: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        displacementMicromap: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDisplacementMicromapPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxDisplacementMicromapSubdivisionLevel: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxDisplacementMicromapSubdivisionLevel: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDriverProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    driverID: VkDriverId
    driverName: bytes
    driverInfo: bytes
    conformanceVersion: VkConformanceVersion
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        driverID: VkDriverId = ...,
        driverName: bytes | str = ...,
        driverInfo: bytes | str = ...,
        conformanceVersion: VkConformanceVersion = ...,
    ) -> None: ...

class VkPhysicalDeviceDrmPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hasPrimary: int
    hasRender: int
    primaryMajor: int
    primaryMinor: int
    renderMajor: int
    renderMinor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hasPrimary: int = ...,
        hasRender: int = ...,
        primaryMajor: int = ...,
        primaryMinor: int = ...,
        renderMajor: int = ...,
        renderMinor: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDynamicRenderingFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dynamicRendering: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dynamicRendering: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDynamicRenderingLocalReadFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dynamicRenderingLocalRead: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dynamicRenderingLocalRead: int = ...,
    ) -> None: ...

class VkPhysicalDeviceDynamicRenderingUnusedAttachmentsFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dynamicRenderingUnusedAttachments: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dynamicRenderingUnusedAttachments: int = ...,
    ) -> None: ...

class VkPhysicalDeviceElapsedTimerQueryFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    elapsedTimerQuery: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        elapsedTimerQuery: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExclusiveScissorFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    exclusiveScissor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        exclusiveScissor: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExtendedDynamicState2FeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    extendedDynamicState2: int
    extendedDynamicState2LogicOp: int
    extendedDynamicState2PatchControlPoints: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        extendedDynamicState2: int = ...,
        extendedDynamicState2LogicOp: int = ...,
        extendedDynamicState2PatchControlPoints: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExtendedDynamicState3FeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    extendedDynamicState3TessellationDomainOrigin: int
    extendedDynamicState3DepthClampEnable: int
    extendedDynamicState3PolygonMode: int
    extendedDynamicState3RasterizationSamples: int
    extendedDynamicState3SampleMask: int
    extendedDynamicState3AlphaToCoverageEnable: int
    extendedDynamicState3AlphaToOneEnable: int
    extendedDynamicState3LogicOpEnable: int
    extendedDynamicState3ColorBlendEnable: int
    extendedDynamicState3ColorBlendEquation: int
    extendedDynamicState3ColorWriteMask: int
    extendedDynamicState3RasterizationStream: int
    extendedDynamicState3ConservativeRasterizationMode: int
    extendedDynamicState3ExtraPrimitiveOverestimationSize: int
    extendedDynamicState3DepthClipEnable: int
    extendedDynamicState3SampleLocationsEnable: int
    extendedDynamicState3ColorBlendAdvanced: int
    extendedDynamicState3ProvokingVertexMode: int
    extendedDynamicState3LineRasterizationMode: int
    extendedDynamicState3LineStippleEnable: int
    extendedDynamicState3DepthClipNegativeOneToOne: int
    extendedDynamicState3ViewportWScalingEnable: int
    extendedDynamicState3ViewportSwizzle: int
    extendedDynamicState3CoverageToColorEnable: int
    extendedDynamicState3CoverageToColorLocation: int
    extendedDynamicState3CoverageModulationMode: int
    extendedDynamicState3CoverageModulationTableEnable: int
    extendedDynamicState3CoverageModulationTable: int
    extendedDynamicState3CoverageReductionMode: int
    extendedDynamicState3RepresentativeFragmentTestEnable: int
    extendedDynamicState3ShadingRateImageEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        extendedDynamicState3TessellationDomainOrigin: int = ...,
        extendedDynamicState3DepthClampEnable: int = ...,
        extendedDynamicState3PolygonMode: int = ...,
        extendedDynamicState3RasterizationSamples: int = ...,
        extendedDynamicState3SampleMask: int = ...,
        extendedDynamicState3AlphaToCoverageEnable: int = ...,
        extendedDynamicState3AlphaToOneEnable: int = ...,
        extendedDynamicState3LogicOpEnable: int = ...,
        extendedDynamicState3ColorBlendEnable: int = ...,
        extendedDynamicState3ColorBlendEquation: int = ...,
        extendedDynamicState3ColorWriteMask: int = ...,
        extendedDynamicState3RasterizationStream: int = ...,
        extendedDynamicState3ConservativeRasterizationMode: int = ...,
        extendedDynamicState3ExtraPrimitiveOverestimationSize: int = ...,
        extendedDynamicState3DepthClipEnable: int = ...,
        extendedDynamicState3SampleLocationsEnable: int = ...,
        extendedDynamicState3ColorBlendAdvanced: int = ...,
        extendedDynamicState3ProvokingVertexMode: int = ...,
        extendedDynamicState3LineRasterizationMode: int = ...,
        extendedDynamicState3LineStippleEnable: int = ...,
        extendedDynamicState3DepthClipNegativeOneToOne: int = ...,
        extendedDynamicState3ViewportWScalingEnable: int = ...,
        extendedDynamicState3ViewportSwizzle: int = ...,
        extendedDynamicState3CoverageToColorEnable: int = ...,
        extendedDynamicState3CoverageToColorLocation: int = ...,
        extendedDynamicState3CoverageModulationMode: int = ...,
        extendedDynamicState3CoverageModulationTableEnable: int = ...,
        extendedDynamicState3CoverageModulationTable: int = ...,
        extendedDynamicState3CoverageReductionMode: int = ...,
        extendedDynamicState3RepresentativeFragmentTestEnable: int = ...,
        extendedDynamicState3ShadingRateImageEnable: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExtendedDynamicState3PropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dynamicPrimitiveTopologyUnrestricted: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dynamicPrimitiveTopologyUnrestricted: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExtendedDynamicStateFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    extendedDynamicState: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        extendedDynamicState: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExtendedFlagsFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    extendedFlags: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        extendedFlags: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExtendedSparseAddressSpaceFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    extendedSparseAddressSpace: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        extendedSparseAddressSpace: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExtendedSparseAddressSpacePropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    extendedSparseAddressSpaceSize: int
    extendedSparseImageUsageFlags: VkImageUsageFlags
    extendedSparseBufferUsageFlags: VkBufferUsageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        extendedSparseAddressSpaceSize: int = ...,
        extendedSparseImageUsageFlags: VkImageUsageFlags = ...,
        extendedSparseBufferUsageFlags: VkBufferUsageFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalBufferInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkBufferCreateFlags
    usage: VkBufferUsageFlags
    handleType: VkExternalMemoryHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkBufferCreateFlags = ...,
        usage: VkBufferUsageFlags = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalComputeQueuePropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalDataSize: int
    maxExternalQueues: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalDataSize: int = ...,
        maxExternalQueues: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalFenceInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalFenceHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalFenceHandleTypeFlagBits = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalFormatResolveFeaturesANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalFormatResolve: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalFormatResolve: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalFormatResolvePropertiesANDROID(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    nullColorAttachmentWithExternalFormatResolve: int
    externalFormatResolveChromaOffsetX: VkChromaLocation
    externalFormatResolveChromaOffsetY: VkChromaLocation
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        nullColorAttachmentWithExternalFormatResolve: int = ...,
        externalFormatResolveChromaOffsetX: VkChromaLocation = ...,
        externalFormatResolveChromaOffsetY: VkChromaLocation = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalImageFormatInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalMemoryHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalMemoryHostPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minImportedHostPointerAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minImportedHostPointerAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalMemoryRDMAFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalMemoryRDMA: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalMemoryRDMA: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalMemoryScreenBufferFeaturesQNX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    screenBufferImport: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        screenBufferImport: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalSemaphoreDrmSyncobjFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    externalSemaphoreDrmSyncobj: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        externalSemaphoreDrmSyncobj: int = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalSemaphoreInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    handleType: VkExternalSemaphoreHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        handleType: VkExternalSemaphoreHandleTypeFlagBits = ...,
    ) -> None: ...

class VkPhysicalDeviceExternalTensorInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkTensorCreateFlagsARM
    pDescription: Any
    handleType: VkExternalMemoryHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkTensorCreateFlagsARM = ...,
        pDescription: VkTensorDescriptionARM | Sequence[VkTensorDescriptionARM] | Buffer | ctypes.Array[Any] | int | None = ...,
        handleType: VkExternalMemoryHandleTypeFlagBits = ...,
    ) -> None: ...

class VkPhysicalDeviceFaultFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceFault: int
    deviceFaultVendorBinary: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceFault: int = ...,
        deviceFaultVendorBinary: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFaultFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceFault: int
    deviceFaultVendorBinary: int
    deviceFaultReportMasked: int
    deviceFaultDeviceLostOnMasked: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceFault: int = ...,
        deviceFaultVendorBinary: int = ...,
        deviceFaultReportMasked: int = ...,
        deviceFaultDeviceLostOnMasked: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFaultPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxDeviceFaultCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxDeviceFaultCount: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFeatures(ctypes.Structure):
    robustBufferAccess: int
    fullDrawIndexUint32: int
    imageCubeArray: int
    independentBlend: int
    geometryShader: int
    tessellationShader: int
    sampleRateShading: int
    dualSrcBlend: int
    logicOp: int
    multiDrawIndirect: int
    drawIndirectFirstInstance: int
    depthClamp: int
    depthBiasClamp: int
    fillModeNonSolid: int
    depthBounds: int
    wideLines: int
    largePoints: int
    alphaToOne: int
    multiViewport: int
    samplerAnisotropy: int
    textureCompressionETC2: int
    textureCompressionASTC_LDR: int
    textureCompressionBC: int
    occlusionQueryPrecise: int
    pipelineStatisticsQuery: int
    vertexPipelineStoresAndAtomics: int
    fragmentStoresAndAtomics: int
    shaderTessellationAndGeometryPointSize: int
    shaderImageGatherExtended: int
    shaderStorageImageExtendedFormats: int
    shaderStorageImageMultisample: int
    shaderStorageImageReadWithoutFormat: int
    shaderStorageImageWriteWithoutFormat: int
    shaderUniformBufferArrayDynamicIndexing: int
    shaderSampledImageArrayDynamicIndexing: int
    shaderStorageBufferArrayDynamicIndexing: int
    shaderStorageImageArrayDynamicIndexing: int
    shaderClipDistance: int
    shaderCullDistance: int
    shaderFloat64: int
    shaderInt64: int
    shaderInt16: int
    shaderResourceResidency: int
    shaderResourceMinLod: int
    sparseBinding: int
    sparseResidencyBuffer: int
    sparseResidencyImage2D: int
    sparseResidencyImage3D: int
    sparseResidency2Samples: int
    sparseResidency4Samples: int
    sparseResidency8Samples: int
    sparseResidency16Samples: int
    sparseResidencyAliased: int
    variableMultisampleRate: int
    inheritedQueries: int
    def __init__(
        self,
        robustBufferAccess: int = ...,
        fullDrawIndexUint32: int = ...,
        imageCubeArray: int = ...,
        independentBlend: int = ...,
        geometryShader: int = ...,
        tessellationShader: int = ...,
        sampleRateShading: int = ...,
        dualSrcBlend: int = ...,
        logicOp: int = ...,
        multiDrawIndirect: int = ...,
        drawIndirectFirstInstance: int = ...,
        depthClamp: int = ...,
        depthBiasClamp: int = ...,
        fillModeNonSolid: int = ...,
        depthBounds: int = ...,
        wideLines: int = ...,
        largePoints: int = ...,
        alphaToOne: int = ...,
        multiViewport: int = ...,
        samplerAnisotropy: int = ...,
        textureCompressionETC2: int = ...,
        textureCompressionASTC_LDR: int = ...,
        textureCompressionBC: int = ...,
        occlusionQueryPrecise: int = ...,
        pipelineStatisticsQuery: int = ...,
        vertexPipelineStoresAndAtomics: int = ...,
        fragmentStoresAndAtomics: int = ...,
        shaderTessellationAndGeometryPointSize: int = ...,
        shaderImageGatherExtended: int = ...,
        shaderStorageImageExtendedFormats: int = ...,
        shaderStorageImageMultisample: int = ...,
        shaderStorageImageReadWithoutFormat: int = ...,
        shaderStorageImageWriteWithoutFormat: int = ...,
        shaderUniformBufferArrayDynamicIndexing: int = ...,
        shaderSampledImageArrayDynamicIndexing: int = ...,
        shaderStorageBufferArrayDynamicIndexing: int = ...,
        shaderStorageImageArrayDynamicIndexing: int = ...,
        shaderClipDistance: int = ...,
        shaderCullDistance: int = ...,
        shaderFloat64: int = ...,
        shaderInt64: int = ...,
        shaderInt16: int = ...,
        shaderResourceResidency: int = ...,
        shaderResourceMinLod: int = ...,
        sparseBinding: int = ...,
        sparseResidencyBuffer: int = ...,
        sparseResidencyImage2D: int = ...,
        sparseResidencyImage3D: int = ...,
        sparseResidency2Samples: int = ...,
        sparseResidency4Samples: int = ...,
        sparseResidency8Samples: int = ...,
        sparseResidency16Samples: int = ...,
        sparseResidencyAliased: int = ...,
        variableMultisampleRate: int = ...,
        inheritedQueries: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFeatures2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    features: VkPhysicalDeviceFeatures
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        features: VkPhysicalDeviceFeatures = ...,
    ) -> None: ...

class VkPhysicalDeviceFloatControlsProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    denormBehaviorIndependence: VkShaderFloatControlsIndependence
    roundingModeIndependence: VkShaderFloatControlsIndependence
    shaderSignedZeroInfNanPreserveFloat16: int
    shaderSignedZeroInfNanPreserveFloat32: int
    shaderSignedZeroInfNanPreserveFloat64: int
    shaderDenormPreserveFloat16: int
    shaderDenormPreserveFloat32: int
    shaderDenormPreserveFloat64: int
    shaderDenormFlushToZeroFloat16: int
    shaderDenormFlushToZeroFloat32: int
    shaderDenormFlushToZeroFloat64: int
    shaderRoundingModeRTEFloat16: int
    shaderRoundingModeRTEFloat32: int
    shaderRoundingModeRTEFloat64: int
    shaderRoundingModeRTZFloat16: int
    shaderRoundingModeRTZFloat32: int
    shaderRoundingModeRTZFloat64: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        denormBehaviorIndependence: VkShaderFloatControlsIndependence = ...,
        roundingModeIndependence: VkShaderFloatControlsIndependence = ...,
        shaderSignedZeroInfNanPreserveFloat16: int = ...,
        shaderSignedZeroInfNanPreserveFloat32: int = ...,
        shaderSignedZeroInfNanPreserveFloat64: int = ...,
        shaderDenormPreserveFloat16: int = ...,
        shaderDenormPreserveFloat32: int = ...,
        shaderDenormPreserveFloat64: int = ...,
        shaderDenormFlushToZeroFloat16: int = ...,
        shaderDenormFlushToZeroFloat32: int = ...,
        shaderDenormFlushToZeroFloat64: int = ...,
        shaderRoundingModeRTEFloat16: int = ...,
        shaderRoundingModeRTEFloat32: int = ...,
        shaderRoundingModeRTEFloat64: int = ...,
        shaderRoundingModeRTZFloat16: int = ...,
        shaderRoundingModeRTZFloat32: int = ...,
        shaderRoundingModeRTZFloat64: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFormatPackFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    formatPack: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        formatPack: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentDensityMap2FeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentDensityMapDeferred: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentDensityMapDeferred: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentDensityMap2PropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    subsampledLoads: int
    subsampledCoarseReconstructionEarlyAccess: int
    maxSubsampledArrayLayers: int
    maxDescriptorSetSubsampledSamplers: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        subsampledLoads: int = ...,
        subsampledCoarseReconstructionEarlyAccess: int = ...,
        maxSubsampledArrayLayers: int = ...,
        maxDescriptorSetSubsampledSamplers: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentDensityMapFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentDensityMap: int
    fragmentDensityMapDynamic: int
    fragmentDensityMapNonSubsampledImages: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentDensityMap: int = ...,
        fragmentDensityMapDynamic: int = ...,
        fragmentDensityMapNonSubsampledImages: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentDensityMapLayeredFeaturesVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentDensityMapLayered: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentDensityMapLayered: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentDensityMapLayeredPropertiesVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxFragmentDensityMapLayers: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxFragmentDensityMapLayers: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentDensityMapOffsetFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentDensityMapOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentDensityMapOffset: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentDensityMapOffsetPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentDensityOffsetGranularity: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentDensityOffsetGranularity: VkExtent2D = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentDensityMapPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minFragmentDensityTexelSize: VkExtent2D
    maxFragmentDensityTexelSize: VkExtent2D
    fragmentDensityInvocations: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minFragmentDensityTexelSize: VkExtent2D = ...,
        maxFragmentDensityTexelSize: VkExtent2D = ...,
        fragmentDensityInvocations: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentShaderBarycentricFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentShaderBarycentric: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentShaderBarycentric: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentShaderBarycentricPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    triStripVertexOrderIndependentOfProvokingVertex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        triStripVertexOrderIndependentOfProvokingVertex: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentShaderInterlockFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentShaderSampleInterlock: int
    fragmentShaderPixelInterlock: int
    fragmentShaderShadingRateInterlock: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentShaderSampleInterlock: int = ...,
        fragmentShaderPixelInterlock: int = ...,
        fragmentShaderShadingRateInterlock: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentShadingRateEnumsFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentShadingRateEnums: int
    supersampleFragmentShadingRates: int
    noInvocationFragmentShadingRates: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentShadingRateEnums: int = ...,
        supersampleFragmentShadingRates: int = ...,
        noInvocationFragmentShadingRates: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentShadingRateEnumsPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxFragmentShadingRateInvocationCount: VkSampleCountFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxFragmentShadingRateInvocationCount: VkSampleCountFlagBits = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentShadingRateFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineFragmentShadingRate: int
    primitiveFragmentShadingRate: int
    attachmentFragmentShadingRate: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineFragmentShadingRate: int = ...,
        primitiveFragmentShadingRate: int = ...,
        attachmentFragmentShadingRate: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentShadingRateKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sampleCounts: VkSampleCountFlags
    fragmentSize: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sampleCounts: VkSampleCountFlags = ...,
        fragmentSize: VkExtent2D = ...,
    ) -> None: ...

class VkPhysicalDeviceFragmentShadingRatePropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minFragmentShadingRateAttachmentTexelSize: VkExtent2D
    maxFragmentShadingRateAttachmentTexelSize: VkExtent2D
    maxFragmentShadingRateAttachmentTexelSizeAspectRatio: int
    primitiveFragmentShadingRateWithMultipleViewports: int
    layeredShadingRateAttachments: int
    fragmentShadingRateNonTrivialCombinerOps: int
    maxFragmentSize: VkExtent2D
    maxFragmentSizeAspectRatio: int
    maxFragmentShadingRateCoverageSamples: int
    maxFragmentShadingRateRasterizationSamples: VkSampleCountFlagBits
    fragmentShadingRateWithShaderDepthStencilWrites: int
    fragmentShadingRateWithSampleMask: int
    fragmentShadingRateWithShaderSampleMask: int
    fragmentShadingRateWithConservativeRasterization: int
    fragmentShadingRateWithFragmentShaderInterlock: int
    fragmentShadingRateWithCustomSampleLocations: int
    fragmentShadingRateStrictMultiplyCombiner: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minFragmentShadingRateAttachmentTexelSize: VkExtent2D = ...,
        maxFragmentShadingRateAttachmentTexelSize: VkExtent2D = ...,
        maxFragmentShadingRateAttachmentTexelSizeAspectRatio: int = ...,
        primitiveFragmentShadingRateWithMultipleViewports: int = ...,
        layeredShadingRateAttachments: int = ...,
        fragmentShadingRateNonTrivialCombinerOps: int = ...,
        maxFragmentSize: VkExtent2D = ...,
        maxFragmentSizeAspectRatio: int = ...,
        maxFragmentShadingRateCoverageSamples: int = ...,
        maxFragmentShadingRateRasterizationSamples: VkSampleCountFlagBits = ...,
        fragmentShadingRateWithShaderDepthStencilWrites: int = ...,
        fragmentShadingRateWithSampleMask: int = ...,
        fragmentShadingRateWithShaderSampleMask: int = ...,
        fragmentShadingRateWithConservativeRasterization: int = ...,
        fragmentShadingRateWithFragmentShaderInterlock: int = ...,
        fragmentShadingRateWithCustomSampleLocations: int = ...,
        fragmentShadingRateStrictMultiplyCombiner: int = ...,
    ) -> None: ...

class VkPhysicalDeviceFrameBoundaryFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    frameBoundary: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        frameBoundary: int = ...,
    ) -> None: ...

class VkPhysicalDeviceGlobalPriorityQueryFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    globalPriorityQuery: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        globalPriorityQuery: int = ...,
    ) -> None: ...

class VkPhysicalDeviceGpaFeaturesAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    perfCounters: int
    streamingPerfCounters: int
    sqThreadTracing: int
    clockModes: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        perfCounters: int = ...,
        streamingPerfCounters: int = ...,
        sqThreadTracing: int = ...,
        clockModes: int = ...,
    ) -> None: ...

class VkPhysicalDeviceGpaProperties2AMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    revisionId: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        revisionId: int = ...,
    ) -> None: ...

class VkPhysicalDeviceGpaPropertiesAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPhysicalDeviceGpaPropertiesFlagsAMD
    maxSqttSeBufferSize: int
    shaderEngineCount: int
    perfBlockCount: int
    pPerfBlocks: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPhysicalDeviceGpaPropertiesFlagsAMD = ...,
        maxSqttSeBufferSize: int = ...,
        shaderEngineCount: int = ...,
        perfBlockCount: int = ...,
        pPerfBlocks: Sequence[VkGpaPerfBlockPropertiesAMD] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPhysicalDeviceGraphicsPipelineLibraryFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    graphicsPipelineLibrary: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        graphicsPipelineLibrary: int = ...,
    ) -> None: ...

class VkPhysicalDeviceGraphicsPipelineLibraryPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    graphicsPipelineLibraryFastLinking: int
    graphicsPipelineLibraryIndependentInterpolationDecoration: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        graphicsPipelineLibraryFastLinking: int = ...,
        graphicsPipelineLibraryIndependentInterpolationDecoration: int = ...,
    ) -> None: ...

class VkPhysicalDeviceGroupProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    physicalDeviceCount: int
    physicalDevices: ctypes.Array[Any]
    subsetAllocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        physicalDeviceCount: int = ...,
        physicalDevices: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        subsetAllocation: int = ...,
    ) -> None: ...

class VkPhysicalDeviceHdrSmpteSt209450FeaturesGOOGLE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hdrSmpteSt209450: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hdrSmpteSt209450: int = ...,
    ) -> None: ...

class VkPhysicalDeviceHdrVividFeaturesHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hdrVivid: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., hdrVivid: int = ...) -> None: ...

class VkPhysicalDeviceHostImageCopyFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hostImageCopy: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hostImageCopy: int = ...,
    ) -> None: ...

class VkPhysicalDeviceHostImageCopyProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    copySrcLayoutCount: int
    pCopySrcLayouts: Any
    copyDstLayoutCount: int
    pCopyDstLayouts: Any
    optimalTilingLayoutUUID: ctypes.Array[Any]
    identicalMemoryTypeRequirements: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        copySrcLayoutCount: int = ...,
        pCopySrcLayouts: Sequence[VkImageLayout] | Buffer | ctypes.Array[Any] | int | None = ...,
        copyDstLayoutCount: int = ...,
        pCopyDstLayouts: Sequence[VkImageLayout] | Buffer | ctypes.Array[Any] | int | None = ...,
        optimalTilingLayoutUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        identicalMemoryTypeRequirements: int = ...,
    ) -> None: ...

class VkPhysicalDeviceHostQueryResetFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hostQueryReset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hostQueryReset: int = ...,
    ) -> None: ...

class VkPhysicalDeviceIDProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceUUID: ctypes.Array[Any]
    driverUUID: ctypes.Array[Any]
    deviceLUID: ctypes.Array[Any]
    deviceNodeMask: int
    deviceLUIDValid: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        driverUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        deviceLUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        deviceNodeMask: int = ...,
        deviceLUIDValid: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImage2DViewOf3DFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image2DViewOf3D: int
    sampler2DViewOf3D: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image2DViewOf3D: int = ...,
        sampler2DViewOf3D: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageAlignmentControlFeaturesMESA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageAlignmentControl: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageAlignmentControl: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageAlignmentControlPropertiesMESA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportedImageAlignmentMask: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportedImageAlignmentMask: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageCompressionControlFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageCompressionControl: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageCompressionControl: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageCompressionControlSwapchainFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageCompressionControlSwapchain: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageCompressionControlSwapchain: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageDrmFormatModifierInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    drmFormatModifier: int
    sharingMode: VkSharingMode
    queueFamilyIndexCount: int
    pQueueFamilyIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        drmFormatModifier: int = ...,
        sharingMode: VkSharingMode = ...,
        queueFamilyIndexCount: int = ...,
        pQueueFamilyIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPhysicalDeviceImageFormatInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    type: VkImageType
    tiling: VkImageTiling
    usage: VkImageUsageFlags
    flags: VkImageCreateFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        type: VkImageType = ...,
        tiling: VkImageTiling = ...,
        usage: VkImageUsageFlags = ...,
        flags: VkImageCreateFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceImageProcessing2FeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    textureBlockMatch2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        textureBlockMatch2: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageProcessing2PropertiesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxBlockMatchWindow: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxBlockMatchWindow: VkExtent2D = ...,
    ) -> None: ...

class VkPhysicalDeviceImageProcessing3FeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageGatherLinear: int
    imageGatherExtendedModes: int
    blockMatchExtendedClampToEdge: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageGatherLinear: int = ...,
        imageGatherExtendedModes: int = ...,
        blockMatchExtendedClampToEdge: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageProcessingFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    textureSampleWeighted: int
    textureBoxFilter: int
    textureBlockMatch: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        textureSampleWeighted: int = ...,
        textureBoxFilter: int = ...,
        textureBlockMatch: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageProcessingPropertiesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxWeightFilterPhases: int
    maxWeightFilterDimension: VkExtent2D
    maxBlockMatchRegion: VkExtent2D
    maxBoxFilterBlockSize: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxWeightFilterPhases: int = ...,
        maxWeightFilterDimension: VkExtent2D = ...,
        maxBlockMatchRegion: VkExtent2D = ...,
        maxBoxFilterBlockSize: VkExtent2D = ...,
    ) -> None: ...

class VkPhysicalDeviceImageRobustnessFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    robustImageAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        robustImageAccess: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageSlicedViewOf3DFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageSlicedViewOf3D: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageSlicedViewOf3D: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageTilingControlFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageTilingControl: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageTilingControl: int = ...,
    ) -> None: ...

class VkPhysicalDeviceImageViewImageFormatInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageViewType: VkImageViewType
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageViewType: VkImageViewType = ...,
    ) -> None: ...

class VkPhysicalDeviceImageViewMinLodFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minLod: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., minLod: int = ...) -> None: ...

class VkPhysicalDeviceImagelessFramebufferFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imagelessFramebuffer: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imagelessFramebuffer: int = ...,
    ) -> None: ...

class VkPhysicalDeviceIndexTypeUint8Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    indexTypeUint8: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        indexTypeUint8: int = ...,
    ) -> None: ...

class VkPhysicalDeviceInfoPropertiesINTEL(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceIpVersionArch: int
    deviceIpVersionRelease: int
    deviceIpVersionRevision: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceIpVersionArch: int = ...,
        deviceIpVersionRelease: int = ...,
        deviceIpVersionRevision: int = ...,
    ) -> None: ...

class VkPhysicalDeviceInheritedViewportScissorFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    inheritedViewportScissor2D: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        inheritedViewportScissor2D: int = ...,
    ) -> None: ...

class VkPhysicalDeviceInlineUniformBlockFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    inlineUniformBlock: int
    descriptorBindingInlineUniformBlockUpdateAfterBind: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        inlineUniformBlock: int = ...,
        descriptorBindingInlineUniformBlockUpdateAfterBind: int = ...,
    ) -> None: ...

class VkPhysicalDeviceInlineUniformBlockProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxInlineUniformBlockSize: int
    maxPerStageDescriptorInlineUniformBlocks: int
    maxPerStageDescriptorUpdateAfterBindInlineUniformBlocks: int
    maxDescriptorSetInlineUniformBlocks: int
    maxDescriptorSetUpdateAfterBindInlineUniformBlocks: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxInlineUniformBlockSize: int = ...,
        maxPerStageDescriptorInlineUniformBlocks: int = ...,
        maxPerStageDescriptorUpdateAfterBindInlineUniformBlocks: int = ...,
        maxDescriptorSetInlineUniformBlocks: int = ...,
        maxDescriptorSetUpdateAfterBindInlineUniformBlocks: int = ...,
    ) -> None: ...

class VkPhysicalDeviceInternallySynchronizedQueuesFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    internallySynchronizedQueues: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        internallySynchronizedQueues: int = ...,
    ) -> None: ...

class VkPhysicalDeviceInvocationMaskFeaturesHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    invocationMask: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        invocationMask: int = ...,
    ) -> None: ...

class VkPhysicalDeviceLayeredApiPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vendorID: int
    deviceID: int
    layeredAPI: VkPhysicalDeviceLayeredApiKHR
    deviceName: bytes
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vendorID: int = ...,
        deviceID: int = ...,
        layeredAPI: VkPhysicalDeviceLayeredApiKHR = ...,
        deviceName: bytes | str = ...,
    ) -> None: ...

class VkPhysicalDeviceLayeredApiPropertiesListKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    layeredApiCount: int
    pLayeredApis: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        layeredApiCount: int = ...,
        pLayeredApis: Sequence[VkPhysicalDeviceLayeredApiPropertiesKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPhysicalDeviceLayeredApiVulkanPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    properties: VkPhysicalDeviceProperties2
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        properties: VkPhysicalDeviceProperties2 = ...,
    ) -> None: ...

class VkPhysicalDeviceLayeredDriverPropertiesMSFT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    underlyingAPI: VkLayeredDriverUnderlyingApiMSFT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        underlyingAPI: VkLayeredDriverUnderlyingApiMSFT = ...,
    ) -> None: ...

class VkPhysicalDeviceLegacyDitheringFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    legacyDithering: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        legacyDithering: int = ...,
    ) -> None: ...

class VkPhysicalDeviceLegacyVertexAttributesFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    legacyVertexAttributes: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        legacyVertexAttributes: int = ...,
    ) -> None: ...

class VkPhysicalDeviceLegacyVertexAttributesPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    nativeUnalignedPerformance: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        nativeUnalignedPerformance: int = ...,
    ) -> None: ...

class VkPhysicalDeviceLimits(ctypes.Structure):
    maxImageDimension1D: int
    maxImageDimension2D: int
    maxImageDimension3D: int
    maxImageDimensionCube: int
    maxImageArrayLayers: int
    maxTexelBufferElements: int
    maxUniformBufferRange: int
    maxStorageBufferRange: int
    maxPushConstantsSize: int
    maxMemoryAllocationCount: int
    maxSamplerAllocationCount: int
    bufferImageGranularity: int
    sparseAddressSpaceSize: int
    maxBoundDescriptorSets: int
    maxPerStageDescriptorSamplers: int
    maxPerStageDescriptorUniformBuffers: int
    maxPerStageDescriptorStorageBuffers: int
    maxPerStageDescriptorSampledImages: int
    maxPerStageDescriptorStorageImages: int
    maxPerStageDescriptorInputAttachments: int
    maxPerStageResources: int
    maxDescriptorSetSamplers: int
    maxDescriptorSetUniformBuffers: int
    maxDescriptorSetUniformBuffersDynamic: int
    maxDescriptorSetStorageBuffers: int
    maxDescriptorSetStorageBuffersDynamic: int
    maxDescriptorSetSampledImages: int
    maxDescriptorSetStorageImages: int
    maxDescriptorSetInputAttachments: int
    maxVertexInputAttributes: int
    maxVertexInputBindings: int
    maxVertexInputAttributeOffset: int
    maxVertexInputBindingStride: int
    maxVertexOutputComponents: int
    maxTessellationGenerationLevel: int
    maxTessellationPatchSize: int
    maxTessellationControlPerVertexInputComponents: int
    maxTessellationControlPerVertexOutputComponents: int
    maxTessellationControlPerPatchOutputComponents: int
    maxTessellationControlTotalOutputComponents: int
    maxTessellationEvaluationInputComponents: int
    maxTessellationEvaluationOutputComponents: int
    maxGeometryShaderInvocations: int
    maxGeometryInputComponents: int
    maxGeometryOutputComponents: int
    maxGeometryOutputVertices: int
    maxGeometryTotalOutputComponents: int
    maxFragmentInputComponents: int
    maxFragmentOutputAttachments: int
    maxFragmentDualSrcAttachments: int
    maxFragmentCombinedOutputResources: int
    maxComputeSharedMemorySize: int
    maxComputeWorkGroupCount: ctypes.Array[Any]
    maxComputeWorkGroupInvocations: int
    maxComputeWorkGroupSize: ctypes.Array[Any]
    subPixelPrecisionBits: int
    subTexelPrecisionBits: int
    mipmapPrecisionBits: int
    maxDrawIndexedIndexValue: int
    maxDrawIndirectCount: int
    maxSamplerLodBias: float
    maxSamplerAnisotropy: float
    maxViewports: int
    maxViewportDimensions: ctypes.Array[Any]
    viewportBoundsRange: ctypes.Array[Any]
    viewportSubPixelBits: int
    minMemoryMapAlignment: int
    minTexelBufferOffsetAlignment: int
    minUniformBufferOffsetAlignment: int
    minStorageBufferOffsetAlignment: int
    minTexelOffset: int
    maxTexelOffset: int
    minTexelGatherOffset: int
    maxTexelGatherOffset: int
    minInterpolationOffset: float
    maxInterpolationOffset: float
    subPixelInterpolationOffsetBits: int
    maxFramebufferWidth: int
    maxFramebufferHeight: int
    maxFramebufferLayers: int
    framebufferColorSampleCounts: VkSampleCountFlags
    framebufferDepthSampleCounts: VkSampleCountFlags
    framebufferStencilSampleCounts: VkSampleCountFlags
    framebufferNoAttachmentsSampleCounts: VkSampleCountFlags
    maxColorAttachments: int
    sampledImageColorSampleCounts: VkSampleCountFlags
    sampledImageIntegerSampleCounts: VkSampleCountFlags
    sampledImageDepthSampleCounts: VkSampleCountFlags
    sampledImageStencilSampleCounts: VkSampleCountFlags
    storageImageSampleCounts: VkSampleCountFlags
    maxSampleMaskWords: int
    timestampComputeAndGraphics: int
    timestampPeriod: float
    maxClipDistances: int
    maxCullDistances: int
    maxCombinedClipAndCullDistances: int
    discreteQueuePriorities: int
    pointSizeRange: ctypes.Array[Any]
    lineWidthRange: ctypes.Array[Any]
    pointSizeGranularity: float
    lineWidthGranularity: float
    strictLines: int
    standardSampleLocations: int
    optimalBufferCopyOffsetAlignment: int
    optimalBufferCopyRowPitchAlignment: int
    nonCoherentAtomSize: int
    def __init__(
        self,
        maxImageDimension1D: int = ...,
        maxImageDimension2D: int = ...,
        maxImageDimension3D: int = ...,
        maxImageDimensionCube: int = ...,
        maxImageArrayLayers: int = ...,
        maxTexelBufferElements: int = ...,
        maxUniformBufferRange: int = ...,
        maxStorageBufferRange: int = ...,
        maxPushConstantsSize: int = ...,
        maxMemoryAllocationCount: int = ...,
        maxSamplerAllocationCount: int = ...,
        bufferImageGranularity: int = ...,
        sparseAddressSpaceSize: int = ...,
        maxBoundDescriptorSets: int = ...,
        maxPerStageDescriptorSamplers: int = ...,
        maxPerStageDescriptorUniformBuffers: int = ...,
        maxPerStageDescriptorStorageBuffers: int = ...,
        maxPerStageDescriptorSampledImages: int = ...,
        maxPerStageDescriptorStorageImages: int = ...,
        maxPerStageDescriptorInputAttachments: int = ...,
        maxPerStageResources: int = ...,
        maxDescriptorSetSamplers: int = ...,
        maxDescriptorSetUniformBuffers: int = ...,
        maxDescriptorSetUniformBuffersDynamic: int = ...,
        maxDescriptorSetStorageBuffers: int = ...,
        maxDescriptorSetStorageBuffersDynamic: int = ...,
        maxDescriptorSetSampledImages: int = ...,
        maxDescriptorSetStorageImages: int = ...,
        maxDescriptorSetInputAttachments: int = ...,
        maxVertexInputAttributes: int = ...,
        maxVertexInputBindings: int = ...,
        maxVertexInputAttributeOffset: int = ...,
        maxVertexInputBindingStride: int = ...,
        maxVertexOutputComponents: int = ...,
        maxTessellationGenerationLevel: int = ...,
        maxTessellationPatchSize: int = ...,
        maxTessellationControlPerVertexInputComponents: int = ...,
        maxTessellationControlPerVertexOutputComponents: int = ...,
        maxTessellationControlPerPatchOutputComponents: int = ...,
        maxTessellationControlTotalOutputComponents: int = ...,
        maxTessellationEvaluationInputComponents: int = ...,
        maxTessellationEvaluationOutputComponents: int = ...,
        maxGeometryShaderInvocations: int = ...,
        maxGeometryInputComponents: int = ...,
        maxGeometryOutputComponents: int = ...,
        maxGeometryOutputVertices: int = ...,
        maxGeometryTotalOutputComponents: int = ...,
        maxFragmentInputComponents: int = ...,
        maxFragmentOutputAttachments: int = ...,
        maxFragmentDualSrcAttachments: int = ...,
        maxFragmentCombinedOutputResources: int = ...,
        maxComputeSharedMemorySize: int = ...,
        maxComputeWorkGroupCount: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxComputeWorkGroupInvocations: int = ...,
        maxComputeWorkGroupSize: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        subPixelPrecisionBits: int = ...,
        subTexelPrecisionBits: int = ...,
        mipmapPrecisionBits: int = ...,
        maxDrawIndexedIndexValue: int = ...,
        maxDrawIndirectCount: int = ...,
        maxSamplerLodBias: float = ...,
        maxSamplerAnisotropy: float = ...,
        maxViewports: int = ...,
        maxViewportDimensions: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        viewportBoundsRange: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        viewportSubPixelBits: int = ...,
        minMemoryMapAlignment: int = ...,
        minTexelBufferOffsetAlignment: int = ...,
        minUniformBufferOffsetAlignment: int = ...,
        minStorageBufferOffsetAlignment: int = ...,
        minTexelOffset: int = ...,
        maxTexelOffset: int = ...,
        minTexelGatherOffset: int = ...,
        maxTexelGatherOffset: int = ...,
        minInterpolationOffset: float = ...,
        maxInterpolationOffset: float = ...,
        subPixelInterpolationOffsetBits: int = ...,
        maxFramebufferWidth: int = ...,
        maxFramebufferHeight: int = ...,
        maxFramebufferLayers: int = ...,
        framebufferColorSampleCounts: VkSampleCountFlags = ...,
        framebufferDepthSampleCounts: VkSampleCountFlags = ...,
        framebufferStencilSampleCounts: VkSampleCountFlags = ...,
        framebufferNoAttachmentsSampleCounts: VkSampleCountFlags = ...,
        maxColorAttachments: int = ...,
        sampledImageColorSampleCounts: VkSampleCountFlags = ...,
        sampledImageIntegerSampleCounts: VkSampleCountFlags = ...,
        sampledImageDepthSampleCounts: VkSampleCountFlags = ...,
        sampledImageStencilSampleCounts: VkSampleCountFlags = ...,
        storageImageSampleCounts: VkSampleCountFlags = ...,
        maxSampleMaskWords: int = ...,
        timestampComputeAndGraphics: int = ...,
        timestampPeriod: float = ...,
        maxClipDistances: int = ...,
        maxCullDistances: int = ...,
        maxCombinedClipAndCullDistances: int = ...,
        discreteQueuePriorities: int = ...,
        pointSizeRange: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        lineWidthRange: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        pointSizeGranularity: float = ...,
        lineWidthGranularity: float = ...,
        strictLines: int = ...,
        standardSampleLocations: int = ...,
        optimalBufferCopyOffsetAlignment: int = ...,
        optimalBufferCopyRowPitchAlignment: int = ...,
        nonCoherentAtomSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceLineRasterizationFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rectangularLines: int
    bresenhamLines: int
    smoothLines: int
    stippledRectangularLines: int
    stippledBresenhamLines: int
    stippledSmoothLines: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rectangularLines: int = ...,
        bresenhamLines: int = ...,
        smoothLines: int = ...,
        stippledRectangularLines: int = ...,
        stippledBresenhamLines: int = ...,
        stippledSmoothLines: int = ...,
    ) -> None: ...

class VkPhysicalDeviceLineRasterizationProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    lineSubPixelPrecisionBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        lineSubPixelPrecisionBits: int = ...,
    ) -> None: ...

class VkPhysicalDeviceLinearColorAttachmentFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    linearColorAttachment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        linearColorAttachment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance10FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance10: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance10: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance10PropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rgba4OpaqueBlackSwizzled: int
    resolveSrgbFormatAppliesTransferFunction: int
    resolveSrgbFormatSupportsTransferFunctionControl: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rgba4OpaqueBlackSwizzled: int = ...,
        resolveSrgbFormatAppliesTransferFunction: int = ...,
        resolveSrgbFormatSupportsTransferFunctionControl: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance11FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance11: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance11: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance12FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance12: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance12: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance12PropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxInputAttachmentIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxInputAttachmentIndex: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance3Properties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxPerSetDescriptors: int
    maxMemoryAllocationSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxPerSetDescriptors: int = ...,
        maxMemoryAllocationSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance4Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance4: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance4: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance4Properties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxBufferSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxBufferSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance5Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance5: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance5: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance5Properties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    earlyFragmentMultisampleCoverageAfterSampleCounting: int
    earlyFragmentSampleMaskTestBeforeSampleCounting: int
    depthStencilSwizzleOneSupport: int
    polygonModePointSize: int
    nonStrictSinglePixelWideLinesUseParallelogram: int
    nonStrictWideLinesUseParallelogram: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        earlyFragmentMultisampleCoverageAfterSampleCounting: int = ...,
        earlyFragmentSampleMaskTestBeforeSampleCounting: int = ...,
        depthStencilSwizzleOneSupport: int = ...,
        polygonModePointSize: int = ...,
        nonStrictSinglePixelWideLinesUseParallelogram: int = ...,
        nonStrictWideLinesUseParallelogram: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance6Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance6: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance6: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance6Properties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    blockTexelViewCompatibleMultipleLayers: int
    maxCombinedImageSamplerDescriptorCount: int
    fragmentShadingRateClampCombinerInputs: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        blockTexelViewCompatibleMultipleLayers: int = ...,
        maxCombinedImageSamplerDescriptorCount: int = ...,
        fragmentShadingRateClampCombinerInputs: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance7FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance7: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance7: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance7PropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    robustFragmentShadingRateAttachmentAccess: int
    separateDepthStencilAttachmentAccess: int
    maxDescriptorSetTotalUniformBuffersDynamic: int
    maxDescriptorSetTotalStorageBuffersDynamic: int
    maxDescriptorSetTotalBuffersDynamic: int
    maxDescriptorSetUpdateAfterBindTotalUniformBuffersDynamic: int
    maxDescriptorSetUpdateAfterBindTotalStorageBuffersDynamic: int
    maxDescriptorSetUpdateAfterBindTotalBuffersDynamic: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        robustFragmentShadingRateAttachmentAccess: int = ...,
        separateDepthStencilAttachmentAccess: int = ...,
        maxDescriptorSetTotalUniformBuffersDynamic: int = ...,
        maxDescriptorSetTotalStorageBuffersDynamic: int = ...,
        maxDescriptorSetTotalBuffersDynamic: int = ...,
        maxDescriptorSetUpdateAfterBindTotalUniformBuffersDynamic: int = ...,
        maxDescriptorSetUpdateAfterBindTotalStorageBuffersDynamic: int = ...,
        maxDescriptorSetUpdateAfterBindTotalBuffersDynamic: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance8FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance8: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance8: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance9FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maintenance9: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maintenance9: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMaintenance9PropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    image2DViewOf3DSparse: int
    defaultVertexAttributeValue: VkDefaultVertexAttributeValueKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        image2DViewOf3DSparse: int = ...,
        defaultVertexAttributeValue: VkDefaultVertexAttributeValueKHR = ...,
    ) -> None: ...

class VkPhysicalDeviceMapMemoryPlacedFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryMapPlaced: int
    memoryMapRangePlaced: int
    memoryUnmapReserve: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryMapPlaced: int = ...,
        memoryMapRangePlaced: int = ...,
        memoryUnmapReserve: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMapMemoryPlacedPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minPlacedMemoryMapAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minPlacedMemoryMapAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMemoryBudgetPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    heapBudget: ctypes.Array[Any]
    heapUsage: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        heapBudget: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        heapUsage: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPhysicalDeviceMemoryDecompressionFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryDecompression: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryDecompression: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMemoryDecompressionPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    decompressionMethods: VkMemoryDecompressionMethodFlagsEXT
    maxDecompressionIndirectCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        decompressionMethods: VkMemoryDecompressionMethodFlagsEXT = ...,
        maxDecompressionIndirectCount: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMemoryPriorityFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryPriority: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryPriority: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMemoryProperties(ctypes.Structure):
    memoryTypeCount: int
    memoryTypes: ctypes.Array[Any]
    memoryHeapCount: int
    memoryHeaps: ctypes.Array[Any]
    def __init__(
        self,
        memoryTypeCount: int = ...,
        memoryTypes: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        memoryHeapCount: int = ...,
        memoryHeaps: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPhysicalDeviceMemoryProperties2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryProperties: VkPhysicalDeviceMemoryProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryProperties: VkPhysicalDeviceMemoryProperties = ...,
    ) -> None: ...

class VkPhysicalDeviceMeshShaderFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    taskShader: int
    meshShader: int
    multiviewMeshShader: int
    primitiveFragmentShadingRateMeshShader: int
    meshShaderQueries: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        taskShader: int = ...,
        meshShader: int = ...,
        multiviewMeshShader: int = ...,
        primitiveFragmentShadingRateMeshShader: int = ...,
        meshShaderQueries: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMeshShaderFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    taskShader: int
    meshShader: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        taskShader: int = ...,
        meshShader: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMeshShaderPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxTaskWorkGroupTotalCount: int
    maxTaskWorkGroupCount: ctypes.Array[Any]
    maxTaskWorkGroupInvocations: int
    maxTaskWorkGroupSize: ctypes.Array[Any]
    maxTaskPayloadSize: int
    maxTaskSharedMemorySize: int
    maxTaskPayloadAndSharedMemorySize: int
    maxMeshWorkGroupTotalCount: int
    maxMeshWorkGroupCount: ctypes.Array[Any]
    maxMeshWorkGroupInvocations: int
    maxMeshWorkGroupSize: ctypes.Array[Any]
    maxMeshSharedMemorySize: int
    maxMeshPayloadAndSharedMemorySize: int
    maxMeshOutputMemorySize: int
    maxMeshPayloadAndOutputMemorySize: int
    maxMeshOutputComponents: int
    maxMeshOutputVertices: int
    maxMeshOutputPrimitives: int
    maxMeshOutputLayers: int
    maxMeshMultiviewViewCount: int
    meshOutputPerVertexGranularity: int
    meshOutputPerPrimitiveGranularity: int
    maxPreferredTaskWorkGroupInvocations: int
    maxPreferredMeshWorkGroupInvocations: int
    prefersLocalInvocationVertexOutput: int
    prefersLocalInvocationPrimitiveOutput: int
    prefersCompactVertexOutput: int
    prefersCompactPrimitiveOutput: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxTaskWorkGroupTotalCount: int = ...,
        maxTaskWorkGroupCount: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxTaskWorkGroupInvocations: int = ...,
        maxTaskWorkGroupSize: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxTaskPayloadSize: int = ...,
        maxTaskSharedMemorySize: int = ...,
        maxTaskPayloadAndSharedMemorySize: int = ...,
        maxMeshWorkGroupTotalCount: int = ...,
        maxMeshWorkGroupCount: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxMeshWorkGroupInvocations: int = ...,
        maxMeshWorkGroupSize: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxMeshSharedMemorySize: int = ...,
        maxMeshPayloadAndSharedMemorySize: int = ...,
        maxMeshOutputMemorySize: int = ...,
        maxMeshPayloadAndOutputMemorySize: int = ...,
        maxMeshOutputComponents: int = ...,
        maxMeshOutputVertices: int = ...,
        maxMeshOutputPrimitives: int = ...,
        maxMeshOutputLayers: int = ...,
        maxMeshMultiviewViewCount: int = ...,
        meshOutputPerVertexGranularity: int = ...,
        meshOutputPerPrimitiveGranularity: int = ...,
        maxPreferredTaskWorkGroupInvocations: int = ...,
        maxPreferredMeshWorkGroupInvocations: int = ...,
        prefersLocalInvocationVertexOutput: int = ...,
        prefersLocalInvocationPrimitiveOutput: int = ...,
        prefersCompactVertexOutput: int = ...,
        prefersCompactPrimitiveOutput: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMeshShaderPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxDrawMeshTasksCount: int
    maxTaskWorkGroupInvocations: int
    maxTaskWorkGroupSize: ctypes.Array[Any]
    maxTaskTotalMemorySize: int
    maxTaskOutputCount: int
    maxMeshWorkGroupInvocations: int
    maxMeshWorkGroupSize: ctypes.Array[Any]
    maxMeshTotalMemorySize: int
    maxMeshOutputVertices: int
    maxMeshOutputPrimitives: int
    maxMeshMultiviewViewCount: int
    meshOutputPerVertexGranularity: int
    meshOutputPerPrimitiveGranularity: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxDrawMeshTasksCount: int = ...,
        maxTaskWorkGroupInvocations: int = ...,
        maxTaskWorkGroupSize: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxTaskTotalMemorySize: int = ...,
        maxTaskOutputCount: int = ...,
        maxMeshWorkGroupInvocations: int = ...,
        maxMeshWorkGroupSize: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxMeshTotalMemorySize: int = ...,
        maxMeshOutputVertices: int = ...,
        maxMeshOutputPrimitives: int = ...,
        maxMeshMultiviewViewCount: int = ...,
        meshOutputPerVertexGranularity: int = ...,
        meshOutputPerPrimitiveGranularity: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultiDrawFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multiDraw: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multiDraw: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultiDrawPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxMultiDrawCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxMultiDrawCount: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultiLevelAccelerationStructureFeaturesAMDX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multiLevelAccelerationStructure: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multiLevelAccelerationStructure: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultisampledRenderToSingleSampledFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multisampledRenderToSingleSampled: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multisampledRenderToSingleSampled: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultisampledRenderToSwapchainFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multisampledRenderToSwapchain: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multisampledRenderToSwapchain: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultiviewFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multiview: int
    multiviewGeometryShader: int
    multiviewTessellationShader: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multiview: int = ...,
        multiviewGeometryShader: int = ...,
        multiviewTessellationShader: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultiviewPerViewAttributesPropertiesNVX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    perViewPositionAllComponents: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        perViewPositionAllComponents: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultiviewPerViewRenderAreasFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multiviewPerViewRenderAreas: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multiviewPerViewRenderAreas: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultiviewPerViewViewportsFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multiviewPerViewViewports: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multiviewPerViewViewports: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMultiviewProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxMultiviewViewCount: int
    maxMultiviewInstanceIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxMultiviewViewCount: int = ...,
        maxMultiviewInstanceIndex: int = ...,
    ) -> None: ...

class VkPhysicalDeviceMutableDescriptorTypeFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mutableDescriptorType: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mutableDescriptorType: int = ...,
    ) -> None: ...

class VkPhysicalDeviceNestedCommandBufferFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    nestedCommandBuffer: int
    nestedCommandBufferRendering: int
    nestedCommandBufferSimultaneousUse: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        nestedCommandBuffer: int = ...,
        nestedCommandBufferRendering: int = ...,
        nestedCommandBufferSimultaneousUse: int = ...,
    ) -> None: ...

class VkPhysicalDeviceNestedCommandBufferPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxCommandBufferNestingLevel: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxCommandBufferNestingLevel: int = ...,
    ) -> None: ...

class VkPhysicalDeviceNonSeamlessCubeMapFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    nonSeamlessCubeMap: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        nonSeamlessCubeMap: int = ...,
    ) -> None: ...

class VkPhysicalDeviceOpacityMicromapFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    micromap: int
    micromapCaptureReplay: int
    micromapHostCommands: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        micromap: int = ...,
        micromapCaptureReplay: int = ...,
        micromapHostCommands: int = ...,
    ) -> None: ...

class VkPhysicalDeviceOpacityMicromapFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    micromap: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., micromap: int = ...) -> None: ...

class VkPhysicalDeviceOpacityMicromapPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxOpacity2StateSubdivisionLevel: int
    maxOpacity4StateSubdivisionLevel: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxOpacity2StateSubdivisionLevel: int = ...,
        maxOpacity4StateSubdivisionLevel: int = ...,
    ) -> None: ...

class VkPhysicalDeviceOpacityMicromapPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxOpacity2StateSubdivisionLevel: int
    maxOpacity4StateSubdivisionLevel: int
    maxOpacityLossy4StateSubdivisionLevel: int
    maxMicromapTriangles: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxOpacity2StateSubdivisionLevel: int = ...,
        maxOpacity4StateSubdivisionLevel: int = ...,
        maxOpacityLossy4StateSubdivisionLevel: int = ...,
        maxMicromapTriangles: int = ...,
    ) -> None: ...

class VkPhysicalDeviceOpticalFlowFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    opticalFlow: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        opticalFlow: int = ...,
    ) -> None: ...

class VkPhysicalDeviceOpticalFlowPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportedOutputGridSizes: VkOpticalFlowGridSizeFlagsNV
    supportedHintGridSizes: VkOpticalFlowGridSizeFlagsNV
    hintSupported: int
    costSupported: int
    bidirectionalFlowSupported: int
    globalFlowSupported: int
    minWidth: int
    minHeight: int
    maxWidth: int
    maxHeight: int
    maxNumRegionsOfInterest: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportedOutputGridSizes: VkOpticalFlowGridSizeFlagsNV = ...,
        supportedHintGridSizes: VkOpticalFlowGridSizeFlagsNV = ...,
        hintSupported: int = ...,
        costSupported: int = ...,
        bidirectionalFlowSupported: int = ...,
        globalFlowSupported: int = ...,
        minWidth: int = ...,
        minHeight: int = ...,
        maxWidth: int = ...,
        maxHeight: int = ...,
        maxNumRegionsOfInterest: int = ...,
    ) -> None: ...

class VkPhysicalDevicePCIBusInfoPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pciDomain: int
    pciBus: int
    pciDevice: int
    pciFunction: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pciDomain: int = ...,
        pciBus: int = ...,
        pciDevice: int = ...,
        pciFunction: int = ...,
    ) -> None: ...

class VkPhysicalDevicePageableDeviceLocalMemoryFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pageableDeviceLocalMemory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pageableDeviceLocalMemory: int = ...,
    ) -> None: ...

class VkPhysicalDevicePartitionedAccelerationStructureFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    partitionedAccelerationStructure: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        partitionedAccelerationStructure: int = ...,
    ) -> None: ...

class VkPhysicalDevicePartitionedAccelerationStructurePropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxPartitionCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxPartitionCount: int = ...,
    ) -> None: ...

class VkPhysicalDevicePerStageDescriptorSetFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    perStageDescriptorSet: int
    dynamicPipelineLayout: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        perStageDescriptorSet: int = ...,
        dynamicPipelineLayout: int = ...,
    ) -> None: ...

class VkPhysicalDevicePerformanceCountersByRegionFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    performanceCountersByRegion: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        performanceCountersByRegion: int = ...,
    ) -> None: ...

class VkPhysicalDevicePerformanceCountersByRegionPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxPerRegionPerformanceCounters: int
    performanceCounterRegionSize: VkExtent2D
    rowStrideAlignment: int
    regionAlignment: int
    identityTransformOrder: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxPerRegionPerformanceCounters: int = ...,
        performanceCounterRegionSize: VkExtent2D = ...,
        rowStrideAlignment: int = ...,
        regionAlignment: int = ...,
        identityTransformOrder: int = ...,
    ) -> None: ...

class VkPhysicalDevicePerformanceQueryFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    performanceCounterQueryPools: int
    performanceCounterMultipleQueryPools: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        performanceCounterQueryPools: int = ...,
        performanceCounterMultipleQueryPools: int = ...,
    ) -> None: ...

class VkPhysicalDevicePerformanceQueryPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    allowCommandBufferQueryCopies: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        allowCommandBufferQueryCopies: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineBinaryFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineBinaries: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineBinaries: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineBinaryPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineBinaryInternalCache: int
    pipelineBinaryInternalCacheControl: int
    pipelineBinaryPrefersInternalCache: int
    pipelineBinaryPrecompiledInternalCache: int
    pipelineBinaryCompressedData: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineBinaryInternalCache: int = ...,
        pipelineBinaryInternalCacheControl: int = ...,
        pipelineBinaryPrefersInternalCache: int = ...,
        pipelineBinaryPrecompiledInternalCache: int = ...,
        pipelineBinaryCompressedData: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineCacheIncrementalModeFeaturesSEC(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineCacheIncrementalMode: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineCacheIncrementalMode: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineCreationCacheControlFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineCreationCacheControl: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineCreationCacheControl: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineExecutablePropertiesFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineExecutableInfo: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineExecutableInfo: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineLibraryGroupHandlesFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineLibraryGroupHandles: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineLibraryGroupHandles: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineOpacityMicromapFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineOpacityMicromap: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineOpacityMicromap: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelinePropertiesFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelinePropertiesIdentifier: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelinePropertiesIdentifier: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineProtectedAccessFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineProtectedAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineProtectedAccess: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineRobustnessFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineRobustness: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineRobustness: int = ...,
    ) -> None: ...

class VkPhysicalDevicePipelineRobustnessProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    defaultRobustnessStorageBuffers: VkPipelineRobustnessBufferBehavior
    defaultRobustnessUniformBuffers: VkPipelineRobustnessBufferBehavior
    defaultRobustnessVertexInputs: VkPipelineRobustnessBufferBehavior
    defaultRobustnessImages: VkPipelineRobustnessImageBehavior
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        defaultRobustnessStorageBuffers: VkPipelineRobustnessBufferBehavior = ...,
        defaultRobustnessUniformBuffers: VkPipelineRobustnessBufferBehavior = ...,
        defaultRobustnessVertexInputs: VkPipelineRobustnessBufferBehavior = ...,
        defaultRobustnessImages: VkPipelineRobustnessImageBehavior = ...,
    ) -> None: ...

class VkPhysicalDevicePointClippingProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pointClippingBehavior: VkPointClippingBehavior
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pointClippingBehavior: VkPointClippingBehavior = ...,
    ) -> None: ...

class VkPhysicalDevicePresentBarrierFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentBarrier: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentBarrier: int = ...,
    ) -> None: ...

class VkPhysicalDevicePresentId2FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentId2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentId2: int = ...,
    ) -> None: ...

class VkPhysicalDevicePresentIdFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentId: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentId: int = ...,
    ) -> None: ...

class VkPhysicalDevicePresentMeteringFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentMetering: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentMetering: int = ...,
    ) -> None: ...

class VkPhysicalDevicePresentModeFifoLatestReadyFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentModeFifoLatestReady: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentModeFifoLatestReady: int = ...,
    ) -> None: ...

class VkPhysicalDevicePresentTimingFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentTiming: int
    presentAtAbsoluteTime: int
    presentAtRelativeTime: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentTiming: int = ...,
        presentAtAbsoluteTime: int = ...,
        presentAtRelativeTime: int = ...,
    ) -> None: ...

class VkPhysicalDevicePresentWait2FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentWait2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentWait2: int = ...,
    ) -> None: ...

class VkPhysicalDevicePresentWaitFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentWait: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentWait: int = ...,
    ) -> None: ...

class VkPhysicalDevicePrimitiveRestartIndexFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    primitiveRestartIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        primitiveRestartIndex: int = ...,
    ) -> None: ...

class VkPhysicalDevicePrimitiveTopologyListRestartFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    primitiveTopologyListRestart: int
    primitiveTopologyPatchListRestart: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        primitiveTopologyListRestart: int = ...,
        primitiveTopologyPatchListRestart: int = ...,
    ) -> None: ...

class VkPhysicalDevicePrimitivesGeneratedQueryFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    primitivesGeneratedQuery: int
    primitivesGeneratedQueryWithRasterizerDiscard: int
    primitivesGeneratedQueryWithNonZeroStreams: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        primitivesGeneratedQuery: int = ...,
        primitivesGeneratedQueryWithRasterizerDiscard: int = ...,
        primitivesGeneratedQueryWithNonZeroStreams: int = ...,
    ) -> None: ...

class VkPhysicalDevicePrivateDataBaseHandleFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    privateDataBaseHandle: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        privateDataBaseHandle: int = ...,
    ) -> None: ...

class VkPhysicalDevicePrivateDataFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    privateData: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        privateData: int = ...,
    ) -> None: ...

class VkPhysicalDeviceProperties(ctypes.Structure):
    apiVersion: int
    driverVersion: int
    vendorID: int
    deviceID: int
    deviceType: VkPhysicalDeviceType
    deviceName: bytes
    pipelineCacheUUID: ctypes.Array[Any]
    limits: VkPhysicalDeviceLimits
    sparseProperties: VkPhysicalDeviceSparseProperties
    def __init__(
        self,
        apiVersion: int = ...,
        driverVersion: int = ...,
        vendorID: int = ...,
        deviceID: int = ...,
        deviceType: VkPhysicalDeviceType = ...,
        deviceName: bytes | str = ...,
        pipelineCacheUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        limits: VkPhysicalDeviceLimits = ...,
        sparseProperties: VkPhysicalDeviceSparseProperties = ...,
    ) -> None: ...

class VkPhysicalDeviceProperties2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    properties: VkPhysicalDeviceProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        properties: VkPhysicalDeviceProperties = ...,
    ) -> None: ...

class VkPhysicalDeviceProtectedMemoryFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    protectedMemory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        protectedMemory: int = ...,
    ) -> None: ...

class VkPhysicalDeviceProtectedMemoryProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    protectedNoFault: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        protectedNoFault: int = ...,
    ) -> None: ...

class VkPhysicalDeviceProvokingVertexFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    provokingVertexLast: int
    transformFeedbackPreservesProvokingVertex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        provokingVertexLast: int = ...,
        transformFeedbackPreservesProvokingVertex: int = ...,
    ) -> None: ...

class VkPhysicalDeviceProvokingVertexPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    provokingVertexModePerPipeline: int
    transformFeedbackPreservesTriangleFanProvokingVertex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        provokingVertexModePerPipeline: int = ...,
        transformFeedbackPreservesTriangleFanProvokingVertex: int = ...,
    ) -> None: ...

class VkPhysicalDevicePushConstantBankFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pushConstantBank: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pushConstantBank: int = ...,
    ) -> None: ...

class VkPhysicalDevicePushConstantBankPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxGraphicsPushConstantBanks: int
    maxComputePushConstantBanks: int
    maxGraphicsPushDataBanks: int
    maxComputePushDataBanks: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxGraphicsPushConstantBanks: int = ...,
        maxComputePushConstantBanks: int = ...,
        maxGraphicsPushDataBanks: int = ...,
        maxComputePushDataBanks: int = ...,
    ) -> None: ...

class VkPhysicalDevicePushDescriptorProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxPushDescriptors: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxPushDescriptors: int = ...,
    ) -> None: ...

class VkPhysicalDeviceQueueFamilyDataGraphProcessingEngineInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queueFamilyIndex: int
    engineType: VkPhysicalDeviceDataGraphProcessingEngineTypeARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queueFamilyIndex: int = ...,
        engineType: VkPhysicalDeviceDataGraphProcessingEngineTypeARM = ...,
    ) -> None: ...

class VkPhysicalDeviceQueuePerfHintFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queuePerfHint: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queuePerfHint: int = ...,
    ) -> None: ...

class VkPhysicalDeviceQueuePerfHintPropertiesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportedQueues: VkQueueFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportedQueues: VkQueueFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceRGBA10X6FormatsFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    formatRgba10x6WithoutYCbCrSampler: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        formatRgba10x6WithoutYCbCrSampler: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRasterizationOrderAttachmentAccessFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rasterizationOrderColorAttachmentAccess: int
    rasterizationOrderDepthAttachmentAccess: int
    rasterizationOrderStencilAttachmentAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rasterizationOrderColorAttachmentAccess: int = ...,
        rasterizationOrderDepthAttachmentAccess: int = ...,
        rasterizationOrderStencilAttachmentAccess: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRawAccessChainsFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderRawAccessChains: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderRawAccessChains: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayQueryFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayQuery: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., rayQuery: int = ...) -> None: ...

class VkPhysicalDeviceRayTracingInvocationReorderFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingInvocationReorder: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingInvocationReorder: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingInvocationReorderFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingInvocationReorder: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingInvocationReorder: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingInvocationReorderPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingInvocationReorderReorderingHint: VkRayTracingInvocationReorderModeEXT
    maxShaderBindingTableRecordIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingInvocationReorderReorderingHint: VkRayTracingInvocationReorderModeEXT = ...,
        maxShaderBindingTableRecordIndex: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingInvocationReorderPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingInvocationReorderReorderingHint: VkRayTracingInvocationReorderModeEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingInvocationReorderReorderingHint: VkRayTracingInvocationReorderModeEXT = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingLinearSweptSpheresFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    spheres: int
    linearSweptSpheres: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        spheres: int = ...,
        linearSweptSpheres: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingMaintenance1FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingMaintenance1: int
    rayTracingPipelineTraceRaysIndirect2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingMaintenance1: int = ...,
        rayTracingPipelineTraceRaysIndirect2: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingMotionBlurFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingMotionBlur: int
    rayTracingMotionBlurPipelineTraceRaysIndirect: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingMotionBlur: int = ...,
        rayTracingMotionBlurPipelineTraceRaysIndirect: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingPipelineFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingPipeline: int
    rayTracingPipelineShaderGroupHandleCaptureReplay: int
    rayTracingPipelineShaderGroupHandleCaptureReplayMixed: int
    rayTracingPipelineTraceRaysIndirect: int
    rayTraversalPrimitiveCulling: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingPipeline: int = ...,
        rayTracingPipelineShaderGroupHandleCaptureReplay: int = ...,
        rayTracingPipelineShaderGroupHandleCaptureReplayMixed: int = ...,
        rayTracingPipelineTraceRaysIndirect: int = ...,
        rayTraversalPrimitiveCulling: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingPipelinePropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderGroupHandleSize: int
    maxRayRecursionDepth: int
    maxShaderGroupStride: int
    shaderGroupBaseAlignment: int
    shaderGroupHandleCaptureReplaySize: int
    maxRayDispatchInvocationCount: int
    shaderGroupHandleAlignment: int
    maxRayHitAttributeSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderGroupHandleSize: int = ...,
        maxRayRecursionDepth: int = ...,
        maxShaderGroupStride: int = ...,
        shaderGroupBaseAlignment: int = ...,
        shaderGroupHandleCaptureReplaySize: int = ...,
        maxRayDispatchInvocationCount: int = ...,
        shaderGroupHandleAlignment: int = ...,
        maxRayHitAttributeSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingPositionFetchFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingPositionFetch: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingPositionFetch: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderGroupHandleSize: int
    maxRecursionDepth: int
    maxShaderGroupStride: int
    shaderGroupBaseAlignment: int
    maxGeometryCount: int
    maxInstanceCount: int
    maxTriangleCount: int
    maxDescriptorSetAccelerationStructures: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderGroupHandleSize: int = ...,
        maxRecursionDepth: int = ...,
        maxShaderGroupStride: int = ...,
        shaderGroupBaseAlignment: int = ...,
        maxGeometryCount: int = ...,
        maxInstanceCount: int = ...,
        maxTriangleCount: int = ...,
        maxDescriptorSetAccelerationStructures: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRayTracingValidationFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rayTracingValidation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rayTracingValidation: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRelaxedLineRasterizationFeaturesIMG(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    relaxedLineRasterization: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        relaxedLineRasterization: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRenderPassStripedFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    renderPassStriped: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        renderPassStriped: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRenderPassStripedPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    renderPassStripeGranularity: VkExtent2D
    maxRenderPassStripes: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        renderPassStripeGranularity: VkExtent2D = ...,
        maxRenderPassStripes: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRepresentativeFragmentTestFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    representativeFragmentTest: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        representativeFragmentTest: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRobustness2FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    robustBufferAccess2: int
    robustImageAccess2: int
    nullDescriptor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        robustBufferAccess2: int = ...,
        robustImageAccess2: int = ...,
        nullDescriptor: int = ...,
    ) -> None: ...

class VkPhysicalDeviceRobustness2PropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    robustStorageBufferAccessSizeAlignment: int
    robustUniformBufferAccessSizeAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        robustStorageBufferAccessSizeAlignment: int = ...,
        robustUniformBufferAccessSizeAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSampleLocationsPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sampleLocationSampleCounts: VkSampleCountFlags
    maxSampleLocationGridSize: VkExtent2D
    sampleLocationCoordinateRange: ctypes.Array[Any]
    sampleLocationSubPixelBits: int
    variableSampleLocations: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sampleLocationSampleCounts: VkSampleCountFlags = ...,
        maxSampleLocationGridSize: VkExtent2D = ...,
        sampleLocationCoordinateRange: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        sampleLocationSubPixelBits: int = ...,
        variableSampleLocations: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSamplerFilterMinmaxProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    filterMinmaxSingleComponentFormats: int
    filterMinmaxImageComponentMapping: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        filterMinmaxSingleComponentFormats: int = ...,
        filterMinmaxImageComponentMapping: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSamplerYcbcrConversionFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    samplerYcbcrConversion: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        samplerYcbcrConversion: int = ...,
    ) -> None: ...

class VkPhysicalDeviceScalarBlockLayoutFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    scalarBlockLayout: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        scalarBlockLayout: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSchedulingControlsDispatchParametersPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    schedulingControlsMaxWarpsCount: int
    schedulingControlsMaxQueuedBatchesCount: int
    schedulingControlsMaxWorkGroupBatchSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        schedulingControlsMaxWarpsCount: int = ...,
        schedulingControlsMaxQueuedBatchesCount: int = ...,
        schedulingControlsMaxWorkGroupBatchSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSchedulingControlsFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    schedulingControls: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        schedulingControls: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSchedulingControlsPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    schedulingControlsFlags: VkPhysicalDeviceSchedulingControlsFlagsARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        schedulingControlsFlags: VkPhysicalDeviceSchedulingControlsFlagsARM = ...,
    ) -> None: ...

class VkPhysicalDeviceSeparateDepthStencilLayoutsFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    separateDepthStencilLayouts: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        separateDepthStencilLayouts: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShader64BitIndexingFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shader64BitIndexing: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shader64BitIndexing: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderAbortFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderAbort: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderAbort: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderAbortPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxShaderAbortMessageSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxShaderAbortMessageSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderAtomicFloat16VectorFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderFloat16VectorAtomics: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderFloat16VectorAtomics: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderAtomicFloat2FeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderBufferFloat16Atomics: int
    shaderBufferFloat16AtomicAdd: int
    shaderBufferFloat16AtomicMinMax: int
    shaderBufferFloat32AtomicMinMax: int
    shaderBufferFloat64AtomicMinMax: int
    shaderSharedFloat16Atomics: int
    shaderSharedFloat16AtomicAdd: int
    shaderSharedFloat16AtomicMinMax: int
    shaderSharedFloat32AtomicMinMax: int
    shaderSharedFloat64AtomicMinMax: int
    shaderImageFloat32AtomicMinMax: int
    sparseImageFloat32AtomicMinMax: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderBufferFloat16Atomics: int = ...,
        shaderBufferFloat16AtomicAdd: int = ...,
        shaderBufferFloat16AtomicMinMax: int = ...,
        shaderBufferFloat32AtomicMinMax: int = ...,
        shaderBufferFloat64AtomicMinMax: int = ...,
        shaderSharedFloat16Atomics: int = ...,
        shaderSharedFloat16AtomicAdd: int = ...,
        shaderSharedFloat16AtomicMinMax: int = ...,
        shaderSharedFloat32AtomicMinMax: int = ...,
        shaderSharedFloat64AtomicMinMax: int = ...,
        shaderImageFloat32AtomicMinMax: int = ...,
        sparseImageFloat32AtomicMinMax: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderAtomicFloatFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderBufferFloat32Atomics: int
    shaderBufferFloat32AtomicAdd: int
    shaderBufferFloat64Atomics: int
    shaderBufferFloat64AtomicAdd: int
    shaderSharedFloat32Atomics: int
    shaderSharedFloat32AtomicAdd: int
    shaderSharedFloat64Atomics: int
    shaderSharedFloat64AtomicAdd: int
    shaderImageFloat32Atomics: int
    shaderImageFloat32AtomicAdd: int
    sparseImageFloat32Atomics: int
    sparseImageFloat32AtomicAdd: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderBufferFloat32Atomics: int = ...,
        shaderBufferFloat32AtomicAdd: int = ...,
        shaderBufferFloat64Atomics: int = ...,
        shaderBufferFloat64AtomicAdd: int = ...,
        shaderSharedFloat32Atomics: int = ...,
        shaderSharedFloat32AtomicAdd: int = ...,
        shaderSharedFloat64Atomics: int = ...,
        shaderSharedFloat64AtomicAdd: int = ...,
        shaderImageFloat32Atomics: int = ...,
        shaderImageFloat32AtomicAdd: int = ...,
        sparseImageFloat32Atomics: int = ...,
        sparseImageFloat32AtomicAdd: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderAtomicInt64Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderBufferInt64Atomics: int
    shaderSharedInt64Atomics: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderBufferInt64Atomics: int = ...,
        shaderSharedInt64Atomics: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderBfloat16FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderBFloat16Type: int
    shaderBFloat16DotProduct: int
    shaderBFloat16CooperativeMatrix: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderBFloat16Type: int = ...,
        shaderBFloat16DotProduct: int = ...,
        shaderBFloat16CooperativeMatrix: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderClockFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderSubgroupClock: int
    shaderDeviceClock: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderSubgroupClock: int = ...,
        shaderDeviceClock: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderConstantDataFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderConstantData: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderConstantData: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderCoreBuiltinsFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderCoreBuiltins: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderCoreBuiltins: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderCoreBuiltinsPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderCoreMask: int
    shaderCoreCount: int
    shaderWarpsPerCore: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderCoreMask: int = ...,
        shaderCoreCount: int = ...,
        shaderWarpsPerCore: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderCoreProperties2AMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderCoreFeatures: VkShaderCorePropertiesFlagsAMD
    activeComputeUnitCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderCoreFeatures: VkShaderCorePropertiesFlagsAMD = ...,
        activeComputeUnitCount: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderCorePropertiesAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderEngineCount: int
    shaderArraysPerEngineCount: int
    computeUnitsPerShaderArray: int
    simdPerComputeUnit: int
    wavefrontsPerSimd: int
    wavefrontSize: int
    sgprsPerSimd: int
    minSgprAllocation: int
    maxSgprAllocation: int
    sgprAllocationGranularity: int
    vgprsPerSimd: int
    minVgprAllocation: int
    maxVgprAllocation: int
    vgprAllocationGranularity: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderEngineCount: int = ...,
        shaderArraysPerEngineCount: int = ...,
        computeUnitsPerShaderArray: int = ...,
        simdPerComputeUnit: int = ...,
        wavefrontsPerSimd: int = ...,
        wavefrontSize: int = ...,
        sgprsPerSimd: int = ...,
        minSgprAllocation: int = ...,
        maxSgprAllocation: int = ...,
        sgprAllocationGranularity: int = ...,
        vgprsPerSimd: int = ...,
        minVgprAllocation: int = ...,
        maxVgprAllocation: int = ...,
        vgprAllocationGranularity: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderCorePropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pixelRate: int
    texelRate: int
    fmaRate: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pixelRate: int = ...,
        texelRate: int = ...,
        fmaRate: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderDemoteToHelperInvocationFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderDemoteToHelperInvocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderDemoteToHelperInvocation: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderDrawParametersFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderDrawParameters: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderDrawParameters: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderEarlyAndLateFragmentTestsFeaturesAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderEarlyAndLateFragmentTests: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderEarlyAndLateFragmentTests: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderEarlyAndLateFragmentTestsFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderEarlyAndLateFragmentTests: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderEarlyAndLateFragmentTests: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderEnqueueFeaturesAMDX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderEnqueue: int
    shaderMeshEnqueue: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderEnqueue: int = ...,
        shaderMeshEnqueue: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderEnqueuePropertiesAMDX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxExecutionGraphDepth: int
    maxExecutionGraphShaderOutputNodes: int
    maxExecutionGraphShaderPayloadSize: int
    maxExecutionGraphShaderPayloadCount: int
    executionGraphDispatchAddressAlignment: int
    maxExecutionGraphWorkgroupCount: ctypes.Array[Any]
    maxExecutionGraphWorkgroups: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxExecutionGraphDepth: int = ...,
        maxExecutionGraphShaderOutputNodes: int = ...,
        maxExecutionGraphShaderPayloadSize: int = ...,
        maxExecutionGraphShaderPayloadCount: int = ...,
        executionGraphDispatchAddressAlignment: int = ...,
        maxExecutionGraphWorkgroupCount: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        maxExecutionGraphWorkgroups: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderExpectAssumeFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderExpectAssume: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderExpectAssume: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderFloat16Int8Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderFloat16: int
    shaderInt8: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderFloat16: int = ...,
        shaderInt8: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderFloat8FeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderFloat8: int
    shaderFloat8CooperativeMatrix: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderFloat8: int = ...,
        shaderFloat8CooperativeMatrix: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderFloatControls2Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderFloatControls2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderFloatControls2: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderFmaFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderFmaFloat16: int
    shaderFmaFloat32: int
    shaderFmaFloat64: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderFmaFloat16: int = ...,
        shaderFmaFloat32: int = ...,
        shaderFmaFloat64: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderImageAtomicInt64FeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderImageInt64Atomics: int
    sparseImageInt64Atomics: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderImageInt64Atomics: int = ...,
        sparseImageInt64Atomics: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderImageFootprintFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageFootprint: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageFootprint: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderInstrumentationFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderInstrumentation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderInstrumentation: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderInstrumentationPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    numMetrics: int
    perBasicBlockGranularity: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        numMetrics: int = ...,
        perBasicBlockGranularity: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderIntegerDotProductFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderIntegerDotProduct: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderIntegerDotProduct: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderIntegerDotProductProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    integerDotProduct8BitUnsignedAccelerated: int
    integerDotProduct8BitSignedAccelerated: int
    integerDotProduct8BitMixedSignednessAccelerated: int
    integerDotProduct4x8BitPackedUnsignedAccelerated: int
    integerDotProduct4x8BitPackedSignedAccelerated: int
    integerDotProduct4x8BitPackedMixedSignednessAccelerated: int
    integerDotProduct16BitUnsignedAccelerated: int
    integerDotProduct16BitSignedAccelerated: int
    integerDotProduct16BitMixedSignednessAccelerated: int
    integerDotProduct32BitUnsignedAccelerated: int
    integerDotProduct32BitSignedAccelerated: int
    integerDotProduct32BitMixedSignednessAccelerated: int
    integerDotProduct64BitUnsignedAccelerated: int
    integerDotProduct64BitSignedAccelerated: int
    integerDotProduct64BitMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating8BitUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating8BitSignedAccelerated: int
    integerDotProductAccumulatingSaturating8BitMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating4x8BitPackedUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating4x8BitPackedSignedAccelerated: int
    integerDotProductAccumulatingSaturating4x8BitPackedMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating16BitUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating16BitSignedAccelerated: int
    integerDotProductAccumulatingSaturating16BitMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating32BitUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating32BitSignedAccelerated: int
    integerDotProductAccumulatingSaturating32BitMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating64BitUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating64BitSignedAccelerated: int
    integerDotProductAccumulatingSaturating64BitMixedSignednessAccelerated: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        integerDotProduct8BitUnsignedAccelerated: int = ...,
        integerDotProduct8BitSignedAccelerated: int = ...,
        integerDotProduct8BitMixedSignednessAccelerated: int = ...,
        integerDotProduct4x8BitPackedUnsignedAccelerated: int = ...,
        integerDotProduct4x8BitPackedSignedAccelerated: int = ...,
        integerDotProduct4x8BitPackedMixedSignednessAccelerated: int = ...,
        integerDotProduct16BitUnsignedAccelerated: int = ...,
        integerDotProduct16BitSignedAccelerated: int = ...,
        integerDotProduct16BitMixedSignednessAccelerated: int = ...,
        integerDotProduct32BitUnsignedAccelerated: int = ...,
        integerDotProduct32BitSignedAccelerated: int = ...,
        integerDotProduct32BitMixedSignednessAccelerated: int = ...,
        integerDotProduct64BitUnsignedAccelerated: int = ...,
        integerDotProduct64BitSignedAccelerated: int = ...,
        integerDotProduct64BitMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating8BitUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating8BitSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating8BitMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating4x8BitPackedUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating4x8BitPackedSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating4x8BitPackedMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating16BitUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating16BitSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating16BitMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating32BitUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating32BitSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating32BitMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating64BitUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating64BitSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating64BitMixedSignednessAccelerated: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderIntegerFunctions2FeaturesINTEL(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderIntegerFunctions2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderIntegerFunctions2: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderLongVectorFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    longVector: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        longVector: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderLongVectorPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxVectorComponents: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxVectorComponents: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderMaximalReconvergenceFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderMaximalReconvergence: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderMaximalReconvergence: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderMixedFloatDotProductFeaturesVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderMixedFloatDotProductFloat16AccFloat32: int
    shaderMixedFloatDotProductFloat16AccFloat16: int
    shaderMixedFloatDotProductBFloat16Acc: int
    shaderMixedFloatDotProductFloat8AccFloat32: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderMixedFloatDotProductFloat16AccFloat32: int = ...,
        shaderMixedFloatDotProductFloat16AccFloat16: int = ...,
        shaderMixedFloatDotProductBFloat16Acc: int = ...,
        shaderMixedFloatDotProductFloat8AccFloat32: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderModuleIdentifierFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderModuleIdentifier: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderModuleIdentifier: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderModuleIdentifierPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderModuleIdentifierAlgorithmUUID: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderModuleIdentifierAlgorithmUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderMultipleWaitQueuesFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderMultipleWaitQueues: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderMultipleWaitQueues: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderMultipleWaitQueuesPropertiesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxShaderWaitQueues: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxShaderWaitQueues: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderOCPMicroscalingTypesFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderFloat4: int
    shaderFloat6: int
    shaderFloat8UnsignedE8M0: int
    shaderMXInt8: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderFloat4: int = ...,
        shaderFloat6: int = ...,
        shaderFloat8UnsignedE8M0: int = ...,
        shaderMXInt8: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderObjectFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderObject: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderObject: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderObjectPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderBinaryUUID: ctypes.Array[Any]
    shaderBinaryVersion: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderBinaryUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        shaderBinaryVersion: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderQuadControlFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderQuadControl: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderQuadControl: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderRelaxedExtendedInstructionFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderRelaxedExtendedInstruction: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderRelaxedExtendedInstruction: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderReplicatedCompositesFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderReplicatedComposites: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderReplicatedComposites: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderSMBuiltinsFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderSMBuiltins: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderSMBuiltins: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderSMBuiltinsPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderSMCount: int
    shaderWarpsPerSM: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderSMCount: int = ...,
        shaderWarpsPerSM: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderSplitBarrierFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderSplitBarrier: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderSplitBarrier: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderSplitBarrierPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    splitBarrierReservedSharedMemory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        splitBarrierReservedSharedMemory: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderSubgroupExtendedTypesFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderSubgroupExtendedTypes: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderSubgroupExtendedTypes: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderSubgroupPartitionedFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderSubgroupPartitioned: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderSubgroupPartitioned: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderSubgroupRotateFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderSubgroupRotate: int
    shaderSubgroupRotateClustered: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderSubgroupRotate: int = ...,
        shaderSubgroupRotateClustered: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderSubgroupUniformControlFlowFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderSubgroupUniformControlFlow: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderSubgroupUniformControlFlow: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderTerminateInvocationFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderTerminateInvocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderTerminateInvocation: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderTileImageFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderTileImageColorReadAccess: int
    shaderTileImageDepthReadAccess: int
    shaderTileImageStencilReadAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderTileImageColorReadAccess: int = ...,
        shaderTileImageDepthReadAccess: int = ...,
        shaderTileImageStencilReadAccess: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderTileImagePropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderTileImageCoherentReadAccelerated: int
    shaderTileImageReadSampleFromPixelRateInvocation: int
    shaderTileImageReadFromHelperInvocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderTileImageCoherentReadAccelerated: int = ...,
        shaderTileImageReadSampleFromPixelRateInvocation: int = ...,
        shaderTileImageReadFromHelperInvocation: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderUniformBufferUnsizedArrayFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderUniformBufferUnsizedArray: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderUniformBufferUnsizedArray: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShaderUntypedPointersFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderUntypedPointers: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderUntypedPointers: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShadingRateImageFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shadingRateImage: int
    shadingRateCoarseSampleOrder: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shadingRateImage: int = ...,
        shadingRateCoarseSampleOrder: int = ...,
    ) -> None: ...

class VkPhysicalDeviceShadingRateImagePropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shadingRateTexelSize: VkExtent2D
    shadingRatePaletteSize: int
    shadingRateMaxCoarseSamples: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shadingRateTexelSize: VkExtent2D = ...,
        shadingRatePaletteSize: int = ...,
        shadingRateMaxCoarseSamples: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSparseImageFormatInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    type: VkImageType
    samples: VkSampleCountFlagBits
    usage: VkImageUsageFlags
    tiling: VkImageTiling
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        type: VkImageType = ...,
        samples: VkSampleCountFlagBits = ...,
        usage: VkImageUsageFlags = ...,
        tiling: VkImageTiling = ...,
    ) -> None: ...

class VkPhysicalDeviceSparseProperties(ctypes.Structure):
    residencyStandard2DBlockShape: int
    residencyStandard2DMultisampleBlockShape: int
    residencyStandard3DBlockShape: int
    residencyAlignedMipSize: int
    residencyNonResidentStrict: int
    def __init__(
        self,
        residencyStandard2DBlockShape: int = ...,
        residencyStandard2DMultisampleBlockShape: int = ...,
        residencyStandard3DBlockShape: int = ...,
        residencyAlignedMipSize: int = ...,
        residencyNonResidentStrict: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSubgroupProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    subgroupSize: int
    supportedStages: VkShaderStageFlags
    supportedOperations: VkSubgroupFeatureFlags
    quadOperationsInAllStages: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        subgroupSize: int = ...,
        supportedStages: VkShaderStageFlags = ...,
        supportedOperations: VkSubgroupFeatureFlags = ...,
        quadOperationsInAllStages: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSubgroupSizeControlFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    subgroupSizeControl: int
    computeFullSubgroups: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        subgroupSizeControl: int = ...,
        computeFullSubgroups: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSubgroupSizeControlProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minSubgroupSize: int
    maxSubgroupSize: int
    maxComputeWorkgroupSubgroups: int
    requiredSubgroupSizeStages: VkShaderStageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minSubgroupSize: int = ...,
        maxSubgroupSize: int = ...,
        maxComputeWorkgroupSubgroups: int = ...,
        requiredSubgroupSizeStages: VkShaderStageFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceSubpassMergeFeedbackFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    subpassMergeFeedback: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        subpassMergeFeedback: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSubpassShadingFeaturesHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    subpassShading: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        subpassShading: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSubpassShadingPropertiesHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxSubpassShadingWorkgroupSizeAspectRatio: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxSubpassShadingWorkgroupSizeAspectRatio: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSurfaceInfo2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    surface: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        surface: VkSurfaceKHR | int = ...,
    ) -> None: ...

class VkPhysicalDeviceSwapchainMaintenance1FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainMaintenance1: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainMaintenance1: int = ...,
    ) -> None: ...

class VkPhysicalDeviceSynchronization2Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    synchronization2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        synchronization2: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTensorFeaturesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensorNonPacked: int
    shaderTensorAccess: int
    shaderStorageTensorArrayDynamicIndexing: int
    shaderStorageTensorArrayNonUniformIndexing: int
    descriptorBindingStorageTensorUpdateAfterBind: int
    tensors: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensorNonPacked: int = ...,
        shaderTensorAccess: int = ...,
        shaderStorageTensorArrayDynamicIndexing: int = ...,
        shaderStorageTensorArrayNonUniformIndexing: int = ...,
        descriptorBindingStorageTensorUpdateAfterBind: int = ...,
        tensors: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTensorPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxTensorDimensionCount: int
    maxTensorElements: int
    maxPerDimensionTensorElements: int
    maxTensorStride: int
    maxTensorSize: int
    maxTensorShaderAccessArrayLength: int
    maxTensorShaderAccessSize: int
    maxDescriptorSetStorageTensors: int
    maxPerStageDescriptorSetStorageTensors: int
    maxDescriptorSetUpdateAfterBindStorageTensors: int
    maxPerStageDescriptorUpdateAfterBindStorageTensors: int
    shaderStorageTensorArrayNonUniformIndexingNative: int
    shaderTensorSupportedStages: VkShaderStageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxTensorDimensionCount: int = ...,
        maxTensorElements: int = ...,
        maxPerDimensionTensorElements: int = ...,
        maxTensorStride: int = ...,
        maxTensorSize: int = ...,
        maxTensorShaderAccessArrayLength: int = ...,
        maxTensorShaderAccessSize: int = ...,
        maxDescriptorSetStorageTensors: int = ...,
        maxPerStageDescriptorSetStorageTensors: int = ...,
        maxDescriptorSetUpdateAfterBindStorageTensors: int = ...,
        maxPerStageDescriptorUpdateAfterBindStorageTensors: int = ...,
        shaderStorageTensorArrayNonUniformIndexingNative: int = ...,
        shaderTensorSupportedStages: VkShaderStageFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceTexelBufferAlignmentFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    texelBufferAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        texelBufferAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTexelBufferAlignmentProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    storageTexelBufferOffsetAlignmentBytes: int
    storageTexelBufferOffsetSingleTexelAlignment: int
    uniformTexelBufferOffsetAlignmentBytes: int
    uniformTexelBufferOffsetSingleTexelAlignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        storageTexelBufferOffsetAlignmentBytes: int = ...,
        storageTexelBufferOffsetSingleTexelAlignment: int = ...,
        uniformTexelBufferOffsetAlignmentBytes: int = ...,
        uniformTexelBufferOffsetSingleTexelAlignment: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTextureCompressionASTC3DFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    textureCompressionASTC_3D: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        textureCompressionASTC_3D: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTextureCompressionASTCHDRFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    textureCompressionASTC_HDR: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        textureCompressionASTC_HDR: int = ...,
    ) -> None: ...

class VkPhysicalDeviceThrottleHintFeaturesSEC(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    throttleHint: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        throttleHint: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTileMemoryHeapFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tileMemoryHeap: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tileMemoryHeap: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTileMemoryHeapPropertiesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queueSubmitBoundary: int
    tileBufferTransfers: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queueSubmitBoundary: int = ...,
        tileBufferTransfers: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTilePropertiesFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tileProperties: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tileProperties: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTileShadingFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tileShading: int
    tileShadingFragmentStage: int
    tileShadingColorAttachments: int
    tileShadingDepthAttachments: int
    tileShadingStencilAttachments: int
    tileShadingInputAttachments: int
    tileShadingSampledAttachments: int
    tileShadingPerTileDraw: int
    tileShadingPerTileDispatch: int
    tileShadingDispatchTile: int
    tileShadingApron: int
    tileShadingAnisotropicApron: int
    tileShadingAtomicOps: int
    tileShadingImageProcessing: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tileShading: int = ...,
        tileShadingFragmentStage: int = ...,
        tileShadingColorAttachments: int = ...,
        tileShadingDepthAttachments: int = ...,
        tileShadingStencilAttachments: int = ...,
        tileShadingInputAttachments: int = ...,
        tileShadingSampledAttachments: int = ...,
        tileShadingPerTileDraw: int = ...,
        tileShadingPerTileDispatch: int = ...,
        tileShadingDispatchTile: int = ...,
        tileShadingApron: int = ...,
        tileShadingAnisotropicApron: int = ...,
        tileShadingAtomicOps: int = ...,
        tileShadingImageProcessing: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTileShadingPropertiesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxApronSize: int
    preferNonCoherent: int
    tileGranularity: VkExtent2D
    maxTileShadingRate: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxApronSize: int = ...,
        preferNonCoherent: int = ...,
        tileGranularity: VkExtent2D = ...,
        maxTileShadingRate: VkExtent2D = ...,
    ) -> None: ...

class VkPhysicalDeviceTimelineSemaphoreFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    timelineSemaphore: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        timelineSemaphore: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTimelineSemaphoreProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxTimelineSemaphoreValueDifference: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxTimelineSemaphoreValueDifference: int = ...,
    ) -> None: ...

class VkPhysicalDeviceToolProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    name: bytes
    version: bytes
    purposes: VkToolPurposeFlags
    description: bytes
    layer: bytes
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        name: bytes | str = ...,
        version: bytes | str = ...,
        purposes: VkToolPurposeFlags = ...,
        description: bytes | str = ...,
        layer: bytes | str = ...,
    ) -> None: ...

class VkPhysicalDeviceTransformFeedbackFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    transformFeedback: int
    geometryStreams: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        transformFeedback: int = ...,
        geometryStreams: int = ...,
    ) -> None: ...

class VkPhysicalDeviceTransformFeedbackPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxTransformFeedbackStreams: int
    maxTransformFeedbackBuffers: int
    maxTransformFeedbackBufferSize: int
    maxTransformFeedbackStreamDataSize: int
    maxTransformFeedbackBufferDataSize: int
    maxTransformFeedbackBufferDataStride: int
    transformFeedbackQueries: int
    transformFeedbackStreamsLinesTriangles: int
    transformFeedbackRasterizationStreamSelect: int
    transformFeedbackDraw: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxTransformFeedbackStreams: int = ...,
        maxTransformFeedbackBuffers: int = ...,
        maxTransformFeedbackBufferSize: int = ...,
        maxTransformFeedbackStreamDataSize: int = ...,
        maxTransformFeedbackBufferDataSize: int = ...,
        maxTransformFeedbackBufferDataStride: int = ...,
        transformFeedbackQueries: int = ...,
        transformFeedbackStreamsLinesTriangles: int = ...,
        transformFeedbackRasterizationStreamSelect: int = ...,
        transformFeedbackDraw: int = ...,
    ) -> None: ...

class VkPhysicalDeviceUnifiedImageLayoutsFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    unifiedImageLayouts: int
    unifiedImageLayoutsVideo: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        unifiedImageLayouts: int = ...,
        unifiedImageLayoutsVideo: int = ...,
    ) -> None: ...

class VkPhysicalDeviceUniformBufferStandardLayoutFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    uniformBufferStandardLayout: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        uniformBufferStandardLayout: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVariablePointersFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    variablePointersStorageBuffer: int
    variablePointers: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        variablePointersStorageBuffer: int = ...,
        variablePointers: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVertexAddressBindingUnrestrictedFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexAddressBindingUnrestricted: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexAddressBindingUnrestricted: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVertexAttributeDivisorFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexAttributeInstanceRateDivisor: int
    vertexAttributeInstanceRateZeroDivisor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexAttributeInstanceRateDivisor: int = ...,
        vertexAttributeInstanceRateZeroDivisor: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVertexAttributeDivisorProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxVertexAttribDivisor: int
    supportsNonZeroFirstInstance: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxVertexAttribDivisor: int = ...,
        supportsNonZeroFirstInstance: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVertexAttributeDivisorPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxVertexAttribDivisor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxVertexAttribDivisor: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVertexAttributeRobustnessFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexAttributeRobustness: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexAttributeRobustness: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVertexInputDynamicStateFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexInputDynamicState: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexInputDynamicState: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoDecodeVP9FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoDecodeVP9: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoDecodeVP9: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoEncodeAV1FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoEncodeAV1: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoEncodeAV1: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoEncodeFeedback2FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoEncodeFeedback2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoEncodeFeedback2: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoEncodeIntraRefreshFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoEncodeIntraRefresh: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoEncodeIntraRefresh: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoEncodeQualityLevelInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pVideoProfile: Any
    qualityLevel: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pVideoProfile: VkVideoProfileInfoKHR | Sequence[VkVideoProfileInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        qualityLevel: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoEncodeQuantizationMapFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoEncodeQuantizationMap: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoEncodeQuantizationMap: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoEncodeRgbConversionFeaturesVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoEncodeRgbConversion: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoEncodeRgbConversion: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoFormatInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageUsage: VkImageUsageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageUsage: VkImageUsageFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoMaintenance1FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoMaintenance1: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoMaintenance1: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVideoMaintenance2FeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoMaintenance2: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoMaintenance2: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkan11Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    storageBuffer16BitAccess: int
    uniformAndStorageBuffer16BitAccess: int
    storagePushConstant16: int
    storageInputOutput16: int
    multiview: int
    multiviewGeometryShader: int
    multiviewTessellationShader: int
    variablePointersStorageBuffer: int
    variablePointers: int
    protectedMemory: int
    samplerYcbcrConversion: int
    shaderDrawParameters: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        storageBuffer16BitAccess: int = ...,
        uniformAndStorageBuffer16BitAccess: int = ...,
        storagePushConstant16: int = ...,
        storageInputOutput16: int = ...,
        multiview: int = ...,
        multiviewGeometryShader: int = ...,
        multiviewTessellationShader: int = ...,
        variablePointersStorageBuffer: int = ...,
        variablePointers: int = ...,
        protectedMemory: int = ...,
        samplerYcbcrConversion: int = ...,
        shaderDrawParameters: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkan11Properties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    deviceUUID: ctypes.Array[Any]
    driverUUID: ctypes.Array[Any]
    deviceLUID: ctypes.Array[Any]
    deviceNodeMask: int
    deviceLUIDValid: int
    subgroupSize: int
    subgroupSupportedStages: VkShaderStageFlags
    subgroupSupportedOperations: VkSubgroupFeatureFlags
    subgroupQuadOperationsInAllStages: int
    pointClippingBehavior: VkPointClippingBehavior
    maxMultiviewViewCount: int
    maxMultiviewInstanceIndex: int
    protectedNoFault: int
    maxPerSetDescriptors: int
    maxMemoryAllocationSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        deviceUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        driverUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        deviceLUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        deviceNodeMask: int = ...,
        deviceLUIDValid: int = ...,
        subgroupSize: int = ...,
        subgroupSupportedStages: VkShaderStageFlags = ...,
        subgroupSupportedOperations: VkSubgroupFeatureFlags = ...,
        subgroupQuadOperationsInAllStages: int = ...,
        pointClippingBehavior: VkPointClippingBehavior = ...,
        maxMultiviewViewCount: int = ...,
        maxMultiviewInstanceIndex: int = ...,
        protectedNoFault: int = ...,
        maxPerSetDescriptors: int = ...,
        maxMemoryAllocationSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkan12Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    samplerMirrorClampToEdge: int
    drawIndirectCount: int
    storageBuffer8BitAccess: int
    uniformAndStorageBuffer8BitAccess: int
    storagePushConstant8: int
    shaderBufferInt64Atomics: int
    shaderSharedInt64Atomics: int
    shaderFloat16: int
    shaderInt8: int
    descriptorIndexing: int
    shaderInputAttachmentArrayDynamicIndexing: int
    shaderUniformTexelBufferArrayDynamicIndexing: int
    shaderStorageTexelBufferArrayDynamicIndexing: int
    shaderUniformBufferArrayNonUniformIndexing: int
    shaderSampledImageArrayNonUniformIndexing: int
    shaderStorageBufferArrayNonUniformIndexing: int
    shaderStorageImageArrayNonUniformIndexing: int
    shaderInputAttachmentArrayNonUniformIndexing: int
    shaderUniformTexelBufferArrayNonUniformIndexing: int
    shaderStorageTexelBufferArrayNonUniformIndexing: int
    descriptorBindingUniformBufferUpdateAfterBind: int
    descriptorBindingSampledImageUpdateAfterBind: int
    descriptorBindingStorageImageUpdateAfterBind: int
    descriptorBindingStorageBufferUpdateAfterBind: int
    descriptorBindingUniformTexelBufferUpdateAfterBind: int
    descriptorBindingStorageTexelBufferUpdateAfterBind: int
    descriptorBindingUpdateUnusedWhilePending: int
    descriptorBindingPartiallyBound: int
    descriptorBindingVariableDescriptorCount: int
    runtimeDescriptorArray: int
    samplerFilterMinmax: int
    scalarBlockLayout: int
    imagelessFramebuffer: int
    uniformBufferStandardLayout: int
    shaderSubgroupExtendedTypes: int
    separateDepthStencilLayouts: int
    hostQueryReset: int
    timelineSemaphore: int
    bufferDeviceAddress: int
    bufferDeviceAddressCaptureReplay: int
    bufferDeviceAddressMultiDevice: int
    vulkanMemoryModel: int
    vulkanMemoryModelDeviceScope: int
    vulkanMemoryModelAvailabilityVisibilityChains: int
    shaderOutputViewportIndex: int
    shaderOutputLayer: int
    subgroupBroadcastDynamicId: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        samplerMirrorClampToEdge: int = ...,
        drawIndirectCount: int = ...,
        storageBuffer8BitAccess: int = ...,
        uniformAndStorageBuffer8BitAccess: int = ...,
        storagePushConstant8: int = ...,
        shaderBufferInt64Atomics: int = ...,
        shaderSharedInt64Atomics: int = ...,
        shaderFloat16: int = ...,
        shaderInt8: int = ...,
        descriptorIndexing: int = ...,
        shaderInputAttachmentArrayDynamicIndexing: int = ...,
        shaderUniformTexelBufferArrayDynamicIndexing: int = ...,
        shaderStorageTexelBufferArrayDynamicIndexing: int = ...,
        shaderUniformBufferArrayNonUniformIndexing: int = ...,
        shaderSampledImageArrayNonUniformIndexing: int = ...,
        shaderStorageBufferArrayNonUniformIndexing: int = ...,
        shaderStorageImageArrayNonUniformIndexing: int = ...,
        shaderInputAttachmentArrayNonUniformIndexing: int = ...,
        shaderUniformTexelBufferArrayNonUniformIndexing: int = ...,
        shaderStorageTexelBufferArrayNonUniformIndexing: int = ...,
        descriptorBindingUniformBufferUpdateAfterBind: int = ...,
        descriptorBindingSampledImageUpdateAfterBind: int = ...,
        descriptorBindingStorageImageUpdateAfterBind: int = ...,
        descriptorBindingStorageBufferUpdateAfterBind: int = ...,
        descriptorBindingUniformTexelBufferUpdateAfterBind: int = ...,
        descriptorBindingStorageTexelBufferUpdateAfterBind: int = ...,
        descriptorBindingUpdateUnusedWhilePending: int = ...,
        descriptorBindingPartiallyBound: int = ...,
        descriptorBindingVariableDescriptorCount: int = ...,
        runtimeDescriptorArray: int = ...,
        samplerFilterMinmax: int = ...,
        scalarBlockLayout: int = ...,
        imagelessFramebuffer: int = ...,
        uniformBufferStandardLayout: int = ...,
        shaderSubgroupExtendedTypes: int = ...,
        separateDepthStencilLayouts: int = ...,
        hostQueryReset: int = ...,
        timelineSemaphore: int = ...,
        bufferDeviceAddress: int = ...,
        bufferDeviceAddressCaptureReplay: int = ...,
        bufferDeviceAddressMultiDevice: int = ...,
        vulkanMemoryModel: int = ...,
        vulkanMemoryModelDeviceScope: int = ...,
        vulkanMemoryModelAvailabilityVisibilityChains: int = ...,
        shaderOutputViewportIndex: int = ...,
        shaderOutputLayer: int = ...,
        subgroupBroadcastDynamicId: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkan12Properties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    driverID: VkDriverId
    driverName: bytes
    driverInfo: bytes
    conformanceVersion: VkConformanceVersion
    denormBehaviorIndependence: VkShaderFloatControlsIndependence
    roundingModeIndependence: VkShaderFloatControlsIndependence
    shaderSignedZeroInfNanPreserveFloat16: int
    shaderSignedZeroInfNanPreserveFloat32: int
    shaderSignedZeroInfNanPreserveFloat64: int
    shaderDenormPreserveFloat16: int
    shaderDenormPreserveFloat32: int
    shaderDenormPreserveFloat64: int
    shaderDenormFlushToZeroFloat16: int
    shaderDenormFlushToZeroFloat32: int
    shaderDenormFlushToZeroFloat64: int
    shaderRoundingModeRTEFloat16: int
    shaderRoundingModeRTEFloat32: int
    shaderRoundingModeRTEFloat64: int
    shaderRoundingModeRTZFloat16: int
    shaderRoundingModeRTZFloat32: int
    shaderRoundingModeRTZFloat64: int
    maxUpdateAfterBindDescriptorsInAllPools: int
    shaderUniformBufferArrayNonUniformIndexingNative: int
    shaderSampledImageArrayNonUniformIndexingNative: int
    shaderStorageBufferArrayNonUniformIndexingNative: int
    shaderStorageImageArrayNonUniformIndexingNative: int
    shaderInputAttachmentArrayNonUniformIndexingNative: int
    robustBufferAccessUpdateAfterBind: int
    quadDivergentImplicitLod: int
    maxPerStageDescriptorUpdateAfterBindSamplers: int
    maxPerStageDescriptorUpdateAfterBindUniformBuffers: int
    maxPerStageDescriptorUpdateAfterBindStorageBuffers: int
    maxPerStageDescriptorUpdateAfterBindSampledImages: int
    maxPerStageDescriptorUpdateAfterBindStorageImages: int
    maxPerStageDescriptorUpdateAfterBindInputAttachments: int
    maxPerStageUpdateAfterBindResources: int
    maxDescriptorSetUpdateAfterBindSamplers: int
    maxDescriptorSetUpdateAfterBindUniformBuffers: int
    maxDescriptorSetUpdateAfterBindUniformBuffersDynamic: int
    maxDescriptorSetUpdateAfterBindStorageBuffers: int
    maxDescriptorSetUpdateAfterBindStorageBuffersDynamic: int
    maxDescriptorSetUpdateAfterBindSampledImages: int
    maxDescriptorSetUpdateAfterBindStorageImages: int
    maxDescriptorSetUpdateAfterBindInputAttachments: int
    supportedDepthResolveModes: VkResolveModeFlags
    supportedStencilResolveModes: VkResolveModeFlags
    independentResolveNone: int
    independentResolve: int
    filterMinmaxSingleComponentFormats: int
    filterMinmaxImageComponentMapping: int
    maxTimelineSemaphoreValueDifference: int
    framebufferIntegerColorSampleCounts: VkSampleCountFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        driverID: VkDriverId = ...,
        driverName: bytes | str = ...,
        driverInfo: bytes | str = ...,
        conformanceVersion: VkConformanceVersion = ...,
        denormBehaviorIndependence: VkShaderFloatControlsIndependence = ...,
        roundingModeIndependence: VkShaderFloatControlsIndependence = ...,
        shaderSignedZeroInfNanPreserveFloat16: int = ...,
        shaderSignedZeroInfNanPreserveFloat32: int = ...,
        shaderSignedZeroInfNanPreserveFloat64: int = ...,
        shaderDenormPreserveFloat16: int = ...,
        shaderDenormPreserveFloat32: int = ...,
        shaderDenormPreserveFloat64: int = ...,
        shaderDenormFlushToZeroFloat16: int = ...,
        shaderDenormFlushToZeroFloat32: int = ...,
        shaderDenormFlushToZeroFloat64: int = ...,
        shaderRoundingModeRTEFloat16: int = ...,
        shaderRoundingModeRTEFloat32: int = ...,
        shaderRoundingModeRTEFloat64: int = ...,
        shaderRoundingModeRTZFloat16: int = ...,
        shaderRoundingModeRTZFloat32: int = ...,
        shaderRoundingModeRTZFloat64: int = ...,
        maxUpdateAfterBindDescriptorsInAllPools: int = ...,
        shaderUniformBufferArrayNonUniformIndexingNative: int = ...,
        shaderSampledImageArrayNonUniformIndexingNative: int = ...,
        shaderStorageBufferArrayNonUniformIndexingNative: int = ...,
        shaderStorageImageArrayNonUniformIndexingNative: int = ...,
        shaderInputAttachmentArrayNonUniformIndexingNative: int = ...,
        robustBufferAccessUpdateAfterBind: int = ...,
        quadDivergentImplicitLod: int = ...,
        maxPerStageDescriptorUpdateAfterBindSamplers: int = ...,
        maxPerStageDescriptorUpdateAfterBindUniformBuffers: int = ...,
        maxPerStageDescriptorUpdateAfterBindStorageBuffers: int = ...,
        maxPerStageDescriptorUpdateAfterBindSampledImages: int = ...,
        maxPerStageDescriptorUpdateAfterBindStorageImages: int = ...,
        maxPerStageDescriptorUpdateAfterBindInputAttachments: int = ...,
        maxPerStageUpdateAfterBindResources: int = ...,
        maxDescriptorSetUpdateAfterBindSamplers: int = ...,
        maxDescriptorSetUpdateAfterBindUniformBuffers: int = ...,
        maxDescriptorSetUpdateAfterBindUniformBuffersDynamic: int = ...,
        maxDescriptorSetUpdateAfterBindStorageBuffers: int = ...,
        maxDescriptorSetUpdateAfterBindStorageBuffersDynamic: int = ...,
        maxDescriptorSetUpdateAfterBindSampledImages: int = ...,
        maxDescriptorSetUpdateAfterBindStorageImages: int = ...,
        maxDescriptorSetUpdateAfterBindInputAttachments: int = ...,
        supportedDepthResolveModes: VkResolveModeFlags = ...,
        supportedStencilResolveModes: VkResolveModeFlags = ...,
        independentResolveNone: int = ...,
        independentResolve: int = ...,
        filterMinmaxSingleComponentFormats: int = ...,
        filterMinmaxImageComponentMapping: int = ...,
        maxTimelineSemaphoreValueDifference: int = ...,
        framebufferIntegerColorSampleCounts: VkSampleCountFlags = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkan13Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    robustImageAccess: int
    inlineUniformBlock: int
    descriptorBindingInlineUniformBlockUpdateAfterBind: int
    pipelineCreationCacheControl: int
    privateData: int
    shaderDemoteToHelperInvocation: int
    shaderTerminateInvocation: int
    subgroupSizeControl: int
    computeFullSubgroups: int
    synchronization2: int
    textureCompressionASTC_HDR: int
    shaderZeroInitializeWorkgroupMemory: int
    dynamicRendering: int
    shaderIntegerDotProduct: int
    maintenance4: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        robustImageAccess: int = ...,
        inlineUniformBlock: int = ...,
        descriptorBindingInlineUniformBlockUpdateAfterBind: int = ...,
        pipelineCreationCacheControl: int = ...,
        privateData: int = ...,
        shaderDemoteToHelperInvocation: int = ...,
        shaderTerminateInvocation: int = ...,
        subgroupSizeControl: int = ...,
        computeFullSubgroups: int = ...,
        synchronization2: int = ...,
        textureCompressionASTC_HDR: int = ...,
        shaderZeroInitializeWorkgroupMemory: int = ...,
        dynamicRendering: int = ...,
        shaderIntegerDotProduct: int = ...,
        maintenance4: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkan13Properties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minSubgroupSize: int
    maxSubgroupSize: int
    maxComputeWorkgroupSubgroups: int
    requiredSubgroupSizeStages: VkShaderStageFlags
    maxInlineUniformBlockSize: int
    maxPerStageDescriptorInlineUniformBlocks: int
    maxPerStageDescriptorUpdateAfterBindInlineUniformBlocks: int
    maxDescriptorSetInlineUniformBlocks: int
    maxDescriptorSetUpdateAfterBindInlineUniformBlocks: int
    maxInlineUniformTotalSize: int
    integerDotProduct8BitUnsignedAccelerated: int
    integerDotProduct8BitSignedAccelerated: int
    integerDotProduct8BitMixedSignednessAccelerated: int
    integerDotProduct4x8BitPackedUnsignedAccelerated: int
    integerDotProduct4x8BitPackedSignedAccelerated: int
    integerDotProduct4x8BitPackedMixedSignednessAccelerated: int
    integerDotProduct16BitUnsignedAccelerated: int
    integerDotProduct16BitSignedAccelerated: int
    integerDotProduct16BitMixedSignednessAccelerated: int
    integerDotProduct32BitUnsignedAccelerated: int
    integerDotProduct32BitSignedAccelerated: int
    integerDotProduct32BitMixedSignednessAccelerated: int
    integerDotProduct64BitUnsignedAccelerated: int
    integerDotProduct64BitSignedAccelerated: int
    integerDotProduct64BitMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating8BitUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating8BitSignedAccelerated: int
    integerDotProductAccumulatingSaturating8BitMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating4x8BitPackedUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating4x8BitPackedSignedAccelerated: int
    integerDotProductAccumulatingSaturating4x8BitPackedMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating16BitUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating16BitSignedAccelerated: int
    integerDotProductAccumulatingSaturating16BitMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating32BitUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating32BitSignedAccelerated: int
    integerDotProductAccumulatingSaturating32BitMixedSignednessAccelerated: int
    integerDotProductAccumulatingSaturating64BitUnsignedAccelerated: int
    integerDotProductAccumulatingSaturating64BitSignedAccelerated: int
    integerDotProductAccumulatingSaturating64BitMixedSignednessAccelerated: int
    storageTexelBufferOffsetAlignmentBytes: int
    storageTexelBufferOffsetSingleTexelAlignment: int
    uniformTexelBufferOffsetAlignmentBytes: int
    uniformTexelBufferOffsetSingleTexelAlignment: int
    maxBufferSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minSubgroupSize: int = ...,
        maxSubgroupSize: int = ...,
        maxComputeWorkgroupSubgroups: int = ...,
        requiredSubgroupSizeStages: VkShaderStageFlags = ...,
        maxInlineUniformBlockSize: int = ...,
        maxPerStageDescriptorInlineUniformBlocks: int = ...,
        maxPerStageDescriptorUpdateAfterBindInlineUniformBlocks: int = ...,
        maxDescriptorSetInlineUniformBlocks: int = ...,
        maxDescriptorSetUpdateAfterBindInlineUniformBlocks: int = ...,
        maxInlineUniformTotalSize: int = ...,
        integerDotProduct8BitUnsignedAccelerated: int = ...,
        integerDotProduct8BitSignedAccelerated: int = ...,
        integerDotProduct8BitMixedSignednessAccelerated: int = ...,
        integerDotProduct4x8BitPackedUnsignedAccelerated: int = ...,
        integerDotProduct4x8BitPackedSignedAccelerated: int = ...,
        integerDotProduct4x8BitPackedMixedSignednessAccelerated: int = ...,
        integerDotProduct16BitUnsignedAccelerated: int = ...,
        integerDotProduct16BitSignedAccelerated: int = ...,
        integerDotProduct16BitMixedSignednessAccelerated: int = ...,
        integerDotProduct32BitUnsignedAccelerated: int = ...,
        integerDotProduct32BitSignedAccelerated: int = ...,
        integerDotProduct32BitMixedSignednessAccelerated: int = ...,
        integerDotProduct64BitUnsignedAccelerated: int = ...,
        integerDotProduct64BitSignedAccelerated: int = ...,
        integerDotProduct64BitMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating8BitUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating8BitSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating8BitMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating4x8BitPackedUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating4x8BitPackedSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating4x8BitPackedMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating16BitUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating16BitSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating16BitMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating32BitUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating32BitSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating32BitMixedSignednessAccelerated: int = ...,
        integerDotProductAccumulatingSaturating64BitUnsignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating64BitSignedAccelerated: int = ...,
        integerDotProductAccumulatingSaturating64BitMixedSignednessAccelerated: int = ...,
        storageTexelBufferOffsetAlignmentBytes: int = ...,
        storageTexelBufferOffsetSingleTexelAlignment: int = ...,
        uniformTexelBufferOffsetAlignmentBytes: int = ...,
        uniformTexelBufferOffsetSingleTexelAlignment: int = ...,
        maxBufferSize: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkan14Features(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    globalPriorityQuery: int
    shaderSubgroupRotate: int
    shaderSubgroupRotateClustered: int
    shaderFloatControls2: int
    shaderExpectAssume: int
    rectangularLines: int
    bresenhamLines: int
    smoothLines: int
    stippledRectangularLines: int
    stippledBresenhamLines: int
    stippledSmoothLines: int
    vertexAttributeInstanceRateDivisor: int
    vertexAttributeInstanceRateZeroDivisor: int
    indexTypeUint8: int
    dynamicRenderingLocalRead: int
    maintenance5: int
    maintenance6: int
    pipelineProtectedAccess: int
    pipelineRobustness: int
    hostImageCopy: int
    pushDescriptor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        globalPriorityQuery: int = ...,
        shaderSubgroupRotate: int = ...,
        shaderSubgroupRotateClustered: int = ...,
        shaderFloatControls2: int = ...,
        shaderExpectAssume: int = ...,
        rectangularLines: int = ...,
        bresenhamLines: int = ...,
        smoothLines: int = ...,
        stippledRectangularLines: int = ...,
        stippledBresenhamLines: int = ...,
        stippledSmoothLines: int = ...,
        vertexAttributeInstanceRateDivisor: int = ...,
        vertexAttributeInstanceRateZeroDivisor: int = ...,
        indexTypeUint8: int = ...,
        dynamicRenderingLocalRead: int = ...,
        maintenance5: int = ...,
        maintenance6: int = ...,
        pipelineProtectedAccess: int = ...,
        pipelineRobustness: int = ...,
        hostImageCopy: int = ...,
        pushDescriptor: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkan14Properties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    lineSubPixelPrecisionBits: int
    maxVertexAttribDivisor: int
    supportsNonZeroFirstInstance: int
    maxPushDescriptors: int
    dynamicRenderingLocalReadDepthStencilAttachments: int
    dynamicRenderingLocalReadMultisampledAttachments: int
    earlyFragmentMultisampleCoverageAfterSampleCounting: int
    earlyFragmentSampleMaskTestBeforeSampleCounting: int
    depthStencilSwizzleOneSupport: int
    polygonModePointSize: int
    nonStrictSinglePixelWideLinesUseParallelogram: int
    nonStrictWideLinesUseParallelogram: int
    blockTexelViewCompatibleMultipleLayers: int
    maxCombinedImageSamplerDescriptorCount: int
    fragmentShadingRateClampCombinerInputs: int
    defaultRobustnessStorageBuffers: VkPipelineRobustnessBufferBehavior
    defaultRobustnessUniformBuffers: VkPipelineRobustnessBufferBehavior
    defaultRobustnessVertexInputs: VkPipelineRobustnessBufferBehavior
    defaultRobustnessImages: VkPipelineRobustnessImageBehavior
    copySrcLayoutCount: int
    pCopySrcLayouts: Any
    copyDstLayoutCount: int
    pCopyDstLayouts: Any
    optimalTilingLayoutUUID: ctypes.Array[Any]
    identicalMemoryTypeRequirements: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        lineSubPixelPrecisionBits: int = ...,
        maxVertexAttribDivisor: int = ...,
        supportsNonZeroFirstInstance: int = ...,
        maxPushDescriptors: int = ...,
        dynamicRenderingLocalReadDepthStencilAttachments: int = ...,
        dynamicRenderingLocalReadMultisampledAttachments: int = ...,
        earlyFragmentMultisampleCoverageAfterSampleCounting: int = ...,
        earlyFragmentSampleMaskTestBeforeSampleCounting: int = ...,
        depthStencilSwizzleOneSupport: int = ...,
        polygonModePointSize: int = ...,
        nonStrictSinglePixelWideLinesUseParallelogram: int = ...,
        nonStrictWideLinesUseParallelogram: int = ...,
        blockTexelViewCompatibleMultipleLayers: int = ...,
        maxCombinedImageSamplerDescriptorCount: int = ...,
        fragmentShadingRateClampCombinerInputs: int = ...,
        defaultRobustnessStorageBuffers: VkPipelineRobustnessBufferBehavior = ...,
        defaultRobustnessUniformBuffers: VkPipelineRobustnessBufferBehavior = ...,
        defaultRobustnessVertexInputs: VkPipelineRobustnessBufferBehavior = ...,
        defaultRobustnessImages: VkPipelineRobustnessImageBehavior = ...,
        copySrcLayoutCount: int = ...,
        pCopySrcLayouts: Sequence[VkImageLayout] | Buffer | ctypes.Array[Any] | int | None = ...,
        copyDstLayoutCount: int = ...,
        pCopyDstLayouts: Sequence[VkImageLayout] | Buffer | ctypes.Array[Any] | int | None = ...,
        optimalTilingLayoutUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        identicalMemoryTypeRequirements: int = ...,
    ) -> None: ...

class VkPhysicalDeviceVulkanMemoryModelFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vulkanMemoryModel: int
    vulkanMemoryModelDeviceScope: int
    vulkanMemoryModelAvailabilityVisibilityChains: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vulkanMemoryModel: int = ...,
        vulkanMemoryModelDeviceScope: int = ...,
        vulkanMemoryModelAvailabilityVisibilityChains: int = ...,
    ) -> None: ...

class VkPhysicalDeviceWorkgroupMemoryExplicitLayoutFeaturesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    workgroupMemoryExplicitLayout: int
    workgroupMemoryExplicitLayoutScalarBlockLayout: int
    workgroupMemoryExplicitLayout8BitAccess: int
    workgroupMemoryExplicitLayout16BitAccess: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        workgroupMemoryExplicitLayout: int = ...,
        workgroupMemoryExplicitLayoutScalarBlockLayout: int = ...,
        workgroupMemoryExplicitLayout8BitAccess: int = ...,
        workgroupMemoryExplicitLayout16BitAccess: int = ...,
    ) -> None: ...

class VkPhysicalDeviceYcbcr2Plane444FormatsFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    ycbcr2plane444Formats: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        ycbcr2plane444Formats: int = ...,
    ) -> None: ...

class VkPhysicalDeviceYcbcrDegammaFeaturesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    ycbcrDegamma: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        ycbcrDegamma: int = ...,
    ) -> None: ...

class VkPhysicalDeviceYcbcrImageArraysFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    ycbcrImageArrays: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        ycbcrImageArrays: int = ...,
    ) -> None: ...

class VkPhysicalDeviceYcbcrImageMipmapsFeaturesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    ycbcrImageMipmaps: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        ycbcrImageMipmaps: int = ...,
    ) -> None: ...

class VkPhysicalDeviceZeroInitializeDeviceMemoryFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    zeroInitializeDeviceMemory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        zeroInitializeDeviceMemory: int = ...,
    ) -> None: ...

class VkPhysicalDeviceZeroInitializeWorkgroupMemoryFeatures(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shaderZeroInitializeWorkgroupMemory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shaderZeroInitializeWorkgroupMemory: int = ...,
    ) -> None: ...

class VkPipelineBinaryCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pKeysAndDataInfo: Any
    pipeline: int
    pPipelineCreateInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pKeysAndDataInfo: VkPipelineBinaryKeysAndDataKHR | Sequence[VkPipelineBinaryKeysAndDataKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pipeline: VkPipeline | int = ...,
        pPipelineCreateInfo: VkPipelineCreateInfoKHR | Sequence[VkPipelineCreateInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineBinaryDataInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineBinary: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineBinary: VkPipelineBinaryKHR | int = ...,
    ) -> None: ...

class VkPipelineBinaryDataKHR(ctypes.Structure):
    dataSize: int
    pData: Any
    def __init__(self, dataSize: int = ..., pData: Any = ...) -> None: ...

class VkPipelineBinaryHandlesInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineBinaryCount: int
    pPipelineBinaries: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineBinaryCount: int = ...,
        pPipelineBinaries: Sequence[VkPipelineBinaryKHR | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineBinaryInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    binaryCount: int
    pPipelineBinaries: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        binaryCount: int = ...,
        pPipelineBinaries: Sequence[VkPipelineBinaryKHR | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineBinaryKeyKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    keySize: int
    key: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        keySize: int = ...,
        key: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPipelineBinaryKeysAndDataKHR(ctypes.Structure):
    binaryCount: int
    pPipelineBinaryKeys: Any
    pPipelineBinaryData: Any
    def __init__(
        self,
        binaryCount: int = ...,
        pPipelineBinaryKeys: Sequence[VkPipelineBinaryKeyKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pPipelineBinaryData: Sequence[VkPipelineBinaryDataKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineCacheCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCacheCreateFlags
    initialDataSize: int
    pInitialData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCacheCreateFlags = ...,
        initialDataSize: int = ...,
        pInitialData: Any = ...,
    ) -> None: ...

class VkPipelineCacheHeaderVersionDataGraphQCOM(ctypes.Structure):
    headerSize: int
    headerVersion: VkPipelineCacheHeaderVersion
    cacheType: VkDataGraphModelCacheTypeQCOM
    cacheVersion: int
    toolchainVersion: ctypes.Array[Any]
    def __init__(
        self,
        headerSize: int = ...,
        headerVersion: VkPipelineCacheHeaderVersion = ...,
        cacheType: VkDataGraphModelCacheTypeQCOM = ...,
        cacheVersion: int = ...,
        toolchainVersion: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPipelineCacheHeaderVersionOne(ctypes.Structure):
    headerSize: int
    headerVersion: VkPipelineCacheHeaderVersion
    vendorID: int
    deviceID: int
    pipelineCacheUUID: ctypes.Array[Any]
    def __init__(
        self,
        headerSize: int = ...,
        headerVersion: VkPipelineCacheHeaderVersion = ...,
        vendorID: int = ...,
        deviceID: int = ...,
        pipelineCacheUUID: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPipelineColorBlendAdvancedStateCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcPremultiplied: int
    dstPremultiplied: int
    blendOverlap: VkBlendOverlapEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcPremultiplied: int = ...,
        dstPremultiplied: int = ...,
        blendOverlap: VkBlendOverlapEXT = ...,
    ) -> None: ...

class VkPipelineColorBlendAttachmentState(ctypes.Structure):
    blendEnable: int
    srcColorBlendFactor: VkBlendFactor
    dstColorBlendFactor: VkBlendFactor
    colorBlendOp: VkBlendOp
    srcAlphaBlendFactor: VkBlendFactor
    dstAlphaBlendFactor: VkBlendFactor
    alphaBlendOp: VkBlendOp
    colorWriteMask: VkColorComponentFlags
    def __init__(
        self,
        blendEnable: int = ...,
        srcColorBlendFactor: VkBlendFactor = ...,
        dstColorBlendFactor: VkBlendFactor = ...,
        colorBlendOp: VkBlendOp = ...,
        srcAlphaBlendFactor: VkBlendFactor = ...,
        dstAlphaBlendFactor: VkBlendFactor = ...,
        alphaBlendOp: VkBlendOp = ...,
        colorWriteMask: VkColorComponentFlags = ...,
    ) -> None: ...

class VkPipelineColorBlendStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineColorBlendStateCreateFlags
    logicOpEnable: int
    logicOp: VkLogicOp
    attachmentCount: int
    pAttachments: Any
    blendConstants: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineColorBlendStateCreateFlags = ...,
        logicOpEnable: int = ...,
        logicOp: VkLogicOp = ...,
        attachmentCount: int = ...,
        pAttachments: Sequence[VkPipelineColorBlendAttachmentState] | Buffer | ctypes.Array[Any] | int | None = ...,
        blendConstants: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPipelineColorWriteCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    attachmentCount: int
    pColorWriteEnables: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        attachmentCount: int = ...,
        pColorWriteEnables: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineCompilerControlCreateInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    compilerControlFlags: VkPipelineCompilerControlFlagsAMD
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        compilerControlFlags: VkPipelineCompilerControlFlagsAMD = ...,
    ) -> None: ...

class VkPipelineCoverageModulationStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCoverageModulationStateCreateFlagsNV
    coverageModulationMode: VkCoverageModulationModeNV
    coverageModulationTableEnable: int
    coverageModulationTableCount: int
    pCoverageModulationTable: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCoverageModulationStateCreateFlagsNV = ...,
        coverageModulationMode: VkCoverageModulationModeNV = ...,
        coverageModulationTableEnable: int = ...,
        coverageModulationTableCount: int = ...,
        pCoverageModulationTable: Sequence[float] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineCoverageReductionStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCoverageReductionStateCreateFlagsNV
    coverageReductionMode: VkCoverageReductionModeNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCoverageReductionStateCreateFlagsNV = ...,
        coverageReductionMode: VkCoverageReductionModeNV = ...,
    ) -> None: ...

class VkPipelineCoverageToColorStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCoverageToColorStateCreateFlagsNV
    coverageToColorEnable: int
    coverageToColorLocation: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCoverageToColorStateCreateFlagsNV = ...,
        coverageToColorEnable: int = ...,
        coverageToColorLocation: int = ...,
    ) -> None: ...

class VkPipelineCreateFlags2CreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCreateFlags2
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCreateFlags2 = ...,
    ) -> None: ...

class VkPipelineCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkPipelineCreationFeedback(ctypes.Structure):
    flags: VkPipelineCreationFeedbackFlags
    duration: int
    def __init__(self, flags: VkPipelineCreationFeedbackFlags = ..., duration: int = ...) -> None: ...

class VkPipelineCreationFeedbackCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pPipelineCreationFeedback: Any
    pipelineStageCreationFeedbackCount: int
    pPipelineStageCreationFeedbacks: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pPipelineCreationFeedback: VkPipelineCreationFeedback | Sequence[VkPipelineCreationFeedback] | Buffer | ctypes.Array[Any] | int | None = ...,
        pipelineStageCreationFeedbackCount: int = ...,
        pPipelineStageCreationFeedbacks: Sequence[VkPipelineCreationFeedback] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineDepthStencilStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineDepthStencilStateCreateFlags
    depthTestEnable: int
    depthWriteEnable: int
    depthCompareOp: VkCompareOp
    depthBoundsTestEnable: int
    stencilTestEnable: int
    front: VkStencilOpState
    back: VkStencilOpState
    minDepthBounds: float
    maxDepthBounds: float
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineDepthStencilStateCreateFlags = ...,
        depthTestEnable: int = ...,
        depthWriteEnable: int = ...,
        depthCompareOp: VkCompareOp = ...,
        depthBoundsTestEnable: int = ...,
        stencilTestEnable: int = ...,
        front: VkStencilOpState = ...,
        back: VkStencilOpState = ...,
        minDepthBounds: float = ...,
        maxDepthBounds: float = ...,
    ) -> None: ...

class VkPipelineDiscardRectangleStateCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineDiscardRectangleStateCreateFlagsEXT
    discardRectangleMode: VkDiscardRectangleModeEXT
    discardRectangleCount: int
    pDiscardRectangles: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineDiscardRectangleStateCreateFlagsEXT = ...,
        discardRectangleMode: VkDiscardRectangleModeEXT = ...,
        discardRectangleCount: int = ...,
        pDiscardRectangles: Sequence[VkRect2D] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineDynamicStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineDynamicStateCreateFlags
    dynamicStateCount: int
    pDynamicStates: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineDynamicStateCreateFlags = ...,
        dynamicStateCount: int = ...,
        pDynamicStates: Sequence[VkDynamicState] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineExecutableInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipeline: int
    executableIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipeline: VkPipeline | int = ...,
        executableIndex: int = ...,
    ) -> None: ...

class VkPipelineExecutableInternalRepresentationKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    name: bytes
    description: bytes
    isText: int
    dataSize: int
    pData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        name: bytes | str = ...,
        description: bytes | str = ...,
        isText: int = ...,
        dataSize: int = ...,
        pData: Any = ...,
    ) -> None: ...

class VkPipelineExecutablePropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stages: VkShaderStageFlags
    name: bytes
    description: bytes
    subgroupSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stages: VkShaderStageFlags = ...,
        name: bytes | str = ...,
        description: bytes | str = ...,
        subgroupSize: int = ...,
    ) -> None: ...

class VkPipelineExecutableStatisticKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    name: bytes
    description: bytes
    format: VkPipelineExecutableStatisticFormatKHR
    value: VkPipelineExecutableStatisticValueKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        name: bytes | str = ...,
        description: bytes | str = ...,
        format: VkPipelineExecutableStatisticFormatKHR = ...,
        value: VkPipelineExecutableStatisticValueKHR = ...,
    ) -> None: ...

class VkPipelineExecutableStatisticValueKHR(ctypes.Union):
    b32: int
    i64: int
    u64: int
    f64: float
    def __init__(self, b32: int = ..., i64: int = ..., u64: int = ..., f64: float = ...) -> None: ...

class VkPipelineFragmentDensityMapLayeredCreateInfoVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxFragmentDensityMapLayers: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxFragmentDensityMapLayers: int = ...,
    ) -> None: ...

class VkPipelineFragmentShadingRateEnumStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shadingRateType: VkFragmentShadingRateTypeNV
    shadingRate: VkFragmentShadingRateNV
    combinerOps: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shadingRateType: VkFragmentShadingRateTypeNV = ...,
        shadingRate: VkFragmentShadingRateNV = ...,
        combinerOps: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPipelineFragmentShadingRateStateCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentSize: VkExtent2D
    combinerOps: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentSize: VkExtent2D = ...,
        combinerOps: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPipelineIndirectDeviceAddressInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineBindPoint: VkPipelineBindPoint
    pipeline: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineBindPoint: VkPipelineBindPoint = ...,
        pipeline: VkPipeline | int = ...,
    ) -> None: ...

class VkPipelineInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipeline: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipeline: VkPipeline | int = ...,
    ) -> None: ...

class VkPipelineInputAssemblyStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineInputAssemblyStateCreateFlags
    topology: VkPrimitiveTopology
    primitiveRestartEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineInputAssemblyStateCreateFlags = ...,
        topology: VkPrimitiveTopology = ...,
        primitiveRestartEnable: int = ...,
    ) -> None: ...

class VkPipelineLayoutCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineLayoutCreateFlags
    setLayoutCount: int
    pSetLayouts: Any
    pushConstantRangeCount: int
    pPushConstantRanges: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineLayoutCreateFlags = ...,
        setLayoutCount: int = ...,
        pSetLayouts: Sequence[VkDescriptorSetLayout | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pushConstantRangeCount: int = ...,
        pPushConstantRanges: Sequence[VkPushConstantRange] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineLibraryCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    libraryCount: int
    pLibraries: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        libraryCount: int = ...,
        pLibraries: Sequence[VkPipeline | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineMultisampleStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineMultisampleStateCreateFlags
    rasterizationSamples: VkSampleCountFlagBits
    sampleShadingEnable: int
    minSampleShading: float
    pSampleMask: Any
    alphaToCoverageEnable: int
    alphaToOneEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineMultisampleStateCreateFlags = ...,
        rasterizationSamples: VkSampleCountFlagBits = ...,
        sampleShadingEnable: int = ...,
        minSampleShading: float = ...,
        pSampleMask: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        alphaToCoverageEnable: int = ...,
        alphaToOneEnable: int = ...,
    ) -> None: ...

class VkPipelinePropertiesIdentifierEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipelineIdentifier: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipelineIdentifier: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkPipelineRasterizationConservativeStateCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineRasterizationConservativeStateCreateFlagsEXT
    conservativeRasterizationMode: VkConservativeRasterizationModeEXT
    extraPrimitiveOverestimationSize: float
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineRasterizationConservativeStateCreateFlagsEXT = ...,
        conservativeRasterizationMode: VkConservativeRasterizationModeEXT = ...,
        extraPrimitiveOverestimationSize: float = ...,
    ) -> None: ...

class VkPipelineRasterizationDepthClipStateCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineRasterizationDepthClipStateCreateFlagsEXT
    depthClipEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineRasterizationDepthClipStateCreateFlagsEXT = ...,
        depthClipEnable: int = ...,
    ) -> None: ...

class VkPipelineRasterizationLineStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    lineRasterizationMode: VkLineRasterizationMode
    stippledLineEnable: int
    lineStippleFactor: int
    lineStipplePattern: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        lineRasterizationMode: VkLineRasterizationMode = ...,
        stippledLineEnable: int = ...,
        lineStippleFactor: int = ...,
        lineStipplePattern: int = ...,
    ) -> None: ...

class VkPipelineRasterizationProvokingVertexStateCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    provokingVertexMode: VkProvokingVertexModeEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        provokingVertexMode: VkProvokingVertexModeEXT = ...,
    ) -> None: ...

class VkPipelineRasterizationStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineRasterizationStateCreateFlags
    depthClampEnable: int
    rasterizerDiscardEnable: int
    polygonMode: VkPolygonMode
    cullMode: VkCullModeFlags
    frontFace: VkFrontFace
    depthBiasEnable: int
    depthBiasConstantFactor: float
    depthBiasClamp: float
    depthBiasSlopeFactor: float
    lineWidth: float
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineRasterizationStateCreateFlags = ...,
        depthClampEnable: int = ...,
        rasterizerDiscardEnable: int = ...,
        polygonMode: VkPolygonMode = ...,
        cullMode: VkCullModeFlags = ...,
        frontFace: VkFrontFace = ...,
        depthBiasEnable: int = ...,
        depthBiasConstantFactor: float = ...,
        depthBiasClamp: float = ...,
        depthBiasSlopeFactor: float = ...,
        lineWidth: float = ...,
    ) -> None: ...

class VkPipelineRasterizationStateRasterizationOrderAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rasterizationOrder: VkRasterizationOrderAMD
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rasterizationOrder: VkRasterizationOrderAMD = ...,
    ) -> None: ...

class VkPipelineRasterizationStateStreamCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineRasterizationStateStreamCreateFlagsEXT
    rasterizationStream: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineRasterizationStateStreamCreateFlagsEXT = ...,
        rasterizationStream: int = ...,
    ) -> None: ...

class VkPipelineRenderingCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    viewMask: int
    colorAttachmentCount: int
    pColorAttachmentFormats: Any
    depthAttachmentFormat: VkFormat
    stencilAttachmentFormat: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        viewMask: int = ...,
        colorAttachmentCount: int = ...,
        pColorAttachmentFormats: Sequence[VkFormat] | Buffer | ctypes.Array[Any] | int | None = ...,
        depthAttachmentFormat: VkFormat = ...,
        stencilAttachmentFormat: VkFormat = ...,
    ) -> None: ...

class VkPipelineRepresentativeFragmentTestStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    representativeFragmentTestEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        representativeFragmentTestEnable: int = ...,
    ) -> None: ...

class VkPipelineRobustnessCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    storageBuffers: VkPipelineRobustnessBufferBehavior
    uniformBuffers: VkPipelineRobustnessBufferBehavior
    vertexInputs: VkPipelineRobustnessBufferBehavior
    images: VkPipelineRobustnessImageBehavior
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        storageBuffers: VkPipelineRobustnessBufferBehavior = ...,
        uniformBuffers: VkPipelineRobustnessBufferBehavior = ...,
        vertexInputs: VkPipelineRobustnessBufferBehavior = ...,
        images: VkPipelineRobustnessImageBehavior = ...,
    ) -> None: ...

class VkPipelineSampleLocationsStateCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sampleLocationsEnable: int
    sampleLocationsInfo: VkSampleLocationsInfoEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sampleLocationsEnable: int = ...,
        sampleLocationsInfo: VkSampleLocationsInfoEXT = ...,
    ) -> None: ...

class VkPipelineShaderStageCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineShaderStageCreateFlags
    stage: VkShaderStageFlagBits
    module: int
    pName: Any
    pSpecializationInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineShaderStageCreateFlags = ...,
        stage: VkShaderStageFlagBits = ...,
        module: VkShaderModule | int = ...,
        pName: str | bytes | int | None = ...,
        pSpecializationInfo: VkSpecializationInfo | Sequence[VkSpecializationInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineShaderStageModuleIdentifierCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    identifierSize: int
    pIdentifier: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        identifierSize: int = ...,
        pIdentifier: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineShaderStageNodeCreateInfoAMDX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pName: Any
    index: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pName: str | bytes | int | None = ...,
        index: int = ...,
    ) -> None: ...

class VkPipelineShaderStageRequiredSubgroupSizeCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    requiredSubgroupSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        requiredSubgroupSize: int = ...,
    ) -> None: ...

class VkPipelineTessellationDomainOriginStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    domainOrigin: VkTessellationDomainOrigin
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        domainOrigin: VkTessellationDomainOrigin = ...,
    ) -> None: ...

class VkPipelineTessellationStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineTessellationStateCreateFlags
    patchControlPoints: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineTessellationStateCreateFlags = ...,
        patchControlPoints: int = ...,
    ) -> None: ...

class VkPipelineVertexInputDivisorStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    vertexBindingDivisorCount: int
    pVertexBindingDivisors: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        vertexBindingDivisorCount: int = ...,
        pVertexBindingDivisors: Sequence[VkVertexInputBindingDivisorDescription] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineVertexInputStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineVertexInputStateCreateFlags
    vertexBindingDescriptionCount: int
    pVertexBindingDescriptions: Any
    vertexAttributeDescriptionCount: int
    pVertexAttributeDescriptions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineVertexInputStateCreateFlags = ...,
        vertexBindingDescriptionCount: int = ...,
        pVertexBindingDescriptions: Sequence[VkVertexInputBindingDescription] | Buffer | ctypes.Array[Any] | int | None = ...,
        vertexAttributeDescriptionCount: int = ...,
        pVertexAttributeDescriptions: Sequence[VkVertexInputAttributeDescription] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineViewportCoarseSampleOrderStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sampleOrderType: VkCoarseSampleOrderTypeNV
    customSampleOrderCount: int
    pCustomSampleOrders: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sampleOrderType: VkCoarseSampleOrderTypeNV = ...,
        customSampleOrderCount: int = ...,
        pCustomSampleOrders: Sequence[VkCoarseSampleOrderCustomNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineViewportDepthClampControlCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthClampMode: VkDepthClampModeEXT
    pDepthClampRange: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthClampMode: VkDepthClampModeEXT = ...,
        pDepthClampRange: VkDepthClampRangeEXT | Sequence[VkDepthClampRangeEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineViewportDepthClipControlCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    negativeOneToOne: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        negativeOneToOne: int = ...,
    ) -> None: ...

class VkPipelineViewportExclusiveScissorStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    exclusiveScissorCount: int
    pExclusiveScissors: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        exclusiveScissorCount: int = ...,
        pExclusiveScissors: Sequence[VkRect2D] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineViewportShadingRateImageStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    shadingRateImageEnable: int
    viewportCount: int
    pShadingRatePalettes: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        shadingRateImageEnable: int = ...,
        viewportCount: int = ...,
        pShadingRatePalettes: Sequence[VkShadingRatePaletteNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineViewportStateCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineViewportStateCreateFlags
    viewportCount: int
    pViewports: Any
    scissorCount: int
    pScissors: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineViewportStateCreateFlags = ...,
        viewportCount: int = ...,
        pViewports: Sequence[VkViewport] | Buffer | ctypes.Array[Any] | int | None = ...,
        scissorCount: int = ...,
        pScissors: Sequence[VkRect2D] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineViewportSwizzleStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineViewportSwizzleStateCreateFlagsNV
    viewportCount: int
    pViewportSwizzles: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineViewportSwizzleStateCreateFlagsNV = ...,
        viewportCount: int = ...,
        pViewportSwizzles: Sequence[VkViewportSwizzleNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPipelineViewportWScalingStateCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    viewportWScalingEnable: int
    viewportCount: int
    pViewportWScalings: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        viewportWScalingEnable: int = ...,
        viewportCount: int = ...,
        pViewportWScalings: Sequence[VkViewportWScalingNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPresentFrameTokenGGP(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    frameToken: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        frameToken: int = ...,
    ) -> None: ...

class VkPresentId2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainCount: int
    pPresentIds: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainCount: int = ...,
        pPresentIds: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPresentIdKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainCount: int
    pPresentIds: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainCount: int = ...,
        pPresentIds: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPresentInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    waitSemaphoreCount: int
    pWaitSemaphores: Any
    swapchainCount: int
    pSwapchains: Any
    pImageIndices: Any
    pResults: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        waitSemaphoreCount: int = ...,
        pWaitSemaphores: Sequence[VkSemaphore | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        swapchainCount: int = ...,
        pSwapchains: Sequence[VkSwapchainKHR | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pImageIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pResults: Sequence[VkResult] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPresentRegionKHR(ctypes.Structure):
    rectangleCount: int
    pRectangles: Any
    def __init__(
        self,
        rectangleCount: int = ...,
        pRectangles: Sequence[VkRectLayerKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPresentRegionsKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainCount: int = ...,
        pRegions: Sequence[VkPresentRegionKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPresentStageTimeEXT(ctypes.Structure):
    stage: VkPresentStageFlagsEXT
    time: int
    def __init__(self, stage: VkPresentStageFlagsEXT = ..., time: int = ...) -> None: ...

class VkPresentTimeGOOGLE(ctypes.Structure):
    presentID: int
    desiredPresentTime: int
    def __init__(self, presentID: int = ..., desiredPresentTime: int = ...) -> None: ...

class VkPresentTimesInfoGOOGLE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainCount: int
    pTimes: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainCount: int = ...,
        pTimes: Sequence[VkPresentTimeGOOGLE] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPresentTimingInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPresentTimingInfoFlagsEXT
    targetTime: int
    timeDomainId: int
    presentStageQueries: VkPresentStageFlagsEXT
    targetTimeDomainPresentStage: VkPresentStageFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPresentTimingInfoFlagsEXT = ...,
        targetTime: int = ...,
        timeDomainId: int = ...,
        presentStageQueries: VkPresentStageFlagsEXT = ...,
        targetTimeDomainPresentStage: VkPresentStageFlagsEXT = ...,
    ) -> None: ...

class VkPresentTimingSurfaceCapabilitiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentTimingSupported: int
    presentAtAbsoluteTimeSupported: int
    presentAtRelativeTimeSupported: int
    presentStageQueries: VkPresentStageFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentTimingSupported: int = ...,
        presentAtAbsoluteTimeSupported: int = ...,
        presentAtRelativeTimeSupported: int = ...,
        presentStageQueries: VkPresentStageFlagsEXT = ...,
    ) -> None: ...

class VkPresentTimingsInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainCount: int
    pTimingInfos: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainCount: int = ...,
        pTimingInfos: Sequence[VkPresentTimingInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPresentWait2InfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentId: int
    timeout: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentId: int = ...,
        timeout: int = ...,
    ) -> None: ...

class VkPrivateDataSlotCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPrivateDataSlotCreateFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPrivateDataSlotCreateFlags = ...,
    ) -> None: ...

class VkProtectedSubmitInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    protectedSubmit: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        protectedSubmit: int = ...,
    ) -> None: ...

class VkPushConstantBankInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    bank: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., bank: int = ...) -> None: ...

class VkPushConstantRange(ctypes.Structure):
    stageFlags: VkShaderStageFlags
    offset: int
    size: int
    def __init__(
        self,
        stageFlags: VkShaderStageFlags = ...,
        offset: int = ...,
        size: int = ...,
    ) -> None: ...

class VkPushConstantsInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    layout: int
    stageFlags: VkShaderStageFlags
    offset: int
    size: int
    pValues: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        layout: VkPipelineLayout | int = ...,
        stageFlags: VkShaderStageFlags = ...,
        offset: int = ...,
        size: int = ...,
        pValues: Any = ...,
    ) -> None: ...

class VkPushDataInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    offset: int
    data: VkHostAddressRangeConstEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        offset: int = ...,
        data: VkHostAddressRangeConstEXT = ...,
    ) -> None: ...

class VkPushDescriptorSetInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stageFlags: VkShaderStageFlags
    layout: int
    set: int
    descriptorWriteCount: int
    pDescriptorWrites: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stageFlags: VkShaderStageFlags = ...,
        layout: VkPipelineLayout | int = ...,
        set: int = ...,
        descriptorWriteCount: int = ...,
        pDescriptorWrites: Sequence[VkWriteDescriptorSet] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkPushDescriptorSetWithTemplateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    descriptorUpdateTemplate: int
    layout: int
    set: int
    pData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        descriptorUpdateTemplate: VkDescriptorUpdateTemplate | int = ...,
        layout: VkPipelineLayout | int = ...,
        set: int = ...,
        pData: Any = ...,
    ) -> None: ...

class VkQueryLowLatencySupportNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pQueriedLowLatencyData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pQueriedLowLatencyData: Any = ...,
    ) -> None: ...

class VkQueryPoolCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkQueryPoolCreateFlags
    queryType: VkQueryType
    queryCount: int
    pipelineStatistics: VkQueryPipelineStatisticFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkQueryPoolCreateFlags = ...,
        queryType: VkQueryType = ...,
        queryCount: int = ...,
        pipelineStatistics: VkQueryPipelineStatisticFlags = ...,
    ) -> None: ...

class VkQueryPoolPerformanceCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queueFamilyIndex: int
    counterIndexCount: int
    pCounterIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queueFamilyIndex: int = ...,
        counterIndexCount: int = ...,
        pCounterIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkQueryPoolPerformanceQueryCreateInfoINTEL(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    performanceCountersSampling: VkQueryPoolSamplingModeINTEL
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        performanceCountersSampling: VkQueryPoolSamplingModeINTEL = ...,
    ) -> None: ...

class VkQueryPoolVideoEncodeFeedbackCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    encodeFeedbackFlags: VkVideoEncodeFeedbackFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        encodeFeedbackFlags: VkVideoEncodeFeedbackFlagsKHR = ...,
    ) -> None: ...

class VkQueryPoolVideoEncodePerPartitionFeedbackCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxPerPartitionFeedbackEntries: int
    perPartitionEncodeFeedbackFlags: VkVideoEncodePerPartitionFeedbackFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxPerPartitionFeedbackEntries: int = ...,
        perPartitionEncodeFeedbackFlags: VkVideoEncodePerPartitionFeedbackFlagsKHR = ...,
    ) -> None: ...

class VkQueueFamilyCheckpointProperties2NV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    checkpointExecutionStageMask: VkPipelineStageFlags2
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        checkpointExecutionStageMask: VkPipelineStageFlags2 = ...,
    ) -> None: ...

class VkQueueFamilyCheckpointPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    checkpointExecutionStageMask: VkPipelineStageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        checkpointExecutionStageMask: VkPipelineStageFlags = ...,
    ) -> None: ...

class VkQueueFamilyDataGraphOpticalFlowPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportedOutputGridSizes: VkDataGraphOpticalFlowGridSizeFlagsARM
    supportedHintGridSizes: VkDataGraphOpticalFlowGridSizeFlagsARM
    hintSupported: int
    costSupported: int
    minWidth: int
    minHeight: int
    maxWidth: int
    maxHeight: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportedOutputGridSizes: VkDataGraphOpticalFlowGridSizeFlagsARM = ...,
        supportedHintGridSizes: VkDataGraphOpticalFlowGridSizeFlagsARM = ...,
        hintSupported: int = ...,
        costSupported: int = ...,
        minWidth: int = ...,
        minHeight: int = ...,
        maxWidth: int = ...,
        maxHeight: int = ...,
    ) -> None: ...

class VkQueueFamilyDataGraphProcessingEnginePropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    foreignSemaphoreHandleTypes: VkExternalSemaphoreHandleTypeFlags
    foreignMemoryHandleTypes: VkExternalMemoryHandleTypeFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        foreignSemaphoreHandleTypes: VkExternalSemaphoreHandleTypeFlags = ...,
        foreignMemoryHandleTypes: VkExternalMemoryHandleTypeFlags = ...,
    ) -> None: ...

class VkQueueFamilyDataGraphPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    engine: VkPhysicalDeviceDataGraphProcessingEngineARM
    operation: VkPhysicalDeviceDataGraphOperationSupportARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        engine: VkPhysicalDeviceDataGraphProcessingEngineARM = ...,
        operation: VkPhysicalDeviceDataGraphOperationSupportARM = ...,
    ) -> None: ...

class VkQueueFamilyDataGraphTOSAPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    profileCount: int
    pProfiles: Any
    extensionCount: int
    pExtensions: Any
    level: VkDataGraphTOSALevelARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        profileCount: int = ...,
        pProfiles: Sequence[VkDataGraphTOSANameQualityARM] | Buffer | ctypes.Array[Any] | int | None = ...,
        extensionCount: int = ...,
        pExtensions: Sequence[VkDataGraphTOSANameQualityARM] | Buffer | ctypes.Array[Any] | int | None = ...,
        level: VkDataGraphTOSALevelARM = ...,
    ) -> None: ...

class VkQueueFamilyGlobalPriorityProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    priorityCount: int
    priorities: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        priorityCount: int = ...,
        priorities: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkQueueFamilyOptimalImageTransferGranularityPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    optimalImageTransferGranularity: VkExtent3D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        optimalImageTransferGranularity: VkExtent3D = ...,
    ) -> None: ...

class VkQueueFamilyOwnershipTransferPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    optimalImageTransferToQueueFamilies: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        optimalImageTransferToQueueFamilies: int = ...,
    ) -> None: ...

class VkQueueFamilyProperties(ctypes.Structure):
    queueFlags: VkQueueFlags
    queueCount: int
    timestampValidBits: int
    minImageTransferGranularity: VkExtent3D
    def __init__(
        self,
        queueFlags: VkQueueFlags = ...,
        queueCount: int = ...,
        timestampValidBits: int = ...,
        minImageTransferGranularity: VkExtent3D = ...,
    ) -> None: ...

class VkQueueFamilyProperties2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queueFamilyProperties: VkQueueFamilyProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queueFamilyProperties: VkQueueFamilyProperties = ...,
    ) -> None: ...

class VkQueueFamilyQueryResultStatusPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queryResultStatusSupport: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queryResultStatusSupport: int = ...,
    ) -> None: ...

class VkQueueFamilyVideoPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoCodecOperations: VkVideoCodecOperationFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoCodecOperations: VkVideoCodecOperationFlagsKHR = ...,
    ) -> None: ...

class VkRayTracingPipelineClusterAccelerationStructureCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    allowClusterAccelerationStructure: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        allowClusterAccelerationStructure: int = ...,
    ) -> None: ...

class VkRayTracingPipelineCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCreateFlags
    stageCount: int
    pStages: Any
    groupCount: int
    pGroups: Any
    maxPipelineRayRecursionDepth: int
    pLibraryInfo: Any
    pLibraryInterface: Any
    pDynamicState: Any
    layout: int
    basePipelineHandle: int
    basePipelineIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCreateFlags = ...,
        stageCount: int = ...,
        pStages: Sequence[VkPipelineShaderStageCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        groupCount: int = ...,
        pGroups: Sequence[VkRayTracingShaderGroupCreateInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        maxPipelineRayRecursionDepth: int = ...,
        pLibraryInfo: VkPipelineLibraryCreateInfoKHR | Sequence[VkPipelineLibraryCreateInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pLibraryInterface: VkRayTracingPipelineInterfaceCreateInfoKHR | Sequence[VkRayTracingPipelineInterfaceCreateInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDynamicState: VkPipelineDynamicStateCreateInfo | Sequence[VkPipelineDynamicStateCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        layout: VkPipelineLayout | int = ...,
        basePipelineHandle: VkPipeline | int = ...,
        basePipelineIndex: int = ...,
    ) -> None: ...

class VkRayTracingPipelineCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkPipelineCreateFlags
    stageCount: int
    pStages: Any
    groupCount: int
    pGroups: Any
    maxRecursionDepth: int
    layout: int
    basePipelineHandle: int
    basePipelineIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkPipelineCreateFlags = ...,
        stageCount: int = ...,
        pStages: Sequence[VkPipelineShaderStageCreateInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        groupCount: int = ...,
        pGroups: Sequence[VkRayTracingShaderGroupCreateInfoNV] | Buffer | ctypes.Array[Any] | int | None = ...,
        maxRecursionDepth: int = ...,
        layout: VkPipelineLayout | int = ...,
        basePipelineHandle: VkPipeline | int = ...,
        basePipelineIndex: int = ...,
    ) -> None: ...

class VkRayTracingPipelineInterfaceCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxPipelineRayPayloadSize: int
    maxPipelineRayHitAttributeSize: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxPipelineRayPayloadSize: int = ...,
        maxPipelineRayHitAttributeSize: int = ...,
    ) -> None: ...

class VkRayTracingShaderGroupCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkRayTracingShaderGroupTypeKHR
    generalShader: int
    closestHitShader: int
    anyHitShader: int
    intersectionShader: int
    pShaderGroupCaptureReplayHandle: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkRayTracingShaderGroupTypeKHR = ...,
        generalShader: int = ...,
        closestHitShader: int = ...,
        anyHitShader: int = ...,
        intersectionShader: int = ...,
        pShaderGroupCaptureReplayHandle: Any = ...,
    ) -> None: ...

class VkRayTracingShaderGroupCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkRayTracingShaderGroupTypeKHR
    generalShader: int
    closestHitShader: int
    anyHitShader: int
    intersectionShader: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkRayTracingShaderGroupTypeKHR = ...,
        generalShader: int = ...,
        closestHitShader: int = ...,
        anyHitShader: int = ...,
        intersectionShader: int = ...,
    ) -> None: ...

class VkRect2D(ctypes.Structure):
    offset: VkOffset2D
    extent: VkExtent2D
    def __init__(self, offset: VkOffset2D = ..., extent: VkExtent2D = ...) -> None: ...

class VkRectLayerKHR(ctypes.Structure):
    offset: VkOffset2D
    extent: VkExtent2D
    layer: int
    def __init__(
        self,
        offset: VkOffset2D = ...,
        extent: VkExtent2D = ...,
        layer: int = ...,
    ) -> None: ...

class VkRefreshCycleDurationGOOGLE(ctypes.Structure):
    refreshDuration: int
    def __init__(self, refreshDuration: int = ...) -> None: ...

class VkReleaseCapturedPipelineDataInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pipeline: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pipeline: VkPipeline | int = ...,
    ) -> None: ...

class VkReleaseSwapchainImagesInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchain: int
    imageIndexCount: int
    pImageIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchain: VkSwapchainKHR | int = ...,
        imageIndexCount: int = ...,
        pImageIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassAttachmentBeginInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    attachmentCount: int
    pAttachments: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        attachmentCount: int = ...,
        pAttachments: Sequence[VkImageView | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassBeginInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    renderPass: int
    framebuffer: int
    renderArea: VkRect2D
    clearValueCount: int
    pClearValues: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        renderPass: VkRenderPass | int = ...,
        framebuffer: VkFramebuffer | int = ...,
        renderArea: VkRect2D = ...,
        clearValueCount: int = ...,
        pClearValues: Sequence[VkClearValue] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkRenderPassCreateFlags
    attachmentCount: int
    pAttachments: Any
    subpassCount: int
    pSubpasses: Any
    dependencyCount: int
    pDependencies: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkRenderPassCreateFlags = ...,
        attachmentCount: int = ...,
        pAttachments: Sequence[VkAttachmentDescription] | Buffer | ctypes.Array[Any] | int | None = ...,
        subpassCount: int = ...,
        pSubpasses: Sequence[VkSubpassDescription] | Buffer | ctypes.Array[Any] | int | None = ...,
        dependencyCount: int = ...,
        pDependencies: Sequence[VkSubpassDependency] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassCreateInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkRenderPassCreateFlags
    attachmentCount: int
    pAttachments: Any
    subpassCount: int
    pSubpasses: Any
    dependencyCount: int
    pDependencies: Any
    correlatedViewMaskCount: int
    pCorrelatedViewMasks: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkRenderPassCreateFlags = ...,
        attachmentCount: int = ...,
        pAttachments: Sequence[VkAttachmentDescription2] | Buffer | ctypes.Array[Any] | int | None = ...,
        subpassCount: int = ...,
        pSubpasses: Sequence[VkSubpassDescription2] | Buffer | ctypes.Array[Any] | int | None = ...,
        dependencyCount: int = ...,
        pDependencies: Sequence[VkSubpassDependency2] | Buffer | ctypes.Array[Any] | int | None = ...,
        correlatedViewMaskCount: int = ...,
        pCorrelatedViewMasks: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassCreationControlEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    disallowMerging: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        disallowMerging: int = ...,
    ) -> None: ...

class VkRenderPassCreationFeedbackCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pRenderPassFeedback: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pRenderPassFeedback: VkRenderPassCreationFeedbackInfoEXT | Sequence[VkRenderPassCreationFeedbackInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassCreationFeedbackInfoEXT(ctypes.Structure):
    postMergeSubpassCount: int
    def __init__(self, postMergeSubpassCount: int = ...) -> None: ...

class VkRenderPassFragmentDensityMapCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentDensityMapAttachment: VkAttachmentReference
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentDensityMapAttachment: VkAttachmentReference = ...,
    ) -> None: ...

class VkRenderPassFragmentDensityMapOffsetEndInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fragmentDensityOffsetCount: int
    pFragmentDensityOffsets: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fragmentDensityOffsetCount: int = ...,
        pFragmentDensityOffsets: Sequence[VkOffset2D] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassInputAttachmentAspectCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    aspectReferenceCount: int
    pAspectReferences: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        aspectReferenceCount: int = ...,
        pAspectReferences: Sequence[VkInputAttachmentAspectReference] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassMultiviewCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    subpassCount: int
    pViewMasks: Any
    dependencyCount: int
    pViewOffsets: Any
    correlationMaskCount: int
    pCorrelationMasks: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        subpassCount: int = ...,
        pViewMasks: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        dependencyCount: int = ...,
        pViewOffsets: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        correlationMaskCount: int = ...,
        pCorrelationMasks: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassPerformanceCountersByRegionBeginInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    counterAddressCount: int
    pCounterAddresses: Any
    serializeRegions: int
    counterIndexCount: int
    pCounterIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        counterAddressCount: int = ...,
        pCounterAddresses: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        serializeRegions: int = ...,
        counterIndexCount: int = ...,
        pCounterIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassSampleLocationsBeginInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    attachmentInitialSampleLocationsCount: int
    pAttachmentInitialSampleLocations: Any
    postSubpassSampleLocationsCount: int
    pPostSubpassSampleLocations: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        attachmentInitialSampleLocationsCount: int = ...,
        pAttachmentInitialSampleLocations: Sequence[VkAttachmentSampleLocationsEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        postSubpassSampleLocationsCount: int = ...,
        pPostSubpassSampleLocations: Sequence[VkSubpassSampleLocationsEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassStripeBeginInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stripeInfoCount: int
    pStripeInfos: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stripeInfoCount: int = ...,
        pStripeInfos: Sequence[VkRenderPassStripeInfoARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassStripeInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stripeArea: VkRect2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stripeArea: VkRect2D = ...,
    ) -> None: ...

class VkRenderPassStripeSubmitInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stripeSemaphoreInfoCount: int
    pStripeSemaphoreInfos: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stripeSemaphoreInfoCount: int = ...,
        pStripeSemaphoreInfos: Sequence[VkSemaphoreSubmitInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassSubpassFeedbackCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pSubpassFeedback: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pSubpassFeedback: VkRenderPassSubpassFeedbackInfoEXT | Sequence[VkRenderPassSubpassFeedbackInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderPassSubpassFeedbackInfoEXT(ctypes.Structure):
    subpassMergeStatus: VkSubpassMergeStatusEXT
    description: bytes
    postMergeIndex: int
    def __init__(
        self,
        subpassMergeStatus: VkSubpassMergeStatusEXT = ...,
        description: bytes | str = ...,
        postMergeIndex: int = ...,
    ) -> None: ...

class VkRenderPassTileShadingCreateInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkTileShadingRenderPassFlagsQCOM
    tileApronSize: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkTileShadingRenderPassFlagsQCOM = ...,
        tileApronSize: VkExtent2D = ...,
    ) -> None: ...

class VkRenderPassTransformBeginInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    transform: VkSurfaceTransformFlagBitsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        transform: VkSurfaceTransformFlagBitsKHR = ...,
    ) -> None: ...

class VkRenderingAreaInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    viewMask: int
    colorAttachmentCount: int
    pColorAttachmentFormats: Any
    depthAttachmentFormat: VkFormat
    stencilAttachmentFormat: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        viewMask: int = ...,
        colorAttachmentCount: int = ...,
        pColorAttachmentFormats: Sequence[VkFormat] | Buffer | ctypes.Array[Any] | int | None = ...,
        depthAttachmentFormat: VkFormat = ...,
        stencilAttachmentFormat: VkFormat = ...,
    ) -> None: ...

class VkRenderingAttachmentFlagsInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkRenderingAttachmentFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkRenderingAttachmentFlagsKHR = ...,
    ) -> None: ...

class VkRenderingAttachmentInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageView: int
    imageLayout: VkImageLayout
    resolveMode: VkResolveModeFlagBits
    resolveImageView: int
    resolveImageLayout: VkImageLayout
    loadOp: VkAttachmentLoadOp
    storeOp: VkAttachmentStoreOp
    clearValue: VkClearValue
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageView: VkImageView | int = ...,
        imageLayout: VkImageLayout = ...,
        resolveMode: VkResolveModeFlagBits = ...,
        resolveImageView: VkImageView | int = ...,
        resolveImageLayout: VkImageLayout = ...,
        loadOp: VkAttachmentLoadOp = ...,
        storeOp: VkAttachmentStoreOp = ...,
        clearValue: VkClearValue = ...,
    ) -> None: ...

class VkRenderingAttachmentLocationInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    colorAttachmentCount: int
    pColorAttachmentLocations: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        colorAttachmentCount: int = ...,
        pColorAttachmentLocations: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderingEndInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkRenderingFragmentDensityMapAttachmentInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageView: int
    imageLayout: VkImageLayout
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageView: VkImageView | int = ...,
        imageLayout: VkImageLayout = ...,
    ) -> None: ...

class VkRenderingFragmentShadingRateAttachmentInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    imageView: int
    imageLayout: VkImageLayout
    shadingRateAttachmentTexelSize: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        imageView: VkImageView | int = ...,
        imageLayout: VkImageLayout = ...,
        shadingRateAttachmentTexelSize: VkExtent2D = ...,
    ) -> None: ...

class VkRenderingInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkRenderingFlags
    renderArea: VkRect2D
    layerCount: int
    viewMask: int
    colorAttachmentCount: int
    pColorAttachments: Any
    pDepthAttachment: Any
    pStencilAttachment: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkRenderingFlags = ...,
        renderArea: VkRect2D = ...,
        layerCount: int = ...,
        viewMask: int = ...,
        colorAttachmentCount: int = ...,
        pColorAttachments: Sequence[VkRenderingAttachmentInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDepthAttachment: VkRenderingAttachmentInfo | Sequence[VkRenderingAttachmentInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStencilAttachment: VkRenderingAttachmentInfo | Sequence[VkRenderingAttachmentInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkRenderingInputAttachmentIndexInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    colorAttachmentCount: int
    pColorAttachmentInputIndices: Any
    pDepthInputAttachmentIndex: Any
    pStencilInputAttachmentIndex: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        colorAttachmentCount: int = ...,
        pColorAttachmentInputIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDepthInputAttachmentIndex: int | Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStencilInputAttachmentIndex: int | Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkResolveImageInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcImage: int
    srcImageLayout: VkImageLayout
    dstImage: int
    dstImageLayout: VkImageLayout
    regionCount: int
    pRegions: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcImage: VkImage | int = ...,
        srcImageLayout: VkImageLayout = ...,
        dstImage: VkImage | int = ...,
        dstImageLayout: VkImageLayout = ...,
        regionCount: int = ...,
        pRegions: Sequence[VkImageResolve2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkResolveImageModeInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkResolveImageFlagsKHR
    resolveMode: VkResolveModeFlagBits
    stencilResolveMode: VkResolveModeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkResolveImageFlagsKHR = ...,
        resolveMode: VkResolveModeFlagBits = ...,
        stencilResolveMode: VkResolveModeFlagBits = ...,
    ) -> None: ...

class VkResourceDescriptorDataEXT(ctypes.Union):
    pImage: Any
    pTexelBuffer: Any
    pAddressRange: Any
    pTensorARM: Any
    def __init__(
        self,
        pImage: VkImageDescriptorInfoEXT | Sequence[VkImageDescriptorInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTexelBuffer: VkTexelBufferDescriptorInfoEXT | Sequence[VkTexelBufferDescriptorInfoEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        pAddressRange: VkDeviceAddressRangeKHR | Sequence[VkDeviceAddressRangeKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTensorARM: VkTensorViewCreateInfoARM | Sequence[VkTensorViewCreateInfoARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkResourceDescriptorInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    type: VkDescriptorType
    data: VkResourceDescriptorDataEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        type: VkDescriptorType = ...,
        data: VkResourceDescriptorDataEXT = ...,
    ) -> None: ...

class VkSRTDataNV(ctypes.Structure):
    sx: float
    a: float
    b: float
    pvx: float
    sy: float
    c: float
    pvy: float
    sz: float
    pvz: float
    qx: float
    qy: float
    qz: float
    qw: float
    tx: float
    ty: float
    tz: float
    def __init__(
        self,
        sx: float = ...,
        a: float = ...,
        b: float = ...,
        pvx: float = ...,
        sy: float = ...,
        c: float = ...,
        pvy: float = ...,
        sz: float = ...,
        pvz: float = ...,
        qx: float = ...,
        qy: float = ...,
        qz: float = ...,
        qw: float = ...,
        tx: float = ...,
        ty: float = ...,
        tz: float = ...,
    ) -> None: ...

class VkSampleLocationEXT(ctypes.Structure):
    x: float
    y: float
    def __init__(self, x: float = ..., y: float = ...) -> None: ...

class VkSampleLocationsInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sampleLocationsPerPixel: VkSampleCountFlagBits
    sampleLocationGridSize: VkExtent2D
    sampleLocationsCount: int
    pSampleLocations: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sampleLocationsPerPixel: VkSampleCountFlagBits = ...,
        sampleLocationGridSize: VkExtent2D = ...,
        sampleLocationsCount: int = ...,
        pSampleLocations: Sequence[VkSampleLocationEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSamplerBlockMatchWindowCreateInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    windowExtent: VkExtent2D
    windowCompareMode: VkBlockMatchWindowCompareModeQCOM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        windowExtent: VkExtent2D = ...,
        windowCompareMode: VkBlockMatchWindowCompareModeQCOM = ...,
    ) -> None: ...

class VkSamplerBorderColorComponentMappingCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    components: VkComponentMapping
    srgb: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        components: VkComponentMapping = ...,
        srgb: int = ...,
    ) -> None: ...

class VkSamplerCaptureDescriptorDataInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sampler: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sampler: VkSampler | int = ...,
    ) -> None: ...

class VkSamplerCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkSamplerCreateFlags
    magFilter: VkFilter
    minFilter: VkFilter
    mipmapMode: VkSamplerMipmapMode
    addressModeU: VkSamplerAddressMode
    addressModeV: VkSamplerAddressMode
    addressModeW: VkSamplerAddressMode
    mipLodBias: float
    anisotropyEnable: int
    maxAnisotropy: float
    compareEnable: int
    compareOp: VkCompareOp
    minLod: float
    maxLod: float
    borderColor: VkBorderColor
    unnormalizedCoordinates: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkSamplerCreateFlags = ...,
        magFilter: VkFilter = ...,
        minFilter: VkFilter = ...,
        mipmapMode: VkSamplerMipmapMode = ...,
        addressModeU: VkSamplerAddressMode = ...,
        addressModeV: VkSamplerAddressMode = ...,
        addressModeW: VkSamplerAddressMode = ...,
        mipLodBias: float = ...,
        anisotropyEnable: int = ...,
        maxAnisotropy: float = ...,
        compareEnable: int = ...,
        compareOp: VkCompareOp = ...,
        minLod: float = ...,
        maxLod: float = ...,
        borderColor: VkBorderColor = ...,
        unnormalizedCoordinates: int = ...,
    ) -> None: ...

class VkSamplerCubicWeightsCreateInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    cubicWeights: VkCubicFilterWeightsQCOM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        cubicWeights: VkCubicFilterWeightsQCOM = ...,
    ) -> None: ...

class VkSamplerCustomBorderColorCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    customBorderColor: VkClearColorValue
    format: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        customBorderColor: VkClearColorValue = ...,
        format: VkFormat = ...,
    ) -> None: ...

class VkSamplerCustomBorderColorIndexCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    index: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., index: int = ...) -> None: ...

class VkSamplerReductionModeCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    reductionMode: VkSamplerReductionMode
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        reductionMode: VkSamplerReductionMode = ...,
    ) -> None: ...

class VkSamplerYcbcrConversionCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    ycbcrModel: VkSamplerYcbcrModelConversion
    ycbcrRange: VkSamplerYcbcrRange
    components: VkComponentMapping
    xChromaOffset: VkChromaLocation
    yChromaOffset: VkChromaLocation
    chromaFilter: VkFilter
    forceExplicitReconstruction: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        ycbcrModel: VkSamplerYcbcrModelConversion = ...,
        ycbcrRange: VkSamplerYcbcrRange = ...,
        components: VkComponentMapping = ...,
        xChromaOffset: VkChromaLocation = ...,
        yChromaOffset: VkChromaLocation = ...,
        chromaFilter: VkFilter = ...,
        forceExplicitReconstruction: int = ...,
    ) -> None: ...

class VkSamplerYcbcrConversionImageFormatProperties(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    combinedImageSamplerDescriptorCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        combinedImageSamplerDescriptorCount: int = ...,
    ) -> None: ...

class VkSamplerYcbcrConversionInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    conversion: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        conversion: VkSamplerYcbcrConversion | int = ...,
    ) -> None: ...

class VkSamplerYcbcrConversionYcbcrDegammaCreateInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    enableYDegamma: int
    enableCbCrDegamma: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        enableYDegamma: int = ...,
        enableCbCrDegamma: int = ...,
    ) -> None: ...

class VkScreenBufferFormatPropertiesQNX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    externalFormat: int
    screenUsage: int
    formatFeatures: VkFormatFeatureFlags
    samplerYcbcrConversionComponents: VkComponentMapping
    suggestedYcbcrModel: VkSamplerYcbcrModelConversion
    suggestedYcbcrRange: VkSamplerYcbcrRange
    suggestedXChromaOffset: VkChromaLocation
    suggestedYChromaOffset: VkChromaLocation
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        externalFormat: int = ...,
        screenUsage: int = ...,
        formatFeatures: VkFormatFeatureFlags = ...,
        samplerYcbcrConversionComponents: VkComponentMapping = ...,
        suggestedYcbcrModel: VkSamplerYcbcrModelConversion = ...,
        suggestedYcbcrRange: VkSamplerYcbcrRange = ...,
        suggestedXChromaOffset: VkChromaLocation = ...,
        suggestedYChromaOffset: VkChromaLocation = ...,
    ) -> None: ...

class VkScreenBufferPropertiesQNX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    allocationSize: int
    memoryTypeBits: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        allocationSize: int = ...,
        memoryTypeBits: int = ...,
    ) -> None: ...

class VkScreenSurfaceCreateInfoQNX(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkScreenSurfaceCreateFlagsQNX
    context: Any
    window: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkScreenSurfaceCreateFlagsQNX = ...,
        context: Any = ...,
        window: Any = ...,
    ) -> None: ...

class VkSemaphoreCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkSemaphoreCreateFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkSemaphoreCreateFlags = ...,
    ) -> None: ...

class VkSemaphoreGetFdInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    handleType: VkExternalSemaphoreHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        handleType: VkExternalSemaphoreHandleTypeFlagBits = ...,
    ) -> None: ...

class VkSemaphoreGetWin32HandleInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    handleType: VkExternalSemaphoreHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        handleType: VkExternalSemaphoreHandleTypeFlagBits = ...,
    ) -> None: ...

class VkSemaphoreGetZirconHandleInfoFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    handleType: VkExternalSemaphoreHandleTypeFlagBits
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        handleType: VkExternalSemaphoreHandleTypeFlagBits = ...,
    ) -> None: ...

class VkSemaphoreSignalInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    value: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        value: int = ...,
    ) -> None: ...

class VkSemaphoreSubmitInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphore: int
    value: int
    stageMask: VkPipelineStageFlags2
    deviceIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphore: VkSemaphore | int = ...,
        value: int = ...,
        stageMask: VkPipelineStageFlags2 = ...,
        deviceIndex: int = ...,
    ) -> None: ...

class VkSemaphoreTypeCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    semaphoreType: VkSemaphoreType
    initialValue: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        semaphoreType: VkSemaphoreType = ...,
        initialValue: int = ...,
    ) -> None: ...

class VkSemaphoreWaitInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkSemaphoreWaitFlags
    semaphoreCount: int
    pSemaphores: Any
    pValues: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkSemaphoreWaitFlags = ...,
        semaphoreCount: int = ...,
        pSemaphores: Sequence[VkSemaphore | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pValues: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSetDescriptorBufferOffsetsInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stageFlags: VkShaderStageFlags
    layout: int
    firstSet: int
    setCount: int
    pBufferIndices: Any
    pOffsets: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stageFlags: VkShaderStageFlags = ...,
        layout: VkPipelineLayout | int = ...,
        firstSet: int = ...,
        setCount: int = ...,
        pBufferIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pOffsets: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSetLatencyMarkerInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentID: int
    marker: VkLatencyMarkerNV
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentID: int = ...,
        marker: VkLatencyMarkerNV = ...,
    ) -> None: ...

class VkSetPresentConfigNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    numFramesPerBatch: int
    presentConfigFeedback: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        numFramesPerBatch: int = ...,
        presentConfigFeedback: int = ...,
    ) -> None: ...

class VkSetStateFlagsIndirectCommandNV(ctypes.Structure):
    data: int
    def __init__(self, data: int = ...) -> None: ...

class VkShaderCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkShaderCreateFlagsEXT
    stage: VkShaderStageFlagBits
    nextStage: VkShaderStageFlags
    codeType: VkShaderCodeTypeEXT
    codeSize: int
    pCode: Any
    pName: Any
    setLayoutCount: int
    pSetLayouts: Any
    pushConstantRangeCount: int
    pPushConstantRanges: Any
    pSpecializationInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkShaderCreateFlagsEXT = ...,
        stage: VkShaderStageFlagBits = ...,
        nextStage: VkShaderStageFlags = ...,
        codeType: VkShaderCodeTypeEXT = ...,
        codeSize: int = ...,
        pCode: Any = ...,
        pName: str | bytes | int | None = ...,
        setLayoutCount: int = ...,
        pSetLayouts: Sequence[VkDescriptorSetLayout | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pushConstantRangeCount: int = ...,
        pPushConstantRanges: Sequence[VkPushConstantRange] | Buffer | ctypes.Array[Any] | int | None = ...,
        pSpecializationInfo: VkSpecializationInfo | Sequence[VkSpecializationInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkShaderDescriptorSetAndBindingMappingInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    mappingCount: int
    pMappings: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        mappingCount: int = ...,
        pMappings: Sequence[VkDescriptorSetAndBindingMappingEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkShaderInstrumentationCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkShaderInstrumentationMetricDataHeaderARM(ctypes.Structure):
    resultIndex: int
    resultSubIndex: int
    stages: VkShaderStageFlags
    basicBlockIndex: int
    def __init__(
        self,
        resultIndex: int = ...,
        resultSubIndex: int = ...,
        stages: VkShaderStageFlags = ...,
        basicBlockIndex: int = ...,
    ) -> None: ...

class VkShaderInstrumentationMetricDescriptionARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    name: bytes
    description: bytes
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        name: bytes | str = ...,
        description: bytes | str = ...,
    ) -> None: ...

class VkShaderModuleCreateInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkShaderModuleCreateFlags
    codeSize: int
    pCode: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkShaderModuleCreateFlags = ...,
        codeSize: int = ...,
        pCode: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkShaderModuleIdentifierEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    identifierSize: int
    identifier: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        identifierSize: int = ...,
        identifier: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkShaderModuleValidationCacheCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    validationCache: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        validationCache: VkValidationCacheEXT | int = ...,
    ) -> None: ...

class VkShaderResourceUsageAMD(ctypes.Structure):
    numUsedVgprs: int
    numUsedSgprs: int
    ldsSizePerLocalWorkGroup: int
    ldsUsageSizeInBytes: int
    scratchMemUsageInBytes: int
    def __init__(
        self,
        numUsedVgprs: int = ...,
        numUsedSgprs: int = ...,
        ldsSizePerLocalWorkGroup: int = ...,
        ldsUsageSizeInBytes: int = ...,
        scratchMemUsageInBytes: int = ...,
    ) -> None: ...

class VkShaderStatisticsInfoAMD(ctypes.Structure):
    shaderStageMask: VkShaderStageFlags
    resourceUsage: VkShaderResourceUsageAMD
    numPhysicalVgprs: int
    numPhysicalSgprs: int
    numAvailableVgprs: int
    numAvailableSgprs: int
    computeWorkGroupSize: ctypes.Array[Any]
    def __init__(
        self,
        shaderStageMask: VkShaderStageFlags = ...,
        resourceUsage: VkShaderResourceUsageAMD = ...,
        numPhysicalVgprs: int = ...,
        numPhysicalSgprs: int = ...,
        numAvailableVgprs: int = ...,
        numAvailableSgprs: int = ...,
        computeWorkGroupSize: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkShadingRatePaletteNV(ctypes.Structure):
    shadingRatePaletteEntryCount: int
    pShadingRatePaletteEntries: Any
    def __init__(
        self,
        shadingRatePaletteEntryCount: int = ...,
        pShadingRatePaletteEntries: Sequence[VkShadingRatePaletteEntryNV] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSharedPresentSurfaceCapabilities2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sharedPresentSupportedUsageFlags: VkImageUsageFlags2KHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sharedPresentSupportedUsageFlags: VkImageUsageFlags2KHR = ...,
    ) -> None: ...

class VkSharedPresentSurfaceCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    sharedPresentSupportedUsageFlags: VkImageUsageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        sharedPresentSupportedUsageFlags: VkImageUsageFlags = ...,
    ) -> None: ...

class VkSparseBufferMemoryBindInfo(ctypes.Structure):
    buffer: int
    bindCount: int
    pBinds: Any
    def __init__(
        self,
        buffer: VkBuffer | int = ...,
        bindCount: int = ...,
        pBinds: Sequence[VkSparseMemoryBind] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSparseImageFormatProperties(ctypes.Structure):
    aspectMask: VkImageAspectFlags
    imageGranularity: VkExtent3D
    flags: VkSparseImageFormatFlags
    def __init__(
        self,
        aspectMask: VkImageAspectFlags = ...,
        imageGranularity: VkExtent3D = ...,
        flags: VkSparseImageFormatFlags = ...,
    ) -> None: ...

class VkSparseImageFormatProperties2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    properties: VkSparseImageFormatProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        properties: VkSparseImageFormatProperties = ...,
    ) -> None: ...

class VkSparseImageMemoryBind(ctypes.Structure):
    subresource: VkImageSubresource
    offset: VkOffset3D
    extent: VkExtent3D
    memory: int
    memoryOffset: int
    flags: VkSparseMemoryBindFlags
    def __init__(
        self,
        subresource: VkImageSubresource = ...,
        offset: VkOffset3D = ...,
        extent: VkExtent3D = ...,
        memory: VkDeviceMemory | int = ...,
        memoryOffset: int = ...,
        flags: VkSparseMemoryBindFlags = ...,
    ) -> None: ...

class VkSparseImageMemoryBindInfo(ctypes.Structure):
    image: int
    bindCount: int
    pBinds: Any
    def __init__(
        self,
        image: VkImage | int = ...,
        bindCount: int = ...,
        pBinds: Sequence[VkSparseImageMemoryBind] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSparseImageMemoryRequirements(ctypes.Structure):
    formatProperties: VkSparseImageFormatProperties
    imageMipTailFirstLod: int
    imageMipTailSize: int
    imageMipTailOffset: int
    imageMipTailStride: int
    def __init__(
        self,
        formatProperties: VkSparseImageFormatProperties = ...,
        imageMipTailFirstLod: int = ...,
        imageMipTailSize: int = ...,
        imageMipTailOffset: int = ...,
        imageMipTailStride: int = ...,
    ) -> None: ...

class VkSparseImageMemoryRequirements2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryRequirements: VkSparseImageMemoryRequirements
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryRequirements: VkSparseImageMemoryRequirements = ...,
    ) -> None: ...

class VkSparseImageOpaqueMemoryBindInfo(ctypes.Structure):
    image: int
    bindCount: int
    pBinds: Any
    def __init__(
        self,
        image: VkImage | int = ...,
        bindCount: int = ...,
        pBinds: Sequence[VkSparseMemoryBind] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSparseMemoryBind(ctypes.Structure):
    resourceOffset: int
    size: int
    memory: int
    memoryOffset: int
    flags: VkSparseMemoryBindFlags
    def __init__(
        self,
        resourceOffset: int = ...,
        size: int = ...,
        memory: VkDeviceMemory | int = ...,
        memoryOffset: int = ...,
        flags: VkSparseMemoryBindFlags = ...,
    ) -> None: ...

class VkSpecializationInfo(ctypes.Structure):
    mapEntryCount: int
    pMapEntries: Any
    dataSize: int
    pData: Any
    def __init__(
        self,
        mapEntryCount: int = ...,
        pMapEntries: Sequence[VkSpecializationMapEntry] | Buffer | ctypes.Array[Any] | int | None = ...,
        dataSize: int = ...,
        pData: Any = ...,
    ) -> None: ...

class VkSpecializationMapEntry(ctypes.Structure):
    constantID: int
    offset: int
    size: int
    def __init__(self, constantID: int = ..., offset: int = ..., size: int = ...) -> None: ...

class VkStencilOpState(ctypes.Structure):
    failOp: VkStencilOp
    passOp: VkStencilOp
    depthFailOp: VkStencilOp
    compareOp: VkCompareOp
    compareMask: int
    writeMask: int
    reference: int
    def __init__(
        self,
        failOp: VkStencilOp = ...,
        passOp: VkStencilOp = ...,
        depthFailOp: VkStencilOp = ...,
        compareOp: VkCompareOp = ...,
        compareMask: int = ...,
        writeMask: int = ...,
        reference: int = ...,
    ) -> None: ...

class VkStreamDescriptorSurfaceCreateInfoGGP(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkStreamDescriptorSurfaceCreateFlagsGGP
    streamDescriptor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkStreamDescriptorSurfaceCreateFlagsGGP = ...,
        streamDescriptor: int = ...,
    ) -> None: ...

class VkStridedDeviceAddressNV(ctypes.Structure):
    startAddress: int
    strideInBytes: int
    def __init__(self, startAddress: int = ..., strideInBytes: int = ...) -> None: ...

class VkStridedDeviceAddressRangeKHR(ctypes.Structure):
    address: int
    size: int
    stride: int
    def __init__(self, address: int = ..., size: int = ..., stride: int = ...) -> None: ...

class VkStridedDeviceAddressRegionKHR(ctypes.Structure):
    deviceAddress: int
    stride: int
    size: int
    def __init__(self, deviceAddress: int = ..., stride: int = ..., size: int = ...) -> None: ...

class VkSubmitInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    waitSemaphoreCount: int
    pWaitSemaphores: Any
    pWaitDstStageMask: Any
    commandBufferCount: int
    pCommandBuffers: Any
    signalSemaphoreCount: int
    pSignalSemaphores: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        waitSemaphoreCount: int = ...,
        pWaitSemaphores: Sequence[VkSemaphore | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pWaitDstStageMask: Sequence[VkPipelineStageFlags] | Buffer | ctypes.Array[Any] | int | None = ...,
        commandBufferCount: int = ...,
        pCommandBuffers: Sequence[VkCommandBuffer | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        signalSemaphoreCount: int = ...,
        pSignalSemaphores: Sequence[VkSemaphore | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSubmitInfo2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkSubmitFlags
    waitSemaphoreInfoCount: int
    pWaitSemaphoreInfos: Any
    commandBufferInfoCount: int
    pCommandBufferInfos: Any
    signalSemaphoreInfoCount: int
    pSignalSemaphoreInfos: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkSubmitFlags = ...,
        waitSemaphoreInfoCount: int = ...,
        pWaitSemaphoreInfos: Sequence[VkSemaphoreSubmitInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        commandBufferInfoCount: int = ...,
        pCommandBufferInfos: Sequence[VkCommandBufferSubmitInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        signalSemaphoreInfoCount: int = ...,
        pSignalSemaphoreInfos: Sequence[VkSemaphoreSubmitInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSubpassBeginInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    contents: VkSubpassContents
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        contents: VkSubpassContents = ...,
    ) -> None: ...

class VkSubpassDependency(ctypes.Structure):
    srcSubpass: int
    dstSubpass: int
    srcStageMask: VkPipelineStageFlags
    dstStageMask: VkPipelineStageFlags
    srcAccessMask: VkAccessFlags
    dstAccessMask: VkAccessFlags
    dependencyFlags: VkDependencyFlags
    def __init__(
        self,
        srcSubpass: int = ...,
        dstSubpass: int = ...,
        srcStageMask: VkPipelineStageFlags = ...,
        dstStageMask: VkPipelineStageFlags = ...,
        srcAccessMask: VkAccessFlags = ...,
        dstAccessMask: VkAccessFlags = ...,
        dependencyFlags: VkDependencyFlags = ...,
    ) -> None: ...

class VkSubpassDependency2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcSubpass: int
    dstSubpass: int
    srcStageMask: VkPipelineStageFlags
    dstStageMask: VkPipelineStageFlags
    srcAccessMask: VkAccessFlags
    dstAccessMask: VkAccessFlags
    dependencyFlags: VkDependencyFlags
    viewOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcSubpass: int = ...,
        dstSubpass: int = ...,
        srcStageMask: VkPipelineStageFlags = ...,
        dstStageMask: VkPipelineStageFlags = ...,
        srcAccessMask: VkAccessFlags = ...,
        dstAccessMask: VkAccessFlags = ...,
        dependencyFlags: VkDependencyFlags = ...,
        viewOffset: int = ...,
    ) -> None: ...

class VkSubpassDescription(ctypes.Structure):
    flags: VkSubpassDescriptionFlags
    pipelineBindPoint: VkPipelineBindPoint
    inputAttachmentCount: int
    pInputAttachments: Any
    colorAttachmentCount: int
    pColorAttachments: Any
    pResolveAttachments: Any
    pDepthStencilAttachment: Any
    preserveAttachmentCount: int
    pPreserveAttachments: Any
    def __init__(
        self,
        flags: VkSubpassDescriptionFlags = ...,
        pipelineBindPoint: VkPipelineBindPoint = ...,
        inputAttachmentCount: int = ...,
        pInputAttachments: Sequence[VkAttachmentReference] | Buffer | ctypes.Array[Any] | int | None = ...,
        colorAttachmentCount: int = ...,
        pColorAttachments: Sequence[VkAttachmentReference] | Buffer | ctypes.Array[Any] | int | None = ...,
        pResolveAttachments: Sequence[VkAttachmentReference] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDepthStencilAttachment: VkAttachmentReference | Sequence[VkAttachmentReference] | Buffer | ctypes.Array[Any] | int | None = ...,
        preserveAttachmentCount: int = ...,
        pPreserveAttachments: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSubpassDescription2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkSubpassDescriptionFlags
    pipelineBindPoint: VkPipelineBindPoint
    viewMask: int
    inputAttachmentCount: int
    pInputAttachments: Any
    colorAttachmentCount: int
    pColorAttachments: Any
    pResolveAttachments: Any
    pDepthStencilAttachment: Any
    preserveAttachmentCount: int
    pPreserveAttachments: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkSubpassDescriptionFlags = ...,
        pipelineBindPoint: VkPipelineBindPoint = ...,
        viewMask: int = ...,
        inputAttachmentCount: int = ...,
        pInputAttachments: Sequence[VkAttachmentReference2] | Buffer | ctypes.Array[Any] | int | None = ...,
        colorAttachmentCount: int = ...,
        pColorAttachments: Sequence[VkAttachmentReference2] | Buffer | ctypes.Array[Any] | int | None = ...,
        pResolveAttachments: Sequence[VkAttachmentReference2] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDepthStencilAttachment: VkAttachmentReference2 | Sequence[VkAttachmentReference2] | Buffer | ctypes.Array[Any] | int | None = ...,
        preserveAttachmentCount: int = ...,
        pPreserveAttachments: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSubpassDescriptionDepthStencilResolve(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    depthResolveMode: VkResolveModeFlagBits
    stencilResolveMode: VkResolveModeFlagBits
    pDepthStencilResolveAttachment: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        depthResolveMode: VkResolveModeFlagBits = ...,
        stencilResolveMode: VkResolveModeFlagBits = ...,
        pDepthStencilResolveAttachment: VkAttachmentReference2 | Sequence[VkAttachmentReference2] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSubpassEndInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ...) -> None: ...

class VkSubpassResolvePerformanceQueryEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    optimal: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., optimal: int = ...) -> None: ...

class VkSubpassSampleLocationsEXT(ctypes.Structure):
    subpassIndex: int
    sampleLocationsInfo: VkSampleLocationsInfoEXT
    def __init__(
        self,
        subpassIndex: int = ...,
        sampleLocationsInfo: VkSampleLocationsInfoEXT = ...,
    ) -> None: ...

class VkSubpassShadingPipelineCreateInfoHUAWEI(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    renderPass: int
    subpass: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        renderPass: VkRenderPass | int = ...,
        subpass: int = ...,
    ) -> None: ...

class VkSubresourceHostMemcpySize(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    size: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., size: int = ...) -> None: ...

class VkSubresourceLayout(ctypes.Structure):
    offset: int
    size: int
    rowPitch: int
    arrayPitch: int
    depthPitch: int
    def __init__(
        self,
        offset: int = ...,
        size: int = ...,
        rowPitch: int = ...,
        arrayPitch: int = ...,
        depthPitch: int = ...,
    ) -> None: ...

class VkSubresourceLayout2(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    subresourceLayout: VkSubresourceLayout
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        subresourceLayout: VkSubresourceLayout = ...,
    ) -> None: ...

class VkSubsampledImageFormatPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    subsampledImageDescriptorCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        subsampledImageDescriptorCount: int = ...,
    ) -> None: ...

class VkSurfaceCapabilities2EXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minImageCount: int
    maxImageCount: int
    currentExtent: VkExtent2D
    minImageExtent: VkExtent2D
    maxImageExtent: VkExtent2D
    maxImageArrayLayers: int
    supportedTransforms: VkSurfaceTransformFlagsKHR
    currentTransform: VkSurfaceTransformFlagBitsKHR
    supportedCompositeAlpha: VkCompositeAlphaFlagsKHR
    supportedUsageFlags: VkImageUsageFlags
    supportedSurfaceCounters: VkSurfaceCounterFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minImageCount: int = ...,
        maxImageCount: int = ...,
        currentExtent: VkExtent2D = ...,
        minImageExtent: VkExtent2D = ...,
        maxImageExtent: VkExtent2D = ...,
        maxImageArrayLayers: int = ...,
        supportedTransforms: VkSurfaceTransformFlagsKHR = ...,
        currentTransform: VkSurfaceTransformFlagBitsKHR = ...,
        supportedCompositeAlpha: VkCompositeAlphaFlagsKHR = ...,
        supportedUsageFlags: VkImageUsageFlags = ...,
        supportedSurfaceCounters: VkSurfaceCounterFlagsEXT = ...,
    ) -> None: ...

class VkSurfaceCapabilities2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    surfaceCapabilities: VkSurfaceCapabilitiesKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        surfaceCapabilities: VkSurfaceCapabilitiesKHR = ...,
    ) -> None: ...

class VkSurfaceCapabilitiesFullScreenExclusiveEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fullScreenExclusiveSupported: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fullScreenExclusiveSupported: int = ...,
    ) -> None: ...

class VkSurfaceCapabilitiesHdrSmpteSt209450GOOGLE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hdrSmpteSt209450Supported: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hdrSmpteSt209450Supported: int = ...,
    ) -> None: ...

class VkSurfaceCapabilitiesKHR(ctypes.Structure):
    minImageCount: int
    maxImageCount: int
    currentExtent: VkExtent2D
    minImageExtent: VkExtent2D
    maxImageExtent: VkExtent2D
    maxImageArrayLayers: int
    supportedTransforms: VkSurfaceTransformFlagsKHR
    currentTransform: VkSurfaceTransformFlagBitsKHR
    supportedCompositeAlpha: VkCompositeAlphaFlagsKHR
    supportedUsageFlags: VkImageUsageFlags
    def __init__(
        self,
        minImageCount: int = ...,
        maxImageCount: int = ...,
        currentExtent: VkExtent2D = ...,
        minImageExtent: VkExtent2D = ...,
        maxImageExtent: VkExtent2D = ...,
        maxImageArrayLayers: int = ...,
        supportedTransforms: VkSurfaceTransformFlagsKHR = ...,
        currentTransform: VkSurfaceTransformFlagBitsKHR = ...,
        supportedCompositeAlpha: VkCompositeAlphaFlagsKHR = ...,
        supportedUsageFlags: VkImageUsageFlags = ...,
    ) -> None: ...

class VkSurfaceCapabilitiesPresentBarrierNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentBarrierSupported: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentBarrierSupported: int = ...,
    ) -> None: ...

class VkSurfaceCapabilitiesPresentId2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentId2Supported: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentId2Supported: int = ...,
    ) -> None: ...

class VkSurfaceCapabilitiesPresentWait2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentWait2Supported: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentWait2Supported: int = ...,
    ) -> None: ...

class VkSurfaceCreateInfoOHOS(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkSurfaceCreateFlagsOHOS
    window: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkSurfaceCreateFlagsOHOS = ...,
        window: Any = ...,
    ) -> None: ...

class VkSurfaceFormat2KHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    surfaceFormat: VkSurfaceFormatKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        surfaceFormat: VkSurfaceFormatKHR = ...,
    ) -> None: ...

class VkSurfaceFormatKHR(ctypes.Structure):
    format: VkFormat
    colorSpace: VkColorSpaceKHR
    def __init__(self, format: VkFormat = ..., colorSpace: VkColorSpaceKHR = ...) -> None: ...

class VkSurfaceFullScreenExclusiveInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    fullScreenExclusive: VkFullScreenExclusiveEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        fullScreenExclusive: VkFullScreenExclusiveEXT = ...,
    ) -> None: ...

class VkSurfaceFullScreenExclusiveWin32InfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hmonitor: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hmonitor: int | None = ...,
    ) -> None: ...

class VkSurfacePresentModeCompatibilityKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentModeCount: int
    pPresentModes: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentModeCount: int = ...,
        pPresentModes: Sequence[VkPresentModeKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSurfacePresentModeKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentMode: VkPresentModeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentMode: VkPresentModeKHR = ...,
    ) -> None: ...

class VkSurfacePresentScalingCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportedPresentScaling: VkPresentScalingFlagsKHR
    supportedPresentGravityX: VkPresentGravityFlagsKHR
    supportedPresentGravityY: VkPresentGravityFlagsKHR
    minScaledImageExtent: VkExtent2D
    maxScaledImageExtent: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportedPresentScaling: VkPresentScalingFlagsKHR = ...,
        supportedPresentGravityX: VkPresentGravityFlagsKHR = ...,
        supportedPresentGravityY: VkPresentGravityFlagsKHR = ...,
        minScaledImageExtent: VkExtent2D = ...,
        maxScaledImageExtent: VkExtent2D = ...,
    ) -> None: ...

class VkSurfaceProtectedCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportsProtected: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportsProtected: int = ...,
    ) -> None: ...

class VkSwapchainCalibratedTimestampInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchain: int
    presentStage: VkPresentStageFlagsEXT
    timeDomainId: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchain: VkSwapchainKHR | int = ...,
        presentStage: VkPresentStageFlagsEXT = ...,
        timeDomainId: int = ...,
    ) -> None: ...

class VkSwapchainCounterCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    surfaceCounters: VkSurfaceCounterFlagsEXT
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        surfaceCounters: VkSurfaceCounterFlagsEXT = ...,
    ) -> None: ...

class VkSwapchainCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkSwapchainCreateFlagsKHR
    surface: int
    minImageCount: int
    imageFormat: VkFormat
    imageColorSpace: VkColorSpaceKHR
    imageExtent: VkExtent2D
    imageArrayLayers: int
    imageUsage: VkImageUsageFlags
    imageSharingMode: VkSharingMode
    queueFamilyIndexCount: int
    pQueueFamilyIndices: Any
    preTransform: VkSurfaceTransformFlagBitsKHR
    compositeAlpha: VkCompositeAlphaFlagBitsKHR
    presentMode: VkPresentModeKHR
    clipped: int
    oldSwapchain: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkSwapchainCreateFlagsKHR = ...,
        surface: VkSurfaceKHR | int = ...,
        minImageCount: int = ...,
        imageFormat: VkFormat = ...,
        imageColorSpace: VkColorSpaceKHR = ...,
        imageExtent: VkExtent2D = ...,
        imageArrayLayers: int = ...,
        imageUsage: VkImageUsageFlags = ...,
        imageSharingMode: VkSharingMode = ...,
        queueFamilyIndexCount: int = ...,
        pQueueFamilyIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        preTransform: VkSurfaceTransformFlagBitsKHR = ...,
        compositeAlpha: VkCompositeAlphaFlagBitsKHR = ...,
        presentMode: VkPresentModeKHR = ...,
        clipped: int = ...,
        oldSwapchain: VkSwapchainKHR | int = ...,
    ) -> None: ...

class VkSwapchainDisplayNativeHdrCreateInfoAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    localDimmingEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        localDimmingEnable: int = ...,
    ) -> None: ...

class VkSwapchainFlagsSurfaceCapabilitiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainSupportedFlags: VkSwapchainCreateFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainSupportedFlags: VkSwapchainCreateFlagsKHR = ...,
    ) -> None: ...

class VkSwapchainLatencyCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    latencyModeEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        latencyModeEnable: int = ...,
    ) -> None: ...

class VkSwapchainPresentBarrierCreateInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentBarrierEnable: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentBarrierEnable: int = ...,
    ) -> None: ...

class VkSwapchainPresentFenceInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainCount: int
    pFences: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainCount: int = ...,
        pFences: Sequence[VkFence | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSwapchainPresentModeInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    swapchainCount: int
    pPresentModes: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        swapchainCount: int = ...,
        pPresentModes: Sequence[VkPresentModeKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSwapchainPresentModesCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    presentModeCount: int
    pPresentModes: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        presentModeCount: int = ...,
        pPresentModes: Sequence[VkPresentModeKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSwapchainPresentScalingCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    scalingBehavior: VkPresentScalingFlagsKHR
    presentGravityX: VkPresentGravityFlagsKHR
    presentGravityY: VkPresentGravityFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        scalingBehavior: VkPresentScalingFlagsKHR = ...,
        presentGravityX: VkPresentGravityFlagsKHR = ...,
        presentGravityY: VkPresentGravityFlagsKHR = ...,
    ) -> None: ...

class VkSwapchainTimeDomainPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    timeDomainCount: int
    pTimeDomains: Any
    pTimeDomainIds: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        timeDomainCount: int = ...,
        pTimeDomains: Sequence[VkTimeDomainKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTimeDomainIds: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkSwapchainTimingPropertiesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    refreshDuration: int
    refreshInterval: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        refreshDuration: int = ...,
        refreshInterval: int = ...,
    ) -> None: ...

class VkSysmemColorSpaceFUCHSIA(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    colorSpace: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        colorSpace: int = ...,
    ) -> None: ...

class VkTensorCaptureDescriptorDataInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensor: VkTensorARM | int = ...,
    ) -> None: ...

class VkTensorCopyARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dimensionCount: int
    pSrcOffset: Any
    pDstOffset: Any
    pExtent: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dimensionCount: int = ...,
        pSrcOffset: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pDstOffset: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pExtent: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkTensorCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkTensorCreateFlagsARM
    pDescription: Any
    sharingMode: VkSharingMode
    queueFamilyIndexCount: int
    pQueueFamilyIndices: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkTensorCreateFlagsARM = ...,
        pDescription: VkTensorDescriptionARM | Sequence[VkTensorDescriptionARM] | Buffer | ctypes.Array[Any] | int | None = ...,
        sharingMode: VkSharingMode = ...,
        queueFamilyIndexCount: int = ...,
        pQueueFamilyIndices: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkTensorDependencyInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensorMemoryBarrierCount: int
    pTensorMemoryBarriers: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensorMemoryBarrierCount: int = ...,
        pTensorMemoryBarriers: Sequence[VkTensorMemoryBarrierARM] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkTensorDescriptionARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tiling: VkTensorTilingARM
    format: VkFormat
    dimensionCount: int
    pDimensions: Any
    pStrides: Any
    usage: VkTensorUsageFlagsARM
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tiling: VkTensorTilingARM = ...,
        format: VkFormat = ...,
        dimensionCount: int = ...,
        pDimensions: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStrides: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        usage: VkTensorUsageFlagsARM = ...,
    ) -> None: ...

class VkTensorExplicitTilingFormatPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    brick16TilingTensorFeatures: VkFormatFeatureFlags2
    brick8TilingTensorFeatures: VkFormatFeatureFlags2
    brick4TilingTensorFeatures: VkFormatFeatureFlags2
    blockUTilingTensorFeatures: VkFormatFeatureFlags2
    blockU64kTilingTensorFeatures: VkFormatFeatureFlags2
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        brick16TilingTensorFeatures: VkFormatFeatureFlags2 = ...,
        brick8TilingTensorFeatures: VkFormatFeatureFlags2 = ...,
        brick4TilingTensorFeatures: VkFormatFeatureFlags2 = ...,
        blockUTilingTensorFeatures: VkFormatFeatureFlags2 = ...,
        blockU64kTilingTensorFeatures: VkFormatFeatureFlags2 = ...,
    ) -> None: ...

class VkTensorFormatPropertiesARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    optimalTilingTensorFeatures: VkFormatFeatureFlags2
    linearTilingTensorFeatures: VkFormatFeatureFlags2
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        optimalTilingTensorFeatures: VkFormatFeatureFlags2 = ...,
        linearTilingTensorFeatures: VkFormatFeatureFlags2 = ...,
    ) -> None: ...

class VkTensorMemoryBarrierARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    srcStageMask: VkPipelineStageFlags2
    srcAccessMask: VkAccessFlags2
    dstStageMask: VkPipelineStageFlags2
    dstAccessMask: VkAccessFlags2
    srcQueueFamilyIndex: int
    dstQueueFamilyIndex: int
    tensor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        srcStageMask: VkPipelineStageFlags2 = ...,
        srcAccessMask: VkAccessFlags2 = ...,
        dstStageMask: VkPipelineStageFlags2 = ...,
        dstAccessMask: VkAccessFlags2 = ...,
        srcQueueFamilyIndex: int = ...,
        dstQueueFamilyIndex: int = ...,
        tensor: VkTensorARM | int = ...,
    ) -> None: ...

class VkTensorMemoryRequirementsInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensor: VkTensorARM | int = ...,
    ) -> None: ...

class VkTensorRollingBackingCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    wraps: ctypes.Array[Any]
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        wraps: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
    ) -> None: ...

class VkTensorViewCaptureDescriptorDataInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensorView: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensorView: VkTensorViewARM | int = ...,
    ) -> None: ...

class VkTensorViewCreateInfoARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkTensorViewCreateFlagsARM
    tensor: int
    format: VkFormat
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkTensorViewCreateFlagsARM = ...,
        tensor: VkTensorARM | int = ...,
        format: VkFormat = ...,
    ) -> None: ...

class VkTexelBufferDescriptorInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    addressRange: VkDeviceAddressRangeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        addressRange: VkDeviceAddressRangeKHR = ...,
    ) -> None: ...

class VkTextureLODGatherFormatPropertiesAMD(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    supportsTextureGatherLODBiasAMD: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        supportsTextureGatherLODBiasAMD: int = ...,
    ) -> None: ...

class VkThrottleHintSubmitInfoSEC(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    throttleHint: VkThrottleHintTypeSEC
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        throttleHint: VkThrottleHintTypeSEC = ...,
    ) -> None: ...

class VkTileMemoryBindInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memory: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memory: VkDeviceMemory | int = ...,
    ) -> None: ...

class VkTileMemoryRequirementsQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    size: int
    alignment: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        size: int = ...,
        alignment: int = ...,
    ) -> None: ...

class VkTileMemorySizeInfoQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    size: int
    def __init__(self, sType: VkStructureType = ..., pNext: Any = ..., size: int = ...) -> None: ...

class VkTilePropertiesQCOM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tileSize: VkExtent3D
    apronSize: VkExtent2D
    origin: VkOffset2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tileSize: VkExtent3D = ...,
        apronSize: VkExtent2D = ...,
        origin: VkOffset2D = ...,
    ) -> None: ...

class VkTimelineSemaphoreSubmitInfo(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    waitSemaphoreValueCount: int
    pWaitSemaphoreValues: Any
    signalSemaphoreValueCount: int
    pSignalSemaphoreValues: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        waitSemaphoreValueCount: int = ...,
        pWaitSemaphoreValues: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        signalSemaphoreValueCount: int = ...,
        pSignalSemaphoreValues: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkTraceRaysIndirectCommand2KHR(ctypes.Structure):
    raygenShaderRecordAddress: int
    raygenShaderRecordSize: int
    missShaderBindingTableAddress: int
    missShaderBindingTableSize: int
    missShaderBindingTableStride: int
    hitShaderBindingTableAddress: int
    hitShaderBindingTableSize: int
    hitShaderBindingTableStride: int
    callableShaderBindingTableAddress: int
    callableShaderBindingTableSize: int
    callableShaderBindingTableStride: int
    width: int
    height: int
    depth: int
    def __init__(
        self,
        raygenShaderRecordAddress: int = ...,
        raygenShaderRecordSize: int = ...,
        missShaderBindingTableAddress: int = ...,
        missShaderBindingTableSize: int = ...,
        missShaderBindingTableStride: int = ...,
        hitShaderBindingTableAddress: int = ...,
        hitShaderBindingTableSize: int = ...,
        hitShaderBindingTableStride: int = ...,
        callableShaderBindingTableAddress: int = ...,
        callableShaderBindingTableSize: int = ...,
        callableShaderBindingTableStride: int = ...,
        width: int = ...,
        height: int = ...,
        depth: int = ...,
    ) -> None: ...

class VkTraceRaysIndirectCommandKHR(ctypes.Structure):
    width: int
    height: int
    depth: int
    def __init__(self, width: int = ..., height: int = ..., depth: int = ...) -> None: ...

class VkTransformMatrixKHR(ctypes.Structure):
    matrix: ctypes.Array[Any]
    def __init__(self, matrix: Sequence[Any] | Buffer | ctypes.Array[Any] = ...) -> None: ...

class VkUbmSurfaceCreateInfoSEC(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkUbmSurfaceCreateFlagsSEC
    device: Any
    surface: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkUbmSurfaceCreateFlagsSEC = ...,
        device: Any = ...,
        surface: Any = ...,
    ) -> None: ...

class VkValidationCacheCreateInfoEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkValidationCacheCreateFlagsEXT
    initialDataSize: int
    pInitialData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkValidationCacheCreateFlagsEXT = ...,
        initialDataSize: int = ...,
        pInitialData: Any = ...,
    ) -> None: ...

class VkValidationFeaturesEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    enabledValidationFeatureCount: int
    pEnabledValidationFeatures: Any
    disabledValidationFeatureCount: int
    pDisabledValidationFeatures: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        enabledValidationFeatureCount: int = ...,
        pEnabledValidationFeatures: Sequence[VkValidationFeatureEnableEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
        disabledValidationFeatureCount: int = ...,
        pDisabledValidationFeatures: Sequence[VkValidationFeatureDisableEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkValidationFlagsEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    disabledValidationCheckCount: int
    pDisabledValidationChecks: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        disabledValidationCheckCount: int = ...,
        pDisabledValidationChecks: Sequence[VkValidationCheckEXT] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVertexInputAttributeDescription(ctypes.Structure):
    location: int
    binding: int
    format: VkFormat
    offset: int
    def __init__(
        self,
        location: int = ...,
        binding: int = ...,
        format: VkFormat = ...,
        offset: int = ...,
    ) -> None: ...

class VkVertexInputAttributeDescription2EXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    location: int
    binding: int
    format: VkFormat
    offset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        location: int = ...,
        binding: int = ...,
        format: VkFormat = ...,
        offset: int = ...,
    ) -> None: ...

class VkVertexInputBindingDescription(ctypes.Structure):
    binding: int
    stride: int
    inputRate: VkVertexInputRate
    def __init__(
        self,
        binding: int = ...,
        stride: int = ...,
        inputRate: VkVertexInputRate = ...,
    ) -> None: ...

class VkVertexInputBindingDescription2EXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    binding: int
    stride: int
    inputRate: VkVertexInputRate
    divisor: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        binding: int = ...,
        stride: int = ...,
        inputRate: VkVertexInputRate = ...,
        divisor: int = ...,
    ) -> None: ...

class VkVertexInputBindingDivisorDescription(ctypes.Structure):
    binding: int
    divisor: int
    def __init__(self, binding: int = ..., divisor: int = ...) -> None: ...

class VkViSurfaceCreateInfoNN(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkViSurfaceCreateFlagsNN
    window: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkViSurfaceCreateFlagsNN = ...,
        window: Any = ...,
    ) -> None: ...

class VkVideoBeginCodingInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoBeginCodingFlagsKHR
    videoSession: int
    videoSessionParameters: int
    referenceSlotCount: int
    pReferenceSlots: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoBeginCodingFlagsKHR = ...,
        videoSession: VkVideoSessionKHR | int = ...,
        videoSessionParameters: VkVideoSessionParametersKHR | int = ...,
        referenceSlotCount: int = ...,
        pReferenceSlots: Sequence[VkVideoReferenceSlotInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoCapabilityFlagsKHR
    minBitstreamBufferOffsetAlignment: int
    minBitstreamBufferSizeAlignment: int
    pictureAccessGranularity: VkExtent2D
    minCodedExtent: VkExtent2D
    maxCodedExtent: VkExtent2D
    maxDpbSlots: int
    maxActiveReferencePictures: int
    stdHeaderVersion: VkExtensionProperties
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoCapabilityFlagsKHR = ...,
        minBitstreamBufferOffsetAlignment: int = ...,
        minBitstreamBufferSizeAlignment: int = ...,
        pictureAccessGranularity: VkExtent2D = ...,
        minCodedExtent: VkExtent2D = ...,
        maxCodedExtent: VkExtent2D = ...,
        maxDpbSlots: int = ...,
        maxActiveReferencePictures: int = ...,
        stdHeaderVersion: VkExtensionProperties = ...,
    ) -> None: ...

class VkVideoCodingControlInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoCodingControlFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoCodingControlFlagsKHR = ...,
    ) -> None: ...

class VkVideoDecodeAV1CapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxLevel: StdVideoAV1Level
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxLevel: StdVideoAV1Level = ...,
    ) -> None: ...

class VkVideoDecodeAV1DpbSlotInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdReferenceInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdReferenceInfo: StdVideoDecodeAV1ReferenceInfo | Sequence[StdVideoDecodeAV1ReferenceInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeAV1InlineSessionParametersInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdSequenceHeader: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdSequenceHeader: StdVideoAV1SequenceHeader | Sequence[StdVideoAV1SequenceHeader] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeAV1PictureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdPictureInfo: Any
    referenceNameSlotIndices: ctypes.Array[Any]
    frameHeaderOffset: int
    tileCount: int
    pTileOffsets: Any
    pTileSizes: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdPictureInfo: StdVideoDecodeAV1PictureInfo | Sequence[StdVideoDecodeAV1PictureInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        referenceNameSlotIndices: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        frameHeaderOffset: int = ...,
        tileCount: int = ...,
        pTileOffsets: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTileSizes: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeAV1ProfileInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdProfile: StdVideoAV1Profile
    filmGrainSupport: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdProfile: StdVideoAV1Profile = ...,
        filmGrainSupport: int = ...,
    ) -> None: ...

class VkVideoDecodeAV1SessionParametersCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdSequenceHeader: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdSequenceHeader: StdVideoAV1SequenceHeader | Sequence[StdVideoAV1SequenceHeader] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoDecodeCapabilityFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoDecodeCapabilityFlagsKHR = ...,
    ) -> None: ...

class VkVideoDecodeH264CapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxLevelIdc: StdVideoH264LevelIdc
    fieldOffsetGranularity: VkOffset2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxLevelIdc: StdVideoH264LevelIdc = ...,
        fieldOffsetGranularity: VkOffset2D = ...,
    ) -> None: ...

class VkVideoDecodeH264DpbSlotInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdReferenceInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdReferenceInfo: StdVideoDecodeH264ReferenceInfo | Sequence[StdVideoDecodeH264ReferenceInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH264InlineSessionParametersInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdSPS: Any
    pStdPPS: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdSPS: StdVideoH264SequenceParameterSet | Sequence[StdVideoH264SequenceParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStdPPS: StdVideoH264PictureParameterSet | Sequence[StdVideoH264PictureParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH264PictureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdPictureInfo: Any
    sliceCount: int
    pSliceOffsets: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdPictureInfo: StdVideoDecodeH264PictureInfo | Sequence[StdVideoDecodeH264PictureInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        sliceCount: int = ...,
        pSliceOffsets: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH264ProfileInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdProfileIdc: StdVideoH264ProfileIdc
    pictureLayout: VkVideoDecodeH264PictureLayoutFlagBitsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdProfileIdc: StdVideoH264ProfileIdc = ...,
        pictureLayout: VkVideoDecodeH264PictureLayoutFlagBitsKHR = ...,
    ) -> None: ...

class VkVideoDecodeH264SessionParametersAddInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdSPSCount: int
    pStdSPSs: Any
    stdPPSCount: int
    pStdPPSs: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdSPSCount: int = ...,
        pStdSPSs: Sequence[StdVideoH264SequenceParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        stdPPSCount: int = ...,
        pStdPPSs: Sequence[StdVideoH264PictureParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH264SessionParametersCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxStdSPSCount: int
    maxStdPPSCount: int
    pParametersAddInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxStdSPSCount: int = ...,
        maxStdPPSCount: int = ...,
        pParametersAddInfo: VkVideoDecodeH264SessionParametersAddInfoKHR | Sequence[VkVideoDecodeH264SessionParametersAddInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH265CapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxLevelIdc: StdVideoH265LevelIdc
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxLevelIdc: StdVideoH265LevelIdc = ...,
    ) -> None: ...

class VkVideoDecodeH265DpbSlotInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdReferenceInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdReferenceInfo: StdVideoDecodeH265ReferenceInfo | Sequence[StdVideoDecodeH265ReferenceInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH265InlineSessionParametersInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdVPS: Any
    pStdSPS: Any
    pStdPPS: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdVPS: StdVideoH265VideoParameterSet | Sequence[StdVideoH265VideoParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStdSPS: StdVideoH265SequenceParameterSet | Sequence[StdVideoH265SequenceParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStdPPS: StdVideoH265PictureParameterSet | Sequence[StdVideoH265PictureParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH265PictureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdPictureInfo: Any
    sliceSegmentCount: int
    pSliceSegmentOffsets: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdPictureInfo: StdVideoDecodeH265PictureInfo | Sequence[StdVideoDecodeH265PictureInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        sliceSegmentCount: int = ...,
        pSliceSegmentOffsets: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH265ProfileInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdProfileIdc: StdVideoH265ProfileIdc
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdProfileIdc: StdVideoH265ProfileIdc = ...,
    ) -> None: ...

class VkVideoDecodeH265SessionParametersAddInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdVPSCount: int
    pStdVPSs: Any
    stdSPSCount: int
    pStdSPSs: Any
    stdPPSCount: int
    pStdPPSs: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdVPSCount: int = ...,
        pStdVPSs: Sequence[StdVideoH265VideoParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        stdSPSCount: int = ...,
        pStdSPSs: Sequence[StdVideoH265SequenceParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        stdPPSCount: int = ...,
        pStdPPSs: Sequence[StdVideoH265PictureParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeH265SessionParametersCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxStdVPSCount: int
    maxStdSPSCount: int
    maxStdPPSCount: int
    pParametersAddInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxStdVPSCount: int = ...,
        maxStdSPSCount: int = ...,
        maxStdPPSCount: int = ...,
        pParametersAddInfo: VkVideoDecodeH265SessionParametersAddInfoKHR | Sequence[VkVideoDecodeH265SessionParametersAddInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoDecodeFlagsKHR
    srcBuffer: int
    srcBufferOffset: int
    srcBufferRange: int
    dstPictureResource: VkVideoPictureResourceInfoKHR
    pSetupReferenceSlot: Any
    referenceSlotCount: int
    pReferenceSlots: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoDecodeFlagsKHR = ...,
        srcBuffer: VkBuffer | int = ...,
        srcBufferOffset: int = ...,
        srcBufferRange: int = ...,
        dstPictureResource: VkVideoPictureResourceInfoKHR = ...,
        pSetupReferenceSlot: VkVideoReferenceSlotInfoKHR | Sequence[VkVideoReferenceSlotInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        referenceSlotCount: int = ...,
        pReferenceSlots: Sequence[VkVideoReferenceSlotInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoDecodeUsageInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoUsageHints: VkVideoDecodeUsageFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoUsageHints: VkVideoDecodeUsageFlagsKHR = ...,
    ) -> None: ...

class VkVideoDecodeVP9CapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxLevel: StdVideoVP9Level
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxLevel: StdVideoVP9Level = ...,
    ) -> None: ...

class VkVideoDecodeVP9PictureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdPictureInfo: Any
    referenceNameSlotIndices: ctypes.Array[Any]
    uncompressedHeaderOffset: int
    compressedHeaderOffset: int
    tilesOffset: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdPictureInfo: StdVideoDecodeVP9PictureInfo | Sequence[StdVideoDecodeVP9PictureInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        referenceNameSlotIndices: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        uncompressedHeaderOffset: int = ...,
        compressedHeaderOffset: int = ...,
        tilesOffset: int = ...,
    ) -> None: ...

class VkVideoDecodeVP9ProfileInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdProfile: StdVideoVP9Profile
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdProfile: StdVideoVP9Profile = ...,
    ) -> None: ...

class VkVideoEncodeAV1CapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeAV1CapabilityFlagsKHR
    maxLevel: StdVideoAV1Level
    codedPictureAlignment: VkExtent2D
    maxTiles: VkExtent2D
    minTileSize: VkExtent2D
    maxTileSize: VkExtent2D
    superblockSizes: VkVideoEncodeAV1SuperblockSizeFlagsKHR
    maxSingleReferenceCount: int
    singleReferenceNameMask: int
    maxUnidirectionalCompoundReferenceCount: int
    maxUnidirectionalCompoundGroup1ReferenceCount: int
    unidirectionalCompoundReferenceNameMask: int
    maxBidirectionalCompoundReferenceCount: int
    maxBidirectionalCompoundGroup1ReferenceCount: int
    maxBidirectionalCompoundGroup2ReferenceCount: int
    bidirectionalCompoundReferenceNameMask: int
    maxTemporalLayerCount: int
    maxSpatialLayerCount: int
    maxOperatingPoints: int
    minQIndex: int
    maxQIndex: int
    prefersGopRemainingFrames: int
    requiresGopRemainingFrames: int
    stdSyntaxFlags: VkVideoEncodeAV1StdFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeAV1CapabilityFlagsKHR = ...,
        maxLevel: StdVideoAV1Level = ...,
        codedPictureAlignment: VkExtent2D = ...,
        maxTiles: VkExtent2D = ...,
        minTileSize: VkExtent2D = ...,
        maxTileSize: VkExtent2D = ...,
        superblockSizes: VkVideoEncodeAV1SuperblockSizeFlagsKHR = ...,
        maxSingleReferenceCount: int = ...,
        singleReferenceNameMask: int = ...,
        maxUnidirectionalCompoundReferenceCount: int = ...,
        maxUnidirectionalCompoundGroup1ReferenceCount: int = ...,
        unidirectionalCompoundReferenceNameMask: int = ...,
        maxBidirectionalCompoundReferenceCount: int = ...,
        maxBidirectionalCompoundGroup1ReferenceCount: int = ...,
        maxBidirectionalCompoundGroup2ReferenceCount: int = ...,
        bidirectionalCompoundReferenceNameMask: int = ...,
        maxTemporalLayerCount: int = ...,
        maxSpatialLayerCount: int = ...,
        maxOperatingPoints: int = ...,
        minQIndex: int = ...,
        maxQIndex: int = ...,
        prefersGopRemainingFrames: int = ...,
        requiresGopRemainingFrames: int = ...,
        stdSyntaxFlags: VkVideoEncodeAV1StdFlagsKHR = ...,
    ) -> None: ...

class VkVideoEncodeAV1DpbSlotInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdReferenceInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdReferenceInfo: StdVideoEncodeAV1ReferenceInfo | Sequence[StdVideoEncodeAV1ReferenceInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeAV1FrameSizeKHR(ctypes.Structure):
    intraFrameSize: int
    predictiveFrameSize: int
    bipredictiveFrameSize: int
    def __init__(
        self,
        intraFrameSize: int = ...,
        predictiveFrameSize: int = ...,
        bipredictiveFrameSize: int = ...,
    ) -> None: ...

class VkVideoEncodeAV1GopRemainingFrameInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useGopRemainingFrames: int
    gopRemainingIntra: int
    gopRemainingPredictive: int
    gopRemainingBipredictive: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useGopRemainingFrames: int = ...,
        gopRemainingIntra: int = ...,
        gopRemainingPredictive: int = ...,
        gopRemainingBipredictive: int = ...,
    ) -> None: ...

class VkVideoEncodeAV1PictureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    predictionMode: VkVideoEncodeAV1PredictionModeKHR
    rateControlGroup: VkVideoEncodeAV1RateControlGroupKHR
    constantQIndex: int
    pStdPictureInfo: Any
    referenceNameSlotIndices: ctypes.Array[Any]
    primaryReferenceCdfOnly: int
    generateObuExtensionHeader: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        predictionMode: VkVideoEncodeAV1PredictionModeKHR = ...,
        rateControlGroup: VkVideoEncodeAV1RateControlGroupKHR = ...,
        constantQIndex: int = ...,
        pStdPictureInfo: StdVideoEncodeAV1PictureInfo | Sequence[StdVideoEncodeAV1PictureInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        referenceNameSlotIndices: Sequence[Any] | Buffer | ctypes.Array[Any] = ...,
        primaryReferenceCdfOnly: int = ...,
        generateObuExtensionHeader: int = ...,
    ) -> None: ...

class VkVideoEncodeAV1ProfileInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdProfile: StdVideoAV1Profile
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdProfile: StdVideoAV1Profile = ...,
    ) -> None: ...

class VkVideoEncodeAV1QIndexKHR(ctypes.Structure):
    intraQIndex: int
    predictiveQIndex: int
    bipredictiveQIndex: int
    def __init__(
        self,
        intraQIndex: int = ...,
        predictiveQIndex: int = ...,
        bipredictiveQIndex: int = ...,
    ) -> None: ...

class VkVideoEncodeAV1QualityLevelPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    preferredRateControlFlags: VkVideoEncodeAV1RateControlFlagsKHR
    preferredGopFrameCount: int
    preferredKeyFramePeriod: int
    preferredConsecutiveBipredictiveFrameCount: int
    preferredTemporalLayerCount: int
    preferredConstantQIndex: VkVideoEncodeAV1QIndexKHR
    preferredMaxSingleReferenceCount: int
    preferredSingleReferenceNameMask: int
    preferredMaxUnidirectionalCompoundReferenceCount: int
    preferredMaxUnidirectionalCompoundGroup1ReferenceCount: int
    preferredUnidirectionalCompoundReferenceNameMask: int
    preferredMaxBidirectionalCompoundReferenceCount: int
    preferredMaxBidirectionalCompoundGroup1ReferenceCount: int
    preferredMaxBidirectionalCompoundGroup2ReferenceCount: int
    preferredBidirectionalCompoundReferenceNameMask: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        preferredRateControlFlags: VkVideoEncodeAV1RateControlFlagsKHR = ...,
        preferredGopFrameCount: int = ...,
        preferredKeyFramePeriod: int = ...,
        preferredConsecutiveBipredictiveFrameCount: int = ...,
        preferredTemporalLayerCount: int = ...,
        preferredConstantQIndex: VkVideoEncodeAV1QIndexKHR = ...,
        preferredMaxSingleReferenceCount: int = ...,
        preferredSingleReferenceNameMask: int = ...,
        preferredMaxUnidirectionalCompoundReferenceCount: int = ...,
        preferredMaxUnidirectionalCompoundGroup1ReferenceCount: int = ...,
        preferredUnidirectionalCompoundReferenceNameMask: int = ...,
        preferredMaxBidirectionalCompoundReferenceCount: int = ...,
        preferredMaxBidirectionalCompoundGroup1ReferenceCount: int = ...,
        preferredMaxBidirectionalCompoundGroup2ReferenceCount: int = ...,
        preferredBidirectionalCompoundReferenceNameMask: int = ...,
    ) -> None: ...

class VkVideoEncodeAV1QuantizationMapCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minQIndexDelta: int
    maxQIndexDelta: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minQIndexDelta: int = ...,
        maxQIndexDelta: int = ...,
    ) -> None: ...

class VkVideoEncodeAV1RateControlInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeAV1RateControlFlagsKHR
    gopFrameCount: int
    keyFramePeriod: int
    consecutiveBipredictiveFrameCount: int
    temporalLayerCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeAV1RateControlFlagsKHR = ...,
        gopFrameCount: int = ...,
        keyFramePeriod: int = ...,
        consecutiveBipredictiveFrameCount: int = ...,
        temporalLayerCount: int = ...,
    ) -> None: ...

class VkVideoEncodeAV1RateControlLayerInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useMinQIndex: int
    minQIndex: VkVideoEncodeAV1QIndexKHR
    useMaxQIndex: int
    maxQIndex: VkVideoEncodeAV1QIndexKHR
    useMaxFrameSize: int
    maxFrameSize: VkVideoEncodeAV1FrameSizeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useMinQIndex: int = ...,
        minQIndex: VkVideoEncodeAV1QIndexKHR = ...,
        useMaxQIndex: int = ...,
        maxQIndex: VkVideoEncodeAV1QIndexKHR = ...,
        useMaxFrameSize: int = ...,
        maxFrameSize: VkVideoEncodeAV1FrameSizeKHR = ...,
    ) -> None: ...

class VkVideoEncodeAV1SessionCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useMaxLevel: int
    maxLevel: StdVideoAV1Level
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useMaxLevel: int = ...,
        maxLevel: StdVideoAV1Level = ...,
    ) -> None: ...

class VkVideoEncodeAV1SessionParametersCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdSequenceHeader: Any
    pStdDecoderModelInfo: Any
    stdOperatingPointCount: int
    pStdOperatingPoints: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdSequenceHeader: StdVideoAV1SequenceHeader | Sequence[StdVideoAV1SequenceHeader] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStdDecoderModelInfo: StdVideoEncodeAV1DecoderModelInfo | Sequence[StdVideoEncodeAV1DecoderModelInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        stdOperatingPointCount: int = ...,
        pStdOperatingPoints: Sequence[StdVideoEncodeAV1OperatingPointInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeCapabilityFlagsKHR
    rateControlModes: VkVideoEncodeRateControlModeFlagsKHR
    maxRateControlLayers: int
    maxBitrate: int
    maxQualityLevels: int
    encodeInputPictureGranularity: VkExtent2D
    supportedEncodeFeedbackFlags: VkVideoEncodeFeedbackFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeCapabilityFlagsKHR = ...,
        rateControlModes: VkVideoEncodeRateControlModeFlagsKHR = ...,
        maxRateControlLayers: int = ...,
        maxBitrate: int = ...,
        maxQualityLevels: int = ...,
        encodeInputPictureGranularity: VkExtent2D = ...,
        supportedEncodeFeedbackFlags: VkVideoEncodeFeedbackFlagsKHR = ...,
    ) -> None: ...

class VkVideoEncodeFeedback2CapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxPerPartitionFeedbackEntries: int
    supportedPerPartitionEncodeFeedbackFlags: VkVideoEncodePerPartitionFeedbackFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxPerPartitionFeedbackEntries: int = ...,
        supportedPerPartitionEncodeFeedbackFlags: VkVideoEncodePerPartitionFeedbackFlagsKHR = ...,
    ) -> None: ...

class VkVideoEncodeH264CapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeH264CapabilityFlagsKHR
    maxLevelIdc: StdVideoH264LevelIdc
    maxSliceCount: int
    maxPPictureL0ReferenceCount: int
    maxBPictureL0ReferenceCount: int
    maxL1ReferenceCount: int
    maxTemporalLayerCount: int
    expectDyadicTemporalLayerPattern: int
    minQp: int
    maxQp: int
    prefersGopRemainingFrames: int
    requiresGopRemainingFrames: int
    stdSyntaxFlags: VkVideoEncodeH264StdFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeH264CapabilityFlagsKHR = ...,
        maxLevelIdc: StdVideoH264LevelIdc = ...,
        maxSliceCount: int = ...,
        maxPPictureL0ReferenceCount: int = ...,
        maxBPictureL0ReferenceCount: int = ...,
        maxL1ReferenceCount: int = ...,
        maxTemporalLayerCount: int = ...,
        expectDyadicTemporalLayerPattern: int = ...,
        minQp: int = ...,
        maxQp: int = ...,
        prefersGopRemainingFrames: int = ...,
        requiresGopRemainingFrames: int = ...,
        stdSyntaxFlags: VkVideoEncodeH264StdFlagsKHR = ...,
    ) -> None: ...

class VkVideoEncodeH264DpbSlotInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdReferenceInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdReferenceInfo: StdVideoEncodeH264ReferenceInfo | Sequence[StdVideoEncodeH264ReferenceInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH264FrameSizeKHR(ctypes.Structure):
    frameISize: int
    framePSize: int
    frameBSize: int
    def __init__(self, frameISize: int = ..., framePSize: int = ..., frameBSize: int = ...) -> None: ...

class VkVideoEncodeH264GopRemainingFrameInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useGopRemainingFrames: int
    gopRemainingI: int
    gopRemainingP: int
    gopRemainingB: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useGopRemainingFrames: int = ...,
        gopRemainingI: int = ...,
        gopRemainingP: int = ...,
        gopRemainingB: int = ...,
    ) -> None: ...

class VkVideoEncodeH264NaluSliceInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    constantQp: int
    pStdSliceHeader: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        constantQp: int = ...,
        pStdSliceHeader: StdVideoEncodeH264SliceHeader | Sequence[StdVideoEncodeH264SliceHeader] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH264PictureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    naluSliceEntryCount: int
    pNaluSliceEntries: Any
    pStdPictureInfo: Any
    generatePrefixNalu: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        naluSliceEntryCount: int = ...,
        pNaluSliceEntries: Sequence[VkVideoEncodeH264NaluSliceInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStdPictureInfo: StdVideoEncodeH264PictureInfo | Sequence[StdVideoEncodeH264PictureInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        generatePrefixNalu: int = ...,
    ) -> None: ...

class VkVideoEncodeH264ProfileInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdProfileIdc: StdVideoH264ProfileIdc
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdProfileIdc: StdVideoH264ProfileIdc = ...,
    ) -> None: ...

class VkVideoEncodeH264QpKHR(ctypes.Structure):
    qpI: int
    qpP: int
    qpB: int
    def __init__(self, qpI: int = ..., qpP: int = ..., qpB: int = ...) -> None: ...

class VkVideoEncodeH264QualityLevelPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    preferredRateControlFlags: VkVideoEncodeH264RateControlFlagsKHR
    preferredGopFrameCount: int
    preferredIdrPeriod: int
    preferredConsecutiveBFrameCount: int
    preferredTemporalLayerCount: int
    preferredConstantQp: VkVideoEncodeH264QpKHR
    preferredMaxL0ReferenceCount: int
    preferredMaxL1ReferenceCount: int
    preferredStdEntropyCodingModeFlag: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        preferredRateControlFlags: VkVideoEncodeH264RateControlFlagsKHR = ...,
        preferredGopFrameCount: int = ...,
        preferredIdrPeriod: int = ...,
        preferredConsecutiveBFrameCount: int = ...,
        preferredTemporalLayerCount: int = ...,
        preferredConstantQp: VkVideoEncodeH264QpKHR = ...,
        preferredMaxL0ReferenceCount: int = ...,
        preferredMaxL1ReferenceCount: int = ...,
        preferredStdEntropyCodingModeFlag: int = ...,
    ) -> None: ...

class VkVideoEncodeH264QuantizationMapCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minQpDelta: int
    maxQpDelta: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minQpDelta: int = ...,
        maxQpDelta: int = ...,
    ) -> None: ...

class VkVideoEncodeH264RateControlInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeH264RateControlFlagsKHR
    gopFrameCount: int
    idrPeriod: int
    consecutiveBFrameCount: int
    temporalLayerCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeH264RateControlFlagsKHR = ...,
        gopFrameCount: int = ...,
        idrPeriod: int = ...,
        consecutiveBFrameCount: int = ...,
        temporalLayerCount: int = ...,
    ) -> None: ...

class VkVideoEncodeH264RateControlLayerInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useMinQp: int
    minQp: VkVideoEncodeH264QpKHR
    useMaxQp: int
    maxQp: VkVideoEncodeH264QpKHR
    useMaxFrameSize: int
    maxFrameSize: VkVideoEncodeH264FrameSizeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useMinQp: int = ...,
        minQp: VkVideoEncodeH264QpKHR = ...,
        useMaxQp: int = ...,
        maxQp: VkVideoEncodeH264QpKHR = ...,
        useMaxFrameSize: int = ...,
        maxFrameSize: VkVideoEncodeH264FrameSizeKHR = ...,
    ) -> None: ...

class VkVideoEncodeH264SessionCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useMaxLevelIdc: int
    maxLevelIdc: StdVideoH264LevelIdc
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useMaxLevelIdc: int = ...,
        maxLevelIdc: StdVideoH264LevelIdc = ...,
    ) -> None: ...

class VkVideoEncodeH264SessionParametersAddInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdSPSCount: int
    pStdSPSs: Any
    stdPPSCount: int
    pStdPPSs: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdSPSCount: int = ...,
        pStdSPSs: Sequence[StdVideoH264SequenceParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        stdPPSCount: int = ...,
        pStdPPSs: Sequence[StdVideoH264PictureParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH264SessionParametersCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxStdSPSCount: int
    maxStdPPSCount: int
    pParametersAddInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxStdSPSCount: int = ...,
        maxStdPPSCount: int = ...,
        pParametersAddInfo: VkVideoEncodeH264SessionParametersAddInfoKHR | Sequence[VkVideoEncodeH264SessionParametersAddInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH264SessionParametersFeedbackInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hasStdSPSOverrides: int
    hasStdPPSOverrides: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hasStdSPSOverrides: int = ...,
        hasStdPPSOverrides: int = ...,
    ) -> None: ...

class VkVideoEncodeH264SessionParametersGetInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    writeStdSPS: int
    writeStdPPS: int
    stdSPSId: int
    stdPPSId: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        writeStdSPS: int = ...,
        writeStdPPS: int = ...,
        stdSPSId: int = ...,
        stdPPSId: int = ...,
    ) -> None: ...

class VkVideoEncodeH265CapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeH265CapabilityFlagsKHR
    maxLevelIdc: StdVideoH265LevelIdc
    maxSliceSegmentCount: int
    maxTiles: VkExtent2D
    ctbSizes: VkVideoEncodeH265CtbSizeFlagsKHR
    transformBlockSizes: VkVideoEncodeH265TransformBlockSizeFlagsKHR
    maxPPictureL0ReferenceCount: int
    maxBPictureL0ReferenceCount: int
    maxL1ReferenceCount: int
    maxSubLayerCount: int
    expectDyadicTemporalSubLayerPattern: int
    minQp: int
    maxQp: int
    prefersGopRemainingFrames: int
    requiresGopRemainingFrames: int
    stdSyntaxFlags: VkVideoEncodeH265StdFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeH265CapabilityFlagsKHR = ...,
        maxLevelIdc: StdVideoH265LevelIdc = ...,
        maxSliceSegmentCount: int = ...,
        maxTiles: VkExtent2D = ...,
        ctbSizes: VkVideoEncodeH265CtbSizeFlagsKHR = ...,
        transformBlockSizes: VkVideoEncodeH265TransformBlockSizeFlagsKHR = ...,
        maxPPictureL0ReferenceCount: int = ...,
        maxBPictureL0ReferenceCount: int = ...,
        maxL1ReferenceCount: int = ...,
        maxSubLayerCount: int = ...,
        expectDyadicTemporalSubLayerPattern: int = ...,
        minQp: int = ...,
        maxQp: int = ...,
        prefersGopRemainingFrames: int = ...,
        requiresGopRemainingFrames: int = ...,
        stdSyntaxFlags: VkVideoEncodeH265StdFlagsKHR = ...,
    ) -> None: ...

class VkVideoEncodeH265DpbSlotInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    pStdReferenceInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        pStdReferenceInfo: StdVideoEncodeH265ReferenceInfo | Sequence[StdVideoEncodeH265ReferenceInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH265FrameSizeKHR(ctypes.Structure):
    frameISize: int
    framePSize: int
    frameBSize: int
    def __init__(self, frameISize: int = ..., framePSize: int = ..., frameBSize: int = ...) -> None: ...

class VkVideoEncodeH265GopRemainingFrameInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useGopRemainingFrames: int
    gopRemainingI: int
    gopRemainingP: int
    gopRemainingB: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useGopRemainingFrames: int = ...,
        gopRemainingI: int = ...,
        gopRemainingP: int = ...,
        gopRemainingB: int = ...,
    ) -> None: ...

class VkVideoEncodeH265NaluSliceSegmentInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    constantQp: int
    pStdSliceSegmentHeader: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        constantQp: int = ...,
        pStdSliceSegmentHeader: StdVideoEncodeH265SliceSegmentHeader | Sequence[StdVideoEncodeH265SliceSegmentHeader] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH265PictureInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    naluSliceSegmentEntryCount: int
    pNaluSliceSegmentEntries: Any
    pStdPictureInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        naluSliceSegmentEntryCount: int = ...,
        pNaluSliceSegmentEntries: Sequence[VkVideoEncodeH265NaluSliceSegmentInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pStdPictureInfo: StdVideoEncodeH265PictureInfo | Sequence[StdVideoEncodeH265PictureInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH265ProfileInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdProfileIdc: StdVideoH265ProfileIdc
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdProfileIdc: StdVideoH265ProfileIdc = ...,
    ) -> None: ...

class VkVideoEncodeH265QpKHR(ctypes.Structure):
    qpI: int
    qpP: int
    qpB: int
    def __init__(self, qpI: int = ..., qpP: int = ..., qpB: int = ...) -> None: ...

class VkVideoEncodeH265QualityLevelPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    preferredRateControlFlags: VkVideoEncodeH265RateControlFlagsKHR
    preferredGopFrameCount: int
    preferredIdrPeriod: int
    preferredConsecutiveBFrameCount: int
    preferredSubLayerCount: int
    preferredConstantQp: VkVideoEncodeH265QpKHR
    preferredMaxL0ReferenceCount: int
    preferredMaxL1ReferenceCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        preferredRateControlFlags: VkVideoEncodeH265RateControlFlagsKHR = ...,
        preferredGopFrameCount: int = ...,
        preferredIdrPeriod: int = ...,
        preferredConsecutiveBFrameCount: int = ...,
        preferredSubLayerCount: int = ...,
        preferredConstantQp: VkVideoEncodeH265QpKHR = ...,
        preferredMaxL0ReferenceCount: int = ...,
        preferredMaxL1ReferenceCount: int = ...,
    ) -> None: ...

class VkVideoEncodeH265QuantizationMapCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    minQpDelta: int
    maxQpDelta: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        minQpDelta: int = ...,
        maxQpDelta: int = ...,
    ) -> None: ...

class VkVideoEncodeH265RateControlInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeH265RateControlFlagsKHR
    gopFrameCount: int
    idrPeriod: int
    consecutiveBFrameCount: int
    subLayerCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeH265RateControlFlagsKHR = ...,
        gopFrameCount: int = ...,
        idrPeriod: int = ...,
        consecutiveBFrameCount: int = ...,
        subLayerCount: int = ...,
    ) -> None: ...

class VkVideoEncodeH265RateControlLayerInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useMinQp: int
    minQp: VkVideoEncodeH265QpKHR
    useMaxQp: int
    maxQp: VkVideoEncodeH265QpKHR
    useMaxFrameSize: int
    maxFrameSize: VkVideoEncodeH265FrameSizeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useMinQp: int = ...,
        minQp: VkVideoEncodeH265QpKHR = ...,
        useMaxQp: int = ...,
        maxQp: VkVideoEncodeH265QpKHR = ...,
        useMaxFrameSize: int = ...,
        maxFrameSize: VkVideoEncodeH265FrameSizeKHR = ...,
    ) -> None: ...

class VkVideoEncodeH265SessionCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    useMaxLevelIdc: int
    maxLevelIdc: StdVideoH265LevelIdc
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        useMaxLevelIdc: int = ...,
        maxLevelIdc: StdVideoH265LevelIdc = ...,
    ) -> None: ...

class VkVideoEncodeH265SessionParametersAddInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    stdVPSCount: int
    pStdVPSs: Any
    stdSPSCount: int
    pStdSPSs: Any
    stdPPSCount: int
    pStdPPSs: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        stdVPSCount: int = ...,
        pStdVPSs: Sequence[StdVideoH265VideoParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        stdSPSCount: int = ...,
        pStdSPSs: Sequence[StdVideoH265SequenceParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
        stdPPSCount: int = ...,
        pStdPPSs: Sequence[StdVideoH265PictureParameterSet] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH265SessionParametersCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxStdVPSCount: int
    maxStdSPSCount: int
    maxStdPPSCount: int
    pParametersAddInfo: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxStdVPSCount: int = ...,
        maxStdSPSCount: int = ...,
        maxStdPPSCount: int = ...,
        pParametersAddInfo: VkVideoEncodeH265SessionParametersAddInfoKHR | Sequence[VkVideoEncodeH265SessionParametersAddInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoEncodeH265SessionParametersFeedbackInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hasStdVPSOverrides: int
    hasStdSPSOverrides: int
    hasStdPPSOverrides: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hasStdVPSOverrides: int = ...,
        hasStdSPSOverrides: int = ...,
        hasStdPPSOverrides: int = ...,
    ) -> None: ...

class VkVideoEncodeH265SessionParametersGetInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    writeStdVPS: int
    writeStdSPS: int
    writeStdPPS: int
    stdVPSId: int
    stdSPSId: int
    stdPPSId: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        writeStdVPS: int = ...,
        writeStdSPS: int = ...,
        writeStdPPS: int = ...,
        stdVPSId: int = ...,
        stdSPSId: int = ...,
        stdPPSId: int = ...,
    ) -> None: ...

class VkVideoEncodeInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeFlagsKHR
    dstBuffer: int
    dstBufferOffset: int
    dstBufferRange: int
    srcPictureResource: VkVideoPictureResourceInfoKHR
    pSetupReferenceSlot: Any
    referenceSlotCount: int
    pReferenceSlots: Any
    precedingExternallyEncodedBytes: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeFlagsKHR = ...,
        dstBuffer: VkBuffer | int = ...,
        dstBufferOffset: int = ...,
        dstBufferRange: int = ...,
        srcPictureResource: VkVideoPictureResourceInfoKHR = ...,
        pSetupReferenceSlot: VkVideoReferenceSlotInfoKHR | Sequence[VkVideoReferenceSlotInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        referenceSlotCount: int = ...,
        pReferenceSlots: Sequence[VkVideoReferenceSlotInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        precedingExternallyEncodedBytes: int = ...,
    ) -> None: ...

class VkVideoEncodeIntraRefreshCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    intraRefreshModes: VkVideoEncodeIntraRefreshModeFlagsKHR
    maxIntraRefreshCycleDuration: int
    maxIntraRefreshActiveReferencePictures: int
    partitionIndependentIntraRefreshRegions: int
    nonRectangularIntraRefreshRegions: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        intraRefreshModes: VkVideoEncodeIntraRefreshModeFlagsKHR = ...,
        maxIntraRefreshCycleDuration: int = ...,
        maxIntraRefreshActiveReferencePictures: int = ...,
        partitionIndependentIntraRefreshRegions: int = ...,
        nonRectangularIntraRefreshRegions: int = ...,
    ) -> None: ...

class VkVideoEncodeIntraRefreshInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    intraRefreshCycleDuration: int
    intraRefreshIndex: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        intraRefreshCycleDuration: int = ...,
        intraRefreshIndex: int = ...,
    ) -> None: ...

class VkVideoEncodeProfileRgbConversionInfoVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    performEncodeRgbConversion: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        performEncodeRgbConversion: int = ...,
    ) -> None: ...

class VkVideoEncodeQualityLevelInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    qualityLevel: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        qualityLevel: int = ...,
    ) -> None: ...

class VkVideoEncodeQualityLevelPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    preferredRateControlMode: VkVideoEncodeRateControlModeFlagBitsKHR
    preferredRateControlLayerCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        preferredRateControlMode: VkVideoEncodeRateControlModeFlagBitsKHR = ...,
        preferredRateControlLayerCount: int = ...,
    ) -> None: ...

class VkVideoEncodeQuantizationMapCapabilitiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    maxQuantizationMapExtent: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        maxQuantizationMapExtent: VkExtent2D = ...,
    ) -> None: ...

class VkVideoEncodeQuantizationMapInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    quantizationMap: int
    quantizationMapExtent: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        quantizationMap: VkImageView | int = ...,
        quantizationMapExtent: VkExtent2D = ...,
    ) -> None: ...

class VkVideoEncodeQuantizationMapSessionParametersCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    quantizationMapTexelSize: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        quantizationMapTexelSize: VkExtent2D = ...,
    ) -> None: ...

class VkVideoEncodeRateControlInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEncodeRateControlFlagsKHR
    rateControlMode: VkVideoEncodeRateControlModeFlagBitsKHR
    layerCount: int
    pLayers: Any
    virtualBufferSizeInMs: int
    initialVirtualBufferSizeInMs: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEncodeRateControlFlagsKHR = ...,
        rateControlMode: VkVideoEncodeRateControlModeFlagBitsKHR = ...,
        layerCount: int = ...,
        pLayers: Sequence[VkVideoEncodeRateControlLayerInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        virtualBufferSizeInMs: int = ...,
        initialVirtualBufferSizeInMs: int = ...,
    ) -> None: ...

class VkVideoEncodeRateControlLayerInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    averageBitrate: int
    maxBitrate: int
    frameRateNumerator: int
    frameRateDenominator: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        averageBitrate: int = ...,
        maxBitrate: int = ...,
        frameRateNumerator: int = ...,
        frameRateDenominator: int = ...,
    ) -> None: ...

class VkVideoEncodeRgbConversionCapabilitiesVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rgbModels: VkVideoEncodeRgbModelConversionFlagsVALVE
    rgbRanges: VkVideoEncodeRgbRangeCompressionFlagsVALVE
    xChromaOffsets: VkVideoEncodeRgbChromaOffsetFlagsVALVE
    yChromaOffsets: VkVideoEncodeRgbChromaOffsetFlagsVALVE
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rgbModels: VkVideoEncodeRgbModelConversionFlagsVALVE = ...,
        rgbRanges: VkVideoEncodeRgbRangeCompressionFlagsVALVE = ...,
        xChromaOffsets: VkVideoEncodeRgbChromaOffsetFlagsVALVE = ...,
        yChromaOffsets: VkVideoEncodeRgbChromaOffsetFlagsVALVE = ...,
    ) -> None: ...

class VkVideoEncodeSessionIntraRefreshCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    intraRefreshMode: VkVideoEncodeIntraRefreshModeFlagBitsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        intraRefreshMode: VkVideoEncodeIntraRefreshModeFlagBitsKHR = ...,
    ) -> None: ...

class VkVideoEncodeSessionParametersFeedbackInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    hasOverrides: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        hasOverrides: int = ...,
    ) -> None: ...

class VkVideoEncodeSessionParametersGetInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoSessionParameters: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoSessionParameters: VkVideoSessionParametersKHR | int = ...,
    ) -> None: ...

class VkVideoEncodeSessionRgbConversionCreateInfoVALVE(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    rgbModel: VkVideoEncodeRgbModelConversionFlagBitsVALVE
    rgbRange: VkVideoEncodeRgbRangeCompressionFlagBitsVALVE
    xChromaOffset: VkVideoEncodeRgbChromaOffsetFlagBitsVALVE
    yChromaOffset: VkVideoEncodeRgbChromaOffsetFlagBitsVALVE
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        rgbModel: VkVideoEncodeRgbModelConversionFlagBitsVALVE = ...,
        rgbRange: VkVideoEncodeRgbRangeCompressionFlagBitsVALVE = ...,
        xChromaOffset: VkVideoEncodeRgbChromaOffsetFlagBitsVALVE = ...,
        yChromaOffset: VkVideoEncodeRgbChromaOffsetFlagBitsVALVE = ...,
    ) -> None: ...

class VkVideoEncodeUsageInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoUsageHints: VkVideoEncodeUsageFlagsKHR
    videoContentHints: VkVideoEncodeContentFlagsKHR
    tuningMode: VkVideoEncodeTuningModeKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoUsageHints: VkVideoEncodeUsageFlagsKHR = ...,
        videoContentHints: VkVideoEncodeContentFlagsKHR = ...,
        tuningMode: VkVideoEncodeTuningModeKHR = ...,
    ) -> None: ...

class VkVideoEndCodingInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoEndCodingFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoEndCodingFlagsKHR = ...,
    ) -> None: ...

class VkVideoFormatAV1QuantizationMapPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    compatibleSuperblockSizes: VkVideoEncodeAV1SuperblockSizeFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        compatibleSuperblockSizes: VkVideoEncodeAV1SuperblockSizeFlagsKHR = ...,
    ) -> None: ...

class VkVideoFormatH265QuantizationMapPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    compatibleCtbSizes: VkVideoEncodeH265CtbSizeFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        compatibleCtbSizes: VkVideoEncodeH265CtbSizeFlagsKHR = ...,
    ) -> None: ...

class VkVideoFormatPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    format: VkFormat
    componentMapping: VkComponentMapping
    imageCreateFlags: VkImageCreateFlags
    imageType: VkImageType
    imageTiling: VkImageTiling
    imageUsageFlags: VkImageUsageFlags
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        format: VkFormat = ...,
        componentMapping: VkComponentMapping = ...,
        imageCreateFlags: VkImageCreateFlags = ...,
        imageType: VkImageType = ...,
        imageTiling: VkImageTiling = ...,
        imageUsageFlags: VkImageUsageFlags = ...,
    ) -> None: ...

class VkVideoFormatQuantizationMapPropertiesKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    quantizationMapTexelSize: VkExtent2D
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        quantizationMapTexelSize: VkExtent2D = ...,
    ) -> None: ...

class VkVideoInlineQueryInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queryPool: int
    firstQuery: int
    queryCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queryPool: VkQueryPool | int = ...,
        firstQuery: int = ...,
        queryCount: int = ...,
    ) -> None: ...

class VkVideoPictureResourceInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    codedOffset: VkOffset2D
    codedExtent: VkExtent2D
    baseArrayLayer: int
    imageViewBinding: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        codedOffset: VkOffset2D = ...,
        codedExtent: VkExtent2D = ...,
        baseArrayLayer: int = ...,
        imageViewBinding: VkImageView | int = ...,
    ) -> None: ...

class VkVideoProfileInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    videoCodecOperation: VkVideoCodecOperationFlagBitsKHR
    chromaSubsampling: VkVideoChromaSubsamplingFlagsKHR
    lumaBitDepth: VkVideoComponentBitDepthFlagsKHR
    chromaBitDepth: VkVideoComponentBitDepthFlagsKHR
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        videoCodecOperation: VkVideoCodecOperationFlagBitsKHR = ...,
        chromaSubsampling: VkVideoChromaSubsamplingFlagsKHR = ...,
        lumaBitDepth: VkVideoComponentBitDepthFlagsKHR = ...,
        chromaBitDepth: VkVideoComponentBitDepthFlagsKHR = ...,
    ) -> None: ...

class VkVideoProfileListInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    profileCount: int
    pProfiles: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        profileCount: int = ...,
        pProfiles: Sequence[VkVideoProfileInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoReferenceIntraRefreshInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dirtyIntraRefreshRegions: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dirtyIntraRefreshRegions: int = ...,
    ) -> None: ...

class VkVideoReferenceSlotInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    slotIndex: int
    pPictureResource: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        slotIndex: int = ...,
        pPictureResource: VkVideoPictureResourceInfoKHR | Sequence[VkVideoPictureResourceInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoSessionCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    queueFamilyIndex: int
    flags: VkVideoSessionCreateFlagsKHR
    pVideoProfile: Any
    pictureFormat: VkFormat
    maxCodedExtent: VkExtent2D
    referencePictureFormat: VkFormat
    maxDpbSlots: int
    maxActiveReferencePictures: int
    pStdHeaderVersion: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        queueFamilyIndex: int = ...,
        flags: VkVideoSessionCreateFlagsKHR = ...,
        pVideoProfile: VkVideoProfileInfoKHR | Sequence[VkVideoProfileInfoKHR] | Buffer | ctypes.Array[Any] | int | None = ...,
        pictureFormat: VkFormat = ...,
        maxCodedExtent: VkExtent2D = ...,
        referencePictureFormat: VkFormat = ...,
        maxDpbSlots: int = ...,
        maxActiveReferencePictures: int = ...,
        pStdHeaderVersion: VkExtensionProperties | Sequence[VkExtensionProperties] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkVideoSessionMemoryRequirementsKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    memoryBindIndex: int
    memoryRequirements: VkMemoryRequirements
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        memoryBindIndex: int = ...,
        memoryRequirements: VkMemoryRequirements = ...,
    ) -> None: ...

class VkVideoSessionParametersCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkVideoSessionParametersCreateFlagsKHR
    videoSessionParametersTemplate: int
    videoSession: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkVideoSessionParametersCreateFlagsKHR = ...,
        videoSessionParametersTemplate: VkVideoSessionParametersKHR | int = ...,
        videoSession: VkVideoSessionKHR | int = ...,
    ) -> None: ...

class VkVideoSessionParametersUpdateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    updateSequenceCount: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        updateSequenceCount: int = ...,
    ) -> None: ...

class VkViewport(ctypes.Structure):
    x: float
    y: float
    width: float
    height: float
    minDepth: float
    maxDepth: float
    def __init__(
        self,
        x: float = ...,
        y: float = ...,
        width: float = ...,
        height: float = ...,
        minDepth: float = ...,
        maxDepth: float = ...,
    ) -> None: ...

class VkViewportSwizzleNV(ctypes.Structure):
    x: VkViewportCoordinateSwizzleNV
    y: VkViewportCoordinateSwizzleNV
    z: VkViewportCoordinateSwizzleNV
    w: VkViewportCoordinateSwizzleNV
    def __init__(
        self,
        x: VkViewportCoordinateSwizzleNV = ...,
        y: VkViewportCoordinateSwizzleNV = ...,
        z: VkViewportCoordinateSwizzleNV = ...,
        w: VkViewportCoordinateSwizzleNV = ...,
    ) -> None: ...

class VkViewportWScalingNV(ctypes.Structure):
    xcoeff: float
    ycoeff: float
    def __init__(self, xcoeff: float = ..., ycoeff: float = ...) -> None: ...

class VkWaylandSurfaceCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkWaylandSurfaceCreateFlagsKHR
    display: Any
    surface: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkWaylandSurfaceCreateFlagsKHR = ...,
        display: Any = ...,
        surface: Any = ...,
    ) -> None: ...

class VkWin32KeyedMutexAcquireReleaseInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    acquireCount: int
    pAcquireSyncs: Any
    pAcquireKeys: Any
    pAcquireTimeouts: Any
    releaseCount: int
    pReleaseSyncs: Any
    pReleaseKeys: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        acquireCount: int = ...,
        pAcquireSyncs: Sequence[VkDeviceMemory | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pAcquireKeys: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pAcquireTimeouts: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        releaseCount: int = ...,
        pReleaseSyncs: Sequence[VkDeviceMemory | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pReleaseKeys: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkWin32KeyedMutexAcquireReleaseInfoNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    acquireCount: int
    pAcquireSyncs: Any
    pAcquireKeys: Any
    pAcquireTimeoutMilliseconds: Any
    releaseCount: int
    pReleaseSyncs: Any
    pReleaseKeys: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        acquireCount: int = ...,
        pAcquireSyncs: Sequence[VkDeviceMemory | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pAcquireKeys: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pAcquireTimeoutMilliseconds: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
        releaseCount: int = ...,
        pReleaseSyncs: Sequence[VkDeviceMemory | int] | Buffer | ctypes.Array[Any] | int | None = ...,
        pReleaseKeys: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkWin32SurfaceCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkWin32SurfaceCreateFlagsKHR
    hinstance: int | None
    hwnd: int | None
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkWin32SurfaceCreateFlagsKHR = ...,
        hinstance: int | None = ...,
        hwnd: int | None = ...,
    ) -> None: ...

class VkWriteDescriptorSet(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dstSet: int
    dstBinding: int
    dstArrayElement: int
    descriptorCount: int
    descriptorType: VkDescriptorType
    pImageInfo: Any
    pBufferInfo: Any
    pTexelBufferView: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dstSet: VkDescriptorSet | int = ...,
        dstBinding: int = ...,
        dstArrayElement: int = ...,
        descriptorCount: int = ...,
        descriptorType: VkDescriptorType = ...,
        pImageInfo: Sequence[VkDescriptorImageInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pBufferInfo: Sequence[VkDescriptorBufferInfo] | Buffer | ctypes.Array[Any] | int | None = ...,
        pTexelBufferView: Sequence[VkBufferView | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkWriteDescriptorSetAccelerationStructureKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    accelerationStructureCount: int
    pAccelerationStructures: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        accelerationStructureCount: int = ...,
        pAccelerationStructures: Sequence[VkAccelerationStructureKHR | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkWriteDescriptorSetAccelerationStructureNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    accelerationStructureCount: int
    pAccelerationStructures: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        accelerationStructureCount: int = ...,
        pAccelerationStructures: Sequence[VkAccelerationStructureNV | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkWriteDescriptorSetInlineUniformBlock(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    dataSize: int
    pData: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        dataSize: int = ...,
        pData: Any = ...,
    ) -> None: ...

class VkWriteDescriptorSetPartitionedAccelerationStructureNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    accelerationStructureCount: int
    pAccelerationStructures: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        accelerationStructureCount: int = ...,
        pAccelerationStructures: Sequence[int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkWriteDescriptorSetTensorARM(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    tensorViewCount: int
    pTensorViews: Any
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        tensorViewCount: int = ...,
        pTensorViews: Sequence[VkTensorViewARM | int] | Buffer | ctypes.Array[Any] | int | None = ...,
    ) -> None: ...

class VkWriteIndirectExecutionSetPipelineEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    index: int
    pipeline: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        index: int = ...,
        pipeline: VkPipeline | int = ...,
    ) -> None: ...

class VkWriteIndirectExecutionSetShaderEXT(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    index: int
    shader: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        index: int = ...,
        shader: VkShaderEXT | int = ...,
    ) -> None: ...

class VkXYColorEXT(ctypes.Structure):
    x: float
    y: float
    def __init__(self, x: float = ..., y: float = ...) -> None: ...

class VkXcbSurfaceCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkXcbSurfaceCreateFlagsKHR
    connection: Any
    window: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkXcbSurfaceCreateFlagsKHR = ...,
        connection: Any = ...,
        window: int = ...,
    ) -> None: ...

class VkXlibSurfaceCreateInfoKHR(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    flags: VkXlibSurfaceCreateFlagsKHR
    dpy: Any
    window: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        flags: VkXlibSurfaceCreateFlagsKHR = ...,
        dpy: Any = ...,
        window: int = ...,
    ) -> None: ...

class VkYcbcrImageMipmapsImageFormatPropertiesNV(ctypes.Structure):
    sType: VkStructureType
    pNext: Any
    multiLevelViews: int
    multiLevelYcbcrConversion: int
    preciseLevelDimensions: int
    def __init__(
        self,
        sType: VkStructureType = ...,
        pNext: Any = ...,
        multiLevelViews: int = ...,
        multiLevelYcbcrConversion: int = ...,
        preciseLevelDimensions: int = ...,
    ) -> None: ...

VkAabbPositionsNV = VkAabbPositionsKHR
VkAccelerationStructureInstanceNV = VkAccelerationStructureInstanceKHR
VkAccelerationStructureTypeNV = VkAccelerationStructureTypeKHR
VkAccessFlagBits2KHR = VkAccessFlagBits2
VkAccessFlags2KHR = VkAccessFlags2
VkAttachmentDescription2KHR = VkAttachmentDescription2
VkAttachmentDescriptionStencilLayoutKHR = VkAttachmentDescriptionStencilLayout
VkAttachmentReference2KHR = VkAttachmentReference2
VkAttachmentReferenceStencilLayoutKHR = VkAttachmentReferenceStencilLayout
VkAttachmentSampleCountInfoNV = VkAttachmentSampleCountInfoAMD
VkBindBufferMemoryDeviceGroupInfoKHR = VkBindBufferMemoryDeviceGroupInfo
VkBindBufferMemoryInfoKHR = VkBindBufferMemoryInfo
VkBindDescriptorSetsInfoKHR = VkBindDescriptorSetsInfo
VkBindImageMemoryDeviceGroupInfoKHR = VkBindImageMemoryDeviceGroupInfo
VkBindImageMemoryInfoKHR = VkBindImageMemoryInfo
VkBindImagePlaneMemoryInfoKHR = VkBindImagePlaneMemoryInfo
VkBindMemoryStatusKHR = VkBindMemoryStatus
VkBlitImageInfo2KHR = VkBlitImageInfo2
VkBufferCopy2KHR = VkBufferCopy2
VkBufferDeviceAddressInfoEXT = VkBufferDeviceAddressInfo
VkBufferDeviceAddressInfoKHR = VkBufferDeviceAddressInfo
VkBufferImageCopy2KHR = VkBufferImageCopy2
VkBufferMemoryBarrier2KHR = VkBufferMemoryBarrier2
VkBufferMemoryRequirementsInfo2KHR = VkBufferMemoryRequirementsInfo2
VkBufferOpaqueCaptureAddressCreateInfoKHR = VkBufferOpaqueCaptureAddressCreateInfo
VkBufferUsageFlagBits2KHR = VkBufferUsageFlagBits2
VkBufferUsageFlags2CreateInfoKHR = VkBufferUsageFlags2CreateInfo
VkBufferUsageFlags2KHR = VkBufferUsageFlags2
VkBuildAccelerationStructureFlagBitsNV = VkBuildAccelerationStructureFlagBitsKHR
VkBuildAccelerationStructureFlagsNV = VkBuildAccelerationStructureFlagsKHR
VkCalibratedTimestampInfoEXT = VkCalibratedTimestampInfoKHR
VkChromaLocationKHR = VkChromaLocation
VkCommandBufferInheritanceRenderingInfoKHR = VkCommandBufferInheritanceRenderingInfo
VkCommandBufferSubmitInfoKHR = VkCommandBufferSubmitInfo
VkCommandPoolTrimFlagsKHR = VkCommandPoolTrimFlags
VkComponentTypeNV = VkComponentTypeKHR
VkConformanceVersionKHR = VkConformanceVersion
VkConvertCooperativeVectorMatrixInfoNV = VkConvertCooperativeVectorMatrixInfoEXT
VkCooperativeVectorMatrixLayoutNV = VkCooperativeVectorMatrixLayoutEXT
VkCooperativeVectorPropertiesNV = VkCooperativeVectorPropertiesEXT
VkCopyAccelerationStructureModeNV = VkCopyAccelerationStructureModeKHR
VkCopyBufferInfo2KHR = VkCopyBufferInfo2
VkCopyBufferToImageInfo2KHR = VkCopyBufferToImageInfo2
VkCopyImageInfo2KHR = VkCopyImageInfo2
VkCopyImageToBufferInfo2KHR = VkCopyImageToBufferInfo2
VkCopyImageToImageInfoEXT = VkCopyImageToImageInfo
VkCopyImageToMemoryInfoEXT = VkCopyImageToMemoryInfo
VkCopyMemoryIndirectCommandNV = VkCopyMemoryIndirectCommandKHR
VkCopyMemoryToImageIndirectCommandNV = VkCopyMemoryToImageIndirectCommandKHR
VkCopyMemoryToImageInfoEXT = VkCopyMemoryToImageInfo
VkDependencyInfoKHR = VkDependencyInfo
VkDescriptorBindingFlagBitsEXT = VkDescriptorBindingFlagBits
VkDescriptorBindingFlagsEXT = VkDescriptorBindingFlags
VkDescriptorPoolInlineUniformBlockCreateInfoEXT = VkDescriptorPoolInlineUniformBlockCreateInfo
VkDescriptorSetLayoutBindingFlagsCreateInfoEXT = VkDescriptorSetLayoutBindingFlagsCreateInfo
VkDescriptorSetLayoutSupportKHR = VkDescriptorSetLayoutSupport
VkDescriptorSetVariableDescriptorCountAllocateInfoEXT = VkDescriptorSetVariableDescriptorCountAllocateInfo
VkDescriptorSetVariableDescriptorCountLayoutSupportEXT = VkDescriptorSetVariableDescriptorCountLayoutSupport
VkDescriptorUpdateTemplateCreateFlagsKHR = VkDescriptorUpdateTemplateCreateFlags
VkDescriptorUpdateTemplateCreateInfoKHR = VkDescriptorUpdateTemplateCreateInfo
VkDescriptorUpdateTemplateEntryKHR = VkDescriptorUpdateTemplateEntry
VkDescriptorUpdateTemplateKHR = VkDescriptorUpdateTemplate
VkDescriptorUpdateTemplateTypeKHR = VkDescriptorUpdateTemplateType
VkDeviceAddressRangeEXT = VkDeviceAddressRangeKHR
VkDeviceBufferMemoryRequirementsKHR = VkDeviceBufferMemoryRequirements
VkDeviceFaultAddressInfoEXT = VkDeviceFaultAddressInfoKHR
VkDeviceFaultAddressTypeEXT = VkDeviceFaultAddressTypeKHR
VkDeviceFaultVendorBinaryHeaderVersionEXT = VkDeviceFaultVendorBinaryHeaderVersionKHR
VkDeviceFaultVendorBinaryHeaderVersionOneEXT = VkDeviceFaultVendorBinaryHeaderVersionOneKHR
VkDeviceFaultVendorInfoEXT = VkDeviceFaultVendorInfoKHR
VkDeviceGroupBindSparseInfoKHR = VkDeviceGroupBindSparseInfo
VkDeviceGroupCommandBufferBeginInfoKHR = VkDeviceGroupCommandBufferBeginInfo
VkDeviceGroupDeviceCreateInfoKHR = VkDeviceGroupDeviceCreateInfo
VkDeviceGroupRenderPassBeginInfoKHR = VkDeviceGroupRenderPassBeginInfo
VkDeviceGroupSubmitInfoKHR = VkDeviceGroupSubmitInfo
VkDeviceImageMemoryRequirementsKHR = VkDeviceImageMemoryRequirements
VkDeviceImageSubresourceInfoKHR = VkDeviceImageSubresourceInfo
VkDeviceMemoryOpaqueCaptureAddressInfoKHR = VkDeviceMemoryOpaqueCaptureAddressInfo
VkDevicePrivateDataCreateInfoEXT = VkDevicePrivateDataCreateInfo
VkDeviceQueueGlobalPriorityCreateInfoEXT = VkDeviceQueueGlobalPriorityCreateInfo
VkDeviceQueueGlobalPriorityCreateInfoKHR = VkDeviceQueueGlobalPriorityCreateInfo
VkDriverIdKHR = VkDriverId
VkExportFenceCreateInfoKHR = VkExportFenceCreateInfo
VkExportMemoryAllocateInfoKHR = VkExportMemoryAllocateInfo
VkExportSemaphoreCreateInfoKHR = VkExportSemaphoreCreateInfo
VkExternalBufferPropertiesKHR = VkExternalBufferProperties
VkExternalFenceFeatureFlagBitsKHR = VkExternalFenceFeatureFlagBits
VkExternalFenceFeatureFlagsKHR = VkExternalFenceFeatureFlags
VkExternalFenceHandleTypeFlagBitsKHR = VkExternalFenceHandleTypeFlagBits
VkExternalFenceHandleTypeFlagsKHR = VkExternalFenceHandleTypeFlags
VkExternalFencePropertiesKHR = VkExternalFenceProperties
VkExternalImageFormatPropertiesKHR = VkExternalImageFormatProperties
VkExternalMemoryBufferCreateInfoKHR = VkExternalMemoryBufferCreateInfo
VkExternalMemoryFeatureFlagBitsKHR = VkExternalMemoryFeatureFlagBits
VkExternalMemoryFeatureFlagsKHR = VkExternalMemoryFeatureFlags
VkExternalMemoryHandleTypeFlagBitsKHR = VkExternalMemoryHandleTypeFlagBits
VkExternalMemoryHandleTypeFlagsKHR = VkExternalMemoryHandleTypeFlags
VkExternalMemoryImageCreateInfoKHR = VkExternalMemoryImageCreateInfo
VkExternalMemoryPropertiesKHR = VkExternalMemoryProperties
VkExternalSemaphoreFeatureFlagBitsKHR = VkExternalSemaphoreFeatureFlagBits
VkExternalSemaphoreFeatureFlagsKHR = VkExternalSemaphoreFeatureFlags
VkExternalSemaphoreHandleTypeFlagBitsKHR = VkExternalSemaphoreHandleTypeFlagBits
VkExternalSemaphoreHandleTypeFlagsKHR = VkExternalSemaphoreHandleTypeFlags
VkExternalSemaphorePropertiesKHR = VkExternalSemaphoreProperties
VkFenceImportFlagBitsKHR = VkFenceImportFlagBits
VkFenceImportFlagsKHR = VkFenceImportFlags
VkFormatFeatureFlagBits2KHR = VkFormatFeatureFlagBits2
VkFormatFeatureFlags2KHR = VkFormatFeatureFlags2
VkFormatProperties2KHR = VkFormatProperties2
VkFormatProperties3KHR = VkFormatProperties3
VkFramebufferAttachmentImageInfoKHR = VkFramebufferAttachmentImageInfo
VkFramebufferAttachmentsCreateInfoKHR = VkFramebufferAttachmentsCreateInfo
VkGeometryFlagBitsNV = VkGeometryFlagBitsKHR
VkGeometryFlagsNV = VkGeometryFlagsKHR
VkGeometryInstanceFlagBitsNV = VkGeometryInstanceFlagBitsKHR
VkGeometryInstanceFlagsNV = VkGeometryInstanceFlagsKHR
VkGeometryTypeNV = VkGeometryTypeKHR
VkHostImageCopyDevicePerformanceQueryEXT = VkHostImageCopyDevicePerformanceQuery
VkHostImageCopyFlagBitsEXT = VkHostImageCopyFlagBits
VkHostImageCopyFlagsEXT = VkHostImageCopyFlags
VkHostImageLayoutTransitionInfoEXT = VkHostImageLayoutTransitionInfo
VkImageBlit2KHR = VkImageBlit2
VkImageCopy2KHR = VkImageCopy2
VkImageFormatListCreateInfoKHR = VkImageFormatListCreateInfo
VkImageFormatProperties2KHR = VkImageFormatProperties2
VkImageMemoryBarrier2KHR = VkImageMemoryBarrier2
VkImageMemoryRequirementsInfo2KHR = VkImageMemoryRequirementsInfo2
VkImagePlaneMemoryRequirementsInfoKHR = VkImagePlaneMemoryRequirementsInfo
VkImageResolve2KHR = VkImageResolve2
VkImageSparseMemoryRequirementsInfo2KHR = VkImageSparseMemoryRequirementsInfo2
VkImageStencilUsageCreateInfoEXT = VkImageStencilUsageCreateInfo
VkImageSubresource2EXT = VkImageSubresource2
VkImageSubresource2KHR = VkImageSubresource2
VkImageToMemoryCopyEXT = VkImageToMemoryCopy
VkImageViewUsageCreateInfoKHR = VkImageViewUsageCreateInfo
VkInputAttachmentAspectReferenceKHR = VkInputAttachmentAspectReference
VkLineRasterizationModeEXT = VkLineRasterizationMode
VkLineRasterizationModeKHR = VkLineRasterizationMode
VkMemoryAllocateFlagBitsKHR = VkMemoryAllocateFlagBits
VkMemoryAllocateFlagsInfoKHR = VkMemoryAllocateFlagsInfo
VkMemoryAllocateFlagsKHR = VkMemoryAllocateFlags
VkMemoryBarrier2KHR = VkMemoryBarrier2
VkMemoryDecompressionMethodFlagBitsNV = VkMemoryDecompressionMethodFlagBitsEXT
VkMemoryDecompressionMethodFlagsNV = VkMemoryDecompressionMethodFlagsEXT
VkMemoryDedicatedAllocateInfoKHR = VkMemoryDedicatedAllocateInfo
VkMemoryDedicatedRequirementsKHR = VkMemoryDedicatedRequirements
VkMemoryMapInfoKHR = VkMemoryMapInfo
VkMemoryOpaqueCaptureAddressAllocateInfoKHR = VkMemoryOpaqueCaptureAddressAllocateInfo
VkMemoryRequirements2KHR = VkMemoryRequirements2
VkMemoryToImageCopyEXT = VkMemoryToImageCopy
VkMemoryUnmapFlagBitsKHR = VkMemoryUnmapFlagBits
VkMemoryUnmapFlagsKHR = VkMemoryUnmapFlags
VkMemoryUnmapInfoKHR = VkMemoryUnmapInfo
VkMicromapTriangleEXT = VkMicromapTriangleKHR
VkMutableDescriptorTypeCreateInfoVALVE = VkMutableDescriptorTypeCreateInfoEXT
VkMutableDescriptorTypeListVALVE = VkMutableDescriptorTypeListEXT
VkOpacityMicromapFormatEXT = VkOpacityMicromapFormatKHR
VkOpacityMicromapSpecialIndexEXT = VkOpacityMicromapSpecialIndexKHR
VkPeerMemoryFeatureFlagBitsKHR = VkPeerMemoryFeatureFlagBits
VkPeerMemoryFeatureFlagsKHR = VkPeerMemoryFeatureFlags
VkPhysicalDevice16BitStorageFeaturesKHR = VkPhysicalDevice16BitStorageFeatures
VkPhysicalDevice8BitStorageFeaturesKHR = VkPhysicalDevice8BitStorageFeatures
VkPhysicalDeviceBufferAddressFeaturesEXT = VkPhysicalDeviceBufferDeviceAddressFeaturesEXT
VkPhysicalDeviceBufferDeviceAddressFeaturesKHR = VkPhysicalDeviceBufferDeviceAddressFeatures
VkPhysicalDeviceComputeShaderDerivativesFeaturesNV = VkPhysicalDeviceComputeShaderDerivativesFeaturesKHR
VkPhysicalDeviceCooperativeVectorPropertiesNV = VkPhysicalDeviceCooperativeVectorPropertiesEXT
VkPhysicalDeviceCopyMemoryIndirectPropertiesNV = VkPhysicalDeviceCopyMemoryIndirectPropertiesKHR
VkPhysicalDeviceDepthClampZeroOneFeaturesEXT = VkPhysicalDeviceDepthClampZeroOneFeaturesKHR
VkPhysicalDeviceDepthStencilResolvePropertiesKHR = VkPhysicalDeviceDepthStencilResolveProperties
VkPhysicalDeviceDescriptorIndexingFeaturesEXT = VkPhysicalDeviceDescriptorIndexingFeatures
VkPhysicalDeviceDescriptorIndexingPropertiesEXT = VkPhysicalDeviceDescriptorIndexingProperties
VkPhysicalDeviceDriverPropertiesKHR = VkPhysicalDeviceDriverProperties
VkPhysicalDeviceDynamicRenderingFeaturesKHR = VkPhysicalDeviceDynamicRenderingFeatures
VkPhysicalDeviceDynamicRenderingLocalReadFeaturesKHR = VkPhysicalDeviceDynamicRenderingLocalReadFeatures
VkPhysicalDeviceExternalBufferInfoKHR = VkPhysicalDeviceExternalBufferInfo
VkPhysicalDeviceExternalFenceInfoKHR = VkPhysicalDeviceExternalFenceInfo
VkPhysicalDeviceExternalImageFormatInfoKHR = VkPhysicalDeviceExternalImageFormatInfo
VkPhysicalDeviceExternalSemaphoreInfoKHR = VkPhysicalDeviceExternalSemaphoreInfo
VkPhysicalDeviceFeatures2KHR = VkPhysicalDeviceFeatures2
VkPhysicalDeviceFloat16Int8FeaturesKHR = VkPhysicalDeviceShaderFloat16Int8Features
VkPhysicalDeviceFloatControlsPropertiesKHR = VkPhysicalDeviceFloatControlsProperties
VkPhysicalDeviceFragmentDensityMapOffsetFeaturesQCOM = VkPhysicalDeviceFragmentDensityMapOffsetFeaturesEXT
VkPhysicalDeviceFragmentDensityMapOffsetPropertiesQCOM = VkPhysicalDeviceFragmentDensityMapOffsetPropertiesEXT
VkPhysicalDeviceFragmentShaderBarycentricFeaturesNV = VkPhysicalDeviceFragmentShaderBarycentricFeaturesKHR
VkPhysicalDeviceGlobalPriorityQueryFeaturesEXT = VkPhysicalDeviceGlobalPriorityQueryFeatures
VkPhysicalDeviceGlobalPriorityQueryFeaturesKHR = VkPhysicalDeviceGlobalPriorityQueryFeatures
VkPhysicalDeviceGroupPropertiesKHR = VkPhysicalDeviceGroupProperties
VkPhysicalDeviceHostImageCopyFeaturesEXT = VkPhysicalDeviceHostImageCopyFeatures
VkPhysicalDeviceHostImageCopyPropertiesEXT = VkPhysicalDeviceHostImageCopyProperties
VkPhysicalDeviceHostQueryResetFeaturesEXT = VkPhysicalDeviceHostQueryResetFeatures
VkPhysicalDeviceIDPropertiesKHR = VkPhysicalDeviceIDProperties
VkPhysicalDeviceImageFormatInfo2KHR = VkPhysicalDeviceImageFormatInfo2
VkPhysicalDeviceImageRobustnessFeaturesEXT = VkPhysicalDeviceImageRobustnessFeatures
VkPhysicalDeviceImagelessFramebufferFeaturesKHR = VkPhysicalDeviceImagelessFramebufferFeatures
VkPhysicalDeviceIndexTypeUint8FeaturesEXT = VkPhysicalDeviceIndexTypeUint8Features
VkPhysicalDeviceIndexTypeUint8FeaturesKHR = VkPhysicalDeviceIndexTypeUint8Features
VkPhysicalDeviceInlineUniformBlockFeaturesEXT = VkPhysicalDeviceInlineUniformBlockFeatures
VkPhysicalDeviceInlineUniformBlockPropertiesEXT = VkPhysicalDeviceInlineUniformBlockProperties
VkPhysicalDeviceLineRasterizationFeaturesEXT = VkPhysicalDeviceLineRasterizationFeatures
VkPhysicalDeviceLineRasterizationFeaturesKHR = VkPhysicalDeviceLineRasterizationFeatures
VkPhysicalDeviceLineRasterizationPropertiesEXT = VkPhysicalDeviceLineRasterizationProperties
VkPhysicalDeviceLineRasterizationPropertiesKHR = VkPhysicalDeviceLineRasterizationProperties
VkPhysicalDeviceMaintenance3PropertiesKHR = VkPhysicalDeviceMaintenance3Properties
VkPhysicalDeviceMaintenance4FeaturesKHR = VkPhysicalDeviceMaintenance4Features
VkPhysicalDeviceMaintenance4PropertiesKHR = VkPhysicalDeviceMaintenance4Properties
VkPhysicalDeviceMaintenance5FeaturesKHR = VkPhysicalDeviceMaintenance5Features
VkPhysicalDeviceMaintenance5PropertiesKHR = VkPhysicalDeviceMaintenance5Properties
VkPhysicalDeviceMaintenance6FeaturesKHR = VkPhysicalDeviceMaintenance6Features
VkPhysicalDeviceMaintenance6PropertiesKHR = VkPhysicalDeviceMaintenance6Properties
VkPhysicalDeviceMemoryDecompressionFeaturesNV = VkPhysicalDeviceMemoryDecompressionFeaturesEXT
VkPhysicalDeviceMemoryDecompressionPropertiesNV = VkPhysicalDeviceMemoryDecompressionPropertiesEXT
VkPhysicalDeviceMemoryProperties2KHR = VkPhysicalDeviceMemoryProperties2
VkPhysicalDeviceMultiviewFeaturesKHR = VkPhysicalDeviceMultiviewFeatures
VkPhysicalDeviceMultiviewPropertiesKHR = VkPhysicalDeviceMultiviewProperties
VkPhysicalDeviceMutableDescriptorTypeFeaturesVALVE = VkPhysicalDeviceMutableDescriptorTypeFeaturesEXT
VkPhysicalDevicePipelineCreationCacheControlFeaturesEXT = VkPhysicalDevicePipelineCreationCacheControlFeatures
VkPhysicalDevicePipelineLibraryGroupHandlesFeaturesEXT = VkPhysicalDevicePipelineLibraryGroupHandlesFeaturesKHR
VkPhysicalDevicePipelineProtectedAccessFeaturesEXT = VkPhysicalDevicePipelineProtectedAccessFeatures
VkPhysicalDevicePipelineRobustnessFeaturesEXT = VkPhysicalDevicePipelineRobustnessFeatures
VkPhysicalDevicePipelineRobustnessPropertiesEXT = VkPhysicalDevicePipelineRobustnessProperties
VkPhysicalDevicePointClippingPropertiesKHR = VkPhysicalDevicePointClippingProperties
VkPhysicalDevicePresentModeFifoLatestReadyFeaturesEXT = VkPhysicalDevicePresentModeFifoLatestReadyFeaturesKHR
VkPhysicalDevicePrivateDataFeaturesEXT = VkPhysicalDevicePrivateDataFeatures
VkPhysicalDeviceProperties2KHR = VkPhysicalDeviceProperties2
VkPhysicalDevicePushDescriptorPropertiesKHR = VkPhysicalDevicePushDescriptorProperties
VkPhysicalDeviceRasterizationOrderAttachmentAccessFeaturesARM = VkPhysicalDeviceRasterizationOrderAttachmentAccessFeaturesEXT
VkPhysicalDeviceRobustness2FeaturesEXT = VkPhysicalDeviceRobustness2FeaturesKHR
VkPhysicalDeviceRobustness2PropertiesEXT = VkPhysicalDeviceRobustness2PropertiesKHR
VkPhysicalDeviceSamplerFilterMinmaxPropertiesEXT = VkPhysicalDeviceSamplerFilterMinmaxProperties
VkPhysicalDeviceSamplerYcbcrConversionFeaturesKHR = VkPhysicalDeviceSamplerYcbcrConversionFeatures
VkPhysicalDeviceScalarBlockLayoutFeaturesEXT = VkPhysicalDeviceScalarBlockLayoutFeatures
VkPhysicalDeviceSeparateDepthStencilLayoutsFeaturesKHR = VkPhysicalDeviceSeparateDepthStencilLayoutsFeatures
VkPhysicalDeviceShaderAtomicInt64FeaturesKHR = VkPhysicalDeviceShaderAtomicInt64Features
VkPhysicalDeviceShaderDemoteToHelperInvocationFeaturesEXT = VkPhysicalDeviceShaderDemoteToHelperInvocationFeatures
VkPhysicalDeviceShaderDrawParameterFeatures = VkPhysicalDeviceShaderDrawParametersFeatures
VkPhysicalDeviceShaderExpectAssumeFeaturesKHR = VkPhysicalDeviceShaderExpectAssumeFeatures
VkPhysicalDeviceShaderFloat16Int8FeaturesKHR = VkPhysicalDeviceShaderFloat16Int8Features
VkPhysicalDeviceShaderFloatControls2FeaturesKHR = VkPhysicalDeviceShaderFloatControls2Features
VkPhysicalDeviceShaderIntegerDotProductFeaturesKHR = VkPhysicalDeviceShaderIntegerDotProductFeatures
VkPhysicalDeviceShaderIntegerDotProductPropertiesKHR = VkPhysicalDeviceShaderIntegerDotProductProperties
VkPhysicalDeviceShaderSubgroupExtendedTypesFeaturesKHR = VkPhysicalDeviceShaderSubgroupExtendedTypesFeatures
VkPhysicalDeviceShaderSubgroupRotateFeaturesKHR = VkPhysicalDeviceShaderSubgroupRotateFeatures
VkPhysicalDeviceShaderTerminateInvocationFeaturesKHR = VkPhysicalDeviceShaderTerminateInvocationFeatures
VkPhysicalDeviceSparseImageFormatInfo2KHR = VkPhysicalDeviceSparseImageFormatInfo2
VkPhysicalDeviceSubgroupSizeControlFeaturesEXT = VkPhysicalDeviceSubgroupSizeControlFeatures
VkPhysicalDeviceSubgroupSizeControlPropertiesEXT = VkPhysicalDeviceSubgroupSizeControlProperties
VkPhysicalDeviceSwapchainMaintenance1FeaturesEXT = VkPhysicalDeviceSwapchainMaintenance1FeaturesKHR
VkPhysicalDeviceSynchronization2FeaturesKHR = VkPhysicalDeviceSynchronization2Features
VkPhysicalDeviceTexelBufferAlignmentPropertiesEXT = VkPhysicalDeviceTexelBufferAlignmentProperties
VkPhysicalDeviceTextureCompressionASTCHDRFeaturesEXT = VkPhysicalDeviceTextureCompressionASTCHDRFeatures
VkPhysicalDeviceTimelineSemaphoreFeaturesKHR = VkPhysicalDeviceTimelineSemaphoreFeatures
VkPhysicalDeviceTimelineSemaphorePropertiesKHR = VkPhysicalDeviceTimelineSemaphoreProperties
VkPhysicalDeviceToolPropertiesEXT = VkPhysicalDeviceToolProperties
VkPhysicalDeviceUniformBufferStandardLayoutFeaturesKHR = VkPhysicalDeviceUniformBufferStandardLayoutFeatures
VkPhysicalDeviceVariablePointerFeatures = VkPhysicalDeviceVariablePointersFeatures
VkPhysicalDeviceVariablePointerFeaturesKHR = VkPhysicalDeviceVariablePointersFeatures
VkPhysicalDeviceVariablePointersFeaturesKHR = VkPhysicalDeviceVariablePointersFeatures
VkPhysicalDeviceVertexAttributeDivisorFeaturesEXT = VkPhysicalDeviceVertexAttributeDivisorFeatures
VkPhysicalDeviceVertexAttributeDivisorFeaturesKHR = VkPhysicalDeviceVertexAttributeDivisorFeatures
VkPhysicalDeviceVertexAttributeDivisorPropertiesKHR = VkPhysicalDeviceVertexAttributeDivisorProperties
VkPhysicalDeviceVulkanMemoryModelFeaturesKHR = VkPhysicalDeviceVulkanMemoryModelFeatures
VkPhysicalDeviceZeroInitializeWorkgroupMemoryFeaturesKHR = VkPhysicalDeviceZeroInitializeWorkgroupMemoryFeatures
VkPipelineCreateFlagBits2KHR = VkPipelineCreateFlagBits2
VkPipelineCreateFlags2CreateInfoKHR = VkPipelineCreateFlags2CreateInfo
VkPipelineCreateFlags2KHR = VkPipelineCreateFlags2
VkPipelineCreationFeedbackCreateInfoEXT = VkPipelineCreationFeedbackCreateInfo
VkPipelineCreationFeedbackEXT = VkPipelineCreationFeedback
VkPipelineCreationFeedbackFlagBitsEXT = VkPipelineCreationFeedbackFlagBits
VkPipelineCreationFeedbackFlagsEXT = VkPipelineCreationFeedbackFlags
VkPipelineInfoEXT = VkPipelineInfoKHR
VkPipelineRasterizationLineStateCreateInfoEXT = VkPipelineRasterizationLineStateCreateInfo
VkPipelineRasterizationLineStateCreateInfoKHR = VkPipelineRasterizationLineStateCreateInfo
VkPipelineRenderingCreateInfoKHR = VkPipelineRenderingCreateInfo
VkPipelineRobustnessBufferBehaviorEXT = VkPipelineRobustnessBufferBehavior
VkPipelineRobustnessCreateInfoEXT = VkPipelineRobustnessCreateInfo
VkPipelineRobustnessImageBehaviorEXT = VkPipelineRobustnessImageBehavior
VkPipelineShaderStageRequiredSubgroupSizeCreateInfoEXT = VkPipelineShaderStageRequiredSubgroupSizeCreateInfo
VkPipelineStageFlagBits2KHR = VkPipelineStageFlagBits2
VkPipelineStageFlags2KHR = VkPipelineStageFlags2
VkPipelineTessellationDomainOriginStateCreateInfoKHR = VkPipelineTessellationDomainOriginStateCreateInfo
VkPipelineVertexInputDivisorStateCreateInfoEXT = VkPipelineVertexInputDivisorStateCreateInfo
VkPipelineVertexInputDivisorStateCreateInfoKHR = VkPipelineVertexInputDivisorStateCreateInfo
VkPointClippingBehaviorKHR = VkPointClippingBehavior
VkPresentGravityFlagBitsEXT = VkPresentGravityFlagBitsKHR
VkPresentGravityFlagsEXT = VkPresentGravityFlagsKHR
VkPresentScalingFlagBitsEXT = VkPresentScalingFlagBitsKHR
VkPresentScalingFlagsEXT = VkPresentScalingFlagsKHR
VkPrivateDataSlotCreateFlagBitsEXT = VkPrivateDataSlotCreateFlagBits
VkPrivateDataSlotCreateFlagsEXT = VkPrivateDataSlotCreateFlags
VkPrivateDataSlotCreateInfoEXT = VkPrivateDataSlotCreateInfo
VkPrivateDataSlotEXT = VkPrivateDataSlot
VkPushConstantsInfoKHR = VkPushConstantsInfo
VkPushDescriptorSetInfoKHR = VkPushDescriptorSetInfo
VkPushDescriptorSetWithTemplateInfoKHR = VkPushDescriptorSetWithTemplateInfo
VkQueryPoolCreateInfoINTEL = VkQueryPoolPerformanceQueryCreateInfoINTEL
VkQueueFamilyGlobalPriorityPropertiesEXT = VkQueueFamilyGlobalPriorityProperties
VkQueueFamilyGlobalPriorityPropertiesKHR = VkQueueFamilyGlobalPriorityProperties
VkQueueFamilyProperties2KHR = VkQueueFamilyProperties2
VkQueueGlobalPriorityEXT = VkQueueGlobalPriority
VkQueueGlobalPriorityKHR = VkQueueGlobalPriority
VkRayTracingInvocationReorderModeNV = VkRayTracingInvocationReorderModeEXT
VkRayTracingShaderGroupTypeNV = VkRayTracingShaderGroupTypeKHR
VkReleaseSwapchainImagesInfoEXT = VkReleaseSwapchainImagesInfoKHR
VkRenderPassAttachmentBeginInfoKHR = VkRenderPassAttachmentBeginInfo
VkRenderPassCreateInfo2KHR = VkRenderPassCreateInfo2
VkRenderPassInputAttachmentAspectCreateInfoKHR = VkRenderPassInputAttachmentAspectCreateInfo
VkRenderPassMultiviewCreateInfoKHR = VkRenderPassMultiviewCreateInfo
VkRenderingAreaInfoKHR = VkRenderingAreaInfo
VkRenderingAttachmentInfoKHR = VkRenderingAttachmentInfo
VkRenderingAttachmentLocationInfoKHR = VkRenderingAttachmentLocationInfo
VkRenderingEndInfoEXT = VkRenderingEndInfoKHR
VkRenderingFlagBitsKHR = VkRenderingFlagBits
VkRenderingFlagsKHR = VkRenderingFlags
VkRenderingInfoKHR = VkRenderingInfo
VkRenderingInputAttachmentIndexInfoKHR = VkRenderingInputAttachmentIndexInfo
VkResolveImageInfo2KHR = VkResolveImageInfo2
VkResolveModeFlagBitsKHR = VkResolveModeFlagBits
VkResolveModeFlagsKHR = VkResolveModeFlags
VkSamplerReductionModeCreateInfoEXT = VkSamplerReductionModeCreateInfo
VkSamplerReductionModeEXT = VkSamplerReductionMode
VkSamplerYcbcrConversionCreateInfoKHR = VkSamplerYcbcrConversionCreateInfo
VkSamplerYcbcrConversionImageFormatPropertiesKHR = VkSamplerYcbcrConversionImageFormatProperties
VkSamplerYcbcrConversionInfoKHR = VkSamplerYcbcrConversionInfo
VkSamplerYcbcrConversionKHR = VkSamplerYcbcrConversion
VkSamplerYcbcrModelConversionKHR = VkSamplerYcbcrModelConversion
VkSamplerYcbcrRangeKHR = VkSamplerYcbcrRange
VkScopeNV = VkScopeKHR
VkSemaphoreImportFlagBitsKHR = VkSemaphoreImportFlagBits
VkSemaphoreImportFlagsKHR = VkSemaphoreImportFlags
VkSemaphoreSignalInfoKHR = VkSemaphoreSignalInfo
VkSemaphoreSubmitInfoKHR = VkSemaphoreSubmitInfo
VkSemaphoreTypeCreateInfoKHR = VkSemaphoreTypeCreateInfo
VkSemaphoreTypeKHR = VkSemaphoreType
VkSemaphoreWaitFlagBitsKHR = VkSemaphoreWaitFlagBits
VkSemaphoreWaitFlagsKHR = VkSemaphoreWaitFlags
VkSemaphoreWaitInfoKHR = VkSemaphoreWaitInfo
VkShaderFloatControlsIndependenceKHR = VkShaderFloatControlsIndependence
VkShaderRequiredSubgroupSizeCreateInfoEXT = VkPipelineShaderStageRequiredSubgroupSizeCreateInfo
VkSparseImageFormatProperties2KHR = VkSparseImageFormatProperties2
VkSparseImageMemoryRequirements2KHR = VkSparseImageMemoryRequirements2
VkSubmitFlagBitsKHR = VkSubmitFlagBits
VkSubmitFlagsKHR = VkSubmitFlags
VkSubmitInfo2KHR = VkSubmitInfo2
VkSubpassBeginInfoKHR = VkSubpassBeginInfo
VkSubpassDependency2KHR = VkSubpassDependency2
VkSubpassDescription2KHR = VkSubpassDescription2
VkSubpassDescriptionDepthStencilResolveKHR = VkSubpassDescriptionDepthStencilResolve
VkSubpassEndInfoKHR = VkSubpassEndInfo
VkSubpassFragmentDensityMapOffsetEndInfoQCOM = VkRenderPassFragmentDensityMapOffsetEndInfoEXT
VkSubresourceHostMemcpySizeEXT = VkSubresourceHostMemcpySize
VkSubresourceLayout2EXT = VkSubresourceLayout2
VkSubresourceLayout2KHR = VkSubresourceLayout2
VkSurfacePresentModeCompatibilityEXT = VkSurfacePresentModeCompatibilityKHR
VkSurfacePresentModeEXT = VkSurfacePresentModeKHR
VkSurfacePresentScalingCapabilitiesEXT = VkSurfacePresentScalingCapabilitiesKHR
VkSwapchainPresentFenceInfoEXT = VkSwapchainPresentFenceInfoKHR
VkSwapchainPresentModeInfoEXT = VkSwapchainPresentModeInfoKHR
VkSwapchainPresentModesCreateInfoEXT = VkSwapchainPresentModesCreateInfoKHR
VkSwapchainPresentScalingCreateInfoEXT = VkSwapchainPresentScalingCreateInfoKHR
VkTessellationDomainOriginKHR = VkTessellationDomainOrigin
VkTimeDomainEXT = VkTimeDomainKHR
VkTimelineSemaphoreSubmitInfoKHR = VkTimelineSemaphoreSubmitInfo
VkToolPurposeFlagBitsEXT = VkToolPurposeFlagBits
VkToolPurposeFlagsEXT = VkToolPurposeFlags
VkTransformMatrixNV = VkTransformMatrixKHR
VkVertexInputBindingDivisorDescriptionEXT = VkVertexInputBindingDivisorDescription
VkVertexInputBindingDivisorDescriptionKHR = VkVertexInputBindingDivisorDescription
VkWriteDescriptorSetInlineUniformBlockEXT = VkWriteDescriptorSetInlineUniformBlock
