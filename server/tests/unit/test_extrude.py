import numpy as np
import pytest
from numpy.typing import NDArray

from reform.contracts.errors import ReformError
from reform.geometry.extrude import extrude_regions
from reform.geometry.mesh import Mesh
from reform.geometry.region import Region


def _square(size: float, center: tuple[float, float] = (0.0, 0.0)) -> NDArray[np.float64]:
    corners = np.array([[-0.5, -0.5], [0.5, -0.5], [0.5, 0.5], [-0.5, 0.5]])
    square: NDArray[np.float64] = corners * size + center
    return square


def signed_volume_mm3(mesh: Mesh) -> float:
    a, b, c = (mesh.positions_mm[mesh.triangles[:, i]] for i in range(3))
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6)


def assert_closed(mesh: Mesh) -> None:
    """Mỗi cạnh có hướng xuất hiện đúng một lần và có đúng một cạnh ngược chiều."""
    edges = np.concatenate([mesh.triangles[:, [i, (i + 1) % 3]] for i in range(3)])
    directed = {(int(a), int(b)) for a, b in edges}
    assert len(directed) == len(edges)
    assert {(b, a) for a, b in directed} == directed


def euler_characteristic(mesh: Mesh) -> int:
    used = np.unique(mesh.triangles).size
    return int(used - len(mesh.triangles) * 3 // 2 + len(mesh.triangles))


def test_square_with_hole_is_a_closed_solid_facing_outwards() -> None:
    mesh = extrude_regions([Region(_square(10), (_square(4, (1, 0)),))], 2.0)
    assert_closed(mesh)
    assert signed_volume_mm3(mesh) == pytest.approx((100 - 16) * 2)
    assert euler_characteristic(mesh) == 0  # một lỗ xuyên
    assert mesh.positions_mm[:, 2].max() == 0.0
    assert mesh.positions_mm[:, 2].min() == -2.0


@pytest.mark.parametrize("reverse_outer", [False, True])
@pytest.mark.parametrize("reverse_hole", [False, True])
def test_input_winding_does_not_matter(reverse_outer: bool, reverse_hole: bool) -> None:
    outer, hole = _square(10), _square(4)
    region = Region(
        outer[::-1] if reverse_outer else outer, (hole[::-1] if reverse_hole else hole,)
    )
    assert signed_volume_mm3(extrude_regions([region], 1.0)) == pytest.approx(84)


def test_aligned_holes_leave_no_gap() -> None:
    holes = tuple(_square(1, (2.54 * i, 2.54 * j)) for i in range(8) for j in range(2))
    mesh = extrude_regions([Region(_square(30, (9, 1)), holes)], 1.6)
    assert_closed(mesh)
    assert signed_volume_mm3(mesh) == pytest.approx((900 - 16) * 1.6)
    assert euler_characteristic(mesh) == 2 - 2 * 16


def test_repeated_and_collinear_points_leave_no_gap() -> None:
    outer = np.array([[0, 0], [5, 0], [10, 0], [10, 0], [10, 10], [0, 10], [0, 5]], dtype=float)
    mesh = extrude_regions([Region(outer)], 1.0)
    assert_closed(mesh)
    assert len(mesh.triangles) == 12  # hình hộp, không có tam giác thừa
    assert signed_volume_mm3(mesh) == pytest.approx(100)


def test_island_inside_a_hole_stays_a_separate_solid() -> None:
    mesh = extrude_regions([Region(_square(10), (_square(6),)), Region(_square(2))], 1.0)
    assert_closed(mesh)
    assert signed_volume_mm3(mesh) == pytest.approx(100 - 36 + 4)
    assert euler_characteristic(mesh) == 0 + 2


@pytest.mark.parametrize("thickness", [0.0, -1.0, float("nan"), float("inf")])
def test_unusable_thickness_is_rejected(thickness: float) -> None:
    with pytest.raises(ReformError) as error:
        extrude_regions([Region(_square(10))], thickness)
    assert error.value.code == "THICKNESS_NOT_POSITIVE"
    assert error.value.field == "recipe.thicknessMm"


@pytest.mark.parametrize(
    "regions",
    [
        [Region(np.array([[0.0, 0.0], [10.0, 10.0], [10.0, 0.0], [0.0, 10.0]]))],
        [Region(_square(10), (_square(4, (5, 0)),))],
        [Region(_square(10)), Region(_square(10, (5, 0)))],
    ],
    ids=["bow tie", "hole crossing the rim", "overlapping regions"],
)
def test_crossing_outlines_are_rejected(regions: list[Region]) -> None:
    with pytest.raises(ReformError) as error:
        extrude_regions(regions, 1.0)
    assert error.value.code == "CONTOUR_SELF_INTERSECTS"
