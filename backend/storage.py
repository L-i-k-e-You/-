"""Serial writes, immutable checkpoint directories, crash reconciliation."""

import contextlib
import json
import os
import re
import shutil
import sqlite3
import threading
import time

from .platform_win import (
    BUILD,
    WORKER,
    checked,
    digest,
    encode,
    put,
    uid,
)

SCHEMA = 1
INPUT = digest(encode(["ML01", "range-v1", 1, 100, digest(checked(WORKER).read_bytes())]))
DDL = """
BEGIN IMMEDIATE;
CREATE TABLE state(id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL);
CREATE TABLE tasks(id TEXT PRIMARY KEY, body TEXT NOT NULL);
CREATE TABLE attempts(id TEXT PRIMARY KEY, task TEXT REFERENCES tasks, slot INTEGER UNIQUE, body TEXT NOT NULL);
CREATE TABLE operations(id TEXT PRIMARY KEY, body TEXT NOT NULL);
CREATE TABLE releases(id TEXT PRIMARY KEY, body TEXT NOT NULL);
CREATE TABLE checkpoints(id TEXT PRIMARY KEY, task TEXT REFERENCES tasks, body TEXT NOT NULL);
CREATE TABLE units(task TEXT REFERENCES tasks, number INTEGER CHECK(number BETWEEN 1 AND 100),
                   checkpoint TEXT REFERENCES checkpoints, PRIMARY KEY(task,number));
CREATE TABLE events(id INTEGER PRIMARY KEY AUTOINCREMENT, body TEXT NOT NULL);
PRAGMA user_version=1;
"""


def now():
    return round(time.time(), 3)


def pack(obj):
    return encode(obj).decode()


def ensure_tree(root):
    for p in checked(root).rglob("*"):
        checked(p)


def open_db(path, new=False):
    for suff in ("", "-journal", "-shm", "-wal"):
        checked(path.parent / (path.name + suff))
    if not new and (not path.is_file() or path.stat().st_size == 0):
        raise ValueError("DATABASE_MISSING")
    db = sqlite3.connect(
        path.as_uri() + ("?mode=rwc" if new else "?mode=rw"),
        uri=True,
        timeout=0.35,
        check_same_thread=False,
        isolation_level=None,
    )
    try:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA trusted_schema=OFF")
        if not new:
            if db.execute("PRAGMA user_version").fetchone()[0] != SCHEMA:
                raise ValueError("SCHEMA")
            if (
                db.execute("PRAGMA integrity_check").fetchone()[0] != "ok"
                or db.execute("PRAGMA foreign_key_check").fetchone()
            ):
                raise ValueError("INTEGRITY")
        if db.execute("PRAGMA journal_mode=DELETE").fetchone()[0] != "delete":
            raise ValueError("JOURNAL")
        for key, value in [("synchronous", 2), ("foreign_keys", 1), ("busy_timeout", 350)]:
            db.execute(f"PRAGMA {key}={value}")
            if db.execute(f"PRAGMA {key}").fetchone()[0] != value:
                raise ValueError("PRAGMA")
        return db
    except BaseException:
        db.close()
        raise


class Ledger:
    def __init__(self, root):
        self.root = checked(root)
        self.lock = threading.RLock()
        self.points = checked(root / "points")
        self.points.mkdir(exist_ok=True)
        self.runs = checked(root / "runs")
        self.runs.mkdir(exist_ok=True)
        path = checked(root / "ledger.db")
        marker = checked(root / "initialized")
        new = (
            not marker.exists()
            and not path.exists()
            and not any(self.points.iterdir())
            and not any(self.runs.iterdir())
        )
        if new:
            put(marker, {"schema": SCHEMA})
        self.db = open_db(path, new)
        if new:
            self.db.executescript(DDL)
            self.meta = dict(
                epoch=uid(),
                revision=1,
                generation=1,
                policy=1,
                run=None,
                review=None,
                control=1,
                changes=[],
                current=None,
                held=True,
                window=None,
                release=None,
                slot="free",
                restored=False,
            )
            self.db.execute("INSERT INTO state VALUES(1,?)", (pack(self.meta),))
            self.db.commit()
        else:
            self.meta = json.loads(self.db.execute("SELECT body FROM state").fetchone()[0])
            if not marker.exists():
                raise ValueError("MARKER")

    @contextlib.contextmanager
    def tx(self):
        with self.lock:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                yield
                self.db.execute("UPDATE state SET body=? WHERE id=1", (pack(self.meta),))
                self.db.commit()
            except BaseException:
                self.db.rollback()
                self.meta = json.loads(self.db.execute("SELECT body FROM state").fetchone()[0])
                raise

    def get(self, table, key):
        row = self.db.execute(f"SELECT body FROM {table} WHERE id=?", (key,)).fetchone()
        return json.loads(row[0]) if row else None

    def rows(self, table, limit=50, task=None, offset=0):
        condition = "WHERE task=?" if task else ""
        args = ([task] if task else []) + [limit, offset]
        return [
            json.loads(row[0])
            for row in self.db.execute(
                f"SELECT body FROM {table} {condition} ORDER BY rowid DESC LIMIT ? OFFSET ?", args
            )
        ]

    def save(self, table, key, row):
        self.db.execute(
            f"INSERT INTO {table}(id,body) VALUES(?,?) ON CONFLICT(id) DO UPDATE SET body=excluded.body",
            (key, pack(row)),
        )

    def attempt(self, a, ended=False):
        self.db.execute(
            """INSERT INTO attempts VALUES(?,?,?,?) ON CONFLICT(id)
          DO UPDATE SET slot=excluded.slot,body=excluded.body""",
            (a["dispatch"], a["taskId"], None if ended else 1, pack(a)),
        )

    def event(self, kind, t=None, reason=None, *, experiment=None):
        self.meta["revision"] += 1
        t = t or {}
        data = dict(
            kind=kind,
            at=now(),
            dataEpoch=self.meta["epoch"],
            entity="center",
            entityRevision=self.meta["revision"],
            taskId=t.get("taskId"),
            attemptId=t.get("attemptId"),
            step=t.get("observedStep"),
            durable=t.get("durableStep"),
            reasonCode=reason,
        )
        if experiment:
            data["experiment"] = experiment
        self.db.execute("INSERT INTO events(body) VALUES(?)", (pack(data),))

    def cursor(self):
        return self.db.execute("SELECT coalesce(max(id),0) FROM events").fetchone()[0]

    def events(self, after, limit=100):
        return [
            dict(json.loads(row[1]), eventId=row[0])
            for row in self.db.execute(
                "SELECT id, body FROM events WHERE id>? ORDER BY id LIMIT ?", (after, limit)
            )
        ]

    def publish(self, t, step, hook):
        start = time.monotonic()
        key = uid()
        temp = checked(self.points / ("partial-" + key))
        temp.mkdir()
        numbers = list(range(1, step + 1))
        put(temp / "numbers.json", numbers)
        hook("partial", step)
        data = checked(temp / "numbers.json").read_bytes()
        if data != encode(numbers):
            raise ValueError("CHECKSUM")
        m = dict(
            id=key,
            schema=SCHEMA,
            inputRef=INPUT,
            taskId=t["taskId"],
            attemptId=t["attemptId"],
            dispatch=t["dispatch"],
            step=step,
            nextStep=step + 1,
            checksum=digest(data),
            size=len(data),
            total=sum(numbers),
            at=now(),
            prior=t["checkpointRef"],
        )
        put(temp / "manifest.json", m)
        os.rename(temp, checked(self.points / key))
        hook("published", step)
        return dict(
            m,
            fingerprint=digest(encode(m)),
            valid=True,
            saveMs=round((time.monotonic() - start) * 1000, 2),
        )

    def _atomic_receipt(self,t):
        # Completed ML02 artifacts are not ML01 numbers or fixture data.
        from workers.ml02_tech import STAGES,BIND
        kind=t.get("kind",""); role=kind.removeprefix("ml02.")
        if (kind!="ml02."+role or role not in STAGES or t.get("inputRef")!=BIND or
                t.get("atomicReceiptVersion")!=1 or t.get("revoked")):raise ValueError("ATOMIC_INPUT")
        scope,folder,_=STAGES[role]; raw=checked(folder/"build-receipt.json").read_bytes();j=json.loads(raw)
        attempt=self.get("attempts",t["dispatch"])
        if not (attempt and j.get("identity")==[t["taskId"],t["attemptId"],t["dispatch"],attempt["generation"]]
                and j.get("scope")==scope and j.get("inputs")==BIND and digest(raw)==t.get("artifactSHA256")):
            raise ValueError("ATOMIC_RECEIPT")
        return raw

    def publish_atomic(self,t):
        raw=self._atomic_receipt(t);key=uid();temp=checked(self.points/("partial-"+key));temp.mkdir()
        m=dict(id=key,schema=SCHEMA,kind=t["kind"],atomicReceiptVersion=1,inputRef=t["inputRef"],
               taskId=t["taskId"],attemptId=t["attemptId"],dispatch=t["dispatch"],step=1,nextStep=2,
               checksum=digest(raw),size=len(raw),at=now(),prior=None)
        put(temp/"manifest.json",m);os.rename(temp,checked(self.points/key))
        return dict(m,fingerprint=digest(encode(m)),valid=True,saveMs=0)

    def verify(self, key, t, expected=None):
        if t.get("atomicReceiptVersion")==1:
            if not re.fullmatch("[0-9a-f]{32}",key):raise ValueError("INPUT")
            raw=checked(self.points/key/"manifest.json").read_bytes();m=json.loads(raw)
            source=self._atomic_receipt(t)
            if not(m.get("id")==key and m.get("schema")==SCHEMA and m.get("step")==1 and m.get("nextStep")==2
                   and m.get("prior") is None and m.get("kind")==t["kind"] and m.get("atomicReceiptVersion")==1
                   and all(m.get(k)==t[k] for k in ("inputRef","dispatch","attemptId","taskId"))
                   and m.get("checksum")==digest(source) and m.get("size")==len(source)
                   and (expected is None or expected==digest(raw))):raise ValueError("ATOMIC_MANIFEST")
            return dict(m,fingerprint=digest(raw),valid=True)
        if not re.fullmatch("[0-9a-f]{32}", key) or t["inputRef"] != INPUT or t.get("revoked"):
            raise ValueError("INPUT")
        path = checked(self.points / key)
        raw = checked(path / "manifest.json").read_bytes()
        m = json.loads(raw)
        n = m["step"]
        attempt = self.get("attempts", m["dispatch"])
        if not (
            type(n) is int
            and 1 <= n <= 100
            and m["nextStep"] == n + 1
            and m["schema"] == SCHEMA
            and m["taskId"] == t["taskId"]
            and m["inputRef"] == INPUT
            and m["id"] == key
            and attempt
            and attempt["taskId"] == t["taskId"]
            and attempt["attemptId"] == m["attemptId"]
            and m["total"] == n * (n + 1) // 2
            and (expected is None or expected == digest(raw))
        ):
            raise ValueError("MANIFEST")
        data = checked(path / "numbers.json").read_bytes()
        if (
            data != encode(list(range(1, n + 1)))
            or len(data) != m["size"]
            or digest(data) != m["checksum"]
        ):
            raise ValueError("CHECKSUM")
        return dict(m, fingerprint=digest(raw), valid=True)

    def register(self, t, m):
        n = m["step"]
        if m["prior"] != t["checkpointRef"] or n <= t["durableStep"]:
            raise ValueError("CHAIN")
        self.db.execute("INSERT INTO checkpoints VALUES(?,?,?)", (m["id"], t["taskId"], pack(m)))
        self.db.executemany(
            "INSERT INTO units VALUES(?,?,?)",
            [(t["taskId"], i, m["id"]) for i in range(t["durableStep"] + 1, n + 1)],
        )
        t.update(checkpointRef=m["id"], durableStep=n)
        self.event("checkpoint", t)

    def _reverify_booktrain2(self, t):
        """One externally authorized revalidation: original completed G2, not a retry/load.
        The prior invalid/fallback events and frozen invalid bodies remain evidence.
        """
        from .platform_win import ROOT
        from workers.ml02_tech import STAGES,BOOK_DIR,BOOK_SECOND
        if t.get("taskId")!="8161af8c68826af13dfc6c31af1dc4a0" or t.get("phase")!="invalid":return False
        freeze=checked(BOOK_DIR/"G2控制器元组错误_原点重新核验冻结.json").read_bytes()
        if digest(freeze)!="5c5b841c9ba2c7f0c00c202f9acce93926babdfa469b1eaaebd17cf235ef41d5":raise ValueError("REVALIDATION_IDENTITY")
        z=json.loads(freeze); old=z["task"]; point=z["invalidPoint"]; a=z["attempt"]; r=z["release"]; folder=STAGES["booktrain2"][1]
        with self.tx():
            # Re-read the exact old invalid state inside this transaction. No historical
            # attempt/release/manifest/event/elapsed timestamp is rewritten.
            if self.get("tasks",old["taskId"])!=old or t!=old or self.get("attempts",a["dispatch"])!=a or self.get("releases",r["releaseId"])!=r or self.get("checkpoints",point["id"])!=point:raise ValueError("REVALIDATION_CHANGED")
            if (self.meta["slot"] not in ("free","released") or self.db.execute("SELECT id FROM attempts WHERE slot IS NOT NULL").fetchone() or len(self.rows("checkpoints",-1,old["taskId"]))!=1 or self.db.execute("SELECT number FROM units WHERE task=?",(old["taskId"],)).fetchone()
                or old["kind"]!="ml02.booktrain2" or old["atomicReceiptVersion"]!=1 or old["reasonCode"]!="CHECKPOINT_MISMATCH" or old["revoked"] or old["observedStep"]!=1 or old["durableStep"]!=0 or old["checkpointRef"] is not None
                or point["valid"] is not False or point["reason"]!="CHECKPOINT_MISMATCH" or a["phase"]!="completed" or a["durableStep"]!=1 or not a["endedAt"] or a["releaseId"]!=r["releaseId"]
                or not(r["process"] and r["locks"] and r["gpu"]=="released" and r["deviceEvidence"]["verified"] and not r["pendingReasons"])):raise ValueError("REVALIDATION_PRECONDITIONS")
            for e in z["events"]:
                row=self.db.execute("SELECT body FROM events WHERE id=?",(e["id"],)).fetchone()
                if not row or row[0]!=e["raw"]:raise ValueError("REVALIDATION_HISTORY")
            history=ROOT/"reports/ML02/D2/续研20261223/技术预验证"
            if (digest(checked(history/"ML02-D4-rev63-G1G2同载实际对照_源码.zip").read_bytes())!=z["oldSourceArchive"] or digest(checked(history/"ML02-D4-rev64-G1G2原入口元组纠正_源码.zip").read_bytes())!=z["correctedSourceArchive"]):raise ValueError("REVALIDATION_SOURCE")
            manifest=checked(self.points/point["id"]/"manifest.json").read_bytes()
            if digest(manifest)!=z["pointRawSHA256"] or point["fingerprint"]!=z["pointRawSHA256"] or digest(self._atomic_receipt(old))!=z["artifactSHA256"] or z["originalTrainingSpec"]!=BOOK_SECOND or len(z["sixStateSHA"])!=6 or any(digest(checked(folder/"checkpoint-32"/n).read_bytes())!=h for n,h in z["sixStateSHA"].items()):raise ValueError("REVALIDATION_BYTES")
            verified=self.verify(point["id"],old,point["fingerprint"])
            if verified["step"]!=1 or verified["prior"] is not None or verified["fingerprint"]!=point["fingerprint"]:raise ValueError("REVALIDATION_VERIFY")
            restored=dict(point);restored.pop("reason");restored["valid"]=True
            new=dict(old,checkpointRef=point["id"],durableStep=1,phase="completed",reasonCode=None)
            self.db.execute("UPDATE checkpoints SET body=? WHERE id=?",(pack(restored),point["id"]))
            self.db.execute("INSERT INTO units VALUES(?,?,?)",(old["taskId"],1,point["id"]))
            self.save("tasks",old["taskId"],new)
            self.event("reconciled",new)
        return True

    def reconcile(self):
        """Called exclusively on startup. Never consume partial data or auto-dispatch."""
        for path in list(self.points.iterdir()):
            checked(path)
            if self.get("checkpoints", path.name):
                continue
            try:
                if not re.fullmatch("[0-9a-f]{32}", path.name):
                    raise ValueError("PARTIAL")
                t = self.get("tasks", self.meta["current"])
                m = self.verify(path.name, t)
                if (
                    t["dispatch"] != m["dispatch"]
                    or self.meta["slot"] not in ("busy", "reserved", "releasing")
                    or m["prior"] != t["checkpointRef"]
                    or m["step"] <= t["durableStep"]
                ):
                    raise ValueError("UNPROVEN")
            except (ValueError, KeyError, OSError, TypeError):
                quarantine = checked(self.root / "quarantine")
                quarantine.mkdir(exist_ok=True)
                path.rename(quarantine / uid())
                with self.tx():
                    self.event("quarantine")
            else:
                with self.tx():
                    t["observedStep"] = max(t["observedStep"], m["step"])
                    self.register(t, m)
                    self.save("tasks", t["taskId"], t)
                    self.event("reconciled", t)
        for t in self.rows("tasks", -1):
            # A single corrected startup exception invalidated this exact preverified
            # atomic point. Never generalize to other invalid checkpoints.
            from .platform_win import ROOT
            if self.root==ROOT/"state/ML01" and t.get("taskId")=="8161af8c68826af13dfc6c31af1dc4a0" and t.get("phase")=="invalid":
                try:
                    if self._reverify_booktrain2(t):t=self.get("tasks",t["taskId"])
                except (ValueError,KeyError,OSError,TypeError,sqlite3.Error):
                    pass  # a mismatch is still invalid; original checks below fail closed
            if t.get("kind") == "ml02.fixture":
                from .ml02 import isolated
                if not isolated(self.root):
                    raise ValueError("FIXTURE_SCOPE")
                continue  # No numbered checkpoints in receipt-only test tasks.
            if t.get("revoked"):
                continue
            best = None
            for p in self.rows("checkpoints", -1, t["taskId"]):
                if not p["valid"]:
                    continue
                try:
                    self.verify(p["id"], t, p["fingerprint"])
                except (ValueError, KeyError, OSError, TypeError):
                    p.update(valid=False, reason="CHECKPOINT_MISMATCH")
                    with self.tx():
                        self.db.execute("UPDATE checkpoints SET body=? WHERE id=?", (pack(p), p["id"]))
                        self.event("invalid", t)
                else:
                    if not best or best["step"] < p["step"]:
                        best = p
            step = best["step"] if best else 0
            valid_input=t["inputRef"]==INPUT
            if t.get("atomicReceiptVersion")==1:
                from workers.ml02_tech import STAGES,BIND
                valid_input=(t["inputRef"]==BIND and t.get("kind","").removeprefix("ml02.") in STAGES)
            if step != t["durableStep"] or not valid_input:
                with self.tx():
                    self.db.execute("DELETE FROM units WHERE task=? AND number>?", (t["taskId"], step))
                    t.update(
                        durableStep=step,
                        checkpointRef=best and best["id"],
                        reasonCode="CHECKPOINT_MISMATCH",
                    )
                    if t["phase"] != "cancelled":
                        t.update(phase="stopped" if best else "invalid")
                    self.save("tasks", t["taskId"], t)
                    self.event("fallback", t)

    def backup(self, dest):
        with self.lock:
            if self.meta["slot"] not in ("free", "released"):
                raise ValueError("BUSY")
            checked(dest).mkdir()
            ensure_tree(self.points)
            shutil.copytree(self.points, dest / "points")
            with contextlib.closing(sqlite3.connect(dest / "ledger.db")) as db:
                self.db.backup(db)
            put(dest / "initialized", {"schema": SCHEMA})
            put(
                dest / "backup.json",
                dict(
                    schema=SCHEMA,
                    build=BUILD,
                    cursor=self.cursor(),
                    at=now(),
                    epoch=self.meta["epoch"],
                    files={
                        str(p.relative_to(dest)): digest(p.read_bytes())
                        for p in dest.rglob("*")
                        if p.is_file()
                    },
                ),
            )


def restore_copy(source, dest):
    """Always use a fresh destination. Never grants an old lease or permission."""
    ensure_tree(source)
    info = json.loads((source / "backup.json").read_bytes())
    files = {
        str(p.relative_to(source)): digest(p.read_bytes())
        for p in source.rglob("*")
        if p.is_file() and p != source / "backup.json"
    }
    if files != info["files"] or info["schema"] != SCHEMA or info["build"] != BUILD:
        raise ValueError("BACKUP")
    shutil.copytree(source, checked(dest))
    db = Ledger(dest)
    try:
        if db.cursor() != info["cursor"] or db.meta["epoch"] != info["epoch"]:
            raise ValueError("BACKUP_MISMATCH")
        for t in db.rows("tasks", -1):
            if not t.get("revoked"):
                for p in db.rows("checkpoints", -1, t["taskId"]):
                    if p["valid"]:
                        db.verify(p["id"], t, p["fingerprint"])
        db.reconcile()
        with db.tx():
            db.meta.update(epoch=uid(), run=None, review=None, window=None, held=True, restored=True)
            db.meta["generation"] += 1
            db.meta["control"] += 1
            for t in db.rows("tasks", -1):
                t.update(restoreBlocked=True, reasonCode="RECOVERY_REQUIRED")
                db.save("tasks", t["taskId"], t)
            db.event("restored")
    finally:
        db.db.close()
