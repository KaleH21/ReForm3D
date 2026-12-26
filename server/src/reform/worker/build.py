import hashlib
import sys
from importlib.metadata import version

import numpy as np

from reform.contracts.errors import ReformError
from reform.contracts.jobs import BuildInput, BuildResult
from reform.exchange.glb import encode_glb
from reform.geometry.extrude import extrude_regions
from reform.geometry.material import Material
from reform.geometry.mesh import FaceGroup, Mesh
from reform.geometry.region import (
    ImagePlacement,
    model_from_image_region,
    with_back_uv,
    with_image_uv,
)
from reform.quality.glb_readback import verify_glb
from reform.vision.contour import trace_regions
from reform.worker.editing import load_image


def model(data: BuildInput, *, preview: bool = False) -> tuple[Mesh, dict[FaceGroup, Material]]:
    scale = data.spec.scale.mm_per_px
    if data.spec.scale.mode == "relative":
        scale = 1.0 if preview else None
    thickness = data.spec.recipe.thickness_mm
    if not scale or not thickness:
        raise ReformError("SCALE_REQUIRED")
    view = next(v for v in data.spec.views if v.role == "build")
    image = load_image(data.source, view)
    photo = image.rgba[:, :, :3].copy()
    h, w = image.mask.shape
    placement = ImagePlacement(mm_per_px=scale, origin_px=((w - 1) / 2, (h - 1) / 2))
    regions = [model_from_image_region(region, placement) for region in trace_regions(image.mask)]
    mesh = with_image_uv(extrude_regions(regions, thickness, unwrap_sides=True), placement, (w, h))
    back = data.spec.back_texture()
    rear = None
    if back:
        if data.back_source is None or data.back_source == data.source:
            raise ReformError("BACK_SOURCE")
        target = load_image(data.back_source, back)
        rows = np.flatnonzero(target.mask.any(axis=1))
        cols = np.flatnonzero(target.mask.any(axis=0))
        if len(rows) < 2 or len(cols) < 2:
            raise ReformError("BACK_SOURCE")
        bounds = (int(cols[0]), int(rows[0]), int(cols[-1]) + 1, int(rows[-1]) + 1)
        height, width = target.mask.shape
        mesh = with_back_uv(mesh, bounds, (width, height))
        rear = target.rgba[:, :, :3].copy()
    r, g, b = bytes.fromhex(data.spec.recipe.side_color[1:])
    return mesh, {
        FaceGroup.FRONT: Material((0, 0, 0), photo, "photo"),
        FaceGroup.BACK: Material(
            (150, 150, 150), rear, "photo" if rear is not None else "estimated"
        ),
        FaceGroup.SIDE: Material((r, g, b), np.array([[[r, g, b]]], dtype=np.uint8), "estimated"),
    }


def main() -> int:
    data = BuildInput.model_validate_json(sys.stdin.buffer.read())
    try:
        mesh, materials = model(data)
        if (data.folder / "cancel").exists():
            return 2
        path = data.folder / "model.glb"
        path.write_bytes(encode_glb(mesh, materials, name="object"))
        (data.folder / "validating").touch()
        content = path.read_bytes()
        measured = verify_glb(
            content,
            mesh,
            texture_count=sum(m.texture is not None for m in materials.values()),
            require_solid=True,
        )
        tools = {
            name: version(name) for name in ("reform", "numpy", "shapely", "pygltflib", "trimesh")
        }
        result = BuildResult(
            triangles=measured.triangle_count,
            tools=tools,
            sha256=hashlib.sha256(content).hexdigest(),
        )
        sys.stdout.write(result.model_dump_json())
        return 0
    except ReformError as exc:
        sys.stdout.write(exc.code)
        return 1


if __name__ == "__main__":
    sys.exit(main())
