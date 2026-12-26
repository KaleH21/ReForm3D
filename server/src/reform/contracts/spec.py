from datetime import datetime
from math import dist, isclose
from typing import Literal
from uuid import UUID, uuid4

from pydantic import Field, FiniteFloat, model_validator

from reform.contracts.base import ContractModel
from reform.contracts.errors import ReformError

ProjectKind = Literal["object", "product", "electronics", "character"]
Point = tuple[FiniteFloat, FiniteFloat]


class MaskEdit(ContractModel):
    action: Literal["keep", "erase", "polygon", "cut", "fill", "remove", "invert", "grab"]
    points: list[Point] = Field(default_factory=list, max_length=4096)
    radius_px: int | None = Field(default=None, ge=1, le=512)

    @model_validator(mode="after")
    def valid_path(self) -> "MaskEdit":
        n = len(self.points)
        if self.action in ("keep", "erase") and not n:
            raise ValueError("Thiếu nét cọ")
        if self.action in ("polygon", "cut") and n < 3:
            raise ValueError("Đa giác cần ba đỉnh")
        if self.action in ("fill", "remove") and n != 1:
            raise ValueError("Cần một điểm trong vùng")
        if self.action == "grab" and n != 2:
            raise ValueError("Chọn hai góc vùng chứa vật")
        return self


class Plane(ContractModel):
    points: tuple[Point, Point, Point, Point]
    aspect: FiniteFloat = Field(gt=0.01, lt=100)


class Recipe(ContractModel):
    side_color: str = Field(default="#6e6e6e", pattern=r"^#[0-9A-Fa-f]{6}$")
    kind: ProjectKind
    method: Literal["extrude"] | None = None
    thickness_mm: FiniteFloat | None = Field(default=None, gt=0)


class Scale(ContractModel):
    mode: Literal["metric", "relative"] = "relative"
    mm_per_px: FiniteFloat | None = Field(default=None, gt=0)
    segment: tuple[Point, Point] | None = None
    length_mm: FiniteFloat | None = Field(default=None, gt=0)

    @model_validator(mode="after")
    def valid_calibration(self) -> "Scale":
        if self.segment is not None:
            span = dist(*self.segment)
            if (
                span < 5
                or not self.length_mm
                or not self.mm_per_px
                or not isclose(self.length_mm / span, self.mm_per_px, rel_tol=1e-8)
            ):
                raise ValueError("Đoạn chuẩn quá ngắn hoặc tỷ lệ không khớp")
        return self


class View(ContractModel):
    id: UUID = Field(default_factory=uuid4)
    rotation_deg: Literal[0, 90, 180, 270] | None = None
    asset_id: UUID
    role: Literal["build", "texture", "reference", "check"]
    side: str = Field(min_length=1, max_length=48)
    crop: tuple[int, int, int, int] | None = None
    plane: Plane | None = None
    segmentation: Literal["auto", "threshold", "alpha"] | None = None
    threshold: int | None = Field(default=None, ge=0, le=255)
    edits: list[MaskEdit] = Field(default_factory=list, max_length=512)
    inverse_homography: tuple[FiniteFloat, ...] | None = Field(
        default=None, min_length=9, max_length=9
    )
    homography: tuple[FiniteFloat, ...] | None = Field(default=None, min_length=9, max_length=9)
    mask_sha256: str | None = Field(default=None, pattern="^[0-9a-f]{64}$")
    landmarks: list[tuple[FiniteFloat, FiniteFloat]] = Field(default_factory=list, max_length=500)


class Measurement(ContractModel):
    id: UUID = Field(default_factory=uuid4)
    target: str = Field(min_length=1, max_length=80)
    value_mm: FiniteFloat = Field(gt=0)
    uncertainty_mm: FiniteFloat | None = Field(default=None, ge=0)
    source: Literal["measured", "document", "inferred", "userSet", "template", "unknown"]
    role: Literal["fit", "check"]


class ProjectSpec(ContractModel):
    schema_version: Literal[1] = 1
    scale: Scale = Scale()
    views: list[View] = Field(default_factory=list, max_length=200)
    measurements: list[Measurement] = Field(default_factory=list, max_length=500)
    recipe: Recipe

    def back_texture(self) -> View | None:
        images = [v for v in self.views if v.role == "texture" and v.side == "back"]
        if not images:
            return None
        if len(images) != 1 or any(
            v.role == "build" and v.asset_id == images[0].asset_id for v in self.views
        ):
            raise ReformError("BACK_SOURCE", "views")
        return images[0]

    @model_validator(mode="after")
    def check_roles(self) -> "ProjectSpec":
        controls = {v.asset_id for v in self.views if v.role == "check"}
        if any(v.asset_id in controls and v.role != "check" for v in self.views):
            raise ValueError("Nguồn đối chứng phải độc lập")
        if len({v.id for v in self.views}) != len(self.views):
            raise ValueError("Trùng góc nhìn")
        return self


class DraftUpdate(ContractModel):
    draft_version: int = Field(ge=0)
    spec: ProjectSpec


class SaveRevision(ContractModel):
    draft_version: int = Field(ge=0)
    label: str = Field(default="", max_length=160)
    branch: ProjectSpec | None = None
    parent_id: UUID | None = None


class Revision(ContractModel):
    id: UUID
    project_id: UUID
    parent_id: UUID | None
    seq: int
    label: str
    spec: ProjectSpec
    created_at: datetime
