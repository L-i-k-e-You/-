"""D1 API / ledger checks. No production instance, model, GPU probe or business input."""

import http.client
import json
import sqlite3
import sys
import time
from concurrent import futures
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path[:0] = [str(Path(__file__).absolute().parents[1]), str(Path(__file__).absolute().parent)]
from d1_fixture import RECORD, SELECT, FixtureCenter, invoke, params, target

from backend import evidence, ml02
from backend.api import asset_map, snapshot
from backend.control import Center, Denied
from backend.launcher import verify_installation
from backend.platform_win import BUILD, ROOT, digest, lock_free, put, restrict, uid

name = "d1-" + uid()
dest = restrict(ROOT / "reports/ML02" / name)
log = {
    "at": time.time(),
    "integration": ml02.INTEGRATION,
    "version": digest((ROOT / "config/version.json").read_bytes()),
    "checks": [],
    "http": [],
    "blocked": [],
    "isolated": name,
}
window = {"seconds": 180, "margin": 10, "exclusive": True}
build = params(1, "V3", "N0.build")
inst = target(name)


def check(label, **data):
    print(label, flush=True)
    log["checks"].append(dict(check=label, **data))


def denied(code, func, *args):
    try:
        func(*args)
    except Denied as exc:
        assert exc.code == code, (code, exc.code)
        log["blocked"].append({"method": func.__name__, "reason": exc.code})
        return
    raise AssertionError("unexpected permission: " + code)


def local():
    verify_installation()
    asset_map()
    root = restrict(ROOT / "tmp" / ("run-" + uid()))
    try:
        FixtureCenter(root)
    except ValueError as exc:
        assert str(exc) == "FIXTURE_SCOPE"
    else:
        raise AssertionError("root scope")
    c = Center(root)
    try:
        s = snapshot(c, "a")
        assert s["verification"]["ML01"]["accepted"]
        x = s["verification"]["ML02"]
        assert x["mode"] == "local" and x["revision"] is None and not x["actions"]
        assert x["realPassed"] is None and all(row["state"] == "未验证" for row in x["steps"])
        assert not x["accepted"] and not x["realExecution"] and not x["personaTraining"]
        for a in [
            RECORD,
            SELECT,
            "d1.reconnect",
            "ml02.unit.run",
            "ml02.plan.freeze",
            "ml02.restore.original",
            "training.start",
            "inference",
            "quantize",
            "ml02.review.record",
        ]:
            denied("FEATURE_OFF", c.preflight, "a", a, build)
        for key in [evidence.GPU, evidence.OWNER]:
            with patch.dict(evidence.PINS, {key: "0" * 64}):
                verification = snapshot(c, "a")["verification"]
                assert not verification["ML01"]["accepted"] and not verification["ML02"]["realExecution"]
                denied("FEATURE_OFF", c.preflight, "a", "ml02.unit.run", build)
        assert not c.thread and not c.data.rows("tasks")
        put(dest / "local.json", s)
        check("X02 formal empty, tampered M17 / owner, real and fixture writes denied")
    finally:
        c.data.db.close()


def failure_cases():
    folder = restrict(ROOT / "tmp" / ("d1-" + uid()))
    c = FixtureCenter(folder)

    def apply(action, p):
        return c.run("a", c.preflight("a", action, p))

    try:
        apply("window.set", window)
        for k in (evidence.OWNER, evidence.GPU):
            cmd = c.preflight("a", RECORD, build)
            with patch.dict(evidence.PINS, {k: "0" * 64}):
                denied("FEATURE_OFF", c.run, "a", cmd)
                denied("FEATURE_OFF", c.preflight, "a", RECORD, build)
        cmd = c.preflight("a", RECORD, build)
        with patch("backend.control.shutil.disk_usage", return_value=SimpleNamespace(free=0)):
            denied("DISK", c.run, "a", cmd)
            denied("DISK", c.preflight, "a", RECORD, build)
        assert not c.data.rows("tasks") and not c.thread
        cmd = c.preflight("a", RECORD, build)
        apply("window.revoke", {})
        denied("TARGET_CHANGED", c.run, "a", cmd)
        denied("WINDOW_UNKNOWN", c.preflight, "a", RECORD, build)
        apply("window.set", window)
        cmd = c.preflight("a", RECORD, build)
        c.yield_now()
        denied("TARGET_CHANGED", c.run, "a", cmd)
        assert c.inhibit.is_set() and c.m["held"]
        apply("window.set", window)
        # An incomplete object is deliberately outside any valid checkpoint.
        partial = c.data.points / ("partial-" + uid())
        partial.mkdir()
        put(partial / "index.json", {"source": "fixture", "complete": False})
        c.inject = "RELEASE_UNKNOWN"
        op = apply(RECORD, build)
        assert op["status"] == "failed"
        x = snapshot(c, "a")["verification"]["ML02"]
        assert x["task"]["result"] is None and not x["task"]["published"]
        assert all(not a["published"] for a in x["artifacts"])
        assert x["steps"][3]["state"] == "失败" and x["releaseState"] == "释放待核"
        assert c.inhibit.is_set() and c.m["held"]
        assert c.worker is None and not c.thread and not c.data.rows("checkpoints")
        c.data.db.close()
        c = FixtureCenter(folder)
        assert not partial.exists() and len(list((folder / "quarantine").iterdir())) == 1
        assert c.lab["fault"] == "RELEASE_UNKNOWN"
        assert c.data.get("operations", op["operationId"])["status"] == "failed"
        assert any(e["kind"] == "quarantine" for e in c.data.events(0))
        denied("RELEASE_PENDING", c.preflight, "a", RECORD, build)
        denied("RELEASE_PENDING", c.preflight, "a", "selfcheck.start", {})
        put(dest / "fault.json", snapshot(c, "a"))
        check(
            "X02 X05 X10 pin loss, disk, revoke, yield, partial file quarantined, unknown release pending across restart",
            folder=folder.name,
        )
    finally:
        c.data.db.close()


def http_call(path, token=None, body=None, codes=(200,)):
    proxy = http.client.HTTPConnection("127.0.0.1", int(origin.split(":")[-1]), timeout=6)
    try:
        h = {"Origin": origin, "Content-Type": "application/json", "X-ML01-Build": BUILD}
        if token:
            h["Authorization"] = "Bearer " + token
        proxy.request(
            "POST" if body is not None else "GET",
            "/api/v1/" + path,
            None if body is None else json.dumps(body),
            h,
        )
        response = proxy.getresponse()
        data = json.loads(response.read())
        assert response.status in codes, (
            path,
            response.status,
            data.get("code") if isinstance(data, dict) else "unexpected",
        )
        log["http"].append(
            {
                "path": path,
                "status": response.status,
                "action": body.get("action") if body else None,
                "error": data.get("code") if isinstance(data, dict) else None,
            }
        )
        return data
    finally:
        proxy.close()


def connect():
    global origin
    info = invoke(name, "start")
    origin = info["url"].rstrip("/")
    assert origin.startswith("http://127.0.0.1:")
    return info["instance"]


def shutdown():
    if not lock_free(inst.lock):
        assert inst.call("exit")["verified"]
        for _ in range(70):
            if lock_free(inst.lock):
                break
            time.sleep(0.07)
    assert lock_free(inst.lock)


def pair():
    return http_call("session/pair", body={"code": inst.call("open")["code"]})["token"]


def pre(key, action, p, codes=(200,)):
    return http_call("preflights", key, {"action": action, "params": p}, codes)


def cmd(key, action, p):
    return http_call("commands", key, pre(key, action, p))


def view(key):
    s = http_call("bootstrap", key)
    x = s["verification"]["ML02"]
    assert x["mode"] == "fixture" and not x["accepted"] and x["realPassed"] is None
    assert x["controlVersion"] == s["control"]["version"] and len(s["capabilities"]) == 19
    assert all(
        c["ml02"]["revision"] == x["revision"] and not c["ml02"]["realExecution"]
        for c in s["capabilities"]
    )
    for y in [http_call("verification/ML02", key), http_call("handoff", key)["verification"]["ML02"]]:
        assert {k: v for k, v in y.items() if k != "observedAt"} == {
            k: v for k, v in x.items() if k != "observedAt"
        }
    assert not any(
        k in json.dumps(x) for k in ["Bearer ", "password", "answer", "holdout", "C:\\", "D:\\"]
    )
    return x


def regression():
    first = connect()
    a, b = pair(), pair()
    assert pre(a, RECORD, build, (409,))["code"] == "WINDOW_UNKNOWN"
    cmd(a, "window.set", window)
    stale = pre(a, RECORD, build)
    cmd(b, "control.takeover", {"scope": "run"})
    assert http_call("commands", a, stale, (409,))["code"] == "CONTROL_STALE"
    assert pre(a, RECORD, build, (409,))["code"] == "SCOPE_DENIED"
    cmd(b, "control.handover", {"scope": "run"})
    stale = pre(a, RECORD, build)
    cmd(b, SELECT, params(2, None, "select"))
    assert http_call("commands", a, stale, (409,))["code"] == "TARGET_CHANGED"
    assert pre(a, RECORD, params(2, "V7", "O.restore"), (409,))["code"] == "UNAVAILABLE"
    cmd(b, SELECT, params(1, None, "select"))
    assert pre(a, RECORD, dict(build, inputDigest="x"), (409,))["code"] == "TARGET_CHANGED"
    stale = pre(a, RECORD, build)
    cmd(b, "window.set", window)
    assert http_call("commands", a, stale, (409,))["code"] == "TARGET_CHANGED"
    assert not http_call("tasks", a)
    check("X05 control, input, revision and window invalidate old intent")
    intents = [pre(k, RECORD, build) for k in (a, b)]
    with futures.ThreadPoolExecutor(2) as pool:
        replies = list(pool.map(lambda k, c: http_call("commands", k, c, (200, 409)), (a, b), intents))
    assert sum("operationId" in r for r in replies) == 1
    winner = next(i for i, r in enumerate(replies) if "operationId" in r)
    original = intents[winner]
    op = http_call("operations/" + original["operationId"], b)
    assert op == http_call("commands", (a, b)[winner], original)
    assert http_call("commands", a, dict(original, count=8), (409,))["code"] == "DUPLICATE"
    task = http_call("tasks/" + op["taskId"], a)
    assert len(task["attempts"]) == 1 and len(http_call("tasks", b)) == 1
    assert http_call("tasks/" + op["taskId"] + "/checkpoints", a) == []
    assert http_call("tasks/" + op["taskId"] + "/metrics", a) == []
    x = view(a)
    assert x["task"]["taskId"] == task["taskId"] and x["steps"][3]["state"] == "等待证据"
    assert x["steps"][3]["missingEvidence"] == ["加载", "实推", "释放"]
    assert x["artifacts"][1]["loaded"] is None and x["checked"] == 3
    put(dest / "r1.json", x)
    check("X03 X06 competing windows, duplicate, task readback, V3 still incomplete", receipt=op)
    cmd(a, "control.takeover", {"scope": "all"})
    cmd(a, "d1.reconnect", params(1, None, "reconnect"))
    s = http_call("bootstrap", a)
    assert s["control"]["run"] == s["control"]["review"] == "mine"
    assert len(http_call("tasks", a)) == 1
    assert pre(b, "control.handover", {"scope": "all"}, (409,))["code"] == "SCOPE_DENIED"
    cmd(a, "control.handover", {"scope": "all"})
    check("X09 simulated quota exhaustion, reconnect did not seize control")
    cmd(b, SELECT, params(2, None, "select"))
    cmd(b, RECORD, params(2, "V6", "N1.compare"))
    failure = view(b)
    assert failure["steps"][6]["state"] == "失败" and failure["rollbackState"] == "原包待恢复"
    put(dest / "r2-before.json", failure)
    cmd(b, RECORD, params(2, "V7", "O.restore"))
    x = view(a)
    assert [r["state"] for r in x["steps"][6:]] == ["失败", "通过"]
    assert x["technicalVerdict"] == "技术验证未通过" and x["rollbackState"] == "原包已恢复"
    assert all(not a["experience"] and not a["published"] for a in x["artifacts"])
    put(dest / "r2-after.json", x)
    for action in (
        "ml02.markPassed",
        "ml02.unit.run",
        "ml02.review.record",
        "ml02.restore.original",
        "training.start",
        "experience.model",
        "experience.persona",
        "experience.rel",
        "dataset.freeze",
    ):
        assert (
            pre(a, action, {"name": "renamed", "ref": "D1-r2-N1", "count": 8}, (403,))["code"]
            == "FEATURE_OFF"
        )
    assert pre(a, RECORD, dict(build, purpose="persona"), (409,))["code"] == "TARGET_CHANGED"
    http_call("verification/ML02", a, {"accepted": True}, (403,))
    http_call("experiments/D1-EX/holdout", a, codes=(404,))
    assert view(b)["checked"] == 7
    check(
        "X07 X08 failed comparison remains failed, renamed package / wrong purpose / override rejected"
    )
    events = http_call("changes?after=0", a)
    assert all(e["experiment"]["instanceId"] == first for e in events if e["kind"] == "d1.receipt")
    http_call("safety/yield", b, {"operationId": uid()})
    assert http_call("bootstrap", a)["policies"]["held"]
    shutdown()
    assert connect() != first
    http_call("bootstrap", a, codes=(401,))
    new = pair()
    assert view(new)["task"] == x["task"]
    cmd(new, SELECT, params(1, None, "select"))
    assert view(new)["task"]["taskId"] == op["taskId"]
    assert http_call("operations/" + original["operationId"], new) == op
    assert len(http_call("tasks", new)) == 3
    assert http_call("commands", new, original, (409,))["code"] == "VERSION"
    shutdown()
    db = sqlite3.connect((inst.root / "ledger.db").as_uri() + "?mode=ro", uri=True)
    try:
        assert db.execute("pragma integrity_check").fetchone()[0] == "ok"
        assert not db.execute("pragma foreign_key_check").fetchone()
        counts = {
            table: db.execute("select count(*) from " + table).fetchone()[0]
            for table in ["tasks", "attempts", "units", "checkpoints", "operations", "events"]
        }
        assert (
            counts["tasks"] == counts["attempts"] == 3 and counts["units"] == counts["checkpoints"] == 0
        )
        assert not db.execute("select id from attempts where slot is not null").fetchall()
        check(
            "X04 X10 cold restart, stale instance denied, both revisions preserved, no dispatch",
            counts=counts,
        )
    finally:
        db.close()


if __name__ == "__main__":
    print(dest, flush=True)
    try:
        local()
        failure_cases()
        regression()
        log["passed"] = True
    finally:
        shutdown()
        put(dest / "checks.json", log)
