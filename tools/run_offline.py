"""Chạy một script Python khi chặn mạng ngoài loopback và ghi lại mọi kết nối thấy được.

Cách dùng: python tools/run_offline.py <python của môi trường> <script> [đối số...]

Hai lớp: audit hook chặn socket của mã Python; còn thư viện native và tiến trình con được
theo dõi qua danh sách kết nối của hệ điều hành, lấy mẫu mỗi 20 ms. Lớp thứ hai chỉ phát
hiện, không chặn, và có thể sót kết nối cực ngắn. Diễn tập ngắt mạng thật thuộc M4.
"""

import ipaddress
import json
import subprocess
import sys
import time
from pathlib import Path

import psutil

BOOTSTRAP = """
import ipaddress, os, runpy, sys
def guard(event, args):
    if event == "socket.getaddrinfo" and args[0] not in (None, "", "localhost", "127.0.0.1", "::1"):
        raise OSError(f"offline: lookup {args[0]}")
    if event in ("socket.connect", "socket.sendto") and isinstance(args[1], tuple):
        if not ipaddress.ip_address(args[1][0]).is_loopback:
            raise OSError(f"offline: connect {args[1][0]}")
sys.addaudithook(guard)
sys.argv = sys.argv[1:]
sys.path[0] = os.path.dirname(os.path.abspath(sys.argv[0]))
runpy.run_path(sys.argv[0], run_name="__main__")
"""


def external_peers(root: psutil.Process) -> set[str]:
    found = set()
    for process in [root, *root.children(recursive=True)]:
        try:
            connections = process.net_connections(kind="inet")
        except psutil.Error:
            continue
        found |= {
            f"{process.name()} -> {c.raddr.ip}:{c.raddr.port}"
            for c in connections
            if c.raddr and not ipaddress.ip_address(c.raddr.ip).is_loopback
        }
    return found


def main() -> int:
    child = subprocess.Popen([str(Path(sys.argv[1]).resolve()), "-c", BOOTSTRAP, *sys.argv[2:]])
    root = psutil.Process(child.pid)
    peers: set[str] = set()
    peak_bytes = 0
    started = time.perf_counter()
    while child.poll() is None:
        try:
            peers |= external_peers(root)
            tree = [root, *root.children(recursive=True)]
            peak_bytes = max(peak_bytes, sum(process.memory_info().rss for process in tree))
        except psutil.Error:
            pass
        time.sleep(0.02)
    summary = {
        "exitCode": child.returncode,
        "externalConnections": sorted(peers),
        "peakTreeMb": round(peak_bytes / 1e6),
        "seconds": round(time.perf_counter() - started, 1),
    }
    print(json.dumps(summary), file=sys.stderr)
    return child.returncode or (1 if peers else 0)


if __name__ == "__main__":
    sys.exit(main())
