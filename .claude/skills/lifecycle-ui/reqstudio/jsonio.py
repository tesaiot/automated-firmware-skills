"""Shared JSON files between the UI, the runner and the session-side ctl script.

Atomic replace with a per-path named mutex on Windows, and readers that allow delete sharing, so a
reader never blocks a writer's os.replace (WinError 5/32).
"""
from __future__ import annotations

import ctypes
import errno
import hashlib
import json
import os
import time
import uuid
from contextlib import contextmanager


def transient_file_lock(error):
    return getattr(error, 'winerror', None) in {5, 32, 33} or (
        isinstance(error, PermissionError) and error.errno in {errno.EACCES, errno.EPERM})


@contextmanager
def file_guard(path):
    """Serialize our Windows readers/replacers across UI and worker processes."""
    if os.name != 'nt':
        yield
        return
    from ctypes import wintypes
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    create = kernel.CreateMutexW
    create.argtypes = [ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR]
    create.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.ReleaseMutex.argtypes = [wintypes.HANDLE]
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    identity = os.path.normcase(str(path.resolve())).encode('utf-8')
    handle = create(None, False, 'Local\\PSE84LC-json-' + hashlib.sha256(identity).hexdigest())
    if not handle:
        raise ctypes.WinError(ctypes.get_last_error())
    acquired = False
    try:
        result = kernel.WaitForSingleObject(handle, 5000)
        if result not in {0, 0x80}:  # acquired, or previous owner exited
            raise TimeoutError('Timed out waiting for the status-file mutex')
        acquired = True
        yield
    finally:
        if acquired:
            kernel.ReleaseMutex(handle)
        kernel.CloseHandle(handle)


def atomic_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.' + uuid.uuid4().hex + '.tmp')
    try:
        temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
        with file_guard(path):
            for attempt in range(8):
                try:
                    temp.replace(path)
                    return
                except OSError as exc:
                    if not transient_file_lock(exc) or attempt == 7:
                        raise
                    time.sleep(min(.02 * 2 ** attempt, .2))
    finally:
        # Only our uniquely named temporary file; never remove/modify the last good status.
        try:
            temp.unlink(missing_ok=True)
        except OSError:
            pass


def shared_read_text(path):
    with file_guard(path):
        return shared_read_unlocked(path)


def shared_read_unlocked(path):
    if os.name != 'nt':
        return path.read_text(encoding='utf-8')
    # Python's normal reader can deny delete sharing on Windows, blocking os.replace.
    import msvcrt
    from ctypes import wintypes
    kernel = ctypes.WinDLL('kernel32', use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD, ctypes.c_void_p,
                       wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create.restype = wintypes.HANDLE
    handle = create(str(path), 0x80000000, 0x1 | 0x2 | 0x4, None, 3, 0x80, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        fd = msvcrt.open_osfhandle(handle, os.O_RDONLY)
    except BaseException:
        kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        kernel.CloseHandle(handle)
        raise
    with os.fdopen(fd, 'r', encoding='utf-8') as reader:
        return reader.read()


def read_json(path, default=None):
    try:
        return json.loads(shared_read_text(path))
    except (OSError, ValueError):
        return {} if default is None else default
