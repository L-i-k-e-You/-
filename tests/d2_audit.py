"""Audit D2 and D1 runs and archive the program only. Never reads state."""

import json
import re
import sqlite3
import sys
import zipfile
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend.api import asset_map
from backend.evidence import status
from backend.launcher import verify_installation
from backend.ml02 import INTEGRATION
from backend.platform_win import ROOT, checked, digest, lock_free, put

verify_installation()
asset_map()
assert status()["accepted"]
folder = ROOT / "reports/ML02"
from backend.d2 import PINS, dossier
api, ui, old, review = sys.argv[1:]
assert re.fullmatch("d2-[0-9a-f]{32}", review)
for name, prefix in zip((api, ui, old), ("d1-", "browser-", "check-")):
    assert re.fullmatch(prefix + "[0-9a-f]{32}", name)


def read(p):
    return json.loads(checked(p).read_bytes())


def sha(p):
    return digest(checked(p).read_bytes())


def one(pattern):
    (item,) = (folder / old).glob(pattern)
    return item


version = read(ROOT / "config/version.json")
front = read(ROOT / "config/web.json")
checks = read(folder / api / "checks.json")
pages = read(folder / ui / "ui.json")
startup = read(one("startup-*.json"))
protocol = read(one("protocol-*/protocol.json"))
prior = read(one("run-*/ui.json"))
assert checks["passed"] and checks["version"] == sha(ROOT / "config/version.json")
assert pages["success"] and not pages["errors"] and not prior["bad"] and "failed" not in prior
assert pages["front"] == front == prior["build"] and front["integration"] == INTEGRATION
assert len(prior["pages"]) == 19 and len(startup["cold"]) == 2 and protocol["success"]
assert pages["formalCursor"][0] == pages["formalCursor"][1]
modes = Counter(r["mode"] for r in pages["routes"])
assert modes == {"local": 19, "fixture": 19, "offline": 19, "demo": 19}
for mode in modes:
    assert sorted(r["id"] for r in pages["routes"] if r["mode"] == mode) == list(range(1, 20))
d2 = read(folder / review / "checks.json")
assert d2["passed"] and d2["released"] and d2["version"] == checks["version"]
assert d2["cursors"][0] == d2["cursors"][1]
assert d2["offline"]["pins"] == PINS and dossier()["disk"] == d2["offline"]["disk"]
assert d2["plan"]["digest"] == pages["planDigest"]
assert all(row.get("planDigest") == (pages["planDigest"] if row["mode"] == "local" else None)
           for row in pages["routes"])
assert len(d2["http"]) == 35 and sum(row["status"] == 403 for row in d2["http"]) == 10
locks = []
for name in [
    api,
    d2['name'],
    protocol["name"],
    prior["name"],
    *[k for k in pages if re.fullmatch("(d1|run)-[0-9a-f]{32}", k)],
]:
    assert re.fullmatch("(d1|run)-[0-9a-f]{32}", name)
    root = checked(ROOT / "tmp" / name)
    assert (root / "service.lock").is_file() and lock_free(root / "service.lock")
    locks.append(name)
    db = sqlite3.connect(checked(root / "ledger.db").as_uri() + "?mode=ro", uri=True)
    try:
        assert db.execute("pragma integrity_check").fetchone()[0] == "ok"
        assert not db.execute("pragma foreign_key_check").fetchone()
        if name == d2["name"]:
            for table in ("tasks", "attempts", "units", "checkpoints"):
                assert db.execute("select count(*) from " + table).fetchone()[0] == 0
            # The launcher requests safety.yield on exit, after the read-only cursor check.
            assert [(op["action"], op["status"], op["taskId"])
                    for op in (json.loads(row[0]) for row in db.execute("select body from operations"))
                    ] == [("safety.yield", "succeeded", None)]
        if name == prior["name"]:
            numbers = [x[0] for x in db.execute("select number from units order by number")]
            assert numbers == list(range(1, 101))
        if name.startswith("d1-"):
            for table in ["tasks", "attempts"]:
                assert db.execute("select count(*) from " + table).fetchone()[0] == 3
            assert not db.execute("select * from units").fetchall()
            assert not db.execute("select * from checkpoints").fetchall()
            if name != api:
                oid = pages["receipt"]["operationId"]
                op = json.loads(
                    db.execute("select body from operations where id=?", (oid,)).fetchone()[0]
                )
                assert op["taskId"] == pages["receipt"]["taskId"] and op["status"] == "succeeded"
    finally:
        db.close()

original = read(folder / "D0-D1/基线.json")
changed = {p for p, h in original.items() if sha(ROOT / p) != h.lower()}
assert changed == {"config/version.json", "config/web.json"}, changed
r8 = read(ROOT / "reports/ML01/R8.json")
assert all(sha(ROOT / "dashboard" / i["name"]) == i["hash"].lower() for i in r8)
assert sha(ROOT / "backups/ML01-1.0.2-5c475b3b.zip") == "450a473f592707c486719108e2ba60135f32c1fc1830ad1995143d1371f9b2df"
assert sha(ROOT / "backups/ML02-D1.1-9336d36d.zip") == "184b105f82589c10112120d59e58b8b227e00bb2e254da9cfabbd9b8aea4d270"
assert sha(folder / "D0-D1/交付记录.md") == "9cfd6766ff5b9f4652f550b984fd78b96e8ef1a7cf38bb3cdd89d27b601091f1"
registered = read(folder / "D0-D1/本人验收登记复核.json")
base = ROOT / "backups/ML02-D1.1-R1.zip"
assert sha(base) == registered["archiveSHA256"] == "a74b59fcfd863bf344689649bc03ab1f7cdb1d8dc1123c83e32ce6ce16acbde5"
with zipfile.ZipFile(base) as z:
    assert z.testzip() is None
    before = {n: digest(z.read(n)) for n in z.namelist()}
    assert before["config/version.json"] == registered["version"]
    for p, h in json.loads(z.read("config/version.json"))["files"].items():
        assert before[p] == h
    for p, h in json.loads(z.read("config/web.json"))["files"].items():
        assert before["dashboard/dist-local/" + p] == h

names = {p for p in before if not p.startswith("dashboard/dist-local/")}
names.update(version["files"])
names.update("dashboard/dist-local/" + p for p in front["files"])
names.update(PINS)
names.update(["dashboard/local/D2Plan.vue", "tests/d2_checks.py", "tests/d2_audit.py"])
current = {n: sha(ROOT / n) for n in sorted(names)}
delta = sorted(n for n in before if n in current and before[n] != current[n])
assert set(delta) == {
    "backend/api.py", "backend/ml02.py", "dashboard/local/build.mjs", "dashboard/local/App.vue",
    "dashboard/local/LocalPage.vue", "dashboard/local/Technical.vue", "dashboard/local/technical.ts",
    "dashboard/dist-local/index.html", "config/web.json", "config/version.json", "tests/d1_ui.cjs",
}, delta
added = sorted(set(current) - set(before))
removed = sorted(set(before) - set(current))
# Dry-run with the old manifest only; do not extract into the live installation.
restored = {n: h for n, h in current.items() if n not in added}
restored.update({n: before[n] for n in delta + removed})
assert restored == before
archive = ROOT / "backups" / (INTEGRATION + "-" + ui[8:16] + ".zip")
with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
    for n in sorted(names):
        z.write(checked(ROOT / n), n)
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    assert {n: digest(z.read(n)) for n in z.namelist()} == current
result = {
    "integration": INTEGRATION,
    "ownerScope": "D0-D1 only",
    "plan": d2["plan"],
    "review": review,
    "d2Http": len(d2["http"]),
    "rollback": base.name,
    "rollbackSHA256": sha(base),
    "ml01": status(),
    "acceptedML02": False,
    "version": sha(ROOT / "config/version.json"),
    "front": front,
    "api": api,
    "browser": ui,
    "regression": old,
    "modes": dict(modes),
    "serviceLocksReleased": locks,
    "ml01Http": len(protocol["calls"]),
    "d1Http": len(checks["http"]),
    "numberCount": len(numbers),
    "total": sum(numbers),
    "r8": len(r8),
    "f6": sum(p.startswith("output/F6/") for p in original),
    "unchanged": len(original) - len(changed),
    "modified": delta,
    "added": added,
    "replacedAssets": removed,
    "rollbackManifestMatches": len(before),
    "archive": archive.name,
    "archiveSHA256": sha(archive),
    "program": current,
    "evidence": {
        p.relative_to(folder).as_posix(): sha(p)
        for source in (api, ui, old, review)
        for p in (folder / source).rglob("*")
        if p.is_file()
    },
}
put(folder / ui / "audit.json", result)
print(
    json.dumps(
        {k: v for k, v in result.items() if k not in ["program", "evidence", "ml01", "front"]},
        ensure_ascii=False,
    )
)
