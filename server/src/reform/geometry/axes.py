"""Đổi giữa hệ mô hình và hệ glTF (xem docs/02-CONTRACTS.md, "Hệ trục và đơn vị").

Mô hình: tay phải, Z lên, mm. glTF: tay phải, Y lên, m.
Chỉ `exchange/` được gọi phép đổi này khi ghi tệp, và chỉ một lần.
"""

import numpy as np
from numpy.typing import NDArray

MM_PER_M = 1000.0

# (x, y, z) -> (x, z, -y). Định thức +1 nên không lật tay phải.
_GLTF_FROM_MODEL_BASIS = np.array([[1.0, 0.0, 0.0], [0.0, 0.0, 1.0], [0.0, -1.0, 0.0]])


def gltf_from_model_points(points_mm: NDArray[np.float64]) -> NDArray[np.float64]:
    """Điểm (..., 3) theo mm trong hệ mô hình sang mét trong hệ glTF."""
    points_m: NDArray[np.float64] = points_mm @ _GLTF_FROM_MODEL_BASIS.T / MM_PER_M
    return points_m


def model_from_gltf_points(points_m: NDArray[np.float64]) -> NDArray[np.float64]:
    """Phép ngược của `gltf_from_model_points`."""
    points_mm: NDArray[np.float64] = points_m @ _GLTF_FROM_MODEL_BASIS * MM_PER_M
    return points_mm


def gltf_from_model_directions(directions: NDArray[np.float64]) -> NDArray[np.float64]:
    """Hướng hoặc pháp tuyến (..., 3): chỉ xoay rồi chuẩn hóa, không đổi đơn vị."""
    lengths = np.linalg.norm(directions, axis=-1, keepdims=True)
    if not np.all(np.isfinite(lengths) & (lengths > 0)):
        raise ValueError("directions must be finite and non-zero")
    unit: NDArray[np.float64] = directions @ _GLTF_FROM_MODEL_BASIS.T / lengths
    return unit


def gltf_from_model_transform(transform: NDArray[np.float64]) -> NDArray[np.float64]:
    """Ma trận affine 4x4 (dịch theo mm) của một node sang cùng phép biến đổi trong glTF.

    Đổi cơ sở cả hai phía nên tích cha-con giữ nguyên ý nghĩa.
    """
    converted = np.eye(4)
    converted[:3, :3] = _GLTF_FROM_MODEL_BASIS @ transform[:3, :3] @ _GLTF_FROM_MODEL_BASIS.T
    converted[:3, 3] = gltf_from_model_points(transform[:3, 3])
    return converted
