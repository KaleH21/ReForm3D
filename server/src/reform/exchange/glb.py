"""Ghi GLB tự chứa: mỗi nhóm mặt một primitive, ảnh nằm trong tệp.

Không ghi NORMAL: theo đặc tả glTF, trình đọc phải tự tính pháp tuyến phẳng, đúng với khối đùn.
"""

import io
from collections.abc import Mapping

import numpy as np
import pygltflib
from numpy.typing import NDArray
from PIL import Image

from reform.geometry.axes import gltf_from_model_points
from reform.geometry.material import Material
from reform.geometry.mesh import FaceGroup, Mesh

_ROUGHNESS = 0.8


def encode_glb(mesh: Mesh, materials: Mapping[FaceGroup, Material], name: str) -> bytes:
    builder = _GlbBuilder()
    points = gltf_from_model_points(mesh.positions_mm).astype(np.float32)
    primitives = []
    for group_id in np.unique(mesh.groups):
        group = FaceGroup(group_id)
        material = materials[group]
        used, indices = np.unique(mesh.triangles[mesh.groups == group], return_inverse=True)
        attributes = pygltflib.Attributes(POSITION=builder.add_vertices(points[used], bounds=True))
        has_texture = material.texture is not None and mesh.uv is not None
        if has_texture and mesh.uv is not None:
            attributes.TEXCOORD_0 = builder.add_vertices(mesh.uv[used].astype(np.float32))
        primitives.append(
            pygltflib.Primitive(
                attributes=attributes,
                indices=builder.add_indices(indices.reshape(-1).astype(np.uint32)),
                material=builder.add_material(group.name.lower(), material, textured=has_texture),
            )
        )
    return builder.finish(primitives, name)


class _GlbBuilder:
    """Gom mảng nhị phân và các bảng của glTF, mỗi khối căn theo 4 byte."""

    def __init__(self) -> None:
        self._gltf = pygltflib.GLTF2(asset=pygltflib.Asset(version="2.0", generator="ReForm 3D"))
        self._blob = bytearray()

    def add_vertices(self, values: NDArray[np.float32], *, bounds: bool = False) -> int:
        return self._add_accessor(
            pygltflib.Accessor(
                bufferView=self._add_view(values.tobytes(), pygltflib.ARRAY_BUFFER),
                componentType=pygltflib.FLOAT,
                count=len(values),
                type={2: pygltflib.VEC2, 3: pygltflib.VEC3}[values.shape[1]],
                min=values.min(axis=0).tolist() if bounds else None,
                max=values.max(axis=0).tolist() if bounds else None,
            )
        )

    def add_indices(self, indices: NDArray[np.uint32]) -> int:
        return self._add_accessor(
            pygltflib.Accessor(
                bufferView=self._add_view(indices.tobytes(), pygltflib.ELEMENT_ARRAY_BUFFER),
                componentType=pygltflib.UNSIGNED_INT,
                count=len(indices),
                type=pygltflib.SCALAR,
            )
        )

    def add_material(self, name: str, material: Material, *, textured: bool) -> int:
        surface = pygltflib.PbrMetallicRoughness(metallicFactor=0.0, roughnessFactor=_ROUGHNESS)
        if textured and material.texture is not None:
            surface.baseColorTexture = pygltflib.TextureInfo(index=self._add_png(material.texture))
        else:
            surface.baseColorFactor = [*_linear_from_srgb(material.rgb), 1.0]
        extras = {"colorSource": material.color_source} if material.color_source else {}
        self._gltf.materials.append(
            pygltflib.Material(name=name, pbrMetallicRoughness=surface, extras=extras)
        )
        return len(self._gltf.materials) - 1

    def finish(self, primitives: list[pygltflib.Primitive], name: str) -> bytes:
        gltf = self._gltf
        gltf.meshes = [pygltflib.Mesh(name=name, primitives=primitives)]
        gltf.nodes = [pygltflib.Node(name=name, mesh=0)]
        gltf.scenes = [pygltflib.Scene(nodes=[0])]
        gltf.scene = 0
        gltf.buffers = [pygltflib.Buffer(byteLength=len(self._blob))]
        gltf.set_binary_blob(bytes(self._blob))
        return b"".join(gltf.save_to_bytes())

    def _add_png(self, pixels: NDArray[np.uint8]) -> int:
        encoded = io.BytesIO()
        Image.fromarray(pixels).save(encoded, format="PNG")
        gltf = self._gltf
        view = self._add_view(encoded.getvalue(), target=None)
        gltf.images.append(pygltflib.Image(bufferView=view, mimeType="image/png"))
        gltf.samplers.append(
            pygltflib.Sampler(wrapS=pygltflib.CLAMP_TO_EDGE, wrapT=pygltflib.CLAMP_TO_EDGE)
        )
        gltf.textures.append(
            pygltflib.Texture(source=len(gltf.images) - 1, sampler=len(gltf.samplers) - 1)
        )
        return len(gltf.textures) - 1

    def _add_accessor(self, accessor: pygltflib.Accessor) -> int:
        self._gltf.accessors.append(accessor)
        return len(self._gltf.accessors) - 1

    def _add_view(self, content: bytes, target: int | None) -> int:
        offset = len(self._blob)
        self._blob += content + b"\0" * (-len(content) % 4)
        self._gltf.bufferViews.append(
            pygltflib.BufferView(
                buffer=0, byteOffset=offset, byteLength=len(content), target=target
            )
        )
        return len(self._gltf.bufferViews) - 1


def _linear_from_srgb(rgb: tuple[int, int, int]) -> list[float]:
    """baseColorFactor của glTF là giá trị tuyến tính, còn màu người dùng chọn là sRGB."""
    encoded = np.array(rgb) / 255
    linear = np.where(encoded <= 0.04045, encoded / 12.92, ((encoded + 0.055) / 1.055) ** 2.4)
    return [float(channel) for channel in linear]
