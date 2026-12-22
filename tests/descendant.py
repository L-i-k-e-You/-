import os, sys, msvcrt, subprocess

if len(sys.argv) > 1 and sys.argv[1] == "control":
    sys.stdin.buffer.read(1)
elif len(sys.argv) > 1:
    with open("tree.lock", "w+b") as f:
        msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        print("locked", flush=True)
        import time

        time.sleep(9)
else:
    child = subprocess.Popen(
        [sys.executable, "-I", "-S", "-B", __file__, "grandchild"], stdout=subprocess.PIPE
    )
    assert child.stdout.readline().strip() == b"locked"
    print("true", flush=True)
    child.wait()
