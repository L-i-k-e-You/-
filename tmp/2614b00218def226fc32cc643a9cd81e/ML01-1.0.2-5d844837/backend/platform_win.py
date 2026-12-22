"""Only handles created here are ever signalled. No process enumeration."""

import contextlib
import ctypes as c
import hashlib
import json
import msvcrt
import os
import secrets
import stat
import subprocess
import sys
import time
from ctypes import wintypes as w
from pathlib import Path

import pywintypes
import win32api as api
import win32con as con
import win32event as event
import win32file as file
import win32job as job
import win32process as process
import win32security as sec

ROOT = Path(__file__).absolute().parents[1]
BUILD = "ML01-1.0.2"
VERSION = 1
WORKER = ROOT / "workers/selfcheck/number.py"
WEB = ROOT / "dashboard/dist-local"
SID = sec.GetTokenInformation(sec.OpenProcessToken(api.GetCurrentProcess(), 8), sec.TokenUser)[0]
USER = sec.ConvertSidToStringSid(SID)
K = c.WinDLL("kernel32", use_last_error=True)


def uid():
    return secrets.token_hex(16)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def encode(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"), sort_keys=True).encode()


def checked(path):
    path = Path(path).absolute()
    if ROOT != Path(r"D:\维多利加模型训练") or not path.is_relative_to(ROOT):
        raise ValueError("ROOT")
    current = ROOT
    for part in ("", *path.relative_to(ROOT).parts):
        if part == ".." or ":" in part:
            raise ValueError("PATH")
        current /= part
        try:
            st = current.lstat()
        except FileNotFoundError:
            continue
        if st.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT or (
            stat.S_ISREG(st.st_mode) and st.st_nlink > 1
        ):
            raise ValueError("LINK")
    return path


def restrict(path):
    checked(path).mkdir(parents=True, exist_ok=True)
    acl = sec.ACL()
    acl.AddAccessAllowedAceEx(sec.ACL_REVISION, 3, 0x1F01FF, SID)
    sec.SetNamedSecurityInfo(
        str(path),
        sec.SE_FILE_OBJECT,
        sec.DACL_SECURITY_INFORMATION | sec.PROTECTED_DACL_SECURITY_INFORMATION,
        None,
        None,
        acl,
        None,
    )
    return path


def security():
    sa = pywintypes.SECURITY_ATTRIBUTES()
    sa.bInheritHandle = False
    sa.SECURITY_DESCRIPTOR = sec.ConvertStringSecurityDescriptorToSecurityDescriptor(
        f"D:P(A;;GA;;;{USER})", 1
    )
    return sa


def put(path, obj):
    with checked(path).open("xb") as f:
        f.write(encode(obj))
        f.flush()
        os.fsync(f.fileno())


def replace(path, obj):
    temp = path.with_suffix("." + uid())
    put(temp, obj)
    os.replace(temp, checked(path))


def stamp(handle):
    return process.GetProcessTimes(handle)["CreationTime"].isoformat()


@contextlib.contextmanager
def exclusive(path):
    h = file.CreateFile(
        str(checked(path)),
        con.GENERIC_READ | con.GENERIC_WRITE,
        0,
        None,
        con.OPEN_ALWAYS,
        con.FILE_ATTRIBUTE_NORMAL,
        None,
    )
    try:
        yield
    finally:
        h.Close()


def lock_free(path):
    try:
        with exclusive(path):
            return True
    except (OSError, pywintypes.error):
        return False


def active(h):
    return job.QueryInformationJobObject(h, job.JobObjectBasicAccountingInformation)["ActiveProcesses"]


def job_name(dispatch):
    return "Global\\Victorique-ML01-" + dispatch


def recovered_process(dispatch):
    try:
        h = job.OpenJobObject(job.JOB_OBJECT_QUERY, False, job_name(dispatch))
    except pywintypes.error as e:
        return e.winerror == 2
    try:
        return active(h) == 0
    finally:
        h.Close()


class Startup(c.Structure):
    _fields_ = [
        ("cb", w.DWORD),
        ("reserved", w.LPWSTR),
        ("desktop", w.LPWSTR),
        ("title", w.LPWSTR),
        ("geometry", w.DWORD * 7),
        ("flags", w.DWORD),
        ("show", w.WORD),
        ("size", w.WORD),
        ("extra", c.c_void_p),
        ("stdin", w.HANDLE),
        ("stdout", w.HANDLE),
        ("stderr", w.HANDLE),
        ("attrs", c.c_void_p),
    ]


class Proc(c.Structure):
    _fields_ = [("handle", w.HANDLE), ("thread", w.HANDLE), ("pid", w.DWORD), ("tid", w.DWORD)]


def require(ok):
    if not ok:
        raise c.WinError(c.get_last_error())


def create_bound(h, args, cwd, handles):
    """Attribute list binds job at creation, even if supervisor dies before first IPC."""
    size = c.c_size_t()
    K.InitializeProcThreadAttributeList(None, 2, 0, c.byref(size))
    buf = c.create_string_buffer(size.value)
    require(K.InitializeProcThreadAttributeList(buf, 2, 0, c.byref(size)))
    jobs = (w.HANDLE * 1)(int(h))
    shared = (w.HANDLE * 2)(*handles)
    try:
        for key, value in [(0x2000D, jobs), (0x20002, shared)]:
            require(K.UpdateProcThreadAttribute(buf, 0, key, c.byref(value), c.sizeof(value), None, None))
        si = Startup(
            cb=c.sizeof(Startup),
            flags=0x100,
            stdin=handles[0],
            stdout=handles[1],
            stderr=handles[1],
            attrs=c.addressof(buf),
        )
        pi = Proc()
        cmd = c.create_unicode_buffer(subprocess.list2cmdline(args))
        env = c.create_unicode_buffer(f"SystemRoot={os.environ['SystemRoot']}\0TEMP={cwd}\0TMP={cwd}\0")
        require(
            K.CreateProcessW(
                args[0],
                cmd,
                None,
                None,
                True,
                0x80000 | 0x400 | subprocess.CREATE_NO_WINDOW | 0x4000,
                env,
                str(cwd),
                c.byref(si),
                c.byref(pi),
            )
        )
        api.CloseHandle(pi.thread)
        return pywintypes.HANDLE(pi.handle), pi.pid
    finally:
        K.DeleteProcThreadAttributeList(buf)


class BoundChild:
    def __init__(self, dispatch, cwd, script=WORKER):
        self.job = job.CreateJobObject(security(), job_name(dispatch))
        if api.GetLastError() == 183:
            self.job.Close()
            raise RuntimeError("JOB_EXISTS")
        limits = job.QueryInformationJobObject(self.job, job.JobObjectExtendedLimitInformation)
        limits["BasicLimitInformation"]["LimitFlags"] = job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        job.SetInformationJobObject(self.job, job.JobObjectExtendedLimitInformation, limits)
        r, send = os.pipe()
        recv, out = os.pipe()
        self.send = os.fdopen(send, "wb", buffering=0)
        self.recv = os.fdopen(recv, "rb", buffering=0)
        try:
            handles = [msvcrt.get_osfhandle(fd) for fd in (r, out)]
            for handle in handles:
                os.set_handle_inheritable(handle, True)
            args = [sys._base_executable, "-I", "-S", "-B", "-u", str(checked(script))]
            self.proc, self.pid = create_bound(self.job, args, checked(cwd), handles)
            self.birth = stamp(self.proc)
            if not job.IsProcessInJob(self.proc, self.job):
                raise RuntimeError("UNBOUND")
        except BaseException:
            self.close()
            raise
        finally:
            os.close(r)
            os.close(out)

    def ask(self, message, timeout=3):
        self.send.write(encode(message) + b"\n")
        return self.receive(timeout)

    def receive(self, timeout):
        end = time.monotonic() + timeout
        handle = msvcrt.get_osfhandle(self.recv.fileno())
        import win32pipe

        while time.monotonic() < end:
            if win32pipe.PeekNamedPipe(handle, 0)[1]:
                return json.loads(self.recv.readline(2048))
            time.sleep(0.015)
        raise TimeoutError("HEARTBEAT")

    def terminate(self):
        if self.job:
            job.TerminateJobObject(self.job, 1)

    def finish(self):
        if event.WaitForSingleObject(self.proc, 800) != 0 or active(self.job):
            self.terminate()
            event.WaitForSingleObject(self.proc, 800)
        return active(self.job) == 0

    def close(self):
        self.job.Close()
        if hasattr(self, "proc"):
            self.proc.Close()
        self.send.close()
        self.recv.close()
