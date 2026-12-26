from datetime import datetime
from pathlib import Path
from typing import Literal
from uuid import UUID

from reform.contracts.base import ContractModel
from reform.contracts.spec import ProjectSpec

Status = Literal[
    "queued",
    "running",
    "validating",
    "cancelling",
    "cancelled",
    "succeeded",
    "failed",
    "interrupted",
]
FINAL = {"cancelled", "succeeded", "failed", "interrupted"}


class JobRequest(ContractModel):
    revision_id: UUID
    type: Literal["build", "export"]


class JobError(ContractModel):
    code: str
    message: str
    action: str


class Job(JobRequest):
    id: UUID
    project_id: UUID
    status: Status
    attempt: int
    retry_of: UUID | None
    created_at: datetime
    artifact_id: UUID | None = None
    error: JobError | None = None
    total: int | None = None


class JobEvent(ContractModel):
    seq: int
    status: Status


class Artifact(ContractModel):
    id: UUID
    project_id: UUID
    revision_id: UUID
    job_id: UUID
    type: Literal["glb"] = "glb"
    size_bytes: int
    sha256: str
    created_at: datetime


class BuildInput(ContractModel):
    back_source: Path | None = None
    spec: ProjectSpec
    source: Path
    folder: Path


class BuildResult(ContractModel):
    triangles: int
    tools: dict[str, str]
    sha256: str
