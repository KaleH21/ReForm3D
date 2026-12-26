"""Khôi phục chỉ mục trước khi nhận tác vụ và dọn đúng vùng do ứng dụng quản lý."""

import shutil
import sys
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path
from uuid import UUID

from reform.contracts.errors import ReformError
from reform.storage.database import Database
from reform.storage.files import Files, safe_child
from reform.storage.jobs import record


@contextmanager
def exclusive(root: Path) -> Iterator[bool]:
    """Khóa tự nhả khi API chết, tránh phục hồi nhầm worker của API còn chạy."""
    try:
        root.mkdir(parents=True, exist_ok=True)
        handle = safe_child(root.resolve(), "instance.lock").open("a+b")
    except PermissionError:
        # Cho phép mở kho đã có ở chế độ chỉ đọc khi thư mục không ghi được.
        if not (root / "reform.db").is_file():
            raise ReformError("STORAGE_READ_ONLY") from None
        yield False
        return
    with handle:
        try:
            handle.seek(0)
            if sys.platform == "win32":
                import msvcrt

                msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl

                fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            raise ReformError("STORAGE_BUSY") from None
        yield True


def recover(database: Database) -> None:
    if database.read_only:
        return
    with database.transaction(write=True) as db:
        rows = db.execute("""SELECT id,status FROM jobs
             WHERE status IN ('running','validating','cancelling')""").fetchall()
        for row in rows:
            record(
                db, UUID(row["id"]), "cancelled" if row["status"] == "cancelling" else "interrupted"
            )
        projects = [
            UUID(r[0]) for r in db.execute("SELECT id FROM projects WHERE deleted_at IS NULL")
        ]
        known = {r[0] for r in db.execute("SELECT id FROM artifacts")}
    files = Files(database.root)
    for key in projects:
        root = files.project(key)
        for name in ("tmp", "artifacts"):
            parent = safe_child(root, name)
            if not parent.is_dir():
                continue
            for child in parent.iterdir():
                if name == "artifacts" and child.name in known:
                    continue
                try:
                    parsed = UUID(child.name)
                except ValueError:
                    continue
                if str(parsed) != child.name or child.is_symlink() or child.is_junction():
                    continue
                if child.is_dir():
                    # Thư mục còn bị khóa sẽ được thử lại ở lần mở sau.
                    shutil.rmtree(child, ignore_errors=True)
