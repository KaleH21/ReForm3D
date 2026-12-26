import os
import sqlite3
from pathlib import Path
from uuid import UUID, uuid4

from reform.contracts.assets import Asset, ImageInfo, Variant
from reform.contracts.errors import ReformError
from reform.storage.database import Database
from reform.storage.files import Files, safe_child


def source_path(files: Files, key: UUID, asset: UUID, variant: Variant) -> Path:
    sources = safe_child(files.project(key), "sources")
    name = str(asset) if variant == "original" else f"{asset}.{variant}"
    return safe_child(sources, name)


def content(database: Database, asset: UUID, variant: Variant) -> tuple[Path, str]:
    with database.transaction() as db:
        row = db.execute(
            """SELECT a.* FROM assets a JOIN projects p ON p.id=a.project_id
          WHERE a.id=? AND p.deleted_at IS NULL""",
            (str(asset),),
        ).fetchone()
        if not row:
            raise ReformError("NOT_FOUND")
        path = source_path(Files(database.root), UUID(row["project_id"]), asset, variant)
        if not path.is_file():
            raise ReformError("NOT_FOUND")
        return path, "image/" + row["format"].lower() if variant == "original" else "image/png"


def publish(
    database: Database,
    key: UUID,
    folder: Path,
    info: ImageInfo,
    digest: str,
    consent: bool,
    stamp: str,
) -> Asset:
    files = Files(database.root)
    asset = uuid4()
    written = []
    try:
        with database.transaction(write=True) as db:
            project = db.execute(
                "SELECT id FROM projects WHERE id=? AND deleted_at IS NULL", (str(key),)
            ).fetchone()
            if project is None:
                raise ReformError("NOT_FOUND")
            match = db.execute(
                "SELECT * FROM assets WHERE project_id=? AND sha256=?", (str(key), digest)
            ).fetchone()
            if match:
                return Asset.model_validate(dict(match))
            size = (folder / "original").stat().st_size
            db.execute(
                """INSERT INTO assets(id,project_id,sha256,format,size_bytes,
                width_px,height_px,orientation,created_at)
                VALUES(?,?,?,?,?,?,?,?,?)""",
                (
                    str(asset),
                    str(key),
                    digest,
                    info.format,
                    size,
                    info.width_px,
                    info.height_px,
                    info.orientation,
                    stamp,
                ),
            )
            db.execute(
                """UPDATE projects SET updated_at=?,
                consent_at=CASE WHEN ? THEN ? ELSE consent_at END
                WHERE id=?""",
                (stamp, consent, stamp, str(key)),
            )
            variants: tuple[Variant, ...] = ("original", "oriented", "thumb")
            for variant in variants:
                target = source_path(files, key, asset, variant)
                os.link(folder / variant, target)
                written.append(target)
            return Asset.model_validate(
                dict(db.execute("SELECT * FROM assets WHERE id=?", (str(asset),)).fetchone())
            )
    except ReformError:
        for path in written:
            path.unlink(missing_ok=True)
        raise


def copy_assets(db: sqlite3.Connection, source: UUID, dest: UUID) -> dict[UUID, UUID]:
    mapping = {}
    for row in db.execute("SELECT id FROM assets WHERE project_id=?", (str(source),)).fetchall():
        old, new = UUID(row["id"]), uuid4()
        mapping[old] = new
        db.execute(
            """INSERT INTO assets SELECT ?,?,sha256,format,size_bytes,width_px,height_px,
            orientation,created_at FROM assets WHERE id=?""",
            (str(new), str(dest), str(old)),
        )
    return mapping
