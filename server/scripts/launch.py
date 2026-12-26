"""Khởi động bản web đã build cùng nguồn với API."""

import secrets
import socket
import sys
from pathlib import Path

import uvicorn
from fastapi.staticfiles import StaticFiles

from reform.main import DATA_ROOT, create_app


def main() -> None:
    code = secrets.token_urlsafe()
    app = create_app(DATA_ROOT, code)
    dist = Path(__file__).resolve().parents[2] / "web/dist"
    if not (dist / "index.html").is_file():
        sys.exit("Cần chạy pnpm --dir web build trước.")
    app.mount("/", StaticFiles(directory=dist, html=True))
    with socket.socket() as listener:
        try:
            listener.bind(("127.0.0.1", 8273))
        except OSError:
            listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        sys.stdout.write(f"http://127.0.0.1:{port}/session?code={code}\n")
        sys.stdout.flush()
        uvicorn.Server(uvicorn.Config(app, access_log=False)).run(sockets=[listener])


if __name__ == "__main__":
    main()
