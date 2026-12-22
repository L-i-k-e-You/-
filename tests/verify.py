"""Isolated fault probes. Production launcher imports no tests."""

import json
import os
import sys
import threading
import time
import traceback
from pathlib import Path

sys.path[:0] = [str(Path(__file__).absolute().parents[1]), str(Path(__file__).absolute().parent)]
from backend.platform_win import *
from backend.control import Center, Denied, IDLE
from backend.storage import Ledger, INPUT, restore_copy, sqlite3
from backend.api import Sessions
from instance import target, entry


def act(c, action, p=None, s="A"):
    return c.run(s, c.preflight(s, action, p or {}))


def approve(c, length=180):
    return act(c, "window.set", dict(seconds=length, margin=5, exclusive=True))


def deny(fn, code):
    try:
        fn()
    except Denied as e:
        assert e.code == code, (code, e.code)
        return
    raise AssertionError("accepted " + code)


def until(fn, seconds=8):
    start = time.monotonic()
    while time.monotonic() - start < seconds:
        if fn():
            return
        time.sleep(0.015)
    raise AssertionError("timeout")


def stop(c):
    c.thread.join(12)
    assert not c.thread.is_alive()
    assert c.worker is None


def task(c):
    with c.lock:
        return c.task()


def work(c):
    approve(c)
    return act(c, "selfcheck.start")


def die(point, folder):
    def crash(k, n):
        if (point == k and (n == 0 or n == 20)) or (point == "final" and k == "published" and n == 100):
            os._exit(71)

    c = Center(folder, 0.001, crash)
    work(c)
    stop(c)
    raise AssertionError(point)


if len(sys.argv) > 2 and sys.argv[1] == "crash":
    die(sys.argv[2], checked(ROOT / "tmp" / sys.argv[3]))
    sys.exit(1)


dest = restrict(ROOT / "reports/ML01" / ("checks-" + uid()))
print(dest, flush=True)


def report(case, **details):
    with (dest / "checks.jsonl").open("ab") as f:
        f.write(encode(dict(case=case, at=time.time(), **details)) + b"\n")
    print(case, details.get("result", "ok"), flush=True)


def evidence(c):
    d = c.data
    t = c.task()
    m = c.m
    return dict(
        directory=d.root.name,
        task=t,
        control=m["control"],
        epoch=m["epoch"],
        policy=m["policy"],
        release=m["release"],
        slot=m["slot"],
        cursor=d.cursor(),
        operations=[{k: v for k, v in row.items() if k != "signature"} for row in d.rows("operations")],
        attempts=d.rows("attempts"),
        checkpoints=d.rows("checkpoints"),
    )


def faults():
    for point, expected in [
        ("reserved", 0),
        ("created", 0),
        ("partial", 10),
        ("published", 20),
        ("registered", 20),
        ("final", 100),
    ]:
        root = restrict(ROOT / "tmp" / uid())
        code = subprocess.run(
            [sys.executable, "-I", "-B", str(Path(__file__).absolute()), "crash", point, root.name],
            timeout=14,
        ).returncode
        assert code == 71, code
        before = time.monotonic()
        c = Center(root)
        elapsed = time.monotonic() - before
        try:
            t = c.task()
            assert c.m["held"] and c.m["slot"] == "released", c.m
            assert t["durableStep"] == expected, t
            assert len(c.data.rows("attempts")) == 1 and c.thread is None
            assert not any(o["status"] == "accepted" for o in c.data.rows("operations"))
            assert t["phase"] == ("completed" if expected == 100 else "stopped" if expected else "failed")
            if point == "partial":
                assert len(list((root / "quarantine").iterdir())) == 1
            report(
                ("M06" if not expected else "M12") + "-" + point,
                recoveryMs=round(elapsed * 1000, 2),
                **evidence(c),
            )
        finally:
            c.data.db.close()


def victim():
    folder = restrict(ROOT / "tmp" / uid())
    script = ROOT / "tests/descendant.py"

    dispatch = uid()
    h = subprocess.Popen(
        [sys._base_executable, "-I", "-B", str(script), "control"],
        cwd=folder,
        stdout=subprocess.PIPE,
        stdin=subprocess.PIPE,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )
    try:
        result = subprocess.run(
            [sys.executable, "-I", "-B", str(ROOT / "tests/victim.py"), dispatch, folder.name],
            capture_output=True,
            timeout=6,
        )
        assert result.returncode == 71, (result.stdout, result.stderr)
        until(lambda: recovered_process(dispatch) and lock_free(folder / "tree.lock"))
        assert h.poll() is None
        report("M13", dispatch=dispatch, activeBefore=int(result.stdout), treeGone=True, otherAlive=True)
    finally:
        h.stdin.close()
        h.wait(4)


def loss():
    def hook(k, n):
        if k == "step" and n == 46:
            c.yield_now()
        if k == "partial" and n == 46:
            raise OSError("synthetic no space")

    c = Center(restrict(ROOT / "tmp" / uid()), 0.007, hook)
    work(c)
    stop(c)
    t = c.task()
    assert (t["observedStep"], t["durableStep"], t["reasonCode"]) == (46, 40, "SAVE_FAILED"), t
    report("M16-save", **evidence(c))
    c.data.db.close()
    c = Center(c.data.root, 0.007)
    approve(c)
    act(c, "task.resume")
    stop(c)
    values = [row[0] for row in c.data.db.execute("SELECT number FROM units ORDER BY number")]
    assert values == list(range(1, 101))
    assert c.task()["phase"] == "completed" and c.data.rows("attempts")[0]["startStep"] == 41
    report("M10-resume", values=values, total=sum(values), **evidence(c))
    return c


def storage(c):
    source = ROOT / "tmp" / uid()
    dest = ROOT / "tmp" / uid()
    c.data.backup(source)
    restore_copy(source, dest)
    other = Center(dest)
    assert other.m["epoch"] != c.m["epoch"] and other.m["restored"] and other.task()["restoreBlocked"]
    deny(lambda: approve(other), "RECOVERY_REQUIRED")
    assert other.data.db.execute("SELECT count(*) FROM units").fetchone()[0] == 100
    report("M19-restore", sourceEpoch=c.m["epoch"], **evidence(other))
    other.data.db.execute("PRAGMA user_version=298")
    other.data.db.close()
    db = dest / "ledger.db"
    before = digest(db.read_bytes())
    try:
        Center(dest)
        raise AssertionError()
    except ValueError:
        assert before == digest(db.read_bytes())
    db.rename(dest / "saved.db")
    try:
        Center(dest)
        raise AssertionError()
    except ValueError:
        assert not db.exists()
    report("M19-reject", futureSchemaUnchanged=True, noReplacement=True)
    c.data.db.close()


def incompatible():
    c = Center(restrict(ROOT / "tmp" / uid()), 0.017)
    work(c)
    until(lambda: task(c)["observedStep"] >= 21)
    act(c, "task.save_exit")
    stop(c)
    approve(c)
    t = c.task()
    path = c.data.points / t["checkpointRef"] / "numbers.json"
    path.rename(path.with_name("lost"))
    deny(lambda: act(c, "task.resume"), "CHECKPOINT_MISMATCH")
    c.data.db.close()
    c = Center(c.data.root)
    assert c.task()["durableStep"] == 20 and c.task()["phase"] == "stopped"
    approve(c)
    with c.data.tx():
        t = c.task()
        t["inputRef"] = "version-changed"
        c.save_task(t, "changed")
    deny(lambda: act(c, "task.resume"), "CHECKPOINT_MISMATCH")
    report("M11", **evidence(c))
    c.data.db.close()


def permission():
    c = Center(restrict(ROOT / "tmp" / uid()), 0.02)
    work(c)
    until(lambda: task(c)["observedStep"] >= 10)
    cmd = c.preflight("A", "task.pause", {})
    act(c, "control.takeover", {"scope": "review"}, "B")
    deny(lambda: c.run("A", cmd), "CONTROL_STALE")
    assert c.m["run"] is None and c.m["review"] == "B"
    act(c, "control.takeover", {"scope": "run"}, "A")
    deny(lambda: act(c, "task.pause", s="B"), "SCOPE_DENIED")
    act(c, "control.takeover", {"scope": "all"}, "B")
    assert c.task()["attemptId"] == 1
    act(c, "window.revoke")
    stop(c)
    assert c.task()["revoked"] and not any(p["valid"] for p in c.data.rows("checkpoints"))
    approve(c)
    deny(lambda: act(c, "task.resume", s="B"), "REVOKED")
    for bad in [
        ROOT / "tmp" / ".." / ".." / "external",
        ROOT.parent / "bad",
        ROOT / "tmp" / "stream:name",
    ]:
        try:
            checked(bad)
            raise AssertionError()
        except ValueError:
            pass
    deny(lambda: act(c, "selfcheck.start", {"path": ".."}), "REQUEST")
    report("M08-M18", **evidence(c))
    c.data.db.close()


def return_and_resume():
    from backend.api import query
    c = Center(restrict(ROOT / "tmp" / uid()), 0.04)
    work(c)
    until(lambda: task(c)["observedStep"] >= 10)
    act(c, "control.takeover", {"scope": "all"})
    old = task(c)["observedStep"]
    before = c.m["control"]
    # Simulate restored communication using a fresh read-only observer.
    view = query(c, "observer", "handoff/changes", {"since":"0"})
    assert view["external"] == "off" and view["changes"]
    deny(lambda: act(c, "review.approve", s="observer"), "FEATURE_OFF")
    deny(lambda: act(c, "task.pause", s="observer"), "SCOPE_DENIED")
    until(lambda: task(c)["observedStep"] >= old + 2)
    assert c.m["run"] == c.m["review"] == "A" and c.m["control"] == before
    report("M09-observer", before=old, after=task(c)["observedStep"], external=view["external"], control=before)
    act(c, "task.save_exit")
    stop(c)
    approve(c)
    count = len(c.data.rows("attempts"))
    c.inhibit.set()
    deny(lambda: act(c, "task.resume"), "WINDOW_UNKNOWN")
    assert len(c.data.rows("attempts")) == count
    approve(c)
    act(c, "task.resume")
    until(lambda: task(c)["phase"] == "running")
    act(c, "task.pause")
    until(lambda: task(c)["phase"] == "paused")
    with c.lock:
        c.window_clock = (time.time(), time.monotonic()-1, time.time()-time.monotonic())
        deny(lambda: act(c, "task.continue"), "EXIT_MARGIN_LOW")
    stop(c)
    assert len(c.data.rows("attempts")) == count+1 and c.m["slot"] == "released"
    report("M14-resume-conflict", **evidence(c))
    c.data.db.close()


def clock():
    c = Center(restrict(ROOT / "tmp" / uid()), 0.09)
    deny(lambda: act(c, "selfcheck.start"), "WINDOW_UNKNOWN")
    deny(lambda: approve(c, 6), "EXIT_MARGIN_LOW")
    approve(c)
    c.window_clock = (time.time(), time.monotonic() - 1, time.time() - time.monotonic())
    deny(lambda: act(c, "selfcheck.start"), "EXIT_MARGIN_LOW")
    approve(c)
    c.window_clock = (time.time(), time.monotonic() + 100, 1)
    deny(lambda: act(c, "selfcheck.start"), "CLOCK")
    assert not c.data.rows("attempts")
    approve(c, 8)
    act(c, "selfcheck.start")
    stop(c)
    assert c.m["release"]["checkedAt"] < c.m["window"]["end"]
    assert c.task()["reasonCode"] == "WINDOW_END" and c.m["held"]
    approve(c)
    act(c, "task.resume")
    until(lambda: task(c)["phase"] == "running")
    with c.lock:
        c.window_clock = (time.time(), time.monotonic() + 100, 0)
    stop(c)
    assert c.m["held"] and c.m["slot"] == "released"
    report("M14", **evidence(c))
    c.data.db.close()


def failure():
    def hold(k, n):
        if k == "released":
            nonlocal held
            path = c.lock_path(task(c))
            held = exclusive(path)
            held.__enter__()

    held = None
    c = Center(restrict(ROOT / "tmp" / uid()), 0.03, hold)
    work(c)
    until(lambda: task(c)["observedStep"] >= 4)
    c.yield_now()
    stop(c)
    assert c.m["slot"] == "pending" and not c.m["release"]["locks"]
    deny(lambda: approve(c), "RELEASE_PENDING")
    report("M16-lock", **evidence(c))
    held.__exit__(None, None, None)
    c.data.db.close()
    c = Center(c.data.root)
    assert c.m["slot"] == "released"
    c.data.db.close()


def missing_release():
    def missing(k, n):
        if k == "released":
            raise OSError("missing receipt")

    c = Center(restrict(ROOT / "tmp" / uid()), 0.018, missing)
    work(c)
    until(lambda: task(c)["observedStep"] >= 4)
    original = c.yield_now()
    stop(c)
    assert c.unsafe and not c.m["release"]
    assert c.data.get("operations", original["operationId"])["status"] == "accepted"
    deny(lambda: approve(c), "STORAGE_UNSAFE")
    report("M16-missing", **evidence(c))
    c.data.db.close()
    c = Center(c.data.root)
    assert c.m["slot"] == "released" and c.m["held"]
    report("M16-recheck", **evidence(c))
    c.data.db.close()


def timeout_exit():
    reached = threading.Event()

    def stall(k, n):
        if k == "step" and n == 2:
            reached.set()
            time.sleep(2.95)

    c = Center(restrict(ROOT / "tmp" / uid()), 0.035, stall)
    work(c)
    assert reached.wait(4)
    worker = c.worker
    start = time.monotonic()
    c.yield_now()
    assert event.WaitForSingleObject(worker.proc, 2800) == 0
    forced = (time.monotonic() - start) * 1000
    stop(c)
    assert c.m["slot"] == "released"
    report("M16-forced", jobExitMs=round(forced, 2), **evidence(c))
    c.data.db.close()


def repeated():
    c = Center(restrict(ROOT / "tmp" / uid()), 0.025)
    approve(c)
    op = uid()
    before = c.yield_now(op)
    approve(c)
    assert c.yield_now(op) == before and not c.inhibit.is_set()
    cmd = c.preflight("A", "selfcheck.start", {})
    c.intents[cmd["intentId"]] = ("A", 0, "expired")
    deny(lambda: c.run("A", cmd), "INTENT_EXPIRED")
    act(c, "selfcheck.start")
    until(lambda: task(c)["observedStep"] >= 4)
    act(c, "task.cancel")
    stop(c)
    assert c.task()["phase"] == "cancelled"
    approve(c)
    deny(lambda: act(c, "task.resume"), "CHECKPOINT_MISMATCH")
    report("M02-M15-cancel", **evidence(c))
    c.data.db.close()


def competition():
    arrived = threading.Event()
    ready = threading.Event()

    def hold(k, n):
        if k == "reserved":
            arrived.set()
            ready.wait(2)

    c = Center(restrict(ROOT / "tmp" / uid()), 0.02, hold)
    approve(c)
    first = c.preflight("A", "selfcheck.start", {})
    second = c.preflight("B", "selfcheck.start", {})
    original = c.run("A", first)
    assert arrived.wait(2)
    assert c.run("A", first) == original
    deny(lambda: c.run("A", dict(first, action="task.pause")), "DUPLICATE")
    deny(lambda: c.run("B", second), "TARGET_CHANGED")
    c.yield_now()
    ready.set()
    stop(c)
    assert "pid" not in c.data.rows("attempts")[0] and c.task()["observedStep"] == 0
    assert len(c.data.rows("attempts")) == 1
    report("M05-M15", **evidence(c))
    c.data.db.close()


if __name__ == "__main__":
    report("environment", python=sys.version, sqlite=sqlite3.sqlite_version, build=BUILD, input=INPUT)
    failed = []
    for case in (
        competition,
        victim,
        faults,
        loss,
        incompatible,
        permission,
        return_and_resume,
        clock,
        failure,
        missing_release,
        timeout_exit,
        repeated,
    ):
        try:
            result = case()
            if case == loss:
                storage(result)
        except Exception:
            failed.append(case.__name__)
            report(case.__name__, result="failed", exception=traceback.format_exc())
            traceback.print_exc()
    sys.exit(bool(failed))
