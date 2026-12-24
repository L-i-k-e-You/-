"""One scoped controller, one worker slot. All durable writes use Ledger.tx."""

import datetime
import secrets
import shutil
import threading
import time

from .platform_win import (
    BoundChild,
    checked,
    digest,
    encode,
    lock_free,
    recovered_process,
    uid,
)
from .storage import INPUT, Ledger, now

ACTIONS = (
    "selfcheck.start",
    "task.pause",
    "task.continue",
    "task.save_exit",
    "task.cancel",
    "task.resume",
    "control.takeover",
    "control.handover",
    "window.set",
    "window.revoke",
    "dispatch.hold",
)
STOPS = ("task.save_exit", "task.cancel", "safety.yield", "window.revoke", "dispatch.hold")
IDLE = ("free", "released")
ERRORS = {
    "CONTROL_STALE": "控制版本已变，请重新确认。",
    "TARGET_CHANGED": "目标或时段已改变，请重新预检。",
    "FEATURE_OFF": "该能力未接入。",
    "SCOPE_DENIED": "当前窗口没有此范围的控制权，请到交接中心接管。",
    "WINDOW_UNKNOWN": "请先在系统设置确认独占时段。",
    "EXIT_MARGIN_LOW": "剩余时段不足以执行和退出。",
    "RELEASE_PENDING": "占用中或释放待核，请先查阅释放回执。",
    "OP_PENDING": "有未决操作，请先查原回执。",
    "CHECKPOINT_MISMATCH": "没有兼容的完整断点，请检查输入与文件。",
    "STORAGE_UNSAFE": "账本或存储需核查，禁止派发。",
    "INTENT_EXPIRED": "确认已过期，请重新预检。",
    "DUPLICATE": "操作号已绑定不同的请求。",
    "REVOKED": "许可已撤回，不能恢复。",
    "STOPPED": "已停派发，请重新确认时段。",
    "SESSION": "配对无效或已过期，请从启动器重新配对。",
    "VERSION": "版本或实例不一致，请重新打开工作台。",
    "REQUEST": "操作参数不符合要求。",
    "RECOVERY_REQUIRED": "还原副本仅供核查，授权与后续结果尚未对账。",
    "UNAVAILABLE": "当前任务状态不支持此操作。",
    "SOURCE": "请求来源不可信。",
    "ACTIVE_TASK": "请先恢复或取消当前自检。",
    "CLOCK": "时钟变化或唤醒，需重新确认时段。",
    "SAVE_FAILED": "保存失败，以最后完整点为准。",
    "INTERRUPTED": "执行中断，未自动重跑。",
    "NOT_FOUND": "没有找到记录，请先核对操作号。",
    "HEARTBEAT": "执行器心跳过期。",
    "YIELD": "已请求立即让行。",
    "WINDOW_END": "已进入退出余量。",
    "START_FAILED": "执行器未确认，禁止继续派发。",
    "RELEASE_UNKNOWN": "进程或文件锁尚未核实。",
    "DISK": "项目盘余量不足或不可核实。",
}


class Denied(Exception):
    def __init__(self, code, status=409, resource_reason=None):
        super().__init__(code)
        self.code, self.status, self.resource_reason = code, status, resource_reason


def local_day(t):
    return datetime.datetime.fromtimestamp(t).date()


def no_hook(point, step):
    pass


class Center:
    def __init__(self, root, delay=0.65, hook=no_hook):
        self.data = d = Ledger(root)
        self.lock = d.lock
        self.instance = uid()
        self.delay = delay
        self.hook = hook
        self.intents = {}
        self.inhibit = threading.Event()
        self.unsafe = False
        self.closing = False
        self.worker = None
        self.thread = None
        self.stop_at = None
        self.window_clock = None
        self.seen_yields = {
            o["operationId"] for o in d.rows("operations", -1) if o["action"] == "safety.yield"
        }
        d.reconcile()
        with d.tx():
            m = d.meta
            m.update(
                generation=m["generation"] + 1,
                policy=m["policy"] + 1,
                held=True,
                window=None,
                control=m["control"] + 1,
                run=None,
                review=None,
            )
            d.event("startup")
        # A historical unknown is final for that attempt. Never extend its duration on restart.
        t = self.task() if self.m["slot"] not in IDLE else None
        a = d.get("attempts", t["dispatch"]) if t else None
        prior = d.get("releases", a["releaseId"]) if a and a.get("releaseId") else None
        closed_unknown = (self.m["slot"] == "pending" and t and t.get("phase") == "pending"
                          and a and a.get("endedAt") is not None and a.get("phase") == "pending"
                          and a.get("reasonCode") == "RELEASE_UNKNOWN" and prior and self.m.get("release") == prior
                          and prior["taskId"] == t["taskId"] == a["taskId"] and prior["attemptId"] == a["attemptId"] == t["attemptId"])
        if self.m["slot"] not in IDLE and not closed_unknown:
            process = recovered_process(t["dispatch"])
            self.lock_path(t).parent.mkdir(exist_ok=True)
            locks = lock_free(self.lock_path(t))
            self.finish(t["dispatch"], process, locks, "INTERRUPTED")
        with d.tx():
            for op in d.rows("operations", -1):
                if op["status"] == "accepted":
                    self.resolve(op["operationId"], "failed", "INTERRUPTED")
        self.inhibit.set()

    @property
    def m(self):
        return self.data.meta

    def task(self):
        return self.data.get("tasks", self.m["current"])

    def lock_path(self, t):
        return checked(self.data.runs / t["dispatch"] / "worker.lock")

    def save_task(self, t, kind, reason=None, bump=True):
        if bump:
            t["taskRevision"] += 1
        self.data.save("tasks", t["taskId"], t)
        self.data.event(kind, t, reason)

    def resolve(self, oid, status, reason=None, ref=None):
        op = self.data.get("operations", oid)
        if op and op["status"] == "accepted":
            op.update(status=status, reasonCode=reason, updatedAt=now(), resultRef=ref)
            self.data.save("operations", oid, op)
            self.data.event("receipt", op, reason)

    def window_reason(self):
        w = self.m["window"]
        if not w or not self.window_clock or self.m["held"] or self.inhibit.is_set():
            return "WINDOW_UNKNOWN"
        if self.clock_bad():
            return "CLOCK"
        if (
            min(w["end"] - time.time(), self.window_clock[1] - time.monotonic())
            <= w["margin"] + self.delay
        ):
            return "EXIT_MARGIN_LOW"
        return None

    def clock_bad(self):
        wall, _, offset = self.window_clock
        return abs(time.time() - time.monotonic() - offset) > 1.5 or local_day(wall) != local_day(now())

    def args(self, action, p):
        if action not in ACTIONS:
            raise Denied("FEATURE_OFF", 403)
        if not isinstance(p, dict):
            raise Denied("REQUEST", 422)
        if action == "window.set":
            if (
                set(p) != {"seconds", "margin", "exclusive"}
                or p["exclusive"] is not True
                or type(p["seconds"]) is not int
                or type(p["margin"]) is not int
                or not 5 <= p["margin"] <= 60
                or not p["margin"] + 2 <= p["seconds"] <= 3600
                or local_day(now()) != local_day(now() + p["seconds"])
            ):
                raise Denied("EXIT_MARGIN_LOW", 422)
        elif action.startswith("control."):
            if set(p) != {"scope"} or p.get("scope") not in ("run", "review", "all"):
                raise Denied("SCOPE_DENIED", 403)
        elif p:
            raise Denied("REQUEST", 422)

    def reason(self, sid, action, p, t):
        m = self.m
        if self.unsafe or self.closing:
            return "STORAGE_UNSAFE"
        if m["restored"]:
            return "RECOVERY_REQUIRED"
        if action.startswith("control."):
            scopes = ("run", "review") if p["scope"] == "all" else [p["scope"]]
            if action == "control.handover" and any(m[s] != sid for s in scopes):
                return "SCOPE_DENIED"
            return None
        if action in ("window.revoke", "dispatch.hold"):
            return "RELEASE_PENDING" if m["slot"] == "pending" else None
        if action == "window.set":
            return None if m["slot"] in IDLE else "RELEASE_PENDING"
        if m["run"] and m["run"] != sid:
            return "SCOPE_DENIED"
        phase = t and t["phase"]
        if action in ("selfcheck.start", "task.resume"):
            if m["slot"] not in IDLE or (self.thread and self.thread.is_alive()):
                return "RELEASE_PENDING"
            if action == "selfcheck.start" and phase == "stopped":
                return "ACTIVE_TASK"
            if action == "task.resume":
                if not t or t.get("revoked"):
                    return "REVOKED" if t else "UNAVAILABLE"
                if phase != "stopped" or t["inputRef"] != INPUT or not t["checkpointRef"]:
                    return "CHECKPOINT_MISMATCH"
            return self.window_reason()
        if action == "task.cancel" and phase == "stopped" and m["slot"] in IDLE:
            return None
        if m["slot"] != "busy":
            return "UNAVAILABLE"
        if action == "task.pause" and phase == "running":
            return None
        if action == "task.continue" and phase == "paused":
            return self.window_reason()
        if action in ("task.save_exit", "task.cancel") and phase in ("running", "paused"):
            return None
        return "UNAVAILABLE"

    def check_files(self, action, t):
        if action not in ("selfcheck.start", "task.resume", "task.continue", "window.set"):
            return
        try:
            if shutil.disk_usage(checked(self.data.root)).free < 64 * 1024 * 1024:
                raise Denied("DISK", 503)
            if action == "task.resume":
                m = self.data.get("checkpoints", t["checkpointRef"])
                if not m or not m["valid"]:
                    raise Denied("CHECKPOINT_MISMATCH")
                self.data.verify(m["id"], t, m["fingerprint"])
        except (OSError, ValueError, KeyError, TypeError):
            raise Denied("CHECKPOINT_MISMATCH" if action == "task.resume" else "STORAGE_UNSAFE") from None

    def revision(self, t):
        return dict(
            expectedInstance=self.instance,
            expectedControlVersion=self.m["control"],
            expectedRevision=t["taskRevision"] if t else 0,
            targetRef=self.m["current"],
            policy=self.m["policy"],
            generation=self.m["generation"],
            inputVersion=INPUT,
        )

    def preflight(self, sid, action, p):
        self.args(action, p)
        with self.lock:
            t = self.task()
            why = self.reason(sid, action, p, t)
            if why:
                raise Denied(why)
            self.check_files(action, t)
            cmd = dict(operationId=uid(), intentId=uid(), action=action, params=p, **self.revision(t))
            self.intents = {k: v for k, v in self.intents.items() if v[1] > time.monotonic()}
            if len(self.intents) >= 256:
                raise Denied("OP_PENDING")
            self.intents[cmd["intentId"]] = (sid, time.monotonic() + 45, digest(encode(cmd)))
            return cmd

    def receipt(self, cmd, signature, t, accepted=False):
        op = dict(
            operationId=cmd["operationId"],
            action=cmd["action"],
            actor="owner",
            signature=signature,
            controlVersion=self.m["control"],
            policy=self.m["policy"],
            taskId=t and t["taskId"],
            attemptId=t and t["attemptId"],
            acceptedAt=now(),
            updatedAt=now(),
            reasonCode=None,
            status="accepted" if accepted else "succeeded",
            resultRef=None,
        )
        self.data.save("operations", op["operationId"], op)
        self.data.event(cmd["action"], t)
        return op

    def run(self, sid, cmd):
        signature = digest(encode(cmd))
        with self.lock:
            if not isinstance(cmd.get("operationId"), str) or not isinstance(cmd.get("intentId"), str):
                raise Denied("REQUEST", 422)
            if cmd.get("expectedInstance") != self.instance:
                raise Denied("VERSION")
            old = self.data.get("operations", cmd["operationId"])
            if old:
                if old["signature"] != signature:
                    raise Denied("DUPLICATE")
                return old
            ticket = self.intents.get(cmd["intentId"])
            if not ticket or ticket[1] <= time.monotonic():
                raise Denied("INTENT_EXPIRED")
            if ticket[0] != sid or not secrets.compare_digest(ticket[2], signature):
                raise Denied("SCOPE_DENIED", 403)
            del self.intents[cmd["intentId"]]
            action, p = cmd["action"], cmd["params"]
            t = self.task()
            self.args(action, p)
            if cmd["expectedControlVersion"] != self.m["control"]:
                raise Denied("CONTROL_STALE")
            if any(cmd[k] != v for k, v in self.revision(t).items()):
                raise Denied("TARGET_CHANGED")
            why = self.reason(sid, action, p, t)
            if why:
                raise Denied(why)
            self.check_files(action, t)
            start = action in ("selfcheck.start", "task.resume")
            with self.data.tx():
                m = self.m
                why = self.reason(sid, action, p, t)
                if why:
                    raise Denied(why)
                if action not in ACTIONS:
                    return self.extension(cmd, signature)
                if action.startswith("control."):
                    for scope in ("run", "review") if p["scope"] == "all" else [p["scope"]]:
                        m[scope] = sid if action == "control.takeover" else None
                    m["control"] += 1
                    m["changes"] = (
                        m["changes"]
                        + [
                            dict(
                                at=now(),
                                action=action,
                                scope=p["scope"],
                                version=m["control"],
                                cursor=self.data.cursor() + 1,
                            )
                        ]
                    )[-100:]
                elif action == "window.set":
                    wall, clock = time.time(), time.monotonic()
                    m.update(
                        window=dict(
                            start=wall,
                            end=wall + p["seconds"],
                            margin=p["margin"],
                            scope="numbers-1-100",
                            exclusive=True,
                        ),
                        held=False,
                        policy=m["policy"] + 1,
                        generation=m["generation"] + 1,
                    )
                    self.window_clock = (wall, clock + p["seconds"], wall - clock)
                    self.inhibit.clear()
                elif start:
                    if action == "selfcheck.start":
                        t = dict(
                            taskId=uid(),
                            kind="selfcheck",
                            inputRef=INPUT,
                            attemptId=0,
                            taskRevision=0,
                            checkpointRef=None,
                            observedStep=0,
                            durableStep=0,
                            revoked=False,
                        )
                    t.update(
                        attemptId=t["attemptId"] + 1,
                        dispatch=uid(),
                        phase="starting",
                        heartbeatAt=None,
                        observedStep=t["durableStep"],
                        reasonCode=None,
                        operation=cmd["operationId"],
                    )
                    m.update(current=t["taskId"], slot="reserved", release=None)
                    self.save_task(t, "reserved")
                    a = dict(
                        taskId=t["taskId"],
                        attemptId=t["attemptId"],
                        dispatch=t["dispatch"],
                        generation=m["generation"],
                        policy=m["policy"],
                        window=m["window"],
                        startStep=t["durableStep"] + 1,
                        at=now(),
                        endedAt=None,
                        heartbeatAt=None,
                    )
                    self.data.attempt(a)
                elif action in ("window.revoke", "dispatch.hold"):
                    self.block(action)
                    if t and action == "window.revoke" and t["phase"] not in ("completed", "cancelled"):
                        t["revoked"] = True
                        for cp in self.data.rows("checkpoints", -1, t["taskId"]):
                            cp.update(valid=False, reason="REVOKED")
                            self.data.db.execute(
                                "UPDATE checkpoints SET body=? WHERE id=?",
                                (encode(cp).decode(), cp["id"]),
                            )
                        if m["slot"] in IDLE:
                            t.update(phase="invalid", reasonCode="REVOKED")
                        self.save_task(t, "revoked")
                    if m["slot"] not in IDLE:
                        return self.request_stop(cmd, signature, t)
                elif action == "task.cancel" and t["phase"] == "stopped":
                    t["phase"] = "cancelled"
                    self.save_task(t, "cancelled")
                elif action in STOPS:
                    self.block(action)
                    return self.request_stop(cmd, signature, t)
                else:
                    t.update(
                        phase="pausing" if action == "task.pause" else "continuing",
                        operation=cmd["operationId"],
                    )
                    self.save_task(t, t["phase"])
                    return self.receipt(cmd, signature, t, True)
                result = self.receipt(cmd, signature, t, start)
            if start:
                self.stop_at = None

                self.thread = threading.Thread(target=self.supervise, args=(a,), daemon=True)
                self.thread.start()
            return result

    def extension(self, cmd, signature):
        # No extension commands in the production controller.
        raise Denied("FEATURE_OFF", 403)

    def block(self, action):
        self.inhibit.set()
        self.stop_at = self.stop_at or time.monotonic()
        self.m.update(held=True, generation=self.m["generation"] + 1, policy=self.m["policy"] + 1)
        if action == "window.revoke":
            self.m["window"] = None

    def request_stop(self, cmd, signature, t):
        self.m["slot"] = "releasing"
        cancel = cmd["action"] == "task.cancel" or t.get("phase") == "cancelling"
        t.update(phase="cancelling" if cancel else "saving")
        self.save_task(t, "stopping")
        return self.receipt(cmd, signature, t, True)

    def yield_now(self, oid=None):
        if oid and oid in self.seen_yields:
            with self.lock:
                return self.data.get("operations", oid)
        self.inhibit.set()
        with self.lock:
            if self.unsafe:
                raise Denied("STORAGE_UNSAFE", 503)
            with self.data.tx():
                t = self.task()
                cmd = dict(action="safety.yield", operationId=oid or uid())
                sign = digest(encode(cmd))
                old = self.data.get("operations", cmd["operationId"])
                if old:
                    if old["signature"] != sign:
                        raise Denied("DUPLICATE")
                    return old
                self.block("safety.yield")
                if self.m["slot"] == "pending":
                    raise Denied("RELEASE_PENDING")
                self.seen_yields.add(cmd["operationId"])
                if self.m["slot"] in IDLE:
                    return self.receipt(cmd, sign, t)
                return self.request_stop(cmd, sign, t)

    def fail_closed(self):
        self.unsafe = True
        self.inhibit.set()
        self.stop_at = time.monotonic()
        child = self.worker
        if child:
            try:
                child.terminate()
            except Exception:
                pass

    def guard(self, a, done):
        wall = a["window"]["end"]
        until = self.window_clock[1]
        previous = time.monotonic()
        while not done.wait(0.05):
            tick = time.monotonic()
            if tick - previous > 2 or self.clock_bad() or self.unsafe:
                self.inhibit.set()
                self.stop_at = self.stop_at or tick
            previous = tick
            if self.inhibit.is_set():
                self.stop_at = self.stop_at or tick
            if (
                tick >= until - 0.4
                or time.time() >= wall - 0.4
                or (self.stop_at and tick - self.stop_at > 2.5)
            ):
                if self.worker:
                    self.worker.terminate()
                break

    def supervise(self, a):
        d = self.data
        child = None
        fault = None
        done = threading.Event()
        guard = threading.Thread(target=self.guard, args=(a, done), daemon=True)
        guard.start()
        identity = [a["taskId"], a["attemptId"], a["dispatch"], a["generation"]]
        folder = d.runs / a["dispatch"]
        try:
            checked(folder).mkdir()
            self.hook("reserved", 0)
            with self.lock:
                if self.window_reason() or self.m["generation"] != a["generation"]:
                    return
                child = self.worker = BoundChild(a["dispatch"], folder)
                a.update(pid=child.pid, birth=child.birth)
                with d.tx():
                    d.attempt(a)
            self.hook("created", 0)
            with self.lock:
                if self.window_reason() or self.m["generation"] != a["generation"]:
                    return
                permit = dict(
                    command="bind",
                    identity=identity,
                    delay=self.delay,
                    step=a["startStep"] - 1,
                    until=a["window"]["end"],
                    budget=self.window_clock[1] - time.monotonic(),
                )
            if child.ask(permit) != {"ready": identity} or lock_free(folder / "worker.lock"):
                raise RuntimeError("BIND")
            with d.tx():
                t = self.task()
                if self.window_reason() or self.m["generation"] != a["generation"]:
                    return
                self.m["slot"] = "busy"
                t.update(phase="running", heartbeatAt=now())
                self.save_task(t, "running")
                self.resolve(t["operation"], "succeeded")
            while True:
                with self.lock:
                    t = self.task()
                    if (
                        self.window_reason()
                        or self.m["generation"] != a["generation"]
                        or t["observedStep"] == 100
                    ):
                        if not self.inhibit.is_set() and t["observedStep"] < 100:
                            fault = "CLOCK" if self.clock_bad() else "WINDOW_END"
                        elif t["observedStep"] < 100 and self.clock_bad():
                            fault = "CLOCK"
                        break
                    paused = t["phase"] in ("pausing", "paused")
                    n = t["observedStep"] + (0 if paused else 1)
                    if self.inhibit.is_set():
                        break
                    child.send.write(
                        encode(dict(command="pause" if paused else "next", identity=identity, number=n))
                        + b"\n"
                    )
                msg = child.receive(3)
                if msg != {"identity": identity, "step": n}:
                    raise RuntimeError("IPC")
                with d.tx():
                    t = self.task()
                    t.update(observedStep=n, heartbeatAt=now())
                    a.update(heartbeatAt=t["heartbeatAt"], step=n)
                    d.attempt(a)
                    if paused and t["phase"] == "pausing" or not paused and t["phase"] == "continuing":
                        t["phase"] = "paused" if paused else "running"
                        self.save_task(t, t["phase"])
                        self.resolve(t["operation"], "succeeded")
                    else:
                        self.save_task(t, "heartbeat" if paused else "progress", bump=False)
                self.hook("step", n)
                if not paused and n % 10 == 0 and not t["revoked"]:
                    self.persist(t)
                if paused:
                    time.sleep(0.32)
            if t["observedStep"] > t["durableStep"] and not t["revoked"] and t["phase"] != "cancelling":
                self.persist(t)
        except SaveError:
            fault = "SAVE_FAILED"
        except TimeoutError:
            fault = "HEARTBEAT"
        except Exception:
            fault = "INTERRUPTED" if child else "START_FAILED"
        finally:
            process = child is None
            try:
                if child:
                    try:
                        child.send.write(encode(dict(command="exit", identity=identity)) + b"\n")
                    except OSError:
                        pass
                    process = child.finish()
            except Exception:
                process = False
            finally:
                done.set()
                guard.join(0.3)
                self.worker = None
                if child:
                    child.close()
            try:
                self.hook("released", 0)
                self.finish(a["dispatch"], process, lock_free(folder / "worker.lock"), fault)
            except Exception:
                self.fail_closed()

    def persist(self, t):
        try:
            m = self.data.publish(t, t["observedStep"], self.hook)
            with self.data.tx():
                current = self.task()
                if current["revoked"]:
                    return
                self.data.register(current, m)
                self.save_task(current, "committed", bump=False)
                t.update(durableStep=m["step"], checkpointRef=m["id"])
            self.hook("registered", m["step"])
        except Exception as e:
            raise SaveError from e

    def finish(self, dispatch, process, locks, reason, *, device=None, process_evidence=None):
        d = self.data
        with d.tx():
            self.inhibit.set()
            t = self.task()
            a = d.get("attempts", dispatch)
            if t["dispatch"] != dispatch:
                raise RuntimeError("ATTEMPT")
            if device is None and t.get("kind") in ("ml02.v2","ml02.v2p","ml02.v2s","ml02.v2w","ml02.v2a","ml02.v2g","ml02.o","ml02.os","ml02.n0r","ml02.oh","ml02.hr","ml02.gzerorep","ml02.gzeroreopen","ml02.gzeroattested","ml02.v5microfocus","ml02.booktrain2","ml02.v2probe130",'ml02.v2shared14',"ml02.booktrain130","ml02.booktrain130lr","ml02.booktraincourse","ml02.booknativeprob","ml02.booknativeprob2","ml02.bookcontrastg80native","ml02.bookfitnative","ml02.bookfit","ml02.bookfitfocus","ml02.bookfitmemft","ml02.bookcoursememft","ml02.bookcourseexplicit",'ml02.bookcoursebidirectional','ml02.bookcoursebid139','ml02.bookfactg0','ml02.bookfact139train','ml02.bookfactg1','ml02.bookfactnewg0','ml02.bookfactepoch2','ml02.bookfactepoch3','ml02.bookfactepoch4','ml02.bookfactepoch5','ml02.bookfactg80','ml02.bookfactg80causal','ml02.bookfactbalanceg96causal','ml02.bookfactg80native','ml02.bookfactg80pairgrad','ml02.bookfactg80pairgraph','ml02.bookfactbalanceg80','ml02.bookfactbalance96','ml02.bookfactbalance96rest','ml02.bookfactbalanceg96','ml02.bookcontrast139train','ml02.bookcontrast139continue'):
                device={"verified":False,"reason":"original supervisor cannot attest device release"}
            good = process and locks and (device is None or device.get("verified") is True)
            released = dict(
                releaseId=uid(),
                taskId=t["taskId"],
                attemptId=t["attemptId"],
                process=process,
                locks=locks,
                gpu=("unused" if device is None else "released" if device.get("verified") is True else "pending"),
                checkedAt=now(),
                evidenceRefs=["JobObject.ActiveProcesses", "worker.lock/share=0"],
                pendingReasons=[k for k, v in [("process", process), ("locks", locks)] if not v],
            )
            if process_evidence is not None:
                evidence = process_evidence
                allowed = ("normal_zero", "terminated_zero", "active_after_deadline", "query_failed", "supervisor_wait_failed", "finish_failed")
                if (set(evidence) == {"result", "activeProcesses", "elapsedMs"} and evidence["result"] in allowed
                    and (evidence["activeProcesses"] is None or type(evidence["activeProcesses"]) is int and evidence["activeProcesses"] >= 0)
                    and type(evidence["elapsedMs"]) is int and evidence["elapsedMs"] >= 0):
                    released["processEvidence"] = evidence
            if device is not None:
                released["deviceEvidence"] = device
                released["evidenceRefs"].append("GPUProcessMemory + nvidia-smi")
                if device.get("verified") is not True:released["pendingReasons"].append("gpu")
            d.save("releases", released["releaseId"], released)
            self.m.update(
                held=True,
                slot="released" if good else "pending",
                release=released,
                generation=self.m["generation"] + 1,
                policy=self.m["policy"] + 1,
            )
            if not good:
                reason = "RELEASE_UNKNOWN"
            phase = (
                "pending"
                if not good
                else "invalid"
                if t["revoked"]
                else "cancelled"
                if t["phase"] == "cancelling"
                else "completed"
                if t["durableStep"] == (1 if t.get("atomicReceiptVersion")==1 else 100)
                else "stopped"
                if t["checkpointRef"]
                else "failed"
            )
            t.update(phase=phase, reasonCode="REVOKED" if t["revoked"] else reason)
            a.update(
                endedAt=now(),
                phase=phase,
                reasonCode=t["reasonCode"],
                step=t["observedStep"],
                durableStep=t["durableStep"],
                releaseId=released["releaseId"],
            )
            d.attempt(a, good)
            self.save_task(t, phase, reason)
            for op in d.rows("operations", -1):
                if op["status"] != "accepted" or op["taskId"] != t["taskId"]:
                    continue
                ok = op["action"] in STOPS and good
                if op["action"] == "task.save_exit":
                    ok = (
                        ok
                        and t["durableStep"] == t["observedStep"]
                        and bool(t["checkpointRef"])
                        and not t["revoked"]
                    )
                if op["action"] == "task.cancel":
                    ok = ok and phase == "cancelled"
                self.resolve(
                    op["operationId"],
                    "succeeded" if ok else "failed",
                    None if ok else reason or "INTERRUPTED",
                    released["releaseId"],
                )
            d.event("release", t, reason)


class SaveError(Exception):
    pass
