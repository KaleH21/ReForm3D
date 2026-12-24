"""Rasterizer tam giác có z-buffer, vector hóa toàn bộ bằng NumPy.

Mỗi tam giác được cắt thành các đoạn ngang theo hàng pixel, nên số phép tính tỷ lệ với
số pixel thật sự được phủ, không theo hộp bao của tam giác dài và mảnh.
"""

from collections.abc import Mapping
from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from reform.geometry.mesh import FaceGroup, Mesh
from reform.render.camera import OrthographicCamera

NO_TRIANGLE = -1


@dataclass(frozen=True, slots=True)
class Material:
    rgb: tuple[int, int, int]
    texture: NDArray[np.uint8] | None = None  # (h, w, 3), thay cho rgb khi mesh có UV


@dataclass(frozen=True, slots=True)
class Frame:
    rgb: NDArray[np.uint8]  # (h, w, 3)
    triangle_ids: NDArray[np.int64]  # (h, w), NO_TRIANGLE ở nền


def render(
    mesh: Mesh,
    materials: Mapping[FaceGroup, Material],
    camera: OrthographicCamera,
    background: tuple[int, int, int] = (233, 239, 241),
    *,
    lit: bool = True,
) -> Frame:
    """`lit=False` giữ nguyên màu gốc để so với ảnh."""
    corners = camera.screen_from_model(mesh.positions_mm)[mesh.triangles]
    ids = visible_triangles(corners, camera.size_px)
    rgb = np.empty((*ids.shape, 3), dtype=np.float64)
    rgb[:] = background

    for group in np.unique(mesh.groups):
        material = materials[FaceGroup(group)]
        rows, columns = np.nonzero((ids != NO_TRIANGLE) & (mesh.groups[ids] == group))
        hit = ids[rows, columns]
        if material.texture is None or mesh.uv is None:
            color = np.broadcast_to(np.array(material.rgb, dtype=np.float64), (len(hit), 3))
        else:
            weights = _barycentric(corners[hit, :, :2], columns + 0.5, rows + 0.5)
            uv = np.einsum("ij,ijk->ik", weights, mesh.uv[mesh.triangles[hit]])
            color = _sample_bilinear(material.texture, uv)
        if lit:
            color = color * _facing_shade(mesh, camera)[hit, np.newaxis]
        rgb[rows, columns] = color
    return Frame(np.rint(rgb).astype(np.uint8), ids)


def visible_triangles(corners: NDArray[np.float64], size_px: int) -> NDArray[np.int64]:
    """Chỉ số tam giác gần mắt nhất tại tâm mỗi pixel, từ đỉnh màn hình (m, 3, 3)."""
    triangle, pixel_x, pixel_y = _covered_pixels(corners, size_px)
    a = corners[triangle, 0]
    slope_x, slope_y = _nearness_slopes(corners)
    nearness = (
        a[:, 2]
        + slope_x[triangle] * (pixel_x + 0.5 - a[:, 0])
        + slope_y[triangle] * (pixel_y + 0.5 - a[:, 1])
    )
    # Tam giác gần như nằm dọc tia nhìn có độ dốc rất lớn; không cho sai số vượt khỏi đỉnh.
    nearness = np.clip(
        nearness, corners[..., 2].min(axis=1)[triangle], corners[..., 2].max(axis=1)[triangle]
    )

    pixel = pixel_y * size_px + pixel_x
    nearest = np.full(size_px * size_px, -np.inf)
    np.maximum.at(nearest, pixel, nearness)
    wins = nearness == nearest[pixel]
    ids = np.full(size_px * size_px, NO_TRIANGLE, dtype=np.int64)
    ids[pixel[wins]] = triangle[wins]
    return ids.reshape(size_px, size_px)


def _covered_pixels(
    corners: NDArray[np.float64], size_px: int
) -> tuple[NDArray[np.int64], NDArray[np.int64], NDArray[np.int64]]:
    """Mọi cặp (tam giác, pixel) mà tâm pixel nằm trong tam giác.

    Biên nửa mở: tâm nằm đúng trên cạnh chung chỉ thuộc một trong hai tam giác.
    """
    y = corners[..., 1]
    first_row = _first_center_at_or_after(y.min(axis=1), size_px)
    end_row = _first_center_at_or_after(y.max(axis=1), size_px)
    triangle, row = _expand_ranges(first_row, end_row)
    center_y = row + 0.5

    left = np.full(len(triangle), np.inf)
    right = np.full(len(triangle), -np.inf)
    for i in range(3):
        start, end = corners[triangle, i, :2], corners[triangle, (i + 1) % 3, :2]
        # Luôn tính từ đầu có y nhỏ hơn để hai tam giác chung cạnh ra cùng một số.
        flip = (start[:, 1] > end[:, 1])[:, np.newaxis]
        low, high = np.where(flip, end, start), np.where(flip, start, end)
        crosses = (low[:, 1] <= center_y) & (center_y < high[:, 1])
        rise = np.where(crosses, high[:, 1] - low[:, 1], 1.0)
        x = low[:, 0] + (center_y - low[:, 1]) / rise * (high[:, 0] - low[:, 0])
        left = np.where(crosses, np.minimum(left, x), left)
        right = np.where(crosses, np.maximum(right, x), right)

    span, column = _expand_ranges(
        _first_center_at_or_after(left, size_px), _first_center_at_or_after(right, size_px)
    )
    return triangle[span], column, row[span]


def _first_center_at_or_after(edge: NDArray[np.float64], size_px: int) -> NDArray[np.int64]:
    return np.clip(np.ceil(edge - 0.5), 0, size_px).astype(np.int64)


def _expand_ranges(
    start: NDArray[np.int64], end: NDArray[np.int64]
) -> tuple[NDArray[np.int64], NDArray[np.int64]]:
    """Trải các khoảng [start, end) thành cặp (chỉ số khoảng, giá trị)."""
    lengths = np.maximum(end - start, 0)
    owner = np.repeat(np.arange(len(start)), lengths)
    offset = np.arange(len(owner)) - np.repeat(np.cumsum(lengths) - lengths, lengths)
    return owner, start[owner] + offset


def _nearness_slopes(
    corners: NDArray[np.float64],
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Độ gần mắt thay đổi bao nhiêu khi đi một pixel theo x và theo y."""
    ab, ac = corners[:, 1] - corners[:, 0], corners[:, 2] - corners[:, 0]
    area = ab[:, 0] * ac[:, 1] - ab[:, 1] * ac[:, 0]
    area = np.where(area == 0, np.inf, area)  # nhìn đúng cạnh: không phủ pixel nào
    return (
        (ab[:, 2] * ac[:, 1] - ab[:, 1] * ac[:, 2]) / area,
        (ab[:, 0] * ac[:, 2] - ab[:, 2] * ac[:, 0]) / area,
    )


def _barycentric(
    triangles: NDArray[np.float64], x: NDArray[np.float64], y: NDArray[np.float64]
) -> NDArray[np.float64]:
    a, b, c = triangles[:, 0], triangles[:, 1], triangles[:, 2]
    area = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    toward_b = ((x - a[:, 0]) * (c[:, 1] - a[:, 1]) - (y - a[:, 1]) * (c[:, 0] - a[:, 0])) / area
    toward_c = ((b[:, 0] - a[:, 0]) * (y - a[:, 1]) - (b[:, 1] - a[:, 1]) * (x - a[:, 0])) / area
    return np.column_stack([1 - toward_b - toward_c, toward_b, toward_c])


def _sample_bilinear(texture: NDArray[np.uint8], uv: NDArray[np.float64]) -> NDArray[np.float64]:
    height, width = texture.shape[:2]
    limit = np.array([width - 1, height - 1])
    position = np.clip(uv * (width, height) - 0.5, 0, limit)
    low = position.astype(np.int64)
    high = np.minimum(low + 1, limit)
    fx, fy = (position - low).T[:, :, np.newaxis]
    top = texture[low[:, 1], low[:, 0]] * (1 - fx) + texture[low[:, 1], high[:, 0]] * fx
    bottom = texture[high[:, 1], low[:, 0]] * (1 - fx) + texture[high[:, 1], high[:, 0]] * fx
    sampled: NDArray[np.float64] = top * (1 - fy) + bottom * fy
    return sampled


def _facing_shade(mesh: Mesh, camera: OrthographicCamera) -> NDArray[np.float64]:
    """Đèn đặt tại mắt: mặt nhìn thẳng sáng nhất, mặt nghiêng tối dần."""
    a, b, c = (mesh.positions_mm[mesh.triangles[:, i]] for i in range(3))
    normals = np.cross(b - a, c - a)
    lengths = np.linalg.norm(normals, axis=1)
    facing = np.abs(normals @ camera.axes[2]) / np.where(lengths == 0, 1.0, lengths)
    shade: NDArray[np.float64] = 0.4 + 0.6 * facing
    return shade
