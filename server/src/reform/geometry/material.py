from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True, slots=True)
class Material:
    rgb: tuple[int, int, int]  # sRGB
    texture: NDArray[np.uint8] | None = None  # (h, w, 3) sRGB, thay cho rgb khi mesh có UV
    color_source: str | None = None
