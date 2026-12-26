import json
import sqlite3
from datetime import UTC, datetime
from uuid import UUID, uuid4

from reform.contracts.errors import ReformError
from reform.contracts.projects import CreateProject, Project, ProjectFilter, ProjectPage
from reform.contracts.spec import DraftUpdate, ProjectSpec, Recipe, Revision, SaveRevision
from reform.storage.assets import copy_assets
from reform.storage.database import Database, check_space
from reform.storage.files import Files
from reform.storage.versions import history, save, update_draft


def now() -> str:
    return datetime.now(UTC).isoformat(timespec="microseconds")


class ProjectStore:
    def __init__(self, database: Database):
        self.database = database
        self.files = Files(database.root)

    def decode(self, row: sqlite3.Row) -> Project:
        key = UUID(row["id"])
        return Project(
            id=key,
            name=row["name"],
            kind=row["kind"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            draft_version=row["draft_version"],
            current_revision_id=row["current_revision_id"],
            draft=json.loads(row["draft_json"]),
            size_bytes=self.files.size(key),
        )

    def get(self, key: UUID) -> Project:
        with self.database.transaction() as db:
            row = db.execute(
                "SELECT * FROM projects WHERE id=? AND deleted_at IS NULL", (str(key),)
            ).fetchone()
            if row is None:
                raise ReformError("NOT_FOUND")
            return self.decode(row)

    def search(self, filters: ProjectFilter) -> ProjectPage:
        args = {
            "query": filters.q.casefold(),
            "kind": filters.kind,
            "modified": filters.modified_after.astimezone(UTC).isoformat()
            if filters.modified_after
            else None,
            "status": filters.status,
        }
        items: list[Project] = []
        total = 0
        with self.database.transaction() as db:
            rows = db.execute(
                """SELECT * FROM projects WHERE deleted_at IS NULL
                AND instr(fold(name),:query)>0 AND (:kind IS NULL OR kind=:kind)
                AND (:modified IS NULL OR updated_at>=:modified)
                AND (:status IS NULL OR (current_revision_id IS NULL)=(:status='draft'))
                ORDER BY updated_at DESC,id""",
                args,
            )
            for row in rows:
                item = self.decode(row)
                if item.size_bytes < filters.min_bytes or (
                    filters.max_bytes is not None and item.size_bytes > filters.max_bytes
                ):
                    continue
                if total >= filters.offset and len(items) < filters.limit:
                    items.append(item)
                total += 1
        return ProjectPage(items=items, total=total, read_only=self.database.read_only)

    def create(self, data: CreateProject, source: Project | None = None) -> Project:
        key = uuid4()
        stamp = now()
        draft = source.draft if source else ProjectSpec(recipe=Recipe(kind=data.kind))
        with self.database.transaction(write=True) as db:
            check_space(self.database.root, source.size_bytes if source else 0)
            db.execute(
                """INSERT INTO projects(id,name,kind,draft_json,created_at,updated_at)
            VALUES(?,?,?,?,?,?)""",
                (
                    str(key),
                    data.name,
                    data.kind,
                    draft.model_dump_json(by_alias=True),
                    stamp,
                    stamp,
                ),
            )
            mapping = copy_assets(db, source.id, key) if source else {}
            if source:
                views = [
                    v.model_copy(update={"asset_id": mapping[v.asset_id]}) for v in draft.views
                ]
                spec = draft.model_copy(update={"views": views})
                db.execute(
                    "UPDATE projects SET draft_json=? WHERE id=?",
                    (spec.model_dump_json(by_alias=True), str(key)),
                )
            self.files.create(key, source.id if source else None, mapping)
        return self.get(key)

    def update(self, key: UUID, data: DraftUpdate) -> Project:
        update_draft(self.database, key, data, now())
        return self.get(key)

    def revisions(self, key: UUID) -> list[Revision]:
        self.get(key)
        return history(self.database, key)

    def commit(self, key: UUID, data: SaveRevision) -> Revision:
        with self.database.transaction(write=True) as db:
            return save(db, key, data, now())

    def rename(self, key: UUID, name: str) -> Project:
        with self.database.transaction(write=True) as db:
            db.execute(
                "UPDATE projects SET name=?,updated_at=? WHERE id=? AND deleted_at IS NULL",
                (name, now(), str(key)),
            )
        return self.get(key)

    def delete(self, key: UUID) -> None:
        with self.database.transaction(write=True) as db:
            change = db.execute(
                "UPDATE projects SET deleted_at=? WHERE id=? AND deleted_at IS NULL",
                (now(), str(key)),
            )
            if not change.rowcount:
                raise ReformError("NOT_FOUND")
        self.purge(key)

    def purge(self, key: UUID) -> None:
        with self.database.transaction(write=True) as db:
            self.files.remove(key)
            db.execute("DELETE FROM projects WHERE id=? AND deleted_at IS NOT NULL", (str(key),))

    def retry_deletions(self) -> None:
        if self.database.read_only:
            return
        with self.database.transaction() as db:
            keys = [
                UUID(r[0])
                for r in db.execute("SELECT id FROM projects WHERE deleted_at IS NOT NULL")
            ]
        for key in keys:
            try:
                self.purge(key)
            except ReformError as exc:
                if exc.code != "STORAGE_UNAVAILABLE":
                    raise
