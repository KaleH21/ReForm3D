import hashlib
import sqlite3
from uuid import UUID, uuid4

from reform.contracts.errors import ReformError
from reform.contracts.jobs import FINAL, Job, JobError, JobEvent, JobRequest, Status
from reform.contracts.spec import ProjectSpec
from reform.storage.database import Database
from reform.storage.projects import now


def record(
    db: sqlite3.Connection, key: UUID, status: Status, error: ReformError | None = None
) -> None:
    stamp = now()
    detail = (
        JobError(
            code=error.code, message=error.text.message, action=error.text.action
        ).model_dump_json()
        if error
        else None
    )
    db.execute(
        """UPDATE jobs SET status=?,stage=?,error_json=?,
        started_at=coalesce(started_at,?),finished_at=? WHERE id=?""",
        (
            status,
            status,
            detail,
            stamp if status == "running" else None,
            stamp if status in FINAL else None,
            str(key),
        ),
    )
    db.execute(
        """INSERT INTO job_events SELECT ?,coalesce(max(seq),0)+1,?,?,?
        FROM job_events WHERE job_id=?""",
        (str(key), status, "{}", stamp, str(key)),
    )


def decode(row: sqlite3.Row | None) -> Job:
    if row is None:
        raise ReformError("NOT_FOUND")
    return Job(
        id=row["id"],
        project_id=row["project_id"],
        revision_id=row["revision_id"],
        type=row["type"],
        status=row["status"],
        attempt=row["attempt"],
        retry_of=row["retry_of"],
        created_at=row["created_at"],
        artifact_id=row["artifact_id"],
        error=JobError.model_validate_json(row["error_json"]) if row["error_json"] else None,
    )


def lookup(db: sqlite3.Connection, key: UUID) -> Job:
    return decode(db.execute("SELECT * FROM jobs WHERE id=?", (str(key),)).fetchone())


def snapshot(db: sqlite3.Connection, project: UUID, revision: UUID) -> ProjectSpec:
    row = db.execute(
        """SELECT r.spec_json FROM revisions r JOIN projects p ON p.id=r.project_id
        WHERE r.id=? AND r.project_id=? AND p.deleted_at IS NULL""",
        (str(revision), str(project)),
    ).fetchone()
    if row is None:
        raise ReformError("NOT_FOUND")
    spec = ProjectSpec.model_validate_json(row[0])
    views = [v for v in spec.views if v.role == "build"]
    if spec.recipe.kind != "object" or spec.recipe.method != "extrude" or len(views) != 1:
        raise ReformError("VALIDATION_FAILED", "spec")
    if not spec.scale.mm_per_px or spec.scale.mode != "metric" or not spec.recipe.thickness_mm:
        raise ReformError("SCALE_REQUIRED")
    spec.back_texture()
    return spec


class QueueStore:
    def __init__(self, database: Database):
        self.database = database

    def enqueue(
        self, project: UUID, data: JobRequest, retry: Job | None = None
    ) -> tuple[Job, bool]:
        digest = hashlib.sha256(data.model_dump_json().encode()).hexdigest()
        with self.database.transaction(write=True) as db:
            snapshot(db, project, data.revision_id)
            existing = db.execute(
                """SELECT * FROM jobs WHERE request_key=? AND
                status IN ('queued','running','validating','cancelling')""",
                (digest,),
            ).fetchone()
            if existing:
                return decode(existing), False
            key = uuid4()
            db.execute(
                """INSERT INTO jobs(id,project_id,revision_id,type,request_key,status,
                attempt,retry_of,created_at) VALUES(?,?,?,?,?,'queued',?,?,?)""",
                (
                    str(key),
                    str(project),
                    str(data.revision_id),
                    data.type,
                    digest,
                    retry.attempt + 1 if retry else 1,
                    str(retry.id) if retry else None,
                    now(),
                ),
            )
            record(db, key, "queued")
            return lookup(db, key), True

    def get(self, key: UUID) -> Job:
        with self.database.transaction() as db:
            return lookup(db, key)

    def list_jobs(self) -> list[Job]:
        with self.database.transaction() as db:
            return [decode(r) for r in db.execute("SELECT * FROM jobs ORDER BY created_at DESC")]

    def events(self, key: UUID, after: int) -> list[JobEvent]:
        with self.database.transaction() as db:
            return [
                JobEvent(seq=r[0], status=r[1])
                for r in db.execute(
                    "SELECT seq,type FROM job_events WHERE job_id=? AND seq>? ORDER BY seq",
                    (str(key), after),
                )
            ]

    def claim(self) -> Job | None:
        with self.database.transaction(write=True) as db:
            row = db.execute(
                "SELECT id FROM jobs WHERE status='queued' ORDER BY created_at LIMIT 1"
            ).fetchone()
            if not row:
                return None
            key = UUID(row[0])
            record(db, key, "running")
            return lookup(db, key)

    def cancel(self, key: UUID) -> Job:
        with self.database.transaction(write=True) as db:
            job = lookup(db, key)
            if job.status == "queued":
                record(db, key, "cancelled")
            elif job.status in ("running", "validating"):
                record(db, key, "cancelling")
            elif job.status in ("failed", "interrupted"):
                raise ReformError("JOB_NOT_CANCELLABLE")
            return lookup(db, key)

    def validating(self, key: UUID) -> None:
        with self.database.transaction(write=True) as db:
            if lookup(db, key).status == "running":
                record(db, key, "validating")

    def fail(self, key: UUID, error: ReformError) -> None:
        with self.database.transaction(write=True) as db:
            status = lookup(db, key).status
            if status == "cancelling":
                record(db, key, "cancelled")
            elif status not in FINAL:
                record(db, key, "failed", error)
