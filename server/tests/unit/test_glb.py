import io
import json
from dataclasses import replace
from typing import Any

import numpy as np
import pytest
import trimesh

from reform.contracts.errors import ReformError
from reform.exchange.glb import encode_glb
from reform.geometry.extrude import extrude_regions
from reform.geometry.material import Material
from reform.geometry.mesh import FaceGroup, Mesh
from reform.geometry.region import Region
from reform.quality.glb_readback import verify_glb
from washer_model import build_washer

Washer = tuple[Mesh, dict[FaceGroup, Material]]


@pytest.fixture(scope="module")
def washer() -> Washer:
    return build_washer()


@pytest.fixture(scope="module")
def content(washer: Washer) -> bytes:
    return encode_glb(*washer, name="washer")


def test_readback_blocks_actual_crack(washer: Washer) -> None:
    mesh, materials = washer
    opened = replace(mesh, triangles=mesh.triangles[:-1], groups=mesh.groups[:-1])
    with pytest.raises(ReformError, match="EXPORT_CHECK_FAILED") as failure:
        verify_glb(encode_glb(opened, materials, "open"), opened, 1, require_solid=True)
    assert failure.value.details["reason"] == "open or inverted solid"


def _with_external_buffer(content: bytes) -> bytes:
    json_end = 20 + int.from_bytes(content[12:16], "little")
    document = json.loads(content[20:json_end])
    document["buffers"][0]["uri"] = "../secret.bin"
    chunk = json.dumps(document).encode()
    chunk += b" " * (-len(chunk) % 4)
    rest = content[json_end:]
    total = (20 + len(chunk) + len(rest)).to_bytes(4, "little")
    return content[:8] + total + len(chunk).to_bytes(4, "little") + content[16:20] + chunk + rest


def _parts(content: bytes) -> dict[str, Any]:
    scene = trimesh.load_scene(io.BytesIO(content), file_type="glb", process=False)
    return {part.visual.material.name: part for part in scene.geometry.values()}


@pytest.mark.parametrize("thickness_mm", [3.0, 6.0])
def test_size_is_written_in_metres_with_y_up(thickness_mm: float) -> None:
    mesh, materials = build_washer(thickness_mm)
    found = verify_glb(encode_glb(mesh, materials, "washer"), mesh, texture_count=1)
    np.testing.assert_allclose(
        found.max_m - found.min_m, [0.040, thickness_mm / 1000, 0.040], rtol=1e-3
    )
    assert found.max_m[1] == 0.0  # mặt trước ở z = 0 của mô hình, hướng lên +Y


def test_asymmetric_model_keeps_its_place_on_every_axis() -> None:
    outline = np.array([[2.0, 5.0], [9.0, 5.0], [2.0, 30.0]])
    mesh = extrude_regions([Region(outline)], 4.0)
    plain = dict.fromkeys(FaceGroup, Material((10, 20, 30)))
    found = verify_glb(encode_glb(mesh, plain, "wedge"), mesh, texture_count=0)
    np.testing.assert_allclose(found.min_m, [0.002, -0.004, -0.030], rtol=1e-6)
    np.testing.assert_allclose(found.max_m, [0.009, 0.0, -0.005], rtol=1e-6)


def test_solid_is_still_closed_and_faces_outwards(content: bytes) -> None:
    whole: Any = trimesh.util.concatenate(
        [trimesh.Trimesh(p.vertices, p.faces, process=False) for p in _parts(content).values()]
    )
    whole.merge_vertices()
    assert whole.is_watertight
    assert whole.volume == pytest.approx(np.pi * (20**2 - 6**2) * 3 * 1e-9, rel=0.01)


@pytest.mark.parametrize(
    ("point_mm", "expected_rgb"),
    [((0.0, 13.0), (198, 40, 40)), ((-10.0, 0.0), (32, 52, 58)), ((0.0, -13.0), (32, 52, 58))],
    ids=["marker", "left", "opposite the marker"],
)
def test_photo_lands_on_the_right_place(
    content: bytes, point_mm: tuple[float, float], expected_rgb: tuple[int, int, int]
) -> None:
    front = _parts(content)["front"]
    point_m = np.array([[point_mm[0] / 1000, 0.0, -point_mm[1] / 1000]])
    weights = trimesh.triangles.points_to_barycentric(  # type: ignore[no-untyped-call]
        front.triangles, np.repeat(point_m, len(front.triangles), axis=0)
    )
    (face,) = np.flatnonzero((weights > 0).all(axis=1))[:1]
    u, v = weights[face] @ front.visual.uv[front.faces[face]]
    image = front.visual.material.baseColorTexture
    # Trimesh đặt gốc V ở dưới, ngược với glTF.
    assert image.getpixel((int(u * image.width), int((1 - v) * image.height))) == expected_rgb


def test_plain_colours_are_stored_as_linear_values(content: bytes) -> None:
    # Trimesh trả baseColorFactor ở dạng 0-255: sRGB 160/255 ứng với tuyến tính 0,3515.
    factor = np.asarray(_parts(content)["back"].visual.material.baseColorFactor)
    np.testing.assert_allclose(factor / 255, [0.0, 0.3515, 0.0, 1.0], atol=1 / 255)


def test_same_input_gives_the_same_bytes(washer: Washer, content: bytes) -> None:
    assert encode_glb(*washer, name="washer") == content


def test_readback_rejects_a_file_that_differs_from_the_model(
    washer: Washer, content: bytes
) -> None:
    mesh, _ = washer
    flipped = mesh.positions_mm * (1, 1, -1)
    shifted_y = mesh.positions_mm + np.array([0, 1, 0])
    cases: dict[str, tuple[bytes, Mesh, int]] = {
        "bounds": (content, replace(mesh, positions_mm=mesh.positions_mm * 1000), 1),
        "bounds ": (content, replace(mesh, positions_mm=flipped), 1),
        "bounds  ": (content, replace(mesh, positions_mm=shifted_y), 1),
        "triangle count": (content, replace(mesh, triangles=mesh.triangles[1:]), 1),
        "texture count": (content, mesh, 2),
        "unreadable": (content[: len(content) // 2], mesh, 1),
        "external resource": (_with_external_buffer(content), mesh, 1),
    }
    for reason, arguments in cases.items():
        with pytest.raises(ReformError) as error:
            verify_glb(*arguments)
        assert error.value.code == "EXPORT_CHECK_FAILED"
        assert str(error.value.details["reason"]).startswith(reason.strip())
