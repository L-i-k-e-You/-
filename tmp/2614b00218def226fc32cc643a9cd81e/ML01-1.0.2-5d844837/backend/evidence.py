"""Read only release-pinned records. A test receipt never authorizes work."""
import json
from .platform_win import ROOT, BUILD, checked, digest

GPU = "reports/ML01/M17-cb9767633310f8362714b3b0a98bf057.json"
OWNER = "config/owner.json"
PINS = {GPU: "ef2220e94fa7fb66e1df0de07e493ff37f37ebc771198b51c82dccce04dd7cf5", OWNER: "66e31e4bc20e1939f98031fcad2a325c3c57415ca9b3aba2636b8e4d8e8e9561"}


def read_record(name):
    try:
        raw = checked(ROOT / name).read_bytes()
        if digest(raw) == PINS[name]:
            record = json.loads(raw)
            if record["build"] == BUILD:
                return record
    except (ValueError, OSError, KeyError, TypeError):
        pass
    return {}


def status():
    owner = read_record(OWNER)
    receipt = read_record(GPU)
    gpu = False
    if receipt.get("success") is True:
        cases = receipt["results"]
        try:
            gpu = (
                [r["mode"] for r in cases] == ["crash", "yield", "finish"]
                and all(r["verified"] and r["missingRejected"] for r in cases)
                and all(digest(checked(ROOT / folder / f).read_bytes()) == receipt["hashes"][f]
                        for folder, f in [("tests", "gpu_worker.py"), ("tests", "gpu_probe.py"),
                                          ("backend", "platform_win.py")])
            )
        except (OSError, ValueError, KeyError):
            gpu = False
    reasons = []
    if not gpu:
        reasons.append("M17 设备释放证据待核")
    if not owner:
        reasons.append("M22 本人确认记录待核")
    # No whole-release decision has been issued for this build.
    reasons.append("ML01 整体验收未确认")
    return dict(
        accepted=not reasons, build=BUILD, reasons=reasons,
        status="证据待核" if not (owner and gpu) else "待整体验收",
        gpu="无模型小任务已验证" if gpu else "待核",
        gpuSource=GPU if gpu else None,
        owner="本人已确认 PDF 操作验收（1.0.1）" if owner else "待核",
        ownerSource=OWNER if owner else None,
        evidence="reports/ML01/验收记录.md",
    )
