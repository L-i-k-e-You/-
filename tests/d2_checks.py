"""Offline policy checks plus the normal control API on a fresh isolated ledger."""
import http.client
import json
import sys
import time
from copy import deepcopy
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path[:0] = [str(Path(__file__).absolute().parents[1]), str(Path(__file__).absolute().parent)]
from instance import entry, target
from backend import d2, ml02
from backend.launcher import verify_installation
from backend.platform_win import ROOT, BUILD, checked, digest, lock_free, put, restrict, uid


def invalid(code, fn, *args):
    try:
        fn(*args)
    except ValueError as e:
        assert str(e) == code, e
    else:
        raise AssertionError(code)


def offline():
    detail = d2.dossier()
    p = detail["draft"]
    q, g, n = d2.pinned(d2.DIR + "公开元数据.json")["repos"]
    cfg = q["config.json"]["summary"]["text_config"]
    assert detail["counts"] == dict(ruleCount=24, total=40, maxBaseline=18, targets=40, microBatches=64)
    for section, key, val in [
        ("rubric", "conditions", 1), ("rubric", "minNet", 25), ("rubric", "repeats", 2),
        ("rubric", "unknown", 0), ("rubric", "minRetentionPercent", 0),
        ("training", "layers", list(range(10))), ("training", "saveEvery", 0),
        ("permissions", "gpu", True), ("budget", "exitMinutes", 0),
    ]:
        bad = deepcopy(p)
        bad[section][key] = val
        invalid("D2_DRAFT", d2.design, bad, cfg)
    for field, val in [("partitions", p["partitions"][:-1]), ("window", True),
                       ("tokenEvidence", "fixture"), ("maskEvidence", "fixture"),
                       ("runtimeEvidence", "fixture"), ("inputManifest", "fixture")]:
        invalid("D2_DRAFT", d2.design, p | {field: val}, cfg)
    assert detail["disk"]["required"] == 381070806955 and detail["disk"]["gap"] == 137721946027
    sizes = [detail["disk"]["parts"][k] for k in ("gguf", "nvfp4", "drafter")]
    for delta in (-1, 0, 1):
        calc = d2.space(p["budget"], detail["disk"]["required"] + delta, *sizes)
        assert calc["gap"] == max(0, -delta) and not calc["schedulable"]
    assert detail["host"]["pythonCompatible"] is False
    assert not any(detail["host"]["packages"].values())
    origin = detail["origin"]
    assert origin["familyMatch"] and origin["configMatch"]
    assert len(origin["mixedChanged"]) == 3 and len(origin["nvMixedChanged"]) == 1
    assert not origin["localVerified"] and origin["commonBackbone"] is None
    assert len(origin["missing"]) == 6
    index = d2.pinned(d2.DIR + "NVFP4公开索引摘要.json")
    chain = deepcopy(p["lineage"])
    invalid("D2_INDEX", d2.provenance, q, g, n, chain, index | {"sha256": "0" * 64})
    for side in ["gguf", "nvfp4"]:
        chain[side]["backbone"] = chain["auxSync"]
    for rev in [chain["auxSync"], q["revision"]]:
        chain["gguf"]["backbone"] = rev
        check = d2.provenance(q, g, n, chain, index)
        assert ("revisionEquivalence" in check["missing"]) == (rev != chain["auxSync"])
        assert "gguf.receipt" in check["missing"] and check["commonBackbone"] is None
    for repo, ext, count in [(g, ".gguf", 2), (n, ".safetensors", 11)]:
        bad = deepcopy(repo)
        key = next(k for k in bad["files"] if k.endswith(ext))
        bad["files"][key]["sha256"] = None
        invalid("D2_FILES", d2.source, bad, ext, count)
        del bad["files"][key]
        invalid("D2_FILES", d2.source, bad, ext, count)
    mock = SimpleNamespace(data=SimpleNamespace(root=ROOT/"tmp"/"unused"), m={"control": 1, "policy": 1})
    def held(accepted=True):
        x = ml02.report(mock, None, dict(accepted=accepted, reasons=[]))
        assert "dossier" not in x and x["plan"]["digest"] is None
        assert not x["realExecution"] and not x["accepted"] and x["realPassed"] is None
        assert not x["actions"] and x["task"] is None
        return x
    held(False)
    with patch.object(ml02, "DECISION_SHA", "0" * 64):
        assert not held()["priorReview"]["completed"]
    with patch.object(ml02, "AUDIT", "reports/ML02/D2/no-such-audit"):
        assert not held()["priorReview"]["completed"]
    for key in d2.PINS:
        with patch.dict(d2.PINS, {key: "0" * 64}):
            assert held()["priorReview"]["completed"]
    return dict(counts=detail["counts"], origin=origin, disk=detail["disk"], host=detail["host"],
                pins=d2.PINS, failedClosed=list(d2.PINS) + ["ML01", "owner", "D1 audit"],
                designRejections=15, byteBoundary=[-1, 0, 1])


def inspect_api(inst, rootname, log):
    service = inst.start(entry(rootname))
    origin = service["url"].rstrip("/")
    assert origin.startswith("http://127.0.0.1:")
    headers = {"Origin": origin, "Content-Type": "application/json", "X-ML01-Build": BUILD}

    def call(path, body=None, page=None, expected=200):
        client = http.client.HTTPConnection("127.0.0.1", int(origin.split(":")[-1]), timeout=8)
        try:
            h = dict(headers)
            if page:
                h["X-ML02-Page"] = str(page)
            client.request("POST" if body else "GET", "/api/v1/" + path,
                           json.dumps(body) if body else None, h)
            response = client.getresponse()
            item = json.loads(response.read())
            log["http"].append(dict(path=path, page=page, status=response.status,
                                    action=body.get("action") if body else None))
            assert response.status == expected, (path, response.status, item.get("code"))
            return item
        finally:
            client.close()
    token = call("session/pair", {"code": inst.call("open")["code"]})["token"]
    headers["Authorization"] = "Bearer " + token
    initial = call("bootstrap")
    x = initial["verification"]["ML02"]
    assert x["priorReview"]["completed"] and initial["verification"]["ML01"]["accepted"]
    assert x["revision"] is None and x["realPassed"] is None and not x["accepted"]
    assert all(not r["evidence"] and not r["metric"] and r["state"] == "未验证" for r in x["steps"])
    assert x["dossier"] == d2.dossier() and not x["realExecution"]
    assert not x["plan"]["executable"] and not x["plan"]["frozen"] and x["plan"]["passed"] is None
    log["plan"] = x["plan"]
    for other in [call("verification/ML02"), call("handoff")["verification"]["ML02"]]:
        assert other | {"observedAt": x["observedAt"]} == x
    for i in range(1, 20):
        state = call("bootstrap", page=i)
        y = state["verification"]["ML02"]
        assert y["plan"] == x["plan"] and y["priorReview"] == x["priorReview"]
        assert y["controlVersion"] == x["controlVersion"] and not y["actions"]
        assert ("dossier" in y) == (i in {1, 9, 10, 11, 12, 13, 14, 18, 19})
        assert ("plannedPartitions" in y) == (i == 8)
        if "dossier" not in y:
            assert "RadixArk" not in json.dumps(state)
    call("bootstrap", page=20, expected=422)
    for action in ("d2.approve", "ml02.plan.freeze", "ml02.unit.run", "ml02.review.record",
                   "d1.record", "model.download", "inference", "training.start", "quantize", "deploy"):
        err = call("preflights", {"action": action, "params": {}}, expected=403)
        assert err["code"] == "FEATURE_OFF"
    after = call("bootstrap")
    assert initial["cursor"] == after["cursor"] and not after["history"]
    log["cursors"] = [initial["cursor"], after["cursor"]]


if __name__ == "__main__":
    verify_installation()
    name = "run-" + uid()
    folder = restrict(ROOT / "reports/ML02" / ("d2-" + name[4:]))
    print(folder, flush=True)
    instance = target(name)
    log = dict(at=time.time(), version=digest(checked(ROOT/"config/version.json").read_bytes()),
               name=name, http=[], passed=False)
    try:
        log["offline"] = offline()
        inspect_api(instance, name, log)
        log["passed"] = True
    finally:
        if not lock_free(instance.lock):
            assert instance.call("exit")["verified"]
            for _ in range(70):
                if lock_free(instance.lock):
                    break
                time.sleep(0.07)
        log["released"] = lock_free(instance.lock)
        put(folder / "checks.json", log)
        assert log["released"]
    print("OK", len(log["http"]), log["plan"])
