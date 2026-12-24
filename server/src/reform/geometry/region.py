"""Vùng phẳng có lỗ, và phép đưa vùng từ ảnh sang hệ mô hình."""

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class Region:
    """Một vòng ngoài và các lỗ. Mỗi vòng là (n, 2), không lặp lại điểm đầu.

    Đảo nằm trong lỗ là một Region riêng.
    """

    outer: NDArray[np.float64]
    holes: tuple[NDArray[np.float64], ...] = ()


def model_from_image_region(
    region_px: Region, mm_per_px: float, origin_px: tuple[float, float]
) -> Region:
    """Pixel (u phải, v xuống, tâm pixel là số nguyên) sang mm (X phải, Y lên)."""
    scale = np.array([mm_per_px, -mm_per_px])
    origin = np.array(origin_px)
    return Region(
        outer=(region_px.outer - origin) * scale,
        holes=tuple((hole - origin) * scale for hole in region_px.holes),
    )
