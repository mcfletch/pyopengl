"""The ``OpenGL.vk`` namespace and modules, and its structures.  No driver is needed."""

import ctypes
import gc
import importlib
import os
import subprocess
import sys

import pytest

from OpenGL import _configflags, vk
from OpenGL._vk import modules, tables
from OpenGL.raw.vk import _errors, _types

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _friendly(raw_name):
    return raw_name.replace('OpenGL.raw.vk.', 'OpenGL.vk.')


@pytest.mark.parametrize('raw_name', sorted(tables.data()['modules']))
def test_every_module_declares_what_its_block_requires(raw_name):
    friendly = importlib.import_module(_friendly(raw_name))
    raw = importlib.import_module(raw_name)
    for name in modules.names(raw_name):
        assert hasattr(friendly, name), name
        assert hasattr(raw, name), name
    assert friendly._EXTENSION_NAME == tables.data()['modules'][raw_name][0]
    assert any(name.startswith('vkInit') for name in friendly.__all__)


def test_every_name_resolves_from_the_namespace():
    data = tables.data()
    for group in ('commands', 'structs', 'handles', 'funcpointers', 'scalars', 'aliases'):
        for name in data[group]:
            assert getattr(vk, name) is not None, name


def test_the_layout_follows_opengl_gl():
    from OpenGL.vk.KHR import ray_tracing_pipeline, swapchain
    from OpenGL.vk.VERSION import VK_1_0, VK_1_3

    assert swapchain.vkCreateSwapchainKHR.__name__ == 'vkCreateSwapchainKHR'
    assert swapchain.VK_KHR_SWAPCHAIN_EXTENSION_NAME == 'VK_KHR_swapchain'
    assert swapchain.VK_IMAGE_LAYOUT_PRESENT_SRC_KHR == 1000001002
    assert callable(ray_tracing_pipeline.vkInitRayTracingPipelineKHR)
    assert VK_1_0.VK_FORMAT_R8G8B8A8_UNORM == 37
    assert VK_1_0.VkBufferCreateInfo is vk.VkBufferCreateInfo
    assert VK_1_3.vkCmdBeginRendering.__name__ == 'vkCmdBeginRendering'


def test_star_import_brings_the_core_versions():
    namespace: dict[str, object] = {}
    exec('from OpenGL.vk import *', namespace)
    for name in ('vkCreateInstance', 'vkCmdBeginRendering', 'VkInstanceCreateInfo', 'VK_SUCCESS', 'VkError'):
        assert name in namespace, name
    assert 'vkCreateSwapchainKHR' not in namespace


def test_constants_print_as_their_names():
    assert repr(vk.VK_FORMAT_R8G8B8A8_UNORM) == 'VK_FORMAT_R8G8B8A8_UNORM'
    assert vk.VK_WHOLE_SIZE == 2 ** 64 - 1
    assert vk.VK_QUEUE_FAMILY_IGNORED == 2 ** 32 - 1
    assert vk.VK_LOD_CLAMP_NONE == 1000.0
    assert vk.VK_API_VERSION_1_3 == vk.make_api_version(0, 1, 3, 0)


def test_each_error_code_has_a_class():
    assert issubclass(vk.VkErrorDeviceLost, vk.VkError)
    assert vk.error_class(vk.VK_ERROR_OUT_OF_DATE_KHR) is vk.VkErrorOutOfDateKHR
    assert _errors.result_name(vk.VK_ERROR_OUT_OF_HOST_MEMORY) == 'VK_ERROR_OUT_OF_HOST_MEMORY'
    assert 'VK_ERROR_DEVICE_LOST' in str(vk.VkErrorDeviceLost(vk.VK_ERROR_DEVICE_LOST, 'vkQueueSubmit'))


def test_an_unknown_name_is_an_attribute_error():
    assert not hasattr(vk, 'vkNotACommand')
    assert not hasattr(_types, 'VkNotAType')


def test_importing_loads_neither_opengl_nor_vulkan():
    """``import OpenGL.vk`` imports no OpenGL API and opens no graphics library."""
    code = (
        'import sys, OpenGL.vk; from OpenGL._vk import loader; '
        'loaded = [m for m in sys.modules if m.startswith(("OpenGL.GL", "OpenGL.EGL", "OpenGL.raw.GL"))]; '
        'mapped = [l for l in open("/proc/self/maps") if "libGL" in l or "libEGL" in l or "libvulkan" in l] '
        'if sys.platform.startswith("linux") else []; '
        'print(loaded, loader._library, len(mapped))'
    )
    environment = dict(os.environ, PYTHONPATH=os.pathsep.join([ROOT] + sys.path))
    completed = subprocess.run(
        [sys.executable, '-c', code], capture_output=True, text=True, env=environment, check=True
    )
    assert completed.stdout.strip() == '[] None 0'


class TestStructures:
    def test_s_type_is_filled_in(self):
        assert vk.VkBufferCreateInfo().sType == vk.VK_STRUCTURE_TYPE_BUFFER_CREATE_INFO

    def test_a_count_is_filled_from_its_array(self):
        info = vk.VkDeviceQueueCreateInfo(pQueuePriorities=[1.0, 0.5])
        assert info.queueCount == 2
        assert info.pQueuePriorities[1] == 0.5

    @pytest.mark.skipif(
        not _configflags.ARRAY_SIZE_CHECKING, reason='PYOPENGL_ARRAY_SIZE_CHECKING is off'
    )
    def test_a_larger_count_than_the_array_is_refused(self):
        with pytest.raises(ValueError, match='queueCount is 3'):
            vk.VkDeviceQueueCreateInfo(queueCount=3, pQueuePriorities=[1.0])

    def test_an_array_assigned_later_sets_its_count(self):
        info = vk.VkSubmitInfo()
        info.pSignalSemaphores = [1, 2]
        assert info.signalSemaphoreCount == 2
        info.pSignalSemaphores = [3]
        assert info.signalSemaphoreCount == 1
        module = vk.VkShaderModuleCreateInfo()
        module.pCode = bytes(12)
        assert module.codeSize == 12

    def test_a_count_given_to_the_constructor_is_kept(self):
        info = vk.VkSubmitInfo(signalSemaphoreCount=1, pSignalSemaphores=[1, 2, 3])
        assert info.signalSemaphoreCount == 1

    def test_none_assigned_to_an_array_leaves_its_count(self):
        binding = vk.VkDescriptorSetLayoutBinding(descriptorCount=4)
        binding.pImmutableSamplers = None
        assert binding.descriptorCount == 4

    def test_arrays_sharing_a_count_must_agree(self):
        with pytest.raises(ValueError, match='differ in length'):
            vk.VkSubmitInfo(pWaitSemaphores=[1, 2], pWaitDstStageMask=[1])

    def test_code_size_is_in_bytes(self):
        info = vk.VkShaderModuleCreateInfo(pCode=bytes(range(16)))
        assert info.codeSize == 16
        assert info.pCode[0] == 0x03020100

    def test_an_unknown_member_is_refused(self):
        with pytest.raises(TypeError, match="no member 'sise'"):
            vk.VkBufferCreateInfo(**{'sise': 4})

    def test_strings_and_lists_of_strings(self):
        info = vk.VkInstanceCreateInfo(ppEnabledExtensionNames=['VK_KHR_surface', b'VK_EXT_debug_utils'])
        assert info.enabledExtensionCount == 2
        assert info.ppEnabledExtensionNames[1] == b'VK_EXT_debug_utils'
        assert vk.VkApplicationInfo(pApplicationName='a name').pApplicationName == b'a name'

    def test_a_string_too_long_for_a_fixed_array_is_refused(self):
        with pytest.raises(ValueError, match='does not fit'):
            vk.VkDebugUtilsLabelEXT(), vk.VkLayerProperties(layerName='x' * 256)

    def test_what_a_pointer_member_names_is_kept_alive(self):
        def build():
            return vk.VkInstanceCreateInfo(
                pNext=vk.VkValidationFeaturesEXT(
                    pEnabledValidationFeatures=[vk.VK_VALIDATION_FEATURE_ENABLE_BEST_PRACTICES_EXT]),
                pApplicationInfo=vk.VkApplicationInfo(pApplicationName='kept'),
                ppEnabledLayerNames=['VK_LAYER_one'],
            )

        info = build()
        copied = (vk.VkInstanceCreateInfo * 1)(info)
        del info
        gc.collect()
        junk = [bytes(256) for _ in range(2000)]
        info = copied[0]
        assert info.pApplicationInfo[0].pApplicationName == b'kept'
        assert info.ppEnabledLayerNames[0] == b'VK_LAYER_one'
        chained = vk.VkValidationFeaturesEXT.from_address(info.pNext)
        assert chained.pEnabledValidationFeatures[0] == vk.VK_VALIDATION_FEATURE_ENABLE_BEST_PRACTICES_EXT
        assert junk

    def test_a_list_of_structures_keeps_what_each_points_at(self):
        info = vk.VkGraphicsPipelineCreateInfo(
            pStages=[vk.VkPipelineShaderStageCreateInfo(pName='entry%d' % i) for i in range(3)])
        gc.collect()
        junk = [bytes(64) for _ in range(2000)]
        assert [info.pStages[i].pName for i in range(3)] == [b'entry0', b'entry1', b'entry2']
        assert info.stageCount == 3 and junk

    def test_a_writable_buffer_is_pointed_at(self):
        data = bytearray(b'abcd')
        info = vk.VkSpecializationInfo(pData=data)
        data[0:1] = b'z'
        assert ctypes.string_at(info.pData, 4) == b'zbcd'
        assert info.dataSize == 4

    def test_numpy_arrays(self):
        np = pytest.importorskip('numpy')
        matrix = np.arange(12, dtype=np.float32).reshape(3, 4)
        assert list(vk.VkTransformMatrixKHR(matrix=matrix).matrix[2]) == [8.0, 9.0, 10.0, 11.0]
        priorities = np.array([0.25, 0.75], dtype=np.float64)
        info = vk.VkDeviceQueueCreateInfo(pQueuePriorities=priorities)
        assert (info.queueCount, info.pQueuePriorities[1]) == (2, 0.75)

    def test_bit_fields(self):
        instance = vk.VkAccelerationStructureInstanceKHR(
            instanceCustomIndex=5, mask=0xFF, instanceShaderBindingTableRecordOffset=3, flags=1)
        assert ctypes.sizeof(instance) == 64
        assert bytes(instance)[48:56] == b'\x05\x00\x00\xff\x03\x00\x00\x01'

    def test_unions(self):
        value = vk.VkClearValue(color=vk.VkClearColorValue(float32=(1.0, 0.0, 0.0, 1.0)))
        assert value.color.uint32[0] == 0x3F800000

    def test_repr_names_the_members_set(self):
        assert repr(vk.VkExtent2D(3, 4)) == 'VkExtent2D(width=3, height=4)'

    def test_handles_print_their_type(self):
        assert repr(vk.VkBuffer(255)) == 'VkBuffer(0xff)'
        assert vk.VkBuffer(255) == 255 and not vk.VkBuffer(0)
        assert vk.VkDevice.dispatchable and not vk.VkBuffer.dispatchable

    def test_aliases_are_the_same_class(self):
        assert vk.VkPhysicalDeviceProperties2KHR is vk.VkPhysicalDeviceProperties2

    def test_every_structure_can_be_made(self):
        for name in tables.data()['structs']:
            made = getattr(vk, name)()
            assert ctypes.sizeof(made) > 0, name
