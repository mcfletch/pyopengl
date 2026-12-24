"""Generating the EGL bindings from the EGL registry.

EGL is published as its own Khronos repository, and nothing here was reading
it, so the shipped tree carried whatever it had accumulated: 116 of the 158
commands the registry declares.  The 41 that were missing were not missing
for a reason -- they were missing because nothing was looking.

These describe what the generator has to produce for them: the declaration a
raw module states, the friendly module that takes it, and the handful of types
the registry names that ``EGL/_types.py`` did not define.
"""

import os

import paths
import pytest

from cdispatch import eglgen, modules

PACKAGE = paths.PACKAGE
EGL_XML = os.path.join(paths.ROOT, 'src', 'eglapi', 'api', 'egl.xml')

pytestmark = pytest.mark.skipif(
    not os.path.exists(EGL_XML),
    reason='no EGL registry checked out; run python src/fetch_registries.py',
)


SMALL_REGISTRY = """<registry>
  <enums>
    <enum value="1" name="EGL_HELD_EXT"/>
    <enum value="2" name="EGL_NEW_EXT"/>
    <enum value="3" name="EGL_ADDED_EXT"/>
    <enum value="EGL_CAST(EGLImage,0)" name="EGL_NO_THING_EXT"/>
  </enums>
  <extensions>
    <extension name="EGL_EXT_enums_only" supported="egl">
      <require><enum name="EGL_NEW_EXT"/><enum name="EGL_NO_THING_EXT"/></require>
    </extension>
    <extension name="EGL_KHR_null_only" supported="egl">
      <require><enum name="EGL_NO_THING_EXT"/></require>
    </extension>
    <extension name="EGL_EXT_shares" supported="egl">
      <require><enum name="EGL_HELD_EXT"/></require>
    </extension>
    <extension name="EGL_EXT_partial" supported="egl">
      <require><enum name="EGL_HELD_EXT"/><enum name="EGL_ADDED_EXT"/></require>
    </extension>
  </extensions>
</registry>
"""


@pytest.fixture(scope='module')
def registry():
    return eglgen.read(EGL_XML)


class TestReadingTheRegistry:
    def test_it_finds_every_command(self, registry):
        assert len(registry.commands) == 158

    def test_a_command_carries_its_signature(self, registry):
        command = registry.commands['eglCreateSyncKHR']
        assert command.result == 'EGLSyncKHR'
        assert command.argument_names == ('dpy', 'type', 'attrib_list')

    def test_a_command_knows_which_extension_declares_it(self, registry):
        assert registry.owner['eglBindWaylandDisplayWL'] == 'EGL_WL_bind_wayland_display'

    def test_an_extension_carries_its_constants(self, registry):
        constants = registry.constants['EGL_WL_bind_wayland_display']
        assert 'EGL_WAYLAND_BUFFER_WL' in constants


class TestHandleSentinels:
    """``EGL_CAST(EGLImage,0)`` is a null handle, and has to compare as one."""

    def test_the_registry_reading_keeps_the_type(self, registry):
        assert registry.sentinels['EGL_NO_IMAGE'] == 'EGLImage'

    def test_an_integer_cast_is_a_constant(self, registry):
        assert 'EGL_NO_FILE_DESCRIPTOR_KHR' not in registry.sentinels

    def test_each_one_is_a_null_handle_of_its_type(self, registry):
        from OpenGL.raw.EGL import _types

        for name, kind in registry.sentinels.items():
            assert getattr(_types, name) == getattr(_types, kind)(), name


class TestAModuleWithASourceFile:
    def test_what_it_lacks_is_added_to_the_file(self, tmp_path):
        registry_path = tmp_path / 'egl.xml'
        registry_path.write_text(SMALL_REGISTRY, encoding='utf-8')
        package = tmp_path / 'OpenGL'
        source = package / 'raw' / 'EGL' / 'EXT' / 'partial.py'
        source.parent.mkdir(parents=True)
        source.write_text(
            "_EXTENSION_NAME = 'EGL_EXT_partial'\n"
            "EGL_HELD_EXT=_C('EGL_HELD_EXT',1)\n",
            encoding='utf-8',
        )
        eglgen.write_missing(eglgen.read(str(registry_path)), str(package))
        module = modules.read_module(str(package), str(source))
        assert module.constants == {'EGL_HELD_EXT': 1, 'EGL_ADDED_EXT': 3}


class TestTypeMapping:
    """What each C type in the registry is written as in a declaration."""

    def test_a_scalar_is_the_typedef(self):
        assert eglgen.ctypes_for('EGLDisplay') == '_cs.EGLDisplay'

    def test_a_pointer_to_a_scalar_is_an_array(self):
        assert eglgen.ctypes_for('EGLint *') == 'arrays.GLintArray'
        assert eglgen.ctypes_for('const  EGLint *') == 'arrays.GLintArray'

    def test_a_char_pointer_is_a_string(self):
        assert eglgen.ctypes_for('const char *') == 'ctypes.c_char_p'

    def test_void_is_none(self):
        assert eglgen.ctypes_for('void') == 'None'

    def test_a_void_pointer_is_a_void_pointer(self):
        assert eglgen.ctypes_for('void *') == 'ctypes.c_void_p'

    def test_a_pointer_to_an_opaque_handle_is_an_array_of_them(self):
        """``EGLDeviceEXT *`` is an out-parameter the caller receives."""
        assert eglgen.ctypes_for('EGLDeviceEXT *') == 'arrays.GLvoidpArray'

    def test_a_foreign_struct_pointer_is_a_void_pointer(self):
        """``struct wl_display *`` belongs to Wayland; we pass it through."""
        assert eglgen.ctypes_for('struct  wl_display *') == 'ctypes.c_void_p'


class TestTheTreeCoversTheRegistry:
    """What was a measurement of the gap is now the guard against it.

    41 commands were absent when the EGL registry was first read.  They have
    been generated; what these assert from here is that the registry has not
    since declared something nobody noticed.
    """

    def test_nothing_the_registry_declares_is_missing(self, registry):
        missing = eglgen.missing_commands(registry, PACKAGE)
        assert missing == [], (
            '%d EGL commands have no binding; regenerate with '
            'python src/generate_egl.py' % (len(missing),)
        )

    def test_a_binding_that_exists_is_not_reported_missing(self, registry):
        """``eglStreamConsumerGLTextureExternalAttribsNV`` is declared with a
        ``*attrib_list``, which the annotation extractor skips -- so it is
        absent from the command records while being perfectly present as a
        binding.  What counts here is the binding.
        """
        missing = eglgen.missing_commands(registry, PACKAGE)
        assert 'eglStreamConsumerGLTextureExternalAttribsNV' not in missing

    def test_grouping_puts_a_command_under_the_extension_that_declares_it(
        self, registry
    ):
        groups = eglgen.by_extension(
            registry, ['eglBindWaylandDisplayWL', 'eglUnbindWaylandDisplayWL']
        )
        assert groups == {
            'EGL_WL_bind_wayland_display': [
                'eglBindWaylandDisplayWL',
                'eglUnbindWaylandDisplayWL',
            ]
        }

    def test_every_type_the_registry_names_is_defined(self, registry):
        """The generator reports what it cannot express rather than guessing;
        nothing should be left for it to report."""
        assert eglgen.undefined_types(registry, PACKAGE) == set()

    def test_no_constant_the_registry_requires_is_missing(self, registry):
        missing = eglgen.missing_constants(registry, PACKAGE)
        assert missing == [], (
            '%d EGL constants are not defined; regenerate with '
            'python src/generate_egl.py' % (len(missing),)
        )

    def test_every_extension_has_a_module(self, registry):
        """An extension that adds only behaviour is still asked about by name."""
        absent = [
            name
            for name in registry.requires
            if not os.path.exists(eglgen._friendly_path(PACKAGE, name))
        ]
        assert absent == []

    def test_a_command_the_tree_lacks_would_be_reported(self, registry):
        """The guard has to be able to fail, so check it against a tree that
        genuinely lacks something."""
        import tempfile

        with tempfile.TemporaryDirectory() as empty:
            os.makedirs(os.path.join(empty, 'raw', 'EGL'))
            assert len(eglgen.missing_commands(registry, empty)) == 158


class TestEmission:
    def test_a_module_declares_its_commands(self, registry):
        module = eglgen.declare(
            registry, 'EGL_WL_bind_wayland_display', ['eglBindWaylandDisplayWL']
        )
        assert module.name == 'OpenGL.raw.EGL.WL.bind_wayland_display'
        assert module.extension == 'EGL_WL_bind_wayland_display'
        (command,) = module.commands
        assert command.argument_names == ('dpy', 'display')
        assert command.types == ('_cs.EGLBoolean', '_cs.EGLDisplay', 'ctypes.c_void_p')

    def test_a_module_declares_its_constants(self, registry):
        module = eglgen.declare(
            registry,
            'EGL_WL_bind_wayland_display',
            constants=['EGL_WAYLAND_BUFFER_WL'],
        )
        assert module.constants == {'EGL_WAYLAND_BUFFER_WL': 0x31D5}

    def test_a_friendly_module_takes_the_definitions(self, registry):
        text = eglgen.emit_friendly(registry, 'EGL_WL_bind_wayland_display')
        assert 'from OpenGL._declarations import define as _define' in text
        assert (
            "_EXTENSION_NAME = _define(globals(), "
            "'OpenGL.raw.EGL.WL.bind_wayland_display')" in text
        )
        assert 'def eglInitBindWaylandDisplayWL():' in text

    def test_the_module_path_follows_the_extension_name(self, registry):
        assert eglgen.module_path('EGL_WL_bind_wayland_display') == (
            'WL', 'bind_wayland_display'
        )
        assert eglgen.module_path('EGL_ANDROID_get_frame_timestamps') == (
            'ANDROID', 'get_frame_timestamps'
        )

    def test_a_name_starting_with_a_digit_keeps_the_prefix(self):
        assert eglgen.module_path('EGL_NV_3dvision_surface') == (
            'NV', 'EGL_3dvision_surface'
        )

    def test_a_core_version_is_named_as_the_tree_names_it(self):
        assert eglgen.module_path('EGL_VERSION_1_5') == ('VERSION', 'EGL_1_5')


@pytest.fixture(scope='module')
def tree(tmp_path_factory):
    """A small registry and a tree holding part of it, after one run."""
    registry_path = tmp_path_factory.mktemp('registry') / 'egl.xml'
    registry_path.write_text(SMALL_REGISTRY, encoding='utf-8')
    package = str(tmp_path_factory.mktemp('tree') / 'OpenGL')
    modules.write_declarations(
        package,
        [
            modules.RawModule(
                name='OpenGL.raw.EGL.EXT.partial',
                extension='EGL_EXT_partial',
                constants={'EGL_HELD_EXT': 1},
            )
        ],
    )
    small = eglgen.read(str(registry_path))
    eglgen.write_missing(small, package)
    return small, package


class TestWriting:
    """What a run adds to a tree that lacks it."""

    def declared(self, tree, name):
        _registry, package = tree
        found = {m.name: m for m in modules.read_modules(package, ['EGL'])}
        return found['OpenGL.raw.EGL.' + name]

    def test_an_extension_of_constants_alone_is_declared(self, tree):
        module = self.declared(tree, 'EXT.enums_only')
        assert module.extension == 'EGL_EXT_enums_only'
        assert module.constants == {'EGL_NEW_EXT': 2}
        assert module.reexports == ['OpenGL.raw.EGL._types']

    def test_a_handle_sentinel_is_left_to_the_types_module(self, tree):
        small, package = tree
        assert eglgen.undefined_sentinels(small, package) == ['EGL_NO_THING_EXT']

    def test_an_extension_of_a_null_handle_alone_gets_a_module(self, tree):
        _small, package = tree
        assert self.declared(tree, 'KHR.null_only').constants == {}
        assert os.path.exists(os.path.join(package, 'EGL', 'KHR', 'null_only.py'))

    def test_a_new_module_declares_what_another_also_defines(self, tree):
        assert self.declared(tree, 'EXT.shares').constants == {'EGL_HELD_EXT': 1}

    def test_it_gets_a_friendly_module(self, tree):
        _registry, package = tree
        assert os.path.exists(os.path.join(package, 'EGL', 'EXT', 'enums_only.py'))
        assert os.path.exists(os.path.join(package, 'raw', 'EGL', 'EXT', '__init__.py'))

    def test_a_declared_extension_gains_what_it_lacks(self, tree):
        module = self.declared(tree, 'EXT.partial')
        assert module.constants == {'EGL_HELD_EXT': 1, 'EGL_ADDED_EXT': 3}

    def test_no_raw_source_file_is_written(self, tree):
        _registry, package = tree
        assert not os.path.exists(
            os.path.join(package, 'raw', 'EGL', 'EXT', 'enums_only.py')
        )

    def test_a_second_run_writes_nothing(self, tree):
        registry, package = tree
        assert eglgen.write_missing(registry, package) == []
