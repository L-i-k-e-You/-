"""Read-only ML02 contract. Only the isolated test Center supplies a fixture."""

import json
import re

from . import d2
from .platform_win import ROOT, checked, digest
from .storage import now

INTEGRATION = "ML02-D3.0"
DECISION = "config/ml02-d01-owner.json"
DECISION_SHA = "54f670f82936f6cefd703c641ccf18d8a2dc76dd659f4bf9f31e989f789d8aaf"
AUDIT = "reports/ML02/browser-9336d36db8816348dd4df0900bced0ee/audit.json"
CONTRACT = 1
STEPS = (
    ("实验预案", 9, ("范围与判据",)),
    ("来源与编码", 9, ("同源证明", "输入对齐")),
    ("投影映射", 11, ("坐标映射", "零增量", "已知增量")),
    ("对照包 N0", 11, ("构建", "加载", "实推", "释放")),
    ("训练端对照", 9, ("有效更新", "G0/G1")),
    ("断点恢复", 10, ("冷载", "恢复对照")),
    ("交付端对照", 12, ("合并副本", "构建", "加载", "实推", "N0/N1")),
    ("回退原包 O", 13, ("候选退出", "原包加载", "原包实推", "释放")),
)
ROLES = {
    1: "summary",
    8: "metadata",
    9: "configuration",
    10: "monitor",
    11: "build",
    12: "comparison",
    13: "artifacts",
    14: "policy",
    18: "overview",
    19: "handoff",
}


def prior_review():
    """This historical decision never sets the experiment or ML02 verdict."""
    try:
        raw = checked(ROOT / DECISION).read_bytes()
        if digest(raw) == DECISION_SHA:
            item = json.loads(raw)
            audit = checked(ROOT / AUDIT).read_bytes()
            if (
                item["integration"] == "ML02-D1.1"
                and item["decision"] == "completed"
                and digest(audit) == item["auditSHA256"]
                and json.loads(audit)["version"] == item["versionSHA256"]
            ):
                return {
                    "completed": True,
                    "status": "D0、D1 无模型接入本人验收已完成",
                    "baseline": item["integration"],
                    "date": item["recordedOn"],
                    "record": DECISION,
                }
    except (OSError, TypeError, KeyError, ValueError):
        pass
    return {"completed": False, "status": "D0、D1 本人验收记录待核"}


def isolated(root):
    return root.parent == ROOT / "tmp" and bool(re.fullmatch("d1-[a-f0-9]{32}", root.name))


def mode(c):
    return "fixture" if isolated(c.data.root) and hasattr(c, "fixture") else "local"


def for_page(snapshot, page):
    """Minimise the shared snapshot on non-participating routes. Never grant by page."""
    if not 1 <= page <= 19:
        raise ValueError("PAGE")
    if page in ROLES and page != 8:
        return snapshot
    tech = snapshot["verification"]["ML02"]
    fields = (
        "integration",
        "contract",
        "mode",
        "status",
        "priorReview",
        "experimentId",
        "revision",
        "accepted",
        "realExecution",
        "personaTraining",
        "realPassed",
        "controlVersion",
        "policyVersion",
        "observedAt",
    )
    summary = {k: tech[k] for k in fields}
    summary.update(viewOnly=True, actions=[], steps=[], comparisons=[], artifacts=[])
    if tech.get("conditionalTrial"):
        summary.update(conditionalTrial=True,inputDigest=tech["inputDigest"])
    if "plan" in tech:
        summary["plan"] = tech["plan"]
    if page == 8:
        summary["manifest"] = tech["manifest"]
        if "dossier" in tech:
            summary["plannedPartitions"] = len(tech["dossier"]["draft"]["partitions"])
    snapshot["verification"]["ML02"] = summary
    snapshot["history"] = [t for t in snapshot["history"] if t["kind"] == "selfcheck"]
    snapshot["events"] = [e for e in snapshot["events"] if not e["kind"].startswith("d1.")]
    snapshot["operations"] = [o for o in snapshot["operations"] if not o["action"].startswith("d1.")]
    for cap in snapshot["capabilities"]:
        cap["ml02"]["actions"] = []
    return snapshot


def report(c, sid, ml01):
    reasons = [*ml01["reasons"], "真实实验、训练、合并、量化和推理未授权。"]
    result = {
        "integration": INTEGRATION,
        "contract": CONTRACT,
        "accepted": False,
        "status": "未验证",
        "realExecution": False,
        "personaTraining": False,
        "realPassed": None,
        "ownerDecision": None,
        "priorReview": prior_review(),
        "mode": "local",
        "reasons": reasons,
        "experimentId": None,
        "revision": None,
        "revisions": [],
        "technicalVerdict": "技术验证未执行",
        "rollbackState": "未执行",
        "releaseState": "不适用",
        "current": None,
        "checked": None,
        "actions": [],
        "task": None,
        "manifest": None,
        "artifacts": [],
        "comparisons": [],
        "steps": [],
        "controlVersion": c.m["control"],
        "observedAt": now(),
        "next": "无真实实验，V0–V7 均未执行。",
        "inputDigest": None,
        "collaboration": "未接入 · 额度未知",
        "deadline": None,
        "fault": None,
        "policyVersion": c.m["policy"],
    }
    for i, (title, page, needs) in enumerate(STEPS):
        result["steps"].append(
            {
                "stepId": f"V{i}",
                "title": title,
                "nextPage": page,
                "stepVersion": 1,
                "state": "未验证",
                "requiredEvidence": list(needs),
                "missingEvidence": list(needs),
                "evidence": [],
                "units": [],
                "invalidatedBy": None,
                "metric": None,
                "lastCheckpointRef": None,
            }
        )
    if mode(c) == "fixture":
        c.fixture(result, sid, ml01)
    else:
        d2.attach(result, ml01)
        if hasattr(c, "present_ml02"):
            c.present_ml02(result, sid, ml01)
    return result


def page_capabilities(pages, state):
    for page in pages:
        i = page["page"]
        if i == 18 and state.get("realExecution") and state.get("conditionalTrial"):
            page["reason"] = state["current"] or state["technicalVerdict"]
        page["ml02"] = {
            "role": ROLES.get(i, "isolated"),
            "mode": state["mode"],
            "revision": state["revision"],
            "planRevision": state.get("plan", {}).get("revision"),
            "experimentId": state["experimentId"],
            "realExecution": state["realExecution"],
            "purpose": "仅技术验证",
            "actions": [a["action"] for a in state["actions"] if a["page"] == i and not a["reason"]],
        }
    return pages
