"""Phép thử gói CAD: tạo solid có lỗ, ghi STEP, đọc lại rồi đo; đọc biên dạng DXF.

In một dòng JSON. Mã thoát 0 khi mọi số đo khớp.
"""

import json
import math
import sys
import tempfile
from pathlib import Path

import cadquery as cq
import ezdxf
from ezdxf import units

SIZE_MM = (50.0, 30.0, 1.6)
HOLE_DIAMETER_MM = 3.0
HOLE_CENTER_MM = (20.0, 10.0)


def check_step(folder: Path) -> dict[str, object]:
    board = cq.Workplane().box(*SIZE_MM).faces(">Z").workplane()
    board = board.pushPoints([HOLE_CENTER_MM]).hole(HOLE_DIAMETER_MM)
    path = folder / "bo mạch.step"
    cq.exporters.export(board, str(path))
    content = path.read_text(encoding="utf-8", errors="replace")

    solids = cq.importers.importStep(str(path)).solids().vals()
    solid = solids[0]
    box = solid.BoundingBox()
    holes = [face for face in solid.Faces() if face.geomType() == "CYLINDER"]
    center = holes[0].Center()
    vertices, triangles = solid.tessellate(0.05)
    expected_volume = math.prod(SIZE_MM) - math.pi * (HOLE_DIAMETER_MM / 2) ** 2 * SIZE_MM[2]
    return {
        "ok": len(solids) == 1
        and len(holes) == 1
        and solid.isValid()
        and all(
            math.isclose(found, size, abs_tol=1e-6)
            for found, size in zip((box.xlen, box.ylen, box.zlen), SIZE_MM, strict=True)
        )
        and math.isclose(solid.Volume(), expected_volume, rel_tol=1e-9)
        and math.isclose(center.x, HOLE_CENTER_MM[0], abs_tol=1e-6)
        and math.isclose(center.y, HOLE_CENTER_MM[1], abs_tol=1e-6)
        and "MILLI" in content,
        "solids": len(solids),
        "sizeMm": [box.xlen, box.ylen, box.zlen],
        "holeCenterMm": [center.x, center.y],
        "previewTriangles": len(triangles),
        "previewVertices": len(vertices),
    }


def check_dxf(folder: Path) -> dict[str, object]:
    path = folder / "outline.dxf"
    drawing = ezdxf.new(units=units.MM)
    space = drawing.modelspace()
    space.add_lwpolyline([(0, 0), (50, 0), (50, 30), (0, 30)], close=True)
    space.add_circle((45, 25), HOLE_DIAMETER_MM / 2)
    drawing.saveas(path)

    loaded = ezdxf.readfile(path)
    kinds = sorted(entity.dxftype() for entity in loaded.modelspace())
    return {
        "ok": loaded.units == units.MM and kinds == ["CIRCLE", "LWPOLYLINE"],
        "entities": kinds,
    }


def main() -> int:
    with tempfile.TemporaryDirectory() as folder:
        report = {"step": check_step(Path(folder)), "dxf": check_dxf(Path(folder))}
    print(json.dumps(report))
    return 0 if all(part["ok"] for part in report.values()) else 1


if __name__ == "__main__":
    sys.exit(main())
