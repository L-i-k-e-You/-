"""One isolated M17 worker. No model or device access before a bounded grant."""
import ctypes as c, os, sys, json, threading, time
from pathlib import Path

timer = threading.Timer(7, os._exit, [98])
timer.daemon = True
timer.start()
grant = json.loads(sys.stdin.readline())
assert time.time() < grant["end"] - 9
k = c.WinDLL("kernel32")
k.CreateFileW.restype = c.c_void_p
lock = k.CreateFileW(str(Path.cwd() / "worker.lock"), 0x40000000, 0, None, 4, 128, None)
assert lock and lock != c.c_void_p(-1).value
lib = c.WinDLL("nvcuda.dll", winmode=0x800)
def cuda(name, *args):
    rc = getattr(lib, "cu" + name)(*args)
    if rc:
        raise RuntimeError(name, rc)
cuda("Init", 0)
dev = c.c_int()
cuda("DeviceGet", c.byref(dev), 0)
luid, mask = c.c_uint64(), c.c_uint()
cuda("DeviceGetLuid", c.byref(luid), c.byref(mask), dev)
ctx, ptr = c.c_void_p(), c.c_uint64()
cuda("DevicePrimaryCtxRetain", c.byref(ctx), dev)
cuda("CtxSetCurrent", ctx)
size = 16 << 20
cuda("MemAlloc_v2", c.byref(ptr), c.c_size_t(size))
cuda("MemsetD8_v2", ptr, 19, c.c_size_t(size))
cuda("CtxSynchronize")
print(json.dumps(dict(pid=os.getpid(), size=size, luid="luid_0x%08X_0x%08X_phys_0" % (luid.value >> 32, luid.value & 0xffffffff))))
cmd = json.loads(sys.stdin.readline())["action"]
if cmd == "crash":
    os._exit(31)
assert cmd in ("finish","yield")
cuda("MemFree_v2", ptr)
cuda("DevicePrimaryCtxRelease_v2", dev)
print(json.dumps(dict(action=cmd, freed=True)))
os._exit(0)
