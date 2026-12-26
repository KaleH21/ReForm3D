"""Vùng phẳng có lỗ, và quan hệ giữa ảnh với mặt phẳng mô hình."""

from dataclasses import dataclass, replace

import numpy as np
from numpy.typing import NDArray

from reform.geometry.mesh import FaceGroup, Mesh


@dataclass(frozen=True, slots=True)
class Region:
    """Một vòng ngoài và các lỗ. Mỗi vòng là (n, 2), không lặp lại điểm đầu.

    Đảo nằm trong lỗ là một Region riêng.
    """

    outer: NDArray[np.float64]
    holes: tuple[NDArray[np.float64], ...] = ()


@dataclass(frozen=True, slots=True)
class ImagePlacement:
    """Đặt ảnh lên mặt XY: pixel u phải, v xuống, tâm pixel là số nguyên; mm X phải, Y lên."""

    mm_per_px: float
    origin_px: tuple[float, float]

    def model_from_image(self, points_px: NDArray[np.float64]) -> NDArray[np.float64]:
        points_mm: NDArray[np.float64] = (points_px - np.array(self.origin_px)) * self._scale()
        return points_mm

    def image_from_model(self, points_mm: NDArray[np.float64]) -> NDArray[np.float64]:
        points_px: NDArray[np.float64] = points_mm / self._scale() + np.array(self.origin_px)
        return points_px

    def _scale(self) -> NDArray[np.float64]:
        return np.array([self.mm_per_px, -self.mm_per_px])


def model_from_image_region(region_px: Region, placement: ImagePlacement) -> Region:
    return Region(
        outer=placement.model_from_image(region_px.outer),
        holes=tuple(placement.model_from_image(hole) for hole in region_px.holes),
    )


def with_image_uv(mesh: Mesh, placement: ImagePlacement, image_size_px: tuple[int, int]) -> Mesh:
    """Gán UV theo vị trí của đỉnh trên ảnh (rộng, cao)."""
    points_px = placement.image_from_model(mesh.positions_mm[:, :2])
    uv = (points_px + 0.5) / np.array(image_size_px)
    if mesh.uv is not None:
        sides = mesh.triangles[mesh.groups == FaceGroup.SIDE]
        uv[sides] = mesh.uv[sides]
    return replace(mesh, uv=uv)


def with_back_uv(mesh: Mesh, bounds: tuple[int, int, int, int], size: tuple[int, int]) -> Mesh:
    """Ảnh sau chụp thẳng, cùng chiều trên. Đảo X một lần khi nhìn từ -Z."""
    assert mesh.uv is not None
    ids = np.unique(mesh.triangles[mesh.groups == FaceGroup.BACK])
    xy = mesh.positions_mm[ids, :2]
    left, top, right, bottom = bounds
    ratio = (xy.max(axis=0) - xy) / np.ptp(xy, axis=0)
    uv = mesh.uv.copy()
    uv[ids] = ((left, top) + ratio * (right - left, bottom - top)) / size
    return replace(mesh, uv=uv)
