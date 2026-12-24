import numpy as np
import pytest
from numpy.typing import NDArray

from reform.geometry.axes import (
    gltf_from_model_directions,
    gltf_from_model_points,
    gltf_from_model_transform,
    model_from_gltf_points,
)

# Ba điểm bất đối xứng không thẳng hàng trên mặt XY và một điểm ngoài mặt phẳng.
POINTS_MM = np.array([[10.0, 0.0, 0.0], [0.0, 20.0, 0.0], [-5.0, -7.0, 0.0], [10.0, 20.0, 3.0]])


def _transform(
    translation_mm: tuple[float, float, float], angle_rad: float, scale: float
) -> NDArray[np.float64]:
    """Xoay quanh một trục lệch, co giãn đều rồi dịch."""
    axis = np.array([1.0, 2.0, 3.0]) / np.sqrt(14.0)
    x, y, z = axis
    cross = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    rotation = np.eye(3) + np.sin(angle_rad) * cross + (1 - np.cos(angle_rad)) * cross @ cross
    matrix = np.eye(4)
    matrix[:3, :3] = rotation * scale
    matrix[:3, 3] = translation_mm
    return matrix


def _apply(matrix: NDArray[np.float64], points: NDArray[np.float64]) -> NDArray[np.float64]:
    return points @ matrix[:3, :3].T + matrix[:3, 3]


def test_model_point_maps_to_documented_gltf_point() -> None:
    np.testing.assert_allclose(
        gltf_from_model_points(np.array([10.0, 20.0, 3.0])), [0.010, 0.003, -0.020]
    )


def test_points_survive_a_round_trip_without_mutating_input() -> None:
    original = POINTS_MM.copy()
    back = model_from_gltf_points(gltf_from_model_points(POINTS_MM))
    np.testing.assert_allclose(back, original, atol=1e-9)
    np.testing.assert_array_equal(POINTS_MM, original)


def test_handedness_is_preserved() -> None:
    converted = gltf_from_model_points(np.eye(3) * 1000.0)
    assert np.linalg.det(converted) > 0


def test_directions_rotate_and_normalise_but_keep_no_unit_scale() -> None:
    np.testing.assert_allclose(
        gltf_from_model_directions(np.array([[0.0, 0.0, 5.0], [0.0, 2.0, 0.0]])),
        [[0.0, 1.0, 0.0], [0.0, 0.0, -1.0]],
        atol=1e-12,
    )


@pytest.mark.parametrize("bad", [0.0, np.nan, np.inf])
def test_directions_without_a_usable_length_are_rejected(bad: float) -> None:
    with pytest.raises(ValueError, match="non-zero"):
        gltf_from_model_directions(np.array([[0.0, 0.0, 1.0], [bad, 0.0, 0.0]]))


def test_parent_and_child_nodes_compose_the_same_in_both_bases() -> None:
    parent = _transform((15.0, -4.0, 8.0), 0.7, 2.0)
    child = _transform((-3.0, 11.0, 5.0), -1.9, 0.5)

    world_mm = _apply(parent, _apply(child, POINTS_MM))
    world_gltf = _apply(
        gltf_from_model_transform(parent) @ gltf_from_model_transform(child),
        gltf_from_model_points(POINTS_MM),
    )

    np.testing.assert_allclose(world_gltf, gltf_from_model_points(world_mm), atol=1e-12)
    np.testing.assert_allclose(model_from_gltf_points(world_gltf), world_mm, atol=1e-9)
