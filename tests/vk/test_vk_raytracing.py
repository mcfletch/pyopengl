"""Ray tracing end to end: acceleration structures, a pipeline, a shader binding table, an image."""

import pytest
from vkharness import IMPLEMENTATIONS, Api, require_device
from vkrt import SIZE, ray_tracing_device, scene, trace_pixels


@pytest.fixture(params=IMPLEMENTATIONS)
def api(request):
    require_device()
    return Api(request.param)


@pytest.fixture
def device(api):
    made = ray_tracing_device(api)
    yield made
    made.close()


def test_trace_a_triangle(device, api):
    pixels = trace_pixels(device, scene(device))

    def pixel(x, y):
        return tuple(pixels[(y * SIZE + x) * 4:(y * SIZE + x) * 4 + 4])

    green, blue = (0, 255, 0, 255), (0, 0, 255, 255)
    assert pixel(3, 3) == green
    assert pixel(SIZE - 4, SIZE - 4) == blue
    assert pixel(SIZE // 4, SIZE // 4) == green
    hits = sum(pixels[offset + 1] == 255 for offset in range(0, len(pixels), 4))
    assert abs(hits - SIZE * SIZE // 2) < SIZE
