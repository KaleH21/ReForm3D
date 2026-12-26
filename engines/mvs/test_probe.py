"""Kiểm tra hai kiểu bản ghi PLY mà OpenMVS xuất."""

import struct
import tempfile
import unittest
from pathlib import Path

import numpy as np
from probe import count_dense_points, read_ply

HEADER = (
    b"ply\nformat binary_little_endian 1.0\nelement vertex 2\n"
    b"property float32 x\nproperty float32 y\nproperty float32 z\n"
)


class PlyTest(unittest.TestCase):
    def test_dense_view_lists_are_not_fixed_width_vertices(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "dense.ply"
            path.write_bytes(
                HEADER
                + b"property list uint8 uint32 view_indices\nend_header\n"
                + struct.pack("<3fBI3fBII", 1, 2, 3, 1, 4, 5, 6, 7, 2, 8, 9)
            )
            self.assertEqual(count_dense_points(path), 2)
            with self.assertRaises(ValueError):
                read_ply(path)

    def test_mesh_vertices_keep_their_coordinates(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "mesh.ply"
            path.write_bytes(
                HEADER + b"element face 0\nend_header\n" + struct.pack("<6f", 1, 2, 3, 5, 6, 7)
            )
            points, faces = read_ply(path)
            np.testing.assert_array_equal(points, [[1, 2, 3], [5, 6, 7]])
            self.assertEqual(faces, 0)
