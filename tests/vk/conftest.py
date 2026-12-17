"""Fixtures every Vulkan test file uses: the implementation under test and a default device."""

from collections.abc import Iterator

import pytest
from vkharness import IMPLEMENTATIONS, Api, Device, require_device


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request: pytest.FixtureRequest) -> Api:
    """``OpenGL.vk`` through each implementation present, in turn."""
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api: Api) -> Iterator[Device]:
    """A device with the validation layer and no extensions, closed after the test."""
    made = Device(api)
    yield made
    made.close()
