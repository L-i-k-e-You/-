"""Non-executable receipt fixtures. Never imported by the production service."""

import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend import evidence, ml02
from backend.control import IDLE, Center, Denied
from backend.launcher import Instance, verify_installation
from backend.platform_win import ROOT, digest, encode, restrict, uid
from backend.storage import now

EXPERIMENT = "D1-EX"
REVISIONS = {1: "N0 只有构建回执", 2: "交付失败与原包回退"}
UNITS = {
    "N0.build": (1, "V3", 11, "登记 N0 构建回执", "构建完成"),
    "N1.compare": (2, "V6", 12, "登记 V6 失败回执", "交付未保留收益"),
    "O.restore": (2, "V7", 13, "登记 V7 回退回执", "原包已恢复"),
}
SELECT, RECORD, RECONNECT = "d1.select", "d1.record", "d1.reconnect"
ACTIONS = (SELECT, RECORD, RECONNECT)


def fingerprint(rev):
    return digest(encode([ml02.INTEGRATION, EXPERIMENT, rev, REVISIONS[rev], UNITS, ml02.STEPS]))


def params(rev, step, unit):
    return {
        "experimentId": EXPERIMENT,
        "revision": rev,
        "inputDigest": fingerprint(rev),
        "stepId": step,
        "unitId": unit,
    }


class FixtureCenter(Center):
    def __init__(self, root, delay=0.65):
        if not ml02.isolated(root):
            raise ValueError("FIXTURE_SCOPE")
        super().__init__(root, delay)
        self.inject = None  # In-process fault tests only. No HTTP or CLI option.
        if "d1" not in self.m:
            with self.data.tx():
                self.m["d1"] = {
                    "active": 1,
                    "version": 1,
                    "at": now(),
                    "tasks": {},
                    "fault": None,
                    "reconnected": False,
                    "inputs": [fingerprint(i) for i in REVISIONS],
                }
                self.data.event("d1.init")
        if self.lab["inputs"] != [fingerprint(i) for i in REVISIONS]:
            raise ValueError("FIXTURE_VERSION")

    @property
    def lab(self):
        return self.m["d1"]

    def revision(self, t):
        return dict(super().revision(t), fixtureVersion=self.lab["version"])

    def args(self, action, p):
        if action not in ACTIONS:
            return super().args(action, p)
        if not isinstance(p, dict) or type(p.get("revision")) is not int:
            raise Denied("REQUEST", 422)
        rev = p["revision"]
        if rev not in REVISIONS or not isinstance(p.get("unitId"), str):
            raise Denied("REQUEST", 422)
        if action == SELECT:
            expected = params(rev, None, "select")
        elif action == RECONNECT:
            expected = params(rev, None, "reconnect")
        else:
            unit = p["unitId"]
            if unit not in UNITS or UNITS[unit][0] != rev:
                raise Denied("FEATURE_OFF", 403)
            expected = params(rev, UNITS[unit][1], unit)
        if p != expected:
            raise Denied("TARGET_CHANGED")

    def reason(self, sid, action, p, t):
        if action not in ACTIONS:
            if self.lab["fault"] and action in ("selfcheck.start", "task.resume"):
                return "RELEASE_PENDING"
            return super().reason(sid, action, p, t)
        if self.unsafe or self.closing:
            return "STORAGE_UNSAFE"
        if self.m["restored"]:
            return "RECOVERY_REQUIRED"
        if self.m["run"] and self.m["run"] != sid:
            return "SCOPE_DENIED"
        if not evidence.status()["accepted"]:
            return "FEATURE_OFF"
        if action == SELECT:
            return "TARGET_CHANGED" if self.lab["active"] == p["revision"] else None
        if p["revision"] != self.lab["active"]:
            return "TARGET_CHANGED"
        if action == RECONNECT:
            return "UNAVAILABLE" if self.lab["reconnected"] else None
        unit = p["unitId"]
        if self.lab["fault"]:
            return "RELEASE_PENDING"
        if unit in self.lab["tasks"]:
            return "DUPLICATE"
        if unit == "O.restore" and "N1.compare" not in self.lab["tasks"]:
            return "UNAVAILABLE"
        if self.m["slot"] not in IDLE or (self.thread and self.thread.is_alive()):
            return "RELEASE_PENDING"
        return self.window_reason()

    def check_files(self, action, t):
        super().check_files("selfcheck.start" if action == RECORD else action, t)

    def extension(self, cmd, signature):
        action, p = cmd["action"], cmd["params"]
        if action not in ACTIONS:
            raise Denied("FEATURE_OFF", 403)
        unit = p["unitId"]
        lab, d, task = self.lab, self.data, None
        lab["version"] += 1
        if action == SELECT:
            lab["active"] = p["revision"]
        elif action == RECONNECT:
            lab["reconnected"] = True
        else:
            at, task_id = now(), uid()
            fault = self.inject
            if fault:
                lab["fault"] = fault
                self.block("dispatch.hold")
            task = dict(
                **p,
                taskId=task_id,
                kind="ml02.fixture",
                attemptId=1,
                taskRevision=1,
                operationId=cmd["operationId"],
                actor="D1",
                controlVersion=self.m["control"],
                recordedAt=at,
                phase="failed" if fault else "completed",
                reasonCode=fault,
                inputRef=p["inputDigest"],
                checkpointRef=None,
                result=None if fault else UNITS[unit][4],
                heartbeatAt=None,
                observedStep=None,
                durableStep=None,
                published=False,
                purpose="仅技术验证",
            )
            d.save("tasks", task_id, task)
            d.attempt(
                {
                    "taskId": task_id,
                    "attemptId": 1,
                    "dispatch": uid(),
                    "at": at,
                    "phase": task["phase"],
                    "endedAt": at,
                    "policy": self.m["policy"],
                    "generation": self.m["generation"],
                    "window": self.m["window"],
                    "reasonCode": fault,
                    "kind": task["kind"],
                },
                ended=True,
            )
            lab["tasks"][unit] = task_id
        op = self.receipt(cmd, signature, task)
        op.update(experiment=p, source="fixture", resultRef=task and task["taskId"])
        if task and task["reasonCode"]:
            op.update(status="failed", reasonCode=task["reasonCode"])
        d.save("operations", op["operationId"], op)
        d.event(
            "d1.receipt",
            task,
            op["reasonCode"],
            experiment=dict(
                **p, instanceId=self.instance, version=lab["version"], operationId=op["operationId"]
            ),
        )
        return op

    def fixture(self, out, sid, ml01):
        lab = self.lab
        rev = lab["active"]
        records = {
            unit: self.data.get("tasks", key)
            for unit, key in lab["tasks"].items()
            if UNITS[unit][0] == rev
        }
        good = {u: t for u, t in records.items() if not t["reasonCode"]}
        built, failed, restored = good.get("N0.build"), good.get("N1.compare"), good.get("O.restore")
        current = "V3" if rev == 1 else "V6"
        task = records.get("O.restore") or records.get("N1.compare") or records.get("N0.build")
        w = self.m["window"]
        out.update(
            mode="fixture",
            experimentId=EXPERIMENT,
            revision=rev,
            fixtureVersion=lab["version"],
            revisions=[{"revision": i, "title": t} for i, t in REVISIONS.items()],
            inputDigest=fingerprint(rev),
            current=current,
            task=task,
            fault=lab["fault"],
            manifest={"id": f"D1-list-r{rev}", "partitions": 3, "purpose": "虚构清单 · 仅技术验证"},
            technicalVerdict="技术验证未通过" if failed else "等待证据",
            releaseState="已核释放" if restored else "释放待核" if (task or lab["fault"]) else "无回执",
            rollbackState="原包已恢复" if restored else "原包待恢复" if failed else "未执行",
            collaboration="模拟恢复 · 未交还外部" if lab["reconnected"] else "模拟额度用尽",
            deadline=w["end"] - w["margin"] if w and not self.window_reason() else None,
        )
        out["next"] = (
            "隔离故障，未发布产物，释放待核，禁止派发。"
            if lab["fault"]
            else "保留 V6 失败与 V7 回退记录，禁止重评或晋级。"
            if restored
            else "转 UI13 核对回退，保留 V6 失败。"
            if failed
            else "N0 已生成，缺加载、实推和释放回执。禁止开训。"
            if built
            else "在 UI11 登记虚构构建回执。"
            if rev == 1
            else "在 UI12 登记虚构对照失败。"
        )

        def action(code, page, title, p):
            why = self.reason(sid, code, p, self.task())
            out["actions"].append(
                {"action": code, "params": p, "page": page, "title": title, "reason": why}
            )

        for other, title in REVISIONS.items():
            if other != rev:
                action(SELECT, 18, f"切换 r{other} · {title}", params(other, None, "select"))
        for unit, (r, step, page, title, _) in UNITS.items():
            if r == rev and unit not in records:
                action(RECORD, page, title, params(r, step, unit))
        if not lab["reconnected"]:
            action(RECONNECT, 19, "模拟协作恢复", params(rev, None, "reconnect"))

        for i, step in enumerate(out["steps"]):
            code = step["stepId"]
            needs = step["requiredEvidence"]
            completed = needs if i < (3 if rev == 1 else 6) else []
            state = "通过" if completed else "前提受阻"
            record = next((t for t in records.values() if t["stepId"] == code), None)
            if code == "V3" and rev == 1:
                completed, state = (["构建"] if built else []), "等待证据" if built else "未开始"
            if code == "V6" and rev == 2:
                completed, state = (needs if failed else needs[:-1]), "失败" if failed else "等待证据"
                if failed:
                    step["metric"] = {
                        "metricId": "N1净改善",
                        "value": -1,
                        "unit": "题",
                        "denominator": 4,
                        "thresholdRef": "净改善 > 0",
                        "evidenceRef": failed["operationId"],
                    }
            if code == "V7" and rev == 2 and failed:
                completed, state = (needs if restored else []), "通过" if restored else "等待证据"
            if record and record["reasonCode"]:
                state = "失败"
            step.update(
                state=state,
                missingEvidence=[n for n in needs if n not in completed],
                units=[record] if record else [],
            )
            for name in completed:
                generated = record and (i != 6 or name == "N0/N1")
                step["evidence"].append(
                    {
                        "name": name,
                        "source": "fixture",
                        "at": record["recordedAt"] if generated else lab["at"],
                        "evidenceRef": record["operationId"]
                        if generated
                        else f"seed-r{rev}-{code}-{name}",
                        "outcome": "失败" if name == "N0/N1" and failed else "具备",
                    }
                )
        out["checked"] = sum(s["state"] == "通过" for s in out["steps"])
        for key in ("O", "N0", "N1"):
            baseline = rev == 2 and key != "O"
            confirmed = baseline or (key == "O" and bool(restored))
            ref = f"D1-r{rev}-{key}" if (baseline or key == "O" or built and key == "N0") else None
            out["artifacts"].append(
                {
                    "name": key,
                    "ref": ref,
                    "purpose": "仅技术验证",
                    "experience": False,
                    "published": False,
                    "build": "只读原包" if key == "O" else "构建完成" if ref else "未生成",
                    "loaded": ref if confirmed else None,
                    "inference": "已回执" if confirmed else "待实推",
                    "release": "已核释放" if confirmed and (key == "N0" or restored) else "待核",
                    "reason": "未保留收益" if key == "N1" and failed else "禁止体验或发布",
                }
            )
        for pair in ("G0/G1", "N0/N1", "O/N0", "O/N1"):
            counts = None
            if rev == 2 and pair == "G0/G1":
                counts = [2, 0, 1, 1]
            if pair == "N0/N1" and failed:
                counts = [0, 1, 2, 1]
            out["comparisons"].append(
                {
                    "pair": pair,
                    "families": 2 if counts else None,
                    "questions": 4 if counts else None,
                    "pairs": sum(counts) if counts else None,
                    "repeats": 1 if counts else None,
                    "missing": 0 if counts else None,
                    "transitions": counts,
                    "net": counts[0] - counts[1] if counts else None,
                    "evidenceRef": (failed["operationId"] if pair == "N0/N1" else "seed-r2-V4-G0/G1")
                    if counts
                    else None,
                }
            )


def target(name):
    if not re.fullmatch("d1-[a-f0-9]{32}", name):
        raise ValueError("FIXTURE_SCOPE")
    return Instance(restrict(ROOT / "tmp" / name))


def invoke(name, command):
    inst = target(name)
    if command == "serve":
        return inst.serve(center_type=FixtureCenter)
    if command == "start":
        verify_installation()
        return inst.start([sys.executable, "-I", "-B", str(Path(__file__).absolute()), name, "serve"])
    return inst.call(command)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        from backend.launcher import display

        name = "d1-" + uid()
        print("ML02 D1 隔离测试 · 全部任务和回执均为虚构 · 不得当作真实验证", name)
        invoke(name, "start")
        try:
            display(invoke(name, "open"), "open")
            while True:
                key = input("1 新码和页面  2 查状态  3 立即让行  4 安全退出  ")
                if key == "4":
                    break
                cmd = {"1": "open", "2": "status", "3": "yield"}.get(key)
                if cmd:
                    display(invoke(name, cmd), cmd)
        finally:
            display(invoke(name, "exit"), "exit")
    else:
        print(json.dumps(invoke(*sys.argv[1:])))
