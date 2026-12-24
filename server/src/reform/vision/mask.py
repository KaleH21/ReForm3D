import cv2
import numpy as np
from numpy.typing import NDArray


def mask_by_contrast(rgb: NDArray[np.uint8]) -> NDArray[np.bool_]:
    """Tách vật khỏi nền trơn bằng ngưỡng Otsu; nền là phía chiếm đa số ở mép ảnh."""
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    _, thresholded = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
    bright = np.asarray(thresholded) > 0
    border = np.concatenate([bright[0], bright[-1], bright[1:-1, 0], bright[1:-1, -1]])
    return ~bright if border.mean() > 0.5 else bright
