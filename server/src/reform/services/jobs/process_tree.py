"""Gắn worker vào nhóm riêng trước khi gửi yêu cầu đầu tiên."""

import ctypes
import os
import signal
import subprocess
import sys
from collections.abc import Iterator
from contextlib import contextmanager, suppress

if sys.platform == "win32":
    from ctypes import wintypes as win

    class BasicLimits(ctypes.Structure):
        _fields_ = [
            ("process_time", ctypes.c_int64),
            ("job_time", ctypes.c_int64),
            ("flags", win.DWORD),
            ("min_ws", ctypes.c_size_t),
            ("max_ws", ctypes.c_size_t),
            ("process_limit", win.DWORD),
            ("affinity", ctypes.c_size_t),
            ("priority", win.DWORD),
            ("scheduling", win.DWORD),
        ]

    class ExtendedLimits(ctypes.Structure):
        _fields_ = [
            ("basic", BasicLimits),
            ("io", ctypes.c_uint64 * 6),
            ("memory", ctypes.c_size_t * 4),
        ]

    @contextmanager
    def windows_job(pid: int) -> Iterator[None]:
        kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        kernel.CreateJobObjectW.restype = win.HANDLE
        kernel.OpenProcess.restype = win.HANDLE
        kernel.CloseHandle.argtypes = [win.HANDLE]
        kernel.SetInformationJobObject.argtypes = [win.HANDLE, ctypes.c_int, win.LPVOID, win.DWORD]
        kernel.AssignProcessToJobObject.argtypes = [win.HANDLE, win.HANDLE]
        job = kernel.CreateJobObjectW(None, None)
        if not job:
            raise ctypes.WinError(ctypes.get_last_error())
        try:
            limits = ExtendedLimits()
            limits.basic.flags = 0x2000  # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
            if not kernel.SetInformationJobObject(
                job, 9, ctypes.byref(limits), ctypes.sizeof(limits)
            ):
                raise ctypes.WinError(ctypes.get_last_error())
            process = kernel.OpenProcess(0x0101, False, pid)  # SET_QUOTA | TERMINATE
            if not process:
                raise ctypes.WinError(ctypes.get_last_error())
            try:
                if not kernel.AssignProcessToJobObject(job, process):
                    raise ctypes.WinError(ctypes.get_last_error())
            finally:
                kernel.CloseHandle(process)
            yield
        finally:
            kernel.CloseHandle(job)


@contextmanager
def process_tree(child: subprocess.Popen[bytes]) -> Iterator[None]:
    try:
        if sys.platform == "win32":
            with windows_job(child.pid):
                yield
        else:
            try:
                yield
            finally:
                with suppress(ProcessLookupError):
                    os.killpg(child.pid, signal.SIGKILL)
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=5)
