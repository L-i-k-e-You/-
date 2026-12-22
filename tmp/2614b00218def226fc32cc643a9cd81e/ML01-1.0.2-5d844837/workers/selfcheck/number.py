"""No imports from the project or third-party packages. One permit per unit."""

import json
import msvcrt
import os
import sys
import threading
import time

deadline = time.monotonic() + 4
wall = time.time() + 4
last = time.monotonic()


def watchdog():
    while True:
        now = time.monotonic()
        if now >= deadline or time.time() >= wall or now - last > 4:
            os._exit(9)
        time.sleep(0.05)


def read():
    global last
    message = json.loads(sys.stdin.buffer.readline(2048))
    last = time.monotonic()
    return message


def reply(value):
    print(json.dumps(value), flush=True)


threading.Thread(target=watchdog, daemon=True).start()
with open("worker.lock", "a+b") as lease:
    msvcrt.locking(lease.fileno(), msvcrt.LK_NBLCK, 1)
    initial = read()
    identity = initial["identity"]
    assert len(identity) == 4 and initial["command"] == "bind"
    wall = initial["until"]
    deadline = min(time.monotonic() + initial["budget"], time.monotonic() + wall - time.time())
    step = initial["step"]
    delay = initial["delay"]
    reply({"ready": identity})
    while True:
        m = read()
        if m["identity"] != identity or m["command"] == "exit":
            break
        if m["command"] == "next":
            if (
                step >= 100
                or m["number"] != step + 1
                or time.monotonic() + delay >= deadline
                or time.time() + delay >= wall
            ):
                break
            time.sleep(delay)
            step += 1
        elif m["command"] != "pause":
            break
        reply({"identity": identity, "step": step})
