from dataclasses import dataclass
from enum import IntEnum

import numpy as np
from numpy.typing import NDArray


class FaceGroup(IntEnum):
    """Phần bề mặt có nguồn màu riêng."""

    FRONT = 0
    BACK = 1
    SIDE = 2


@dataclass(frozen=True, slots=True)
class Mesh:
    """Lưới tam giác. Đỉnh đi ngược chiều kim đồng hồ khi nhìn từ ngoài vào."""

    positions_mm: NDArray[np.float64]  # (n, 3)
    triangles: NDArray[np.uint32]  # (m, 3)
    groups: NDArray[np.uint8]  # (m,), giá trị FaceGroup
    uv: NDArray[np.float64] | None = None  # (n, 2), gốc trên trái như glTF
