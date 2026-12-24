from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class Mesh:
    """Lưới tam giác. Đỉnh đi ngược chiều kim đồng hồ khi nhìn từ ngoài vào."""

    positions_mm: NDArray[np.float64]  # (n, 3)
    triangles: NDArray[np.uint32]  # (m, 3)
