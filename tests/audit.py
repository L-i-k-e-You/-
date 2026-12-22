"""Read-only cross-check on one selected run. Does not run services."""

import json
from pathlib import Path
import sqlite3
import statistics
import sys
import zipfile

sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend.launcher import verify_installation, ROOT
from backend.platform_win import digest, checked, lock_free, put, BUILD, WEB, restrict
from backend.api import asset_map
from backend.evidence import GPU, PINS, status
from backend.storage import INPUT

root = ROOT / "reports/ML01"


def read(p):
    return json.loads(checked(p).read_bytes())


verify_installation()
asset_map()
ui, checks, protocol, demo = sys.argv[1:]
web = read(root / ui / "ui.json")
http = read(root / protocol / "protocol.json")
faults = [json.loads(line) for line in (root / checks / "checks.jsonl").read_text("utf-8").splitlines()]
cases = {c["case"]: c for c in faults}
assert web["build"] == read(ROOT / "config/web.json")
assert not web["bad"] and "failed" not in web and len(web["pages"]) == 19
assert status()["ownerSource"] and status()["gpuSource"]
assert http["build"] == cases["environment"]["build"] == BUILD
assert http["success"] and cases["environment"]["input"] == INPUT
assert all("exception" not in f for f in faults)
assert cases["M10-resume"]["values"] == list(range(1, 101))
assert cases["M19-restore"]["epoch"] != cases["M10-resume"]["epoch"]
r8 = read(root / "R8.json")
assert all(
    item["R8"] and digest(checked(ROOT / "dashboard" / item["name"]).read_bytes()).upper() == item["hash"]
    for item in r8
)
legacy = read(root / demo / "output/F6/runs.jsonl")
assert not legacy["bad"] and any("C23" in s for s in legacy["log"])


def stats(nums):
    return dict(count=len(nums), min=min(nums), median=round(statistics.median(nums), 3), max=max(nums))


def db_check(folder):
    path = checked(folder / "ledger.db")
    assert lock_free(folder / "service.lock")
    db = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
    try:
        units = [row[0] for row in db.execute("select number from units order by number")]
        if folder.name == ui:
            assert units == list(range(1, 101))
        assert db.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not db.execute("PRAGMA foreign_key_check").fetchone()
        records = {
            t: [json.loads(r[0]) for r in db.execute(f"select body from {t}")]
            for t in ["tasks", "attempts", "releases", "operations", "checkpoints", "events"]
        }
        assert not any(a["status"] == "accepted" for a in records["operations"])
        assert all(r["process"] and r["locks"] and r["gpu"] == "unused" for r in records["releases"])
        if folder.name == ui:
            put(
                root / ui / "ledger.json",
                dict(
                    values=units,
                    total=sum(units),
                    **{
                        k: [
                            {key: v for key, v in row.items() if key not in ("signature", "birth", "pid")}
                            for row in values
                        ]
                        for k, values in records.items()
                    },
                ),
            )
        return dict(
            units=len(units),
            total=sum(units),
            counts={k: len(v) for k, v in records.items()},
            saveMs=stats([p["saveMs"] for p in records["checkpoints"]])
            if records["checkpoints"]
            else None,
            outcomeMs=stats(
                [
                    round((o["updatedAt"] - o["acceptedAt"]) * 1000, 2)
                    for o in records["operations"]
                    if o["action"] in ("task.save_exit", "safety.yield")
                ]
            )
            if folder.name == ui
            else None,
        )
    finally:
        db.close()


result = dict(
    build=BUILD,
    r8Matching=len(r8),
    input=INPUT,
    front=web["build"],
    version=read(ROOT / "config/version.json"),
    ui=ui,
    protocol=protocol,
    checks=checks,
    demo=demo,
    db=db_check(ROOT / "tmp" / ui),
    formal="excluded: isolated regression",
    httpCount=len(http["calls"]),
    browser=web["browser"],
    startupMs=[web["coldMs"], *http["coldMs"]],
    yieldMs=[http["emergencyMs"], web["emergencyMs"]],
    restartMs=http["restartMs"],
    bootstrapMs=stats(
        [c["ms"] for c in http["calls"] if c["path"] == "bootstrap" and c["status"] == 200]
    ),
    recoveryMs=stats([f["recoveryMs"] for f in faults if "recoveryMs" in f]),
    forcedMs=cases["M16-forced"]["jobExitMs"],
)
put(root / ui / "audit.json", result)
print(json.dumps({k: v for k, v in result.items() if k not in ("front", "version")}, ensure_ascii=False))
archive = restrict(ROOT / "backups") / (BUILD + "-" + ui[4:12] + ".zip")
with zipfile.ZipFile(archive, "x", zipfile.ZIP_DEFLATED) as z:
    for pattern in [
        GPU,
        "backend/*.py",
        "workers/selfcheck/*.py",
        "config/requirements.txt",
        "config/version.json",
        "config/web.json",
        "config/owner.json",
        "dashboard/dist-local/**/*",
        "dashboard/local/*",
        "tests/*.py",
        "tests/*.mjs",
        "tests/*.cjs",
        "启动维多利加研究中心.cmd",
        "备份维多利加研究中心.cmd",
    ]:
        for path in ROOT.glob(pattern):
            if checked(path).is_file():
                z.write(path, path.relative_to(ROOT))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for path,sha in PINS.items():
        assert digest(z.read(path)) == sha
    for path, sha in result["version"]["files"].items():
        assert digest(z.read(path)) == sha
    for path, sha in result["front"]["files"].items():
        assert digest(z.read("dashboard/dist-local/" + path)) == sha
print(archive.name, digest(archive.read_bytes()))
