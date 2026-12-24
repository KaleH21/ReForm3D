"""Phép thử sớm cho nhân vật: skin, clip và morph có sống sót qua pygltflib hay không.

Dựng một cánh tay hai xương, ghi GLB, đọc lại bằng bộ đọc tối giản viết riêng ở đây rồi
tự tính biến dạng. Bộ xuất nhân vật thật thuộc kế hoạch 07.
"""

import json
import subprocess
from pathlib import Path
from typing import Any

import numpy as np
import pygltflib as gl
from numpy.typing import NDArray

REPO = Path(__file__).parents[3]
RINGS, SIDES, RADIUS_M, LENGTH_M = 21, 16, 0.05, 1.0
Array = NDArray[Any]


def _arm() -> tuple[Array, Array, Array, Array]:
    """Ống dọc trục Y, khuỷu ở y = 0,5. Trọng số chuyển dần quanh khuỷu."""
    heights = np.repeat(np.linspace(0, LENGTH_M, RINGS), SIDES)
    angles = np.tile(np.arange(SIDES) * 2 * np.pi / SIDES, RINGS)
    positions = np.column_stack(
        [RADIUS_M * np.cos(angles), heights, -RADIUS_M * np.sin(angles)]
    ).astype(np.float32)
    lower = np.arange((RINGS - 1) * SIDES)
    side = lower // SIDES * SIDES + (lower + 1) % SIDES
    triangles = np.concatenate(
        [
            np.column_stack([lower, side, side + SIDES]),
            np.column_stack([lower, side + SIDES, lower + SIDES]),
        ]
    ).astype(np.uint16)
    forearm = np.clip((heights - 0.4) / 0.2, 0, 1)
    weights = np.zeros((len(positions), 4), dtype=np.float32)
    weights[:, 0], weights[:, 1] = 1 - forearm, forearm
    joints = np.zeros((len(positions), 4), dtype=np.uint8)
    joints[:, 1] = forearm > 0  # chỉ số khớp phải là 0 khi trọng số bằng 0
    return positions, triangles, weights, joints


def _write_arm(path: Path) -> None:
    positions, triangles, weights, joints = _arm()
    bulge = np.zeros_like(positions)
    bulge[:, 0] = 0.02
    half = float(np.sqrt(0.5))
    inverse_bind = np.stack([np.eye(4), np.eye(4)])
    inverse_bind[1, 1, 3] = -0.5
    gltf, blob = gl.GLTF2(asset=gl.Asset(version="2.0")), bytearray()

    def add(values: Array, kind: str, component: int, target: int | None = None) -> int:
        gltf.bufferViews.append(
            gl.BufferView(buffer=0, byteOffset=len(blob), byteLength=values.nbytes, target=target)
        )
        blob.extend(values.tobytes() + b"\0" * (-values.nbytes % 4))
        flat = values.reshape(len(values), -1)
        bounded = kind in (gl.VEC3, gl.SCALAR) and component == gl.FLOAT
        gltf.accessors.append(
            gl.Accessor(
                bufferView=len(gltf.bufferViews) - 1,
                componentType=component,
                count=len(values),
                type=kind,
                min=flat.min(axis=0).tolist() if bounded else None,
                max=flat.max(axis=0).tolist() if bounded else None,
            )
        )
        return len(gltf.accessors) - 1

    vertex, index = gl.ARRAY_BUFFER, gl.ELEMENT_ARRAY_BUFFER
    primitive = gl.Primitive(
        attributes=gl.Attributes(
            POSITION=add(positions, gl.VEC3, gl.FLOAT, vertex),
            JOINTS_0=add(joints, gl.VEC4, gl.UNSIGNED_BYTE, vertex),
            WEIGHTS_0=add(weights, gl.VEC4, gl.FLOAT, vertex),
        ),
        indices=add(triangles.reshape(-1), gl.SCALAR, gl.UNSIGNED_SHORT, index),
        targets=[gl.Attributes(POSITION=add(bulge, gl.VEC3, gl.FLOAT, vertex))],
    )
    gltf.meshes = [gl.Mesh(name="arm", primitives=[primitive], weights=[0.0])]
    gltf.nodes = [
        gl.Node(name="arm", mesh=0, skin=0),
        gl.Node(name="upper_arm", children=[2]),
        gl.Node(name="forearm", translation=[0.0, 0.5, 0.0]),
    ]
    gltf.scenes, gltf.scene = [gl.Scene(nodes=[0, 1])], 0
    column_major = inverse_bind.transpose(0, 2, 1).astype(np.float32)
    gltf.skins = [gl.Skin(joints=[1, 2], inverseBindMatrices=add(column_major, gl.MAT4, gl.FLOAT))]
    times = add(np.array([0, 1], dtype=np.float32), gl.SCALAR, gl.FLOAT)
    bend = np.array([[0, 0, 0, 1], [0, 0, half, half]], dtype=np.float32)
    swell = np.array([0, 1], dtype=np.float32)
    gltf.animations = [
        gl.Animation(
            name="bend",
            samplers=[
                gl.AnimationSampler(input=times, output=add(bend, gl.VEC4, gl.FLOAT)),
                gl.AnimationSampler(input=times, output=add(swell, gl.SCALAR, gl.FLOAT)),
            ],
            channels=[
                gl.AnimationChannel(
                    sampler=0, target=gl.AnimationChannelTarget(node=2, path="rotation")
                ),
                gl.AnimationChannel(
                    sampler=1, target=gl.AnimationChannelTarget(node=0, path="weights")
                ),
            ],
        )
    ]
    gltf.buffers = [gl.Buffer(byteLength=len(blob))]
    gltf.set_binary_blob(bytes(blob))
    path.write_bytes(b"".join(gltf.save_to_bytes()))


class _Reader:
    """Đọc GLB thẳng từ byte theo đặc tả, không qua pygltflib."""

    def __init__(self, content: bytes) -> None:
        end = 20 + int.from_bytes(content[12:16], "little")
        self.document: dict[str, Any] = json.loads(content[20:end])
        self._binary = content[end + 8 :]

    def array(self, accessor: int) -> Array:
        entry = self.document["accessors"][accessor]
        view = self.document["bufferViews"][entry["bufferView"]]
        dtype = {5121: np.uint8, 5123: np.uint16, 5126: np.float32}[entry["componentType"]]
        width = {"SCALAR": 1, "VEC3": 3, "VEC4": 4, "MAT4": 16}[entry["type"]]
        start = view.get("byteOffset", 0)
        values = np.frombuffer(self._binary[start : start + view["byteLength"]], dtype=dtype)
        return values.reshape(entry["count"], width)


def _rotation(quaternion: Array) -> Array:
    x, y, z, w = quaternion
    return np.array(
        [
            [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
            [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
            [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
        ]
    )


def _posed(reader: _Reader, frame: int) -> Array:
    """Morph trước, skin sau, đúng thứ tự của glTF."""
    document = reader.document
    primitive = document["meshes"][0]["primitives"][0]
    samplers = document["animations"][0]["samplers"]
    quaternion, morph = (reader.array(sampler["output"])[frame] for sampler in samplers)

    positions = reader.array(primitive["attributes"]["POSITION"]).astype(np.float64)
    positions = positions + morph[0] * reader.array(primitive["targets"][0]["POSITION"])
    upper, fore = np.eye(4), np.eye(4)
    fore[:3, :3] = _rotation(quaternion)
    fore[:3, 3] = document["nodes"][2]["translation"]
    skin = document["skins"][0]
    inverse_bind = reader.array(skin["inverseBindMatrices"]).reshape(-1, 4, 4).transpose(0, 2, 1)
    matrices = np.stack([upper, upper @ fore]) @ inverse_bind

    homogeneous = np.column_stack([positions, np.ones(len(positions))])
    per_joint = np.einsum("jab,nb->nja", matrices, homogeneous)[..., :3]
    joints = reader.array(primitive["attributes"]["JOINTS_0"]).astype(int)
    weights = reader.array(primitive["attributes"]["WEIGHTS_0"])
    np.testing.assert_allclose(weights.sum(axis=1), 1, atol=1e-6)
    posed: Array = np.einsum(
        "nk,nkc->nc", weights, per_joint[np.arange(len(joints))[:, None], joints]
    )
    return posed


def test_skin_clip_and_morph_survive_the_round_trip(tmp_path: Path) -> None:
    path = tmp_path / "arm.glb"
    _write_arm(path)
    reader = _Reader(path.read_bytes())
    rest, bent = _posed(reader, 0), _posed(reader, 1)

    np.testing.assert_allclose(rest, _arm()[0], atol=1e-6)
    shoulder, wrist = slice(0, SIDES), slice(-SIDES, None)
    # Khuỷu gập 90 độ quanh Z: cổ tay từ (0, 1) tới (-0,5, 0,5), morph dời 0,02 theo X cục bộ.
    np.testing.assert_allclose(rest[wrist].mean(axis=0), (0, 1, 0), atol=1e-6)
    np.testing.assert_allclose(bent[wrist].mean(axis=0), (-0.5, 0.52, 0), atol=1e-6)
    np.testing.assert_allclose(bent[shoulder].mean(axis=0), (0.02, 0, 0), atol=1e-6)

    result = subprocess.run(
        ["node", "tools/validate-gltf.mjs", str(path)],
        cwd=REPO,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    report = json.loads(result.stdout)
    assert (report["issues"]["numErrors"], report["issues"]["numWarnings"]) == (0, 0), report
    assert report["info"]["animationCount"] == 1
    assert report["info"]["hasMorphTargets"]
    assert report["info"]["hasSkins"]
