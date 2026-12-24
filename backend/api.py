import asyncio
import json
import re
import secrets
import sqlite3
import threading
import time

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response, StreamingResponse

from . import ml02
from .control import IDLE, ACTIONS, ERRORS, Denied
from .platform_win import BUILD, ROOT, VERSION, WEB, checked, digest, encode, uid
from .storage import INPUT, SCHEMA, now

PREFIX = "/api/v1"
FRONT = "ML01-1.0.2"
HEADERS = {
    "Cache-Control": "no-store",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "X-Content-Type-Options": "nosniff",
    "Cross-Origin-Resource-Policy": "same-origin",
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'self'; "
    "connect-src 'self'; img-src 'self'; frame-ancestors 'none'; "
    "base-uri 'none'; form-action 'none'",
}

CAPS = [
    ("home", "控制服务自检与接管", 19),
    ("reading", "ML03 未接入原作与卷章定位，补读不可用。", 18),
    ("extraction", "ML04 缺少获准的原文定位与提取服务。", 2),
    ("profile", "ML04 尚无获准档案、反例与修订记录。", 5),
    ("evidence", "未接入阅读、引用或衍生使用许可，不查询受限来源。", 18),
    ("review", "ML05 独立盲审和裁决未接入。接管审核范围不能替代独立审核。", 19),
    ("samples", "ML06 缺少来源许可与独立审核，禁止生成、编辑或导出样本。", 6),
    ("datasets", "ML06 尚无冻结清单、许可和分区，自检编号不能作为训练集。", 7),
    ("training", "仅可查控制预检与预案。未授权真实模型执行，ML07 人格训练未接入。", 19),
    ("monitor", "无模型自检与技术回执分列，训练指标不适用。", 19),
    ("quantization", "合并、转换、量化与打包均未接入。缺少获准的输入和恢复证据。", 18),
    ("evaluation", "G、N 与 A–E 对照需要合格版本、独立盲比与评估授权。", 18),
    ("versions", "可查控制服务版本与技术回执，禁止加载、切换或回退模型。", 14),
    ("settings", "本机授权、单项时段与退出余量", 19),
    ("model", "缺少合格人格包、真实推理服务和最小身份隔离验证。", 18),
    ("persona", "缺少获准档案、知识版本及外部私人记忆关闭证据。", 4),
    ("rel", "完整 Rel 体验未接入，缺少独立集成授权和权限验证。不探测外部服务。", 18),
    ("validation", "ML02 未验证，真实 V0–V7 均未执行。", 19),
    ("handoff", "接管不重启任务，不授予模型或资料权限。", 14),
]


def capabilities(accepted):
    return [
        dict(
            page=i,
            feature=feature,
            implemented=i in (1, 9, 10, 13, 14, 18, 19),
            access="control" if i in (1, 10, 14, 19) else "read" if i in (9, 13, 18) else "blocked",
            evidence="ML01_control_accepted" if accepted else "unaccepted",
            availability="selfcheck" if i in (1, 10, 14, 19) else "business_off",
            reasonCodes=[] if i in (1, 10, 14, 19) else ["FEATURE_OFF"],
            reason=reason,
            nextPage=page,
        )
        for i, (feature, reason, page) in enumerate(CAPS, 1)
    ]


def asset_map():
    manifest = json.loads(checked(ROOT / "config/web.json").read_bytes())
    if manifest["build"] != FRONT or manifest.get("integration") != ml02.INTEGRATION:
        raise ValueError("BUILD")
    files = {}
    types = {
        ".html": "text/html; charset=utf-8",
        ".css": "text/css",
        ".js": "text/javascript",
        ".png": "image/png",
    }
    for rel, sha in manifest["files"].items():
        if not re.fullmatch(
            r"(?:assets/[\w-]+\.(?:js|css)|index\.html|(?:book|glass|mark[012])\.png)", rel
        ):
            raise ValueError("STATIC")
        path = checked(WEB / rel)
        data = path.read_bytes()
        if digest(data) != sha:
            raise ValueError("STATIC")
        files["/" + rel] = (data, types[path.suffix])
    files["/"] = files["/index.html"]
    return files


class Sessions:
    def __init__(self):
        self.lock = threading.Lock()
        self.codes = {}
        self.tokens = {}

    def issue(self):
        with self.lock:
            self.codes = {k: v for k, v in self.codes.items() if v[0] > time.monotonic()}
            if len(self.codes) > 20:
                self.codes.clear()
            code = f"{secrets.randbelow(10**10):010}"
            self.codes[code] = (time.monotonic() + 120, 5)
            return code

    def pair(self, code):
        with self.lock:
            deadline, _ = self.codes.pop(code, (0, 0))
            if time.monotonic() >= deadline:
                self.codes = {
                    k: (d, n - 1) for k, (d, n) in self.codes.items() if n > 1 and d > time.monotonic()
                }
                raise Denied("SESSION", 401)
            token = secrets.token_urlsafe(32)
            self.tokens = {k: v for k, v in self.tokens.items() if v[1] > time.monotonic()}
            self.tokens[token] = (uid(), time.monotonic() + 1800)
            return {"token": token, "expiresIn": 1800}

    def check(self, key):
        sid, end = self.tokens.get(key, (None, 0))
        if end <= time.monotonic():
            raise Denied("SESSION", 401)
        return sid


def public(obj):
    return {
        k: v for k, v in obj.items() if k not in ("signature", "operation", "dispatch", "pid", "birth")
    }


def verification(c, sid=None):
    from .evidence import status

    state = status()
    state["lastTask"] = c.task() and c.task()["phase"]
    return {
        "ML01": state,
        "ML02": ml02.report(c, sid, state),
    }


def snapshot(c, sid):
    with c.lock:
        if c.unsafe:
            raise Denied("STORAGE_UNSAFE", 503)
        d, m, t = c.data, c.m, c.task()
        cursor = d.cursor()
        obs = now()
        permissions = {}
        for a in ACTIONS:
            permissions[a] = c.reason(sid, a, {"scope": "run"}, t)
        if t:
            t = public(t)
            t.update(allowedActions=[a for a, v in permissions.items() if not v])

        def owner(s):
            return "local" if not m[s] else "mine" if m[s] == sid else "other"

        verification_state = verification(c, sid)
        tech = verification_state["ML02"]
        return dict(
            apiVersion=VERSION,
            buildId=BUILD,
            frontBuild=FRONT,
            instanceId=c.instance,
            dataEpoch=m["epoch"],
            schema=SCHEMA,
            cursor=cursor,
            revision=m["revision"],
            source="local",
            observedAt=obs,
            validUntil=obs + 6,
            task=t,
            inputVersion=INPUT,
            permissions=permissions,
            errors=ERRORS,
            capabilities=ml02.page_capabilities(
                capabilities(verification_state["ML01"]["accepted"]), tech
            ),
            verification=verification_state,
            policies=dict(
                window=m["window"],
                revision=m["policy"],
                held=m["held"],
                reason=c.window_reason(),
                restored=m["restored"],
                scope=(m["window"] or {}).get("scope","selfcheck"),
            ),
            resources=dict(slot=m["slot"], release=m["release"], gpu=((m["release"] or {}).get("gpu","pending") if m["slot"] in ("released","pending") else "reserved" if t and t.get("kind") in ("ml02.v2","ml02.v2p","ml02.v2s","ml02.v2w","ml02.v2a","ml02.v2g","ml02.o","ml02.os","ml02.n0r","ml02.oh","ml02.hr") and m["slot"] not in IDLE else "unused"), observedAt=obs),
            control=dict(
                run=owner("run"), review=owner("review"), version=m["control"], changes=m["changes"][-10:]
            ),
            operations=[public(row) for row in d.rows("operations", 20)],
            attempts=[public(row) for row in d.rows("attempts", 20, t["taskId"])] if t else [],
            checkpoints=[public(row) for row in d.rows("checkpoints", 15, t["taskId"])] if t else [],
            events=d.events(max(0, cursor - 15)),
            history=[public(row) for row in d.rows("tasks", 10)],
        )


def query(c, sid, path, q):
    with c.lock:
        d = c.data
        if path in ("bootstrap", "capabilities", "policies", "resources"):
            state = snapshot(c, sid)
            return state if path == "bootstrap" else state[path]
        if path == "changes":
            return d.events(int(q.get("after", "0")))
        if path in ("handoff", "handoff/changes"):
            since = int(q.get("since", "0"))
            return dict(
                build=BUILD,
                control=c.m["control"],
                cursor=d.cursor(),
                slot=c.m["slot"],
                changes=[row for row in c.m["changes"] if row["cursor"] > since],
                events=d.events(since),
                external="off",
                verification=verification(c, sid),
            )
        if path in ("verification/ML01", "verification/ML02"):
            return verification(c, sid)[path.split("/")[1]]
        if path in ("tasks", "operations"):
            return [public(o) for o in d.rows(path, 50, offset=max(0, int(q.get("offset", "0"))))]
        match = re.fullmatch(
            r"(tasks|operations|releases)/([a-f0-9]{32})(?:/(metrics|checkpoints))?", path
        )
        if match:
            table, key, field = match.groups()
            record = d.get(table, key)
            if record and not field:
                res = public(record)
                if table == "tasks":
                    res["attempts"] = [public(o) for o in d.rows("attempts", -1, key)]
                return res
            if record and table == "tasks":
                if field == "metrics":
                    return [
                        e
                        for e in d.events(int(q.get("after", "0")), 1000)
                        if e["taskId"] == key and e["kind"] == "progress"
                    ]
                return [public(o) for o in d.rows("checkpoints", -1, key)]
        raise Denied("NOT_FOUND", 404)


def application(c, sessions, host):
    files = asset_map()
    app = FastAPI(openapi_url=None, docs_url=None, redoc_url=None, redirect_slashes=False)

    async def stream(request, key, cursor):
        cursor_only = request.headers.get("x-ml02-events") == "cursor"
        beat = 0
        while not c.closing and not c.unsafe and not await request.is_disconnected():
            try:
                sessions.check(key)
            except Denied:
                break
            with c.lock:
                events = c.data.events(cursor)
            for item in events:
                cursor = item["eventId"]
                if cursor_only:
                    item = {k: item[k] for k in ("eventId", "dataEpoch", "entityRevision")}
                yield b"id: " + str(cursor).encode() + b"\ndata: " + encode(item) + b"\n\n"
            if time.monotonic() >= beat:
                yield b": heartbeat\n\n"
                beat = time.monotonic() + 1.5
            await asyncio.sleep(0.18)

    @app.api_route("/{path:path}", methods=["GET", "POST", "HEAD", "OPTIONS", "PUT", "DELETE", "PATCH"])
    async def handle(request: Request, path: str):
        h = request.headers
        try:
            if h.getlist("host") != [host] or (
                h.getlist("origin") and h.getlist("origin") != ["http://" + host]
            ):
                raise Denied("SOURCE", 403)
            if request.method == "GET" and "/" + path in files:
                data, mime = files["/" + path]
                return Response(data, headers=HEADERS, media_type=mime)
            if request.method == "GET" and "/" + path == PREFIX + "/health/live":
                return JSONResponse({"live": True}, headers=HEADERS)
            if not path.startswith("api/v1/") or request.method not in ("POST", "GET"):
                raise Denied("NOT_FOUND", 404)
            path = path[7:]
            if request.method == "POST":
                if (
                    h.getlist("origin") != ["http://" + host]
                    or h.get("content-type") != "application/json"
                ):
                    raise Denied("SOURCE", 403)
                if not 1 <= int(h.get("content-length", "0")) <= 4096:
                    raise Denied("REQUEST", 422)
                raw = await asyncio.wait_for(request.body(), 3)
                body = json.loads(raw)
                if not isinstance(body, dict):
                    raise Denied("REQUEST", 422)
                if path == "session/pair":
                    if (
                        h.get("x-ml01-build") != FRONT
                        or set(body) != {"code"}
                        or not isinstance(body["code"], str)
                    ):
                        raise Denied("VERSION", 409)
                    pair = sessions.pair(body["code"])
                    return JSONResponse(dict(pair, ml02Mode=ml02.mode(c)), headers=HEADERS)
            key = h.get("authorization", "").removeprefix("Bearer ")
            if h.get("authorization") != "Bearer " + key:
                raise Denied("SESSION", 401)
            sid = sessions.check(key)
            if h.get("x-ml01-build") != FRONT:
                raise Denied("VERSION")
            if request.method == "GET":
                if path == "events":
                    cursor = int(request.query_params.get("after", 0))
                    return StreamingResponse(
                        stream(request, key, cursor), media_type="text/event-stream", headers=HEADERS
                    )
                result = query(c, sid, path, request.query_params)
                if path == "bootstrap" and "x-ml02-page" in h:
                    result = ml02.for_page(result, int(h["x-ml02-page"]))
            elif path == "session/close":
                sessions.tokens.pop(key, None)
                result = dict(closed=True)
            elif (
                path == "safety/yield"
                and set(body) == {"operationId"}
                and re.fullmatch("[a-f0-9]{32}", str(body["operationId"]))
            ):
                result = public(c.yield_now(body["operationId"]))
            elif path == "preflights" and set(body) == {"action", "params"}:
                result = c.preflight(sid, body["action"], body["params"])
            elif path == "commands":
                result = public(c.run(sid, body))
            else:
                raise Denied("FEATURE_OFF", 403)
            accepted = (
                request.method == "POST"
                and isinstance(result, dict)
                and result.get("status") == "accepted"
            )
            return JSONResponse(result, 202 if accepted else 200, headers=HEADERS)
        except Denied as e:
            return JSONResponse(
                dict(code=e.code, detail=ERRORS.get(e.code, e.code), **({"resourceReason":e.resource_reason} if e.resource_reason in ("DEVICE_ID","GPU_ACCOUNTING","FOREIGN_ENGINE","GPU_VRAM","GPU_PROCESS_MEMORY","GPU_MEMORY_CHANGE","GPU_NOT_QUIET","HOST_MEMORY","GPU_JOB_OWNERSHIP","GPU_CPU_ROLE_COMPUTE","GPU_CPU_ROLE_GRAPHICS","GPU_ENGINE_UNCLASSIFIED","GPU_ENGINE_UNOBSERVED") else {})), e.status, headers=HEADERS
            )
        except (TypeError, ValueError, OverflowError, TimeoutError, RecursionError):
            return JSONResponse(dict(code="REQUEST", detail=ERRORS["REQUEST"]), 422, headers=HEADERS)
        except (OSError, sqlite3.Error):
            c.fail_closed()
            return JSONResponse(
                dict(code="STORAGE_UNSAFE", detail=ERRORS["STORAGE_UNSAFE"]), 503, headers=HEADERS
            )

    return app
