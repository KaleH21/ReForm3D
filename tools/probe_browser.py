"""Kiểm tra bản build với API thật và hồ sơ Chromium mới trên Windows."""

import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

import uvicorn
from fastapi import Request
from fastapi.staticfiles import StaticFiles

from reform.main import create_app

SHELL = Path(os.environ["LOCALAPPDATA"]) / "ms-playwright/chromium_headless_shell-1255"
DIST = Path(__file__).resolve().parents[1] / "web/dist"


def main() -> int:
    with tempfile.TemporaryDirectory() as root:
        return check_page(Path(root))


def check_page(root: Path) -> int:
    code = secrets.token_urlsafe()
    app = create_app(root, code)
    browsers = list(SHELL.glob("*/chrome-headless-shell.exe"))
    if len(browsers) != 1:
        sys.exit("Cần Chromium Headless Shell bản Playwright 1255 trong cache cục bộ.")
    requests: list[str] = []

    @app.middleware("http")
    async def restrict_origin(request: Request, call_next):
        requests.append(request.url.path)
        response = await call_next(request)
        # Favicon trống trong index.html dùng data:, không phát sinh yêu cầu mạng.
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; img-src 'self' data:; report-uri /blocked"
        )
        return response

    app.mount("/", StaticFiles(directory=DIST, html=True))
    server = uvicorn.Server(uvicorn.Config(app, log_level="error"))
    with socket.socket() as listener, tempfile.TemporaryDirectory() as profile:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        worker = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
        worker.start()
        try:
            deadline = time.monotonic() + 10
            while not server.started:
                if not worker.is_alive() or time.monotonic() > deadline:
                    raise RuntimeError("API chưa sẵn sàng")
                time.sleep(0.05)
            result = subprocess.run(
                [
                    str(browsers[0]),
                    "--headless",
                    "--disable-gpu",
                    "--disable-webgl",
                    "--disable-background-networking",
                    "--no-first-run",
                    "--proxy-server=http://127.0.0.1:1",
                    "--proxy-bypass-list=127.0.0.1",
                    "--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1",
                    f"--user-data-dir={profile}",
                    "--virtual-time-budget=5000",
                    "--dump-dom",
                    f"http://127.0.0.1:{port}/session?code={code}",
                ],
                capture_output=True,
                timeout=60,
                check=True,
            )
        finally:
            server.should_exit = True
            worker.join(timeout=5)

    dom = result.stdout.decode("utf-8")
    connected = "Đã kết nối. Phiên bản" in dom and "Bạn muốn tạo mô hình gì?" in dom
    print(json.dumps({"connected": connected, "requests": requests}))
    return 0 if connected and "/api/v1/health" in requests and "/blocked" not in requests else 1


if __name__ == "__main__":
    sys.exit(main())
