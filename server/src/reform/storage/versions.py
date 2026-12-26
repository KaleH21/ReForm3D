import sqlite3
from uuid import UUID, uuid4

from reform.contracts.errors import ReformError
from reform.contracts.spec import DraftUpdate, ProjectSpec, Revision, SaveRevision
from reform.storage.database import Database


def validate_spec(db: sqlite3.Connection, key: UUID, spec: ProjectSpec) -> None:
    row = db.execute(
        "SELECT kind FROM projects WHERE id=? AND deleted_at IS NULL", (str(key),)
    ).fetchone()
    if row is None:
        raise ReformError("NOT_FOUND")
    ids = {a[0] for a in db.execute("SELECT id FROM assets WHERE project_id=?", (str(key),))}
    if spec.recipe.kind != row[0] or any(str(v.asset_id) not in ids for v in spec.views):
        raise ReformError("VALIDATION_FAILED", "spec")


def update_draft(database: Database, key: UUID, update: DraftUpdate, stamp: str) -> None:
    with database.transaction(write=True) as db:
        validate_spec(db, key, update.spec)
        changed = db.execute(
            """UPDATE projects SET draft_json=?,draft_version=draft_version+1,
          updated_at=? WHERE id=? AND draft_version=? AND deleted_at IS NULL""",
            (update.spec.model_dump_json(by_alias=True), stamp, str(key), update.draft_version),
        )
        if not changed.rowcount:
            raise ReformError("DRAFT_CONFLICT", "draftVersion")


def decode(row: sqlite3.Row) -> Revision:
    return Revision(
        id=row["id"],
        project_id=row["project_id"],
        seq=row["seq"],
        parent_id=row["parent_id"],
        label=row["label"],
        created_at=row["created_at"],
        spec=ProjectSpec.model_validate_json(row["spec_json"]),
    )


def history(database: Database, key: UUID) -> list[Revision]:
    with database.transaction() as db:
        return [
            decode(row)
            for row in db.execute(
                "SELECT * FROM revisions WHERE project_id=? ORDER BY seq DESC", (str(key),)
            )
        ]


def save(db: sqlite3.Connection, key: UUID, data: SaveRevision, stamp: str) -> Revision:
    project = db.execute(
        "SELECT * FROM projects WHERE id=? AND deleted_at IS NULL", (str(key),)
    ).fetchone()
    if project is None:
        raise ReformError("NOT_FOUND")
    if data.branch is None:
        if data.draft_version != project["draft_version"]:
            raise ReformError("DRAFT_CONFLICT", "draftVersion")
        spec = ProjectSpec.model_validate_json(project["draft_json"])
        parent = project["current_revision_id"]
    else:
        spec = data.branch
        parent = str(data.parent_id) if data.parent_id else None
    validate_spec(db, key, spec)
    if parent:
        previous = db.execute(
            "SELECT * FROM revisions WHERE project_id=? AND id=?", (str(key), parent)
        ).fetchone()
        if previous is None:
            raise ReformError("NOT_FOUND")
        if decode(previous).spec == spec:
            return decode(previous)
    seq = db.execute(
        "SELECT coalesce(max(seq),0)+1 FROM revisions WHERE project_id=?", (str(key),)
    ).fetchone()[0]
    new_id = str(uuid4())
    db.execute(
        """INSERT INTO revisions(id,project_id,parent_id,seq,label,
        spec_json,schema_version,created_at)
        VALUES(?,?,?,?,?,?,?,?)""",
        (
            new_id,
            str(key),
            parent,
            seq,
            data.label,
            spec.model_dump_json(by_alias=True),
            spec.schema_version,
            stamp,
        ),
    )
    if data.branch is None:
        db.execute(
            "UPDATE projects SET current_revision_id=?,updated_at=? WHERE id=?",
            (new_id, stamp, str(key)),
        )
    return decode(db.execute("SELECT * FROM revisions WHERE id=?", (new_id,)).fetchone())
