from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import Field, field_validator

from reform.contracts.base import ContractModel
from reform.contracts.spec import ProjectKind as ProjectKind
from reform.contracts.spec import ProjectSpec


class ProjectName(ContractModel):
    name: str = Field(min_length=1, max_length=160)

    @field_validator("name")
    @classmethod
    def trim(cls, value: str) -> str:
        if not value.strip() or not value.isprintable():
            raise ValueError("Tên dự án không hợp lệ")
        return value.strip()


class CreateProject(ProjectName):
    kind: ProjectKind


class Project(CreateProject):
    id: UUID
    created_at: datetime
    updated_at: datetime
    current_revision_id: UUID | None
    draft_version: int
    draft: ProjectSpec
    size_bytes: int


class ProjectPage(ContractModel):
    items: list[Project]
    total: int
    read_only: bool


class ProjectFilter(ContractModel):
    q: str = ""
    kind: ProjectKind | None = None
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=30, ge=1, le=100)
    modified_after: datetime | None = None
    min_bytes: int = Field(default=0, ge=0)
    max_bytes: int | None = Field(default=None, ge=0)
    status: Literal["draft", "saved"] | None = None
