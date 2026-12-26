import io
import json
from dataclasses import dataclass

import numpy as np
import trimesh
from numpy.typing import NDArray

from reform.contracts.errors import ReformError
from reform.geometry.mesh import Mesh

# float32 giữ khoảng 7 chữ số; lệch hơn mức này là sai thật, không phải làm tròn.
_RELATIVE_TOLERANCE = 1e-6


@dataclass(frozen=True, slots=True)
class GlbReadback:
    min_m: NDArray[np.float64]  # (3,)
    max_m: NDArray[np.float64]  # (3,)
    triangle_count: int
    texture_count: int


def verify_glb(
    content: bytes, mesh: Mesh, texture_count: int, *, require_solid: bool = False
) -> GlbReadback:
    """Đọc GLB bằng Trimesh và so với mô hình nguồn. Khác nhau thì không được công bố."""
    if _mentions_external_file(content):
        raise _mismatch("external resource")
    try:
        found = _read(content, require_solid)
    except ReformError:
        raise
    except Exception as error:  # Trimesh ném nhiều loại lỗi khác nhau với tệp hỏng
        raise _mismatch(f"unreadable: {type(error).__name__}") from error

    low, high = mesh.positions_mm.min(axis=0), mesh.positions_mm.max(axis=0)
    # Viết lại quy ước (x, z, -y) / 1000 tại đây để không lặp lại lỗi của bên ghi, nếu có.
    expected_min = np.array([low[0], low[2], -high[1]]) / 1000
    expected_max = np.array([high[0], high[2], -low[1]]) / 1000
    tolerance_m = _RELATIVE_TOLERANCE * float(np.abs([expected_min, expected_max]).max())
    offsets = np.abs([found.min_m - expected_min, found.max_m - expected_max])
    if not (offsets <= tolerance_m).all():  # NaN cũng rơi vào đây
        raise _mismatch("bounds")
    if found.triangle_count != len(mesh.triangles):
        raise _mismatch("triangle count")
    if found.texture_count != texture_count:
        raise _mismatch("texture count")
    return found


def _read(content: bytes, require_solid: bool) -> GlbReadback:
    scene = trimesh.load_scene(io.BytesIO(content), file_type="glb", process=False)
    materials = [getattr(part.visual, "material", None) for part in scene.geometry.values()]
    parts = [part for part in scene.dump() if isinstance(part, trimesh.Trimesh)]
    corners = np.concatenate([part.triangles.reshape(-1, 3) for part in parts])
    if require_solid:
        # Chỉ hàn các vị trí trùng khít trên bản kiểm tra, giữ seam UV trong tệp.
        vertices, indices = np.unique(corners, axis=0, return_inverse=True)
        solid = trimesh.Trimesh(vertices=vertices, faces=indices.reshape(-1, 3), process=False)
        if not solid.is_volume:
            raise _mismatch("open or inverted solid")
    return GlbReadback(
        min_m=corners.min(axis=0),
        max_m=corners.max(axis=0),
        triangle_count=len(corners) // 3,
        texture_count=sum(
            getattr(material, "baseColorTexture", None) is not None for material in materials
        ),
    )


def _mentions_external_file(content: bytes) -> bool:
    json_length = int.from_bytes(content[12:16], "little")
    try:
        document = json.loads(content[20 : 20 + json_length])
    except ValueError:
        return False  # tệp hỏng: để bước đọc báo lỗi
    return any("uri" in item for key in ("buffers", "images") for item in document.get(key, []))


def _mismatch(reason: str) -> ReformError:
    return ReformError("EXPORT_CHECK_FAILED", details={"reason": reason})
