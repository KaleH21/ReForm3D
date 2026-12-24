"""Ảnh thử có camera biết trước: hộp có họa tiết đặt trên mặt bàn, chiếu phối cảnh.

Hộp lồi nên chỉ cần vẽ mặt bàn rồi vẽ các mặt hộp hướng về camera. Hệ tọa độ: mm, Z lên.
"""

from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np
from numpy.typing import NDArray

BOX_MM = (60.0, 40.0, 30.0)
TABLE_HALF_MM = 110.0
IMAGE_SIZE = (960, 720)
FOCAL_PX = 1000.0
TEXTURE_PX_PER_MM = 10

Array = NDArray[np.float64]


@dataclass(frozen=True)
class Camera:
    rotation: Array  # camera_from_world (3, 3)
    center: Array  # mm

    def project(self, points: Array) -> Array:
        local = (points - self.center) @ self.rotation.T
        principal = np.array(IMAGE_SIZE) / 2
        return local[:, :2] / local[:, 2:] * FOCAL_PX + principal


def _texture(rng: np.random.Generator, width_mm: float, height_mm: float) -> NDArray[np.uint8]:
    """Nhiễu nhiều tỷ lệ, có màu nền riêng cho từng mặt."""
    size = (int(width_mm * TEXTURE_PX_PER_MM), int(height_mm * TEXTURE_PX_PER_MM))
    total = np.zeros((size[1], size[0], 3))
    for cell_mm, strength in ((8, 0.5), (3, 0.7), (1.2, 0.8), (0.6, 0.5)):
        shape = (max(2, int(height_mm / cell_mm)), max(2, int(width_mm / cell_mm)), 3)
        total += strength * cv2.resize(rng.random(shape), size, interpolation=cv2.INTER_CUBIC)
    total = (total - total.min()) / np.ptp(total)
    tint = rng.uniform(0.6, 1.0, 3)
    return np.rint(total * tint * 255).astype(np.uint8)


def _faces() -> list[tuple[Array, Array]]:
    """(bốn góc, pháp tuyến): mặt bàn trước, rồi năm mặt hộp nhìn thấy được."""
    x, y, z = BOX_MM[0] / 2, BOX_MM[1] / 2, BOX_MM[2]
    t = TABLE_HALF_MM
    quads = [
        ([[-t, t, 0], [t, t, 0], [t, -t, 0], [-t, -t, 0]], [0, 0, 1]),
        ([[-x, y, z], [x, y, z], [x, -y, z], [-x, -y, z]], [0, 0, 1]),
        ([[-x, -y, z], [x, -y, z], [x, -y, 0], [-x, -y, 0]], [0, -1, 0]),
        ([[x, y, z], [-x, y, z], [-x, y, 0], [x, y, 0]], [0, 1, 0]),
        ([[x, -y, z], [x, y, z], [x, y, 0], [x, -y, 0]], [1, 0, 0]),
        ([[-x, y, z], [-x, -y, z], [-x, -y, 0], [-x, y, 0]], [-1, 0, 0]),
    ]
    return [(np.array(q, dtype=float), np.array(n, dtype=float)) for q, n in quads]


def _look_at(center: Array, target: Array) -> Camera:
    forward = (target - center) / np.linalg.norm(target - center)
    right = np.cross(forward, [0, 0, 1])
    right /= np.linalg.norm(right)
    return Camera(np.stack([right, np.cross(forward, right), forward]), center)


def cameras(count: int) -> list[Camera]:
    """Hai vòng ở độ cao khác nhau, bước góc đều."""
    result = []
    for i in range(count):
        angle = 2 * np.pi * i / count
        elevation = np.radians(32 if i % 2 else 52)
        direction = np.array(
            [
                np.cos(angle) * np.cos(elevation),
                np.sin(angle) * np.cos(elevation),
                np.sin(elevation),
            ]
        )
        result.append(_look_at(direction * 190.0, np.array([0.0, 0.0, 10.0])))
    return result


def write_images(folder: Path, count: int, seed: int = 5) -> dict[str, Camera]:
    rng = np.random.default_rng(seed)
    faces = [
        (corners, normal, _texture(rng, *_side_lengths(corners))) for corners, normal in _faces()
    ]
    folder.mkdir(parents=True, exist_ok=True)
    placed = {}
    for index, camera in enumerate(cameras(count)):
        image = np.full((IMAGE_SIZE[1], IMAGE_SIZE[0], 3), 128, dtype=np.uint8)
        for corners, normal, texture in faces:
            if normal @ (camera.center - corners[0]) > 0:
                _draw(image, camera.project(corners), texture)
        name = f"{index:03d}.png"
        cv2.imwrite(str(folder / name), image)
        placed[name] = camera
    return placed


def _side_lengths(corners: Array) -> tuple[float, float]:
    return (
        float(np.linalg.norm(corners[1] - corners[0])),
        float(np.linalg.norm(corners[2] - corners[1])),
    )


def _draw(image: NDArray[np.uint8], quad: Array, texture: NDArray[np.uint8]) -> None:
    height, width = texture.shape[:2]
    source = np.array([[0, 0], [width, 0], [width, height], [0, height]], np.float32) - 0.5
    homography = cv2.getPerspectiveTransform(source, (quad - 0.5).astype(np.float32))
    # Lọc mờ nhẹ trước khi thu nhỏ để không tạo răng cưa giả.
    smooth = cv2.GaussianBlur(texture, (0, 0), 0.8)
    warped = cv2.warpPerspective(smooth, homography, IMAGE_SIZE, flags=cv2.INTER_LINEAR)
    cover = cv2.warpPerspective(
        np.full((height, width), 255, np.uint8), homography, IMAGE_SIZE, flags=cv2.INTER_LINEAR
    )
    alpha = cover[..., None] / 255.0
    image[:] = np.rint(warped * 1.0 + image * (1 - alpha)).clip(0, 255).astype(np.uint8)
