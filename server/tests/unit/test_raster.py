import numpy as np
import pytest
from numpy.typing import NDArray

from reform.render.camera import fit_camera
from reform.render.raster import NO_TRIANGLE, _covered_pixels, visible_triangles


def _screen_square(low: float, high: float, nearness: float) -> NDArray[np.float64]:
    a, b, c, d = [low, low], [high, low], [high, high], [low, high]
    flat = np.array([[a, b, c], [a, c, d]])
    return np.concatenate([flat, np.full((2, 3, 1), nearness)], axis=2)


@pytest.mark.parametrize("near_first", [True, False])
def test_nearer_surface_wins_whatever_the_draw_order(near_first: bool) -> None:
    near, far = _screen_square(4, 12, 5.0), _screen_square(0, 16, 1.0)
    ids = visible_triangles(np.concatenate([near, far] if near_first else [far, near]), 16)
    is_near = (ids < 2) == near_first
    assert is_near[4:12, 4:12].all()
    assert is_near.sum() == 64


def test_crossing_surfaces_swap_where_they_meet() -> None:
    flat = _screen_square(0, 16, 0.0)
    tilted = _screen_square(0, 16, 0.0)
    tilted[..., 2] = tilted[..., 0] - 8  # gần hơn ở nửa phải
    ids = visible_triangles(np.concatenate([flat, tilted]), 16)
    assert (ids[:, :8] < 2).all()
    assert (ids[:, 8:] >= 2).all()


def test_shared_edges_cover_every_pixel_exactly_once() -> None:
    rng = np.random.default_rng(7)
    rim = np.array([[0, 0], [32, 0], [32, 32], [0, 32]], dtype=float)
    # Tâm quạt cả ở vị trí bất kỳ lẫn đúng tâm pixel, nơi cạnh chung dễ bị đếm hai lần.
    for hub in [*rng.uniform(1, 31, (50, 2)), np.array([16.5, 16.5]), np.array([8.0, 8.5])]:
        fan = np.array([[hub, rim[i], rim[(i + 1) % 4]] for i in range(4)])
        corners = np.concatenate([fan, np.zeros((4, 3, 1))], axis=2)
        _, x, y = _covered_pixels(corners, 32)
        assert np.bincount(y * 32 + x, minlength=32 * 32).tolist() == [1] * (32 * 32)


def test_geometry_outside_the_frame_is_clipped() -> None:
    ids = visible_triangles(_screen_square(-100, 8, 0.0), 16)
    assert (ids != NO_TRIANGLE).sum() == 64


def test_camera_axes_follow_the_viewer() -> None:
    points = np.array([[-1.0, -1.0, -1.0], [1.0, 1.0, 1.0]])
    probe = np.array([[1.0, 0.0, 0.0]])
    front = fit_camera(points, (0, 0, 1), (0, 1, 0), 100).screen_from_model(probe)
    back = fit_camera(points, (0, 0, -1), (0, 1, 0), 100).screen_from_model(probe)
    assert front[0, 0] > 50 > back[0, 0]
    with pytest.raises(ValueError, match="parallel"):
        fit_camera(points, (0, 1, 0), (0, 1, 0), 100)
