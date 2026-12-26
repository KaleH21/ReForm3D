"""Đùn vùng phẳng thành khối kín."""

import math
from collections.abc import Sequence

import numpy as np
from numpy.typing import NDArray
from shapely import (
    MultiPolygon,
    Polygon,
    constrained_delaunay_triangles,
    get_coordinates,
    get_parts,
)
from shapely.validation import explain_validity

from reform.contracts.errors import ReformError
from reform.geometry.mesh import FaceGroup, Mesh
from reform.geometry.region import Region


def extrude_regions(
    regions: Sequence[Region], thickness_mm: float, *, unwrap_sides: bool = False
) -> Mesh:
    """Đùn theo -Z; mặt trước nằm ở z = 0. Giữ mọi lỗ và mọi vùng rời."""
    if not (math.isfinite(thickness_mm) and thickness_mm > 0):
        raise ReformError("THICKNESS_NOT_POSITIVE", field="recipe.thicknessMm")
    if not regions:
        raise ReformError("NO_REGION_FOUND", field="recipe.outline")
    _reject_crossing_outlines(regions)

    positions: list[NDArray[np.float64]] = []
    triangles: list[NDArray[np.uint32]] = []
    groups: list[NDArray[np.uint8]] = []
    vertex_count = 0
    uvs: list[NDArray[np.float64]] = []
    for region in regions:
        solid = _extrude_region(region, thickness_mm, unwrap_sides)
        if solid.uv is not None:
            uvs.append(solid.uv)
        positions.append(solid.positions_mm)
        triangles.append(solid.triangles + np.uint32(vertex_count))
        groups.append(solid.groups)
        vertex_count += len(solid.positions_mm)
    return Mesh(
        np.concatenate(positions),
        np.concatenate(triangles),
        np.concatenate(groups),
        np.concatenate(uvs) if uvs else None,
    )


def _reject_crossing_outlines(regions: Sequence[Region]) -> None:
    shape = MultiPolygon([Polygon(region.outer, region.holes) for region in regions])
    if not shape.is_valid:
        raise ReformError(
            "CONTOUR_SELF_INTERSECTS",
            field="recipe.outline",
            details={"reason": explain_validity(shape)},
        )


def _extrude_region(region: Region, thickness_mm: float, unwrap_sides: bool) -> Mesh:
    rings = [_clean_ring(region.outer, counter_clockwise=True)]
    rings += [_clean_ring(hole, counter_clockwise=False) for hole in region.holes]
    ring_ends = np.cumsum([len(ring) for ring in rings])
    outline = np.concatenate(rings)
    count = len(outline)

    front = _triangulate(rings)
    back = front[:, ::-1] + count

    # Vòng ngoài ngược chiều, lỗ cùng chiều kim đồng hồ: vật liệu luôn ở bên trái cạnh.
    start = np.arange(count)
    end = start + 1
    end[ring_ends - 1] = np.concatenate([[0], ring_ends[:-1]])
    walls = np.concatenate(
        [
            np.column_stack([start, start + count, end + count]),
            np.column_stack([start, end + count, end]),
        ]
    )

    mesh = Mesh(
        positions_mm=np.concatenate(
            [
                np.column_stack([outline, np.zeros(count)]),
                np.column_stack([outline, np.full(count, -thickness_mm)]),
            ]
        ),
        triangles=np.concatenate([front, back, walls]).astype(np.uint32),
        groups=np.repeat(
            np.array([FaceGroup.FRONT, FaceGroup.BACK, FaceGroup.SIDE], dtype=np.uint8),
            [len(front), len(back), len(walls)],
        ),
    )
    if not unwrap_sides:
        return mesh
    # Tách hai nắp khỏi dải cạnh. Mỗi vòng có một đường nối tại U=0 và U=1.
    strips = []
    for ring in rings:
        closed = np.concatenate([ring, ring[:1]])
        distance = np.r_[0.0, np.cumsum(np.linalg.norm(np.diff(closed, axis=0), axis=1))]
        strips.append(distance / distance[-1])
    u = np.concatenate(strips)
    offsets = np.repeat(np.arange(len(rings)), [len(ring) for ring in rings])
    i = start + offsets + 2 * count
    j = i + len(u)
    mesh.triangles[-2 * count : -count] = np.column_stack([i, j, j + 1])
    mesh.triangles[-count:] = np.column_stack([i, j + 1, i + 1])
    closed_ids = np.insert(start, ring_ends, np.r_[0, ring_ends[:-1]])
    positions = np.concatenate(
        [mesh.positions_mm, mesh.positions_mm[closed_ids], mesh.positions_mm[closed_ids + count]]
    )
    uv = np.concatenate(
        [
            np.zeros((2 * count, 2)),
            np.column_stack([u, np.zeros_like(u)]),
            np.column_stack([u, np.ones_like(u)]),
        ]
    )
    return Mesh(positions, mesh.triangles, mesh.groups, uv)


def _clean_ring(ring: NDArray[np.float64], *, counter_clockwise: bool) -> NDArray[np.float64]:
    """Bỏ điểm trùng và điểm thẳng hàng vì chúng sinh tam giác suy biến, rồi đặt chiều đi."""
    ring = ring[np.any(ring != np.roll(ring, 1, axis=0), axis=1)]
    incoming = ring - np.roll(ring, 1, axis=0)
    outgoing = np.roll(ring, -1, axis=0) - ring
    turn = incoming[:, 0] * outgoing[:, 1] - incoming[:, 1] * outgoing[:, 0]
    lengths = np.linalg.norm(incoming, axis=1) * np.linalg.norm(outgoing, axis=1)
    ring = ring[np.abs(turn) > 1e-12 * lengths]
    return ring if (_signed_area(ring) > 0) == counter_clockwise else ring[::-1]


def _signed_area(ring: NDArray[np.float64]) -> float:
    following = np.roll(ring, -1, axis=0)
    return float(np.sum(ring[:, 0] * following[:, 1] - ring[:, 1] * following[:, 0]) / 2)


def _triangulate(rings: Sequence[NDArray[np.float64]]) -> NDArray[np.int64]:
    """Tam giác (m, 3) ngược chiều kim đồng hồ, chỉ số theo thứ tự nối các vòng.

    Dùng Delaunay có ràng buộc vì earcut bỏ sót đỉnh khi các lỗ thẳng hàng, làm khối hở.
    """
    outline = np.concatenate(rings)
    parts = get_parts(constrained_delaunay_triangles(Polygon(rings[0], rings[1:])))
    corners = get_coordinates(parts).reshape(-1, 4, 2)[:, :3]  # điểm thứ tư lặp lại điểm đầu
    index_of = {(x, y): index for index, (x, y) in enumerate(outline.tolist())}
    faces = np.array([index_of[x, y] for x, y in corners.reshape(-1, 2).tolist()]).reshape(-1, 3)

    a, b, c = (corners[:, i] for i in range(3))
    turn = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    faces[turn < 0] = faces[turn < 0][:, ::-1]
    return faces
