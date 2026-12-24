from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class OrthographicCamera:
    """Camera chiếu trực giao. Ảnh vuông, x sang phải, y xuống, tâm pixel ở nửa số nguyên."""

    axes: NDArray[np.float64]  # (3, 3): hàng là phải, lên, hướng về mắt
    center_mm: NDArray[np.float64]  # (3,)
    px_per_mm: float
    size_px: int

    def screen_from_model(self, points_mm: NDArray[np.float64]) -> NDArray[np.float64]:
        """Trả (n, 3): x, y theo pixel và độ gần mắt theo mm (lớn hơn là gần hơn)."""
        view = (points_mm - self.center_mm) @ self.axes.T
        half = self.size_px / 2
        return np.column_stack(
            [half + view[:, 0] * self.px_per_mm, half - view[:, 1] * self.px_per_mm, view[:, 2]]
        )


def fit_camera(
    points_mm: NDArray[np.float64],
    toward_eye: tuple[float, float, float],
    up: tuple[float, float, float],
    size_px: int,
) -> OrthographicCamera:
    """Đặt vật vào giữa khung. Tỷ lệ tính theo hình cầu bao nên không đổi khi xoay."""
    eye = np.array(toward_eye) / np.linalg.norm(toward_eye)
    right = np.cross(up, eye)
    length = np.linalg.norm(right)
    if length < 1e-9:
        raise ValueError("up must not be parallel to the viewing direction")
    right = right / length

    center = (points_mm.min(axis=0) + points_mm.max(axis=0)) / 2
    radius_mm = float(np.linalg.norm(points_mm - center, axis=1).max())
    return OrthographicCamera(
        axes=np.stack([right, np.cross(eye, right), eye]),
        center_mm=center,
        px_per_mm=0.45 * size_px / radius_mm,  # chừa lề 5% mỗi bên
        size_px=size_px,
    )
