from uuid import uuid4

import numpy as np
import pytest

from reform.contracts.errors import ReformError
from reform.contracts.spec import ProjectSpec
from reform.geometry.extrude import extrude_regions
from reform.geometry.mesh import FaceGroup
from reform.geometry.region import Region


def test_arc_length_uv_resets_at_hole_and_closes_each_seam() -> None:
    region = Region(
        np.array([[0.0, 0], [8, 0], [8, 4], [0, 4]]),
        (np.array([[1.0, 1], [1, 2], [3, 2], [3, 1]]),),
    )
    mesh = extrude_regions([region], 3, unwrap_sides=True)
    assert mesh.uv is not None
    walls = mesh.triangles[mesh.groups == FaceGroup.SIDE]
    for face in walls:
        xyz = mesh.positions_mm[face]
        uv = mesh.uv[face]
        perimeter = 24 if (xyz[:, :2] == 0).any() or (xyz[:, :2] >= 4).any() else 6
        assert np.ptp(uv[:, 0]) * perimeter == pytest.approx(
            np.linalg.norm(np.ptp(xyz[:, :2], axis=0))
        )
        np.testing.assert_allclose(uv[:, 1], -xyz[:, 2] / 3)
    assert (mesh.uv[np.unique(walls), 0] == 1).sum() == 4


def test_back_source_excludes_reference_control_and_duplicate() -> None:
    source = uuid4()
    for role in ("reference", "check", "texture"):
        spec = ProjectSpec.model_validate(
            {
                "recipe": {"kind": "object"},
                "views": [{"assetId": source, "side": "back", "role": role}],
            }
        )
        assert (spec.back_texture() is not None) == (role == "texture")
    spec.views.append(spec.views[0].model_copy(update={"role": "build", "id": uuid4()}))
    with pytest.raises(ReformError, match="BACK_SOURCE"):
        spec.back_texture()
