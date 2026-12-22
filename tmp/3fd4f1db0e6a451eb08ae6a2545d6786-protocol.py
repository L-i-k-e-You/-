"""Real loopback, no system proxy or external URL."""

import concurrent.futures as cf
import http.client
import json
import socket
import sys
import time
from pathlib import Path

sys.path[:0] = [str(Path(__file__).absolute().parents[1]), str(Path(__file__).absolute().parent)]
sys.path.insert(0,str(Path(__file__).absolute().parents[1] / 'tests'))
from instance import target, entry
from backend.platform_win import ROOT, BUILD, uid, restrict, put, lock_free, checked
from backend.api import Sessions, Denied

name = "run-" + uid()
inst = target(name)
dest = restrict(ROOT / "reports/ML02/check-d664a6ab35e54c4d8d0241c711f6aece" / ("protocol-" + name[4:]))
print(dest, flush=True)
log = dict(at=time.time(), build=BUILD, name=name, calls=[])


def call(path, code=200, body=None, auth=None, headers=None):
    h = {"X-ML01-Build": BUILD, "Content-Type": "application/json", "Origin": origin}
    if auth:
        h["Authorization"] = "Bearer " + auth
    h.update(headers or {})
    client = http.client.HTTPConnection("127.0.0.1", port, timeout=4)
    start = time.monotonic()
    try:
        client.request(
            "GET" if body is None else "POST",
            "/api/v1/" + path,
            None if body is None else json.dumps(body),
            h,
        )
        response = client.getresponse()
        assert response.getheader("Cache-Control") == "no-store" and not response.getheader(
            "Access-Control-Allow-Origin"
        )
        data = json.loads(response.read())
        log["calls"].append(
            dict(
                path=path,
                status=response.status,
                ms=round((time.monotonic() - start) * 1000, 2),
                code=data.get("code") if isinstance(data, dict) else None,
            )
        )
        assert response.status in (code if isinstance(code, tuple) else (code,)), (path, response.status)
        return data
    finally:
        client.close()


def connect():
    global origin, port
    start = time.monotonic()
    stat = inst.start(entry(name))
    log.setdefault("coldMs", []).append(round((time.monotonic() - start) * 1000, 2))
    origin = stat["url"].rstrip("/")
    port = int(origin.split(":")[-1])
    return stat


def pair():
    code = inst.call("open")["code"]
    body = dict(code=code)
    token = call("session/pair", body=body)["token"]
    call("session/pair", 401, body)
    return token


def wait_exit():
    for _ in range(80):
        if lock_free(inst.lock):
            return
        time.sleep(0.08)
    raise AssertionError("exit")


def test():
    with socket.socket() as foreign:
        foreign.bind(("127.0.0.1", 0))
        foreign.listen()
        put(inst.descriptor, dict(instance="old", port=foreign.getsockname()[1]))
        with cf.ThreadPoolExecutor(2) as pool:
            results = list(pool.map(lambda _: connect(), [0, 1]))
        assert results[0]["instance"] == results[1]["instance"] and foreign.getsockname()[1] != port
        log["instance"] = results[0]["instance"]
        foreign.settimeout(0.04)
        try:
            foreign.accept()
            raise AssertionError("misdirected")
        except TimeoutError:
            pass
    call("health/live")
    call("bootstrap", 401)
    call("session/pair", 403, {"code": "0"}, headers={"Origin": "http://example.invalid"})
    call("session/pair", 403, {"code": "0"}, headers={"Content-Type": "text/plain"})
    call("session/pair", 403, {"code": "0"}, headers={"Host": "127.0.0.1:1"})
    call("commands", 401, {})
    a, b = pair(), pair()
    call("bootstrap", 409, auth=a, headers={"X-ML01-Build": "old"})
    call("bootstrap", 403, auth=a, headers={"Origin": "null"})
    call("commands", 403, {}, a, {"Origin": ""})
    call("preflights", 403, dict(action="training.start", params={}), a)
    call("preflights", 403, dict(action="control.takeover", params=dict(scope="external")), a)
    call("preflights", 422, dict(action="selfcheck.start", params=dict(path="..")), a)
    state = call("verification/ML01", auth=a)
    assert state["gpuSource"] and state["ownerSource"] and state["accepted"] and not state["reasons"]
    assert state == call("handoff", auth=a)["verification"]["ML01"]
    assert not call("verification/ML02", auth=a)["accepted"]
    call("verification/ML02", 403, {"passed": True}, a)
    call("preflights", 409, dict(action="selfcheck.start", params={}), a)
    assert not call("tasks", auth=b)
    for path in [
        "capabilities",
        "policies",
        "resources",
        "verification/ML01",
        "verification/ML02",
        "handoff",
        "operations?scope=mine",
    ]:
        call(path, auth=a)
    c = call(
        "preflights",
        body=dict(action="window.set", params=dict(exclusive=True, seconds=90, margin=6)),
        auth=a,
    )
    call("commands", 403, dict(c, targetRef=uid()), a)
    call("commands", 403, c, b)
    call("commands", 200, c, a)
    commands = [
        call("preflights", body=dict(action="selfcheck.start", params={}), auth=x) for x in (a, b)
    ]
    with cf.ThreadPoolExecutor(2) as pool:
        states = list(pool.map(lambda args: call("commands", (202, 409), *args), zip(commands, [a, b])))
    accepted = [i for i, x in enumerate(states) if "operationId" in x]
    assert len(accepted) == 1
    index = accepted[0]
    cmd, key = commands[index], [a, b][index]
    call("commands", 409, dict(cmd, expectedRevision=22), key)
    for _ in range(40):
        old = call("operations/" + cmd["operationId"], auth=a)
        if old["status"] == "succeeded":
            break
        time.sleep(0.06)
    assert old["status"] == "succeeded" and old == call("commands", 200, cmd, key)
    log["op"] = old
    time.sleep(0.85)
    task = call("tasks/" + old["taskId"], auth=a)
    assert len(task["attempts"]) == 1
    call("tasks/" + old["taskId"] + "/metrics", auth=b)
    call("tasks/" + old["taskId"] + "/checkpoints", auth=b)
    call("changes?after=0", auth=a)
    call("handoff/changes?since=0", auth=a)
    call("session/close", 200, {}, a)
    call("bootstrap", 401, auth=a)
    start = time.monotonic()
    record = inst.call("yield")
    log["emergencyMs"] = round((time.monotonic() - start) * 1000, 2)
    assert record["verified"] and record["durable"] > 0
    log["release"] = record["release"]
    call("releases/" + record["release"]["releaseId"], auth=b)
    snap = call("bootstrap", auth=b)
    assert snap["resources"]["slot"] == "released" and len(snap["attempts"]) == 1
    first = snap["instanceId"]
    inst.call("exit")
    wait_exit()
    start = time.monotonic()
    assert connect()["instance"] != first
    call("bootstrap", 401, auth=b)
    snap = call("bootstrap", auth=pair())
    assert snap["task"]["taskId"] == old["taskId"] and snap["task"]["phase"] == "stopped"
    assert snap["policies"]["held"] and len(snap["attempts"]) == 1
    log["restartMs"] = round((time.monotonic() - start) * 1000, 2)
    log["restart"] = {key: snap[key] for key in ("cursor", "dataEpoch", "instanceId", "task")}
    log["checks"] = "M01 M02 M05 M09 M15 M18"
    sessions = Sessions()
    one = sessions.issue()
    sessions.codes[one] = (0, 1)
    try:
        sessions.pair(one)
        raise AssertionError()
    except Denied:
        pass
    token = sessions.pair(sessions.issue())["token"]
    sessions.tokens[token] = ("expired", 0)
    try:
        sessions.check(token)
        raise AssertionError()
    except Denied:
        pass
    print("OK", log["checks"])
    log["success"] = True


try:
    test()
finally:
    if not lock_free(inst.lock):
        inst.call("exit")
        wait_exit()
    put(dest / "protocol.json", log)

