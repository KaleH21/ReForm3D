import shutil
import sqlite3
import tempfile
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from uuid import uuid4

from reform.contracts.errors import ReformError
from reform.storage.job_schema import JOB_SCHEMA

MIGRATIONS = (
    (
        """CREATE TABLE projects(
        id TEXT PRIMARY KEY, name TEXT NOT NULL, kind TEXT NOT NULL,
        current_revision_id TEXT, draft_json TEXT NOT NULL,
        draft_version INTEGER NOT NULL DEFAULT 0, consent_at TEXT,
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL, deleted_at TEXT
    )""",
        "CREATE INDEX recent ON projects(updated_at DESC)",
    ),
    (
        """CREATE TABLE assets(
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
            sha256 TEXT NOT NULL, format TEXT NOT NULL, size_bytes INTEGER NOT NULL,
            width_px INTEGER NOT NULL, height_px INTEGER NOT NULL, orientation INTEGER NOT NULL,
            created_at TEXT NOT NULL, UNIQUE(project_id,sha256))""",
        """CREATE TABLE revisions(
            id TEXT PRIMARY KEY, project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
            parent_id TEXT REFERENCES revisions(id), seq INTEGER NOT NULL, label TEXT NOT NULL,
            spec_json TEXT NOT NULL, schema_version INTEGER NOT NULL, created_at TEXT NOT NULL,
            UNIQUE(project_id,seq))""",
        """CREATE TRIGGER immutable_revision BEFORE UPDATE ON revisions
            BEGIN SELECT RAISE(ABORT,'revision is immutable'); END""",
    ),
    JOB_SCHEMA,
)


def check_space(root: Path, required_bytes: int = 0) -> None:
    if shutil.disk_usage(root).free < required_bytes + 16 * 1024 * 1024:
        raise ReformError("DISK_ALMOST_FULL")


class Database:
    def __init__(self, root: Path, *, writable: bool = True):
        self.root = root.resolve()
        self.path = self.root / "reform.db"
        self.read_only = not writable
        if self.read_only:
            return
        try:
            self.root.mkdir(exist_ok=True, parents=True)
            check_space(self.root)
            with tempfile.TemporaryFile(dir=self.root):
                pass
            with closing(self.connect()) as db:
                self.migrate(db)
        except (OSError, sqlite3.Error, ReformError):
            self.read_only = True
            if not self.path.exists():
                raise ReformError("STORAGE_READ_ONLY") from None

    def connect(self) -> sqlite3.Connection:
        uri = self.path.as_uri() + ("?mode=ro" if self.read_only else "")
        db = sqlite3.connect(uri, uri=True)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.create_function("fold", 1, str.casefold)
        return db

    def migrate(self, db: sqlite3.Connection) -> None:
        current = int(db.execute("PRAGMA user_version").fetchone()[0])
        if current > len(MIGRATIONS):
            self.read_only = True
            return
        if current == len(MIGRATIONS):
            return
        if self.path.stat().st_size:
            folder = self.root / "backups"
            folder.mkdir(exist_ok=True)
            with closing(sqlite3.connect(folder / f"{uuid4()}.db")) as backup:
                db.backup(backup)
        with db:
            db.execute("BEGIN IMMEDIATE")
            for migration in MIGRATIONS[current:]:
                for sql in migration:
                    db.execute(sql)
            db.execute(f"PRAGMA user_version={len(MIGRATIONS)}")

    @contextmanager
    def transaction(self, *, write: bool = False) -> Iterator[sqlite3.Connection]:
        if write:
            if self.read_only:
                raise ReformError("STORAGE_READ_ONLY")
            check_space(self.root)
        try:
            with closing(self.connect()) as db, db:
                if write:
                    db.execute("BEGIN IMMEDIATE")
                else:
                    db.execute("PRAGMA query_only=ON")
                yield db
        except (sqlite3.Error, OSError) as exc:
            if getattr(exc, "sqlite_errorcode", None) == sqlite3.SQLITE_FULL:
                raise ReformError("DISK_ALMOST_FULL") from None
            raise ReformError("STORAGE_UNAVAILABLE") from None
