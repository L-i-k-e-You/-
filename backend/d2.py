"""Read-only D2 dossier. No model paths, network, execution or ledger writes."""
import json
import re

from .platform_win import ROOT, checked, digest

PLAN = "config/ml02-d2.json"
DIR = "reports/ML02/D2/"
PINS = {
    PLAN: "99f008ccaa8e5b83593c65eb857cd6a44d8991ef620cfc2aaf35f78982d3e906",
    DIR + "公开元数据.json": "d98cf833e6f1df0dc5c404398b474c0e7daf63def04eff10b0906bb4d460be33",
    DIR + "工具与草稿组件.json": "cd78c66c303a5f4122a8b3fc305c4109b0eec86aaf8cdfcb0cfe613de4aea96a",
    DIR + "环境快照.json": "9dff58d068f1891293815047913f865603563bd8acd39d1564d4c9b188f3e33e",
    DIR + "工具环境.json": "484d3e6419b9cb221ba2fe62781c34a4b65d79235a39e21099c50cc4b3275f03",
    DIR + "NVFP4公开索引摘要.json": "d46dea0b94a94eb6873c896172b77ff058d017f8333d03fc46d1f97dcc0c9b25",
    DIR + "上游核对.json": "7c3a8d3658ed6e4c8beeb3e0c16d015510a7cc8d0015ef86bcc43104fd0c9579",
}


def pinned(path):
    raw = checked(ROOT / path).read_bytes()
    if digest(raw) != PINS[path]:
        raise ValueError("D2_EVIDENCE")
    return json.loads(raw)


def design(p, config):
    r, t = p["rubric"], p["training"]
    denominator = r["families"] * r["conditions"]
    layers = [i for i, kind in enumerate(config["layer_types"]) if kind == "full_attention"]
    granted = {k for k, allowed in p["permissions"].items() if allowed}
    if not (
        granted == {"publicMetadata", "projectInventory", "offlineChecks"}
        and all(p[key] is None for key in ("window", "inputManifest", "tokenEvidence",
                                           "maskEvidence", "runtimeEvidence"))
        and [s["name"] for s in p["partitions"]] == ["探索", "训练", "开发验证", "技术留出"]
        and r["conditions"] == 2 and 2 <= r["minNet"] <= denominator
        and r["unknown"] > 0 and r["unrelated"] > 0 and r["repeats"] == 1
        and 0 < r["minRetentionPercent"] <= 100
        and layers == t["layers"] and t["projections"] == ["Q", "K", "V", "O"]
        and t["steps"] >= t["saveEvery"] > 0 and t["steps"] % t["saveEvery"] == 0
        and p["budget"]["totalMinutes"] >= p["budget"]["unitMinutes"] > 0
        and p["budget"]["exitMinutes"] > 0
    ):
        raise ValueError("D2_DRAFT")
    return dict(ruleCount=denominator, total=denominator + r["unknown"] + r["unrelated"],
                maxBaseline=denominator - r["minNet"], targets=len(layers) * len(t["projections"]),
                microBatches=t["steps"] * t["accumulate"])


def source(repo, suffix, count):
    files = [{"path": k, "bytes": f["bytes"], "sha256": f["sha256"]}
             for k, f in sorted(repo["files"].items()) if k.endswith(suffix)]
    if len(files) != count or any(
        f["bytes"] <= 0 or not re.fullmatch("[0-9a-f]{64}", f["sha256"] or "") for f in files
    ):
        raise ValueError("D2_FILES")
    return dict(repo=repo["repo"], revision=repo["revision"], license=repo["license"],
                files=files, bytes=sum(f["bytes"] for f in files),
                companions=sorted(k for k in repo["files"] if not k.endswith(suffix)))


def provenance(q, g, n, lineage, index):
    # A common name, auxiliary sync or matching text configuration cannot identify converter input.
    mixed = [k for k, v in q["model.safetensors.index.json"]["summary"].items()
             if v.get("other") and v.get("mtp")]
    changed = next(x["changed"] for x in q["log"] if x["id"] == lineage["auxSync"])
    if (n["revision"] != index["rev"] or n["repo"] != index["repo"] or
            n["files"][index["file"]]["sha256"] != index["sha256"]):
        raise ValueError("D2_INDEX")
    mixed_n = [k for k, v in index["counts"].items() if v.get("other") and v.get("mtp")]
    missing = []
    for side in ("gguf", "nvfp4"):
        item = lineage[side]
        for field in ("backbone", "receipt", "toolRevision"):
            size = 64 if field == "receipt" else 40
            if not re.fullmatch(f"[0-9a-f]{{{size}}}", item[field] or ""):
                missing.append(side + "." + field)
    g_rev, n_rev = [lineage[k]["backbone"] for k in ("gguf", "nvfp4")]
    if g_rev and n_rev and g_rev != n_rev:
        missing.append("revisionEquivalence")
    if not lineage["localManifest"]:
        missing.append("localManifest")
    return dict(familyMatch=g["base"] == n["base"] == [q["repo"]],
                configMatch=q["config.json"]["summary"]["text_config"] == n["config.json"]["summary"]["text_config"],
                mixedChanged=sorted(set(mixed).intersection(changed)), missing=missing,
                nvMixedChanged=sorted(set(mixed_n).intersection(n["log"][-1]["changed"])),
                commonBackbone=None, auxiliaryOnly=lineage["auxSync"],
                checkpoint=q["revision"], localVerified=False)


def space(budget, free, gguf, nvfp4, drafter):
    # Exact public counts for this list, explicit provisional sizes for unbuilt files.
    gb = 10**9
    parts = dict(gguf=gguf, nvfp4=nvfp4, mergeCopy=nvfp4, drafter=drafter,
                 builds=round(2 * budget["packGB"] * gb), original=round(budget["originalGB"] * gb),
                 temporary=round(budget["temporaryGB"] * gb), failure=round(budget["failureGB"] * gb),
                 reserve=round(budget["reserveGB"] * gb))
    if min(parts.values()) <= 0:
        raise ValueError("D2_BUDGET")
    required = sum(parts.values())
    return dict(parts=parts, free=free, required=required, gap=max(0, required-free),
                measuredPeak=None, schedulable=False)


def dossier():
    p = pinned(PLAN)
    public = pinned(DIR + "公开元数据.json")
    tools = pinned(DIR + "工具与草稿组件.json")
    system = pinned(DIR + "环境快照.json")
    env = pinned(DIR + "工具环境.json")
    index = pinned(DIR + "NVFP4公开索引摘要.json")
    links = pinned(DIR + "上游核对.json")
    q, g, n = public["repos"]
    origin = provenance(q, g, n, p["lineage"], index)
    candidates = [source(g, ".gguf", 2), source(n, ".safetensors", 11)]
    drafter = tools["drafter"]
    if links["python"]["requirement"] != 'requires-python = ">=3.9,<3.15"':
        raise ValueError("D2_PYTHON_RANGE")
    for repo, page in zip((q, g, n, drafter), links["pages"], strict=True):
        expected = f"https://huggingface.co/{repo['repo']}/tree/{repo['revision']}"
        if page["tree"].split("/UD-Q4_K_XL")[0] != expected:
            raise ValueError("D2_UPSTREAM")
    costs = [sum(f["bytes"] for f in repo["files"].values()) for repo in (g, n)]
    disk = space(p["budget"], system["projectDiskFreeBytes"], *costs,
                 sum(f["size"] for f in drafter["files"]))
    versions = {k.lower(): v for k, v in env["packages"].items()}
    python = env["python"].split()[0]
    gpu = next(x for x in system["displayRegistry"] if x["DriverDesc"].startswith("NVIDIA "))
    host = dict(at=system["observed"], os=system["os"]["Version"], cpu=system["cpu"]["Name"],
                ram=system["ramBytes"], gpu=gpu["DriverDesc"], driver=gpu["DriverVersion"],
                vram=gpu["HardwareInformation.qwMemorySize"], python=python,
                pythonCompatible=(3, 9) <= tuple(map(int, python.split(".")[:2])) < (3, 15),
                packages={k: versions.get(k) for k in
                          ("torch", "transformers", "peft", "gguf", "unsloth", "tokenizers", "tiktoken")})
    blockers = {
        "V0": ["输入版本与分区隔离证据", "独立保管与评分器", "噪声校准与退出实测", "独占窗口与执行许可"],
        "V1": ["共同主干与转换链", "本机分片摘要与许可核准", "训练模板和 Basalt 真实 ID",
               "逐 token 标签与因果位移", "独立工具链与实测能力"],
    }
    if disk["gap"]:
        blockers["V0"].append("拟定磁盘预算缺口")
    if not host["pythonCompatible"]:
        blockers["V1"].append("控制环境 Python 不符候选要求")
    return dict(draft=p, counts=design(p, q["config.json"]["summary"]["text_config"]),
                sources=candidates, origin=origin, host=host, disk=disk, missing=blockers,
                tools=tools["tools"], drafter=dict(repo=drafter["repo"], revision=drafter["revision"]),
                evidence=PINS.copy(), published=public["time"])


def attach(result, ml01):
    if result["mode"] == "fixture":
        return
    header = {"status": "D2 依据待核", "revision": None, "digest": None,
              "frozen": False, "executable": False, "passed": None}
    result["plan"] = header
    try:
        detail = dossier()
        if not ml01["accepted"] or not result["priorReview"]["completed"]:
            raise ValueError("PRIOR")
    except (OSError, ValueError, TypeError, KeyError, StopIteration, IndexError):
        result["next"] = "D2 预案、来源或前置依据待核。V0–V7 均未执行。"
        result["reasons"].append(result["next"])
        return
    header.update(status="D2 草案 · 同源待证", revision=detail["draft"]["revision"],
                  digest=digest(json.dumps(PINS, sort_keys=True).encode()))
    result["dossier"] = detail
    result["next"] = "V0–V7 均未执行。先核对 V0 预算与 V1 主干来源，不下载、不运行。"
    for step in result["steps"][:2]:
        needs = (["分区与判据核定", "预算和授权"] if step["stepId"] == "V0"
                 else ["共同主干", "实际 ID 与掩码", "工具链"])
        step.update(requiredEvidence=needs, missingEvidence=needs.copy())
    result["reasons"].append("V0 未冻结，V1 共同主干、真实 ID 和掩码未验证。")
