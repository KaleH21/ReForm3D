import hashlib
import json
from pathlib import Path
from uuid import UUID, uuid4

from reform.contracts.errors import ReformError
from reform.contracts.jobs import Artifact, BuildInput, BuildResult, Job
from reform.storage.assets import source_path
from reform.storage.database import Database
from reform.storage.files import Files, safe_child
from reform.storage.jobs import lookup, record, snapshot
from reform.storage.projects import now


class Artifacts:
    def __init__(self, db: Database):
        self.db = db
        self.files = Files(db.root)

    def prepare(self, job: Job) -> BuildInput:
        with self.db.transaction() as db:
            spec = snapshot(db, job.project_id, job.revision_id)
            view = next(v for v in spec.views if v.role == "build")
            source = source_path(self.files, job.project_id, view.asset_id, "oriented")
            folder = safe_child(safe_child(self.files.project(job.project_id), "tmp"), str(job.id))
            folder.mkdir()
            back = spec.back_texture()
            rear = (
                source_path(self.files, job.project_id, back.asset_id, "oriented") if back else None
            )
            return BuildInput(source=source, spec=spec, folder=folder, back_source=rear)

    def directory(self, project: UUID, key: UUID) -> Path:
        return safe_child(safe_child(self.files.project(project), "artifacts"), str(key))

    def publish(self, job: Job, folder: Path, result: BuildResult) -> None:
        key = uuid4()
        target = self.directory(job.project_id, key)
        path = safe_child(folder, "model.glb")
        with path.open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != result.sha256:
                raise ReformError("EXPORT_CHECK_FAILED")
        (folder / "validating").unlink(missing_ok=True)
        with self.db.transaction(write=True) as db:
            if lookup(db, job.id).status != "validating":
                raise ReformError("JOB_NOT_CANCELLABLE")
            db.execute(
                """INSERT INTO artifacts VALUES(?,?,?,?,?,?,?,?,?,?)""",
                (
                    str(key),
                    str(job.project_id),
                    str(job.revision_id),
                    str(job.id),
                    "glb",
                    path.stat().st_size,
                    result.sha256,
                    json.dumps(result.tools),
                    json.dumps({"triangles": result.triangles}),
                    now(),
                ),
            )
            db.execute("UPDATE jobs SET artifact_id=? WHERE id=?", (str(key), str(job.id)))
            folder.rename(target)
            record(db, job.id, "succeeded")

    def get(self, key: UUID) -> Artifact:
        with self.db.transaction() as db:
            row = db.execute(
                """SELECT a.id,a.project_id,a.revision_id,a.job_id,a.type,a.size_bytes,
                a.sha256,a.created_at FROM artifacts a JOIN projects p ON a.project_id=p.id
                WHERE a.id=? AND p.deleted_at IS NULL""",
                (str(key),),
            ).fetchone()
            if row is None:
                raise ReformError("NOT_FOUND")
            return Artifact.model_validate(dict(row))

    def content(self, key: UUID) -> Path:
        item = self.get(key)
        return safe_child(self.directory(item.project_id, key), "model.glb")
