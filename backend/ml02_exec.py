"""ML02's scoped V2/V3 technical actions in the existing ML01 controller, not a second scheduler.

The original numeric window never authorises this action. A new window uses the same
session, intent, slot, ledger, Job Object, safety yield, monotonic deadline and release.
There is no model launch in this module and no automatic repetition of a failed build.
"""
import hashlib, json, shutil, threading, time
from pathlib import Path
from .control import Center, Denied, IDLE, local_day
from .platform_win import ROOT, BoundChild, checked, digest, encode, lock_free, uid
from workers.ml02_tech import BOOK_DIR,BOOK_SPEC,BOOK_TRAIN,BOOK_TRAIN_FILE,BOOK_G1,BOOK_G1_FILE,BOOK_SEEN,BOOK_SEEN_FILE,BOOK_SECOND,BOOK_SECOND_FILE,BOOK_SECOND_EVAL,BOOK_SECOND_EVAL_FILE,BOOK_COMPARE,BOOK_COMPARE_FILE,BOOK_COMPARE_LIMIT,GDN_PROBE,GDN_PROBE_FILE,GDN_MAP_FILE,GDN_PROBE_LIMIT,GDN_TRAIN,GDN_TRAIN_FILE,GDN_TRAIN_LIMIT,GDN_LR_TRAIN,GDN_LR_TRAIN_FILE,GDN_LR_TRAIN_LIMIT,GDN_COURSE,GDN_COURSE_FILE,GDN_COURSE_LIMIT,GDN_COURSE_DIR,GDN_FIT,GDN_FIT_FILE,GDN_FIT_LIMIT,GDN_FIT_STATIC,GDN_FIT_EVAL,GDN_FIT_EVAL_FILE,GDN_FIT_EVAL_LIMIT,GDN_FIT_NATIVE,GDN_FIT_NATIVE_FILE,GDN_FIT_NATIVE_LIMIT,GDN_FIT_CPU,GDN_FIT_CPU_FILE,GDN_FIT_CPU_LIMIT,GDN_FIT_FOCUS,GDN_FIT_FOCUS_FILE,GDN_FIT_FOCUS_LIMIT,GDN_FIT_MEMFT,GDN_FIT_MEMFT_FILE,GDN_FIT_MEMFT_LIMIT,GDN_FIT_MEMFT_EVAL,GDN_FIT_MEMFT_EVAL_FILE,GDN_FIT_MEMFT_EVAL_LIMIT,GDN_FIT_PUBLIC,GDN_FIT_PUBLIC_FILE,GDN_FIT_PUBLIC_LIMIT,GDN_COURSE_MEMFT,GDN_COURSE_MEMFT_FILE,GDN_COURSE_MEMFT_LIMIT,GDN_COURSE_MEMFT_EVAL,GDN_COURSE_MEMFT_EVAL_FILE,GDN_COURSE_MEMFT_EVAL_LIMIT,GDN_COURSE_MEMFT_EVAL2,GDN_COURSE_MEMFT_EVAL2_FILE,GDN_COURSE_MEMFT_EVAL2_LIMIT,GDN_EXPLICIT_COURSE,GDN_EXPLICIT_COURSE_DIR,GDN_EXPLICIT_COURSE_FILE,GDN_EXPLICIT_COURSE_LIMIT,GDN_EXPLICIT_EVAL,GDN_EXPLICIT_EVAL_FILE,GDN_EXPLICIT_EVAL_LIMIT,GDN_FIT_FOCUS_EVAL,GDN_FIT_FOCUS_EVAL_FILE,GDN_FIT_FOCUS_EVAL_LIMIT,GDN_FIT_FOCUS_EVAL2,GDN_FIT_FOCUS_EVAL2_FILE,GDN_FIT_FOCUS_EVAL2_LIMIT,GDN_FIT_FOCUS_EVAL3,GDN_FIT_FOCUS_EVAL3_FILE,GDN_FIT_FOCUS_EVAL3_LIMIT,GDN_FIT_PACK,GDN_FIT_PACK_SHA,GDN_COURSE_EVAL,GDN_COURSE_EVAL_FILE,GDN_COURSE_EVAL_LIMIT,GDN_NATIVE_PROB,GDN_NATIVE_PROB_FILE,GDN_NATIVE_PROB_LIMIT,GDN_NATIVE_PROB2,GDN_NATIVE_PROB2_FILE,GDN_NATIVE_PROB2_LIMIT,GDN_COURSE_PROOF,GDN_COURSE_PACK,GDN_COURSE_PACK_SHA,GDN_CLOSED,GDN_CLOSED_FILE,GDN_CLOSED_LIMIT,GDN_CLOSED_PACK,GDN_CLOSED_PACK_SHA,GDN_LR_CLOSED,GDN_LR_CLOSED_FILE,GDN_LR_CLOSED_LIMIT,GDN_LR_CLOSED_PACK,GDN_LR_CLOSED_PACK_SHA,GDN_LR_SEEN,GDN_LR_SEEN_FILE,GDN_LR_SEEN_LIMIT,GDN_LR_SEEN2,GDN_LR_SEEN2_FILE,GDN_LR_SEEN2_LIMIT
from workers.ml02_tech import GDN_BID,GDN_BID_LIMIT,GDN_BID_DIR,GDN_BID_FILE,bidirectional_course,GDN_BID_EVAL,GDN_BID_EVAL_FILE,GDN_BID_EVAL_LIMIT,bidirectional_evaluation_identity
from workers.ml02_tech import SHARED14,SHARED14_FILE,SHARED14_LIMIT,shared14_spec
from workers.ml02_tech import SHARED139,SHARED139_FILE,SHARED139_LIMIT,shared139_spec
from workers.ml02_tech import SHARED139_EVAL,SHARED139_EVAL_FILE,SHARED139_EVAL_LIMIT,shared139_evaluation_identity,SEEN139_DIAG,SEEN139_DIAG_FILE,SEEN139_DIAG_LIMIT,seen139_diagnostic_identity,CONTRAST_DIR,CONTRAST_G0,CONTRAST_G0_FILE,CONTRAST_G0_LIMIT,contrast_g0_identity,CONTRAST_EVAL,CONTRAST_EVAL_FILE,CONTRAST_EVAL_LIMIT,contrast_eval_identity,CONTRAST_EVAL2,CONTRAST_EVAL2_FILE,CONTRAST_EVAL2_LIMIT,CONTRAST_EVAL48,CONTRAST_EVAL48_FILE,CONTRAST_EVAL48_LIMIT,contrast_eval48_identity,CONTRAST_EVAL64,CONTRAST_EVAL64_FILE,CONTRAST_EVAL64_LIMIT,contrast_eval64_identity,CONTRAST_EVAL80,CONTRAST_EVAL80_FILE,CONTRAST_EVAL80_LIMIT,contrast_eval80_identity,CONTRAST_EVAL80_TAIL,CONTRAST_EVAL80_TAIL_FILE,CONTRAST_EVAL80_TAIL_LIMIT,contrast_eval80_tail_identity,CONTRAST_EVAL64_RESULT,CONTRAST_EVAL48_RESULT,CONTRAST_SECOND_PROOF,CONTRAST_SECOND_PROOF_FILE,contrast_eval2_identity,CONTRAST_FIRST,CONTRAST_FIRST_FILE,CONTRAST_FIRST_LIMIT,CONTRAST_PREP,contrast_first_course,CONTRAST_SECOND,CONTRAST_SECOND_FILE,CONTRAST_SECOND_LIMIT,contrast_second_course,CONTRAST_THIRD,CONTRAST_THIRD_FILE,CONTRAST_THIRD_LIMIT,CONTRAST_EVAL2_PROOF,CONTRAST_EVAL2_PROOF_FILE,contrast_third_course,CONTRAST_MID,CONTRAST_MID_FILE,CONTRAST_MID_LIMIT,contrast_mid_course,CONTRAST_LAST,CONTRAST_LAST_FILE,CONTRAST_LAST_LIMIT,contrast_last_course,CONTRAST_FOURTH,CONTRAST_FOURTH_FILE,CONTRAST_FOURTH_LIMIT,contrast_fourth_course,CONTRAST_FIFTH,CONTRAST_FIFTH_FILE,CONTRAST_FIFTH_LIMIT,contrast_fifth_course,CONTRAST_SIXTH,CONTRAST_SIXTH_FILE,CONTRAST_SIXTH_LIMIT,contrast_sixth_course,CONTRAST_COMPETITION,CONTRAST_COMPETITION_FILE,CONTRAST_COMPETITION_LIMIT,CONTRAST_SEMANTIC,CONTRAST_SEMANTIC_FILE,CONTRAST_SEMANTIC_LIMIT,CONTRAST_SEMANTIC_EVAL,CONTRAST_SEMANTIC_EVAL_FILE,CONTRAST_SEMANTIC_EVAL_LIMIT,CONTRAST_TEACHER,CONTRAST_TEACHER_FILE,CONTRAST_TEACHER_LIMIT,CONTRAST_TEACHER2,CONTRAST_TEACHER2_FILE,CONTRAST_TEACHER2_LIMIT,CONTRAST_CROSS_DIR,CONTRAST_CROSS,CONTRAST_CROSS_FILE,CONTRAST_CROSS_LIMIT,CONTRAST_CROSS_EVAL,CONTRAST_CROSS_EVAL_FILE,CONTRAST_CROSS_EVAL_LIMIT,CONTRAST_CROSS_TAIL,CONTRAST_CROSS_TAIL_FILE,CONTRAST_CROSS_TAIL_LIMIT,contrast_cross_tail_identity,CONTRAST_G80_NATIVE,CONTRAST_G80_NATIVE_FILE,CONTRAST_G80_NATIVE_LIMIT,contrast_g80_native_identity,CONTRAST_G80_ROUTE,CONTRAST_G80_ROUTE_FILE,CONTRAST_G80_ROUTE_LIMIT,contrast_g80_route_identity,CONTRAST_GROUPMIX,CONTRAST_GROUPMIX_FILE,CONTRAST_GROUPMIX_LIMIT,contrast_groupmix_identity,CONTRAST_G80_NATIVE_RESULT_FILE,CONTRAST_TEACHER2_FAILURE,CONTRAST_TEACHER2_FAILURE_FILE,contrast_cross_course,CONTRAST_TEACHER_FAILURE,CONTRAST_TEACHER_FAILURE_FILE,CONTRAST_SEMANTIC_FAILURE,CONTRAST_SEMANTIC_FAILURE_FILE,contrast_teacher_identity,CONTRAST_COMP_FAILURE,CONTRAST_PAIR_RESULT,contrast_competition_course,CONTRAST_COMP_EVAL,CONTRAST_COMP_EVAL_FILE,CONTRAST_COMP_EVAL_LIMIT,CONTRAST_EVAL96_RESULT,contrast_comp_eval_identity,CONTRAST_EVAL96,CONTRAST_EVAL96_FILE,CONTRAST_EVAL96_LIMIT,contrast_eval96_identity,CONTRAST_PAIR,CONTRAST_PAIR_FILE,CONTRAST_PAIR_LIMIT,contrast_pair_identity,CONTRAST_PAIR_TAIL,CONTRAST_PAIR_TAIL_FILE,CONTRAST_PAIR_TAIL_LIMIT,CONTRAST_PAIR_PARTIAL,CONTRAST_PAIR_PARTIAL_FILE,contrast_pair_tail_identity,contrast_fourth_intervals,contrast_next_checkpoint_fits
from workers.ml02_tech import SINGLE_FACT_BALANCE_PLAN,SINGLE_FACT_BALANCE_EVAL_ROLES,single_fact_balance_plan,single_fact_balance_evaluation_identity,SINGLE_FACT_CAUSAL_ROLES,single_fact_causal_identity,SINGLE_FACT_DIR,SINGLE_FACT_G0,SINGLE_FACT_TRAIN,SINGLE_FACT_G1,SINGLE_FACT_STATIC,SINGLE_FACT_DATA,SINGLE_FACT_ROLES,SINGLE_FACT_WRITE,SINGLE_FACT_D_FLOOR,SINGLE_FACT_FIXED80,SINGLE_FACT_RESUME_ROLES,SINGLE_FACT_FOLLOWUP_ROLES,SINGLE_FACT_NEW_G0,SINGLE_FACT_G80,single_fact_pin,single_fact_course,single_fact_evaluation_identity,single_fact_resume_course,single_fact_followup_evaluation_identity,single_fact_identity,single_fact_floor,single_fact_fresh_baseline_evidence
from .storage import now
from workers.ml02_tech import STAGES,O_ONCE,HC_POLICY,ONE_POLICY,QUIET_POLICY,TRAIN_POLICY,TRAIN_RELEASE,TRAIN_BATCH,TRAIN_COMPILER,TRAIN_EDGE,TRAIN_CP,V5_DEFER,G_GRAPH,G_PANEL,G_CPU,G_CPU_PANEL,G_CPU_192,G_PROB,SECOND,PRE_EVAL,TRAIN_READ,SUPER_BASE,BRIEF,TASK_PANEL,MAP_PANEL,UNIT_PANEL,EXPLORATORY,REFORM_RESUME,REFORM_PANEL,MICRO_SPECS,MICRO,ALIGN_RULE,ALIGNED_LOW,ALIGNED_CPU_LOW,AA_ROLES,AA_SHA,AA_FILE,REL_SHA,REL_FILE,one_copy_path

WINDOW = "ml02.n0.window"
BUILD = "ml02.n0.build"
SCOPE = "ML02:V3:RadixArk:N0:cpu"
BINDING = "934bed6b1e7816d303869e82d67fb3f969aba80d2edfabc43633763a7509ffe0"
FOLDER = ROOT / "reports/ML02/D2/续研20261223/技术预验证"
BIND_FILE = FOLDER / "技术实测前置绑定修订3.json"
OUT = ROOT / "models/quantized/ML02-V3-N0-20261223"
WORKER = ROOT / "workers/ml02_tech.py"
MINUTES = 60
WINDOW_PARAMS = dict(seconds=40*MINUTES,margin=10*MINUTES,exclusive=True,scope=SCOPE,inputs=BINDING)
BUILD_PARAMS = dict(scope=SCOPE,inputs=BINDING)
# Owner 2026-12-24 00:12: only a new present-tense admission, not historical GPU release.
AA_OLD=("3f6084ed158bd8e2e217332392043f1f","aca9e53fbefdecd484bf5184106d41eb","65ccfb7ca8b0b919146778b2b4dc21676d37db223a0ccd6ed15741befc2a54f6")
BOOK_OLD=("8bda022cf4d932b0a9ea67df28d87ae1","498df93b4e9a9a6bb8ad709ed2c8fd88","70757c64761089fca289d5026f510473d018b54f6c7d2c783d2812ed5335e0ed")
BOOK_BODY="4b90c8fd1468eb1c2ef3142d074406a66894910f58a253f19244ca023dce3c16"
SHARED14_OLD=("e52b564d39f55bc9ba26773309d114ba","be2085a9106380287968dc9ed600b0fe","893a9c4d9ae707032965596da69aff31351bced040571c1cb2253de9573b9f74")
SHARED14_BODY="8c53a4389c5a6d6957481964c2945f12cfacd30f90259835f4e0a6c20ac20080"
SHARED14_TASK="694a60701dbe0f90e849e942403541da47fbb231be42db26a6de93990f5848b6"
SHARED14_OLD_CENTER=(8380,"2026-12-24T02:21:13.210000+00:00","87cc38397555c3fed6c3f7733ba526f4")
SEEN139_OLD=("10397b86a4dc101f72ff4a80bbb01b18","440552ef87d61a3038f0810788244056","2bf8ffd316cf286d994dbbae01894cbff72b2e785993ea8e76786a849d6f353c")
SEEN139_BODY="e2d25d823aab37a160f9dcd6ef429acb15cc37450b21369bd511b7c1d1008c42"
SEEN139_TASK="8036edbdd73fe05d44fce5e28b14a7883f92dd62a0c0629ce4837b70768429c4"
SEEN139_OLD_CENTER=(15704,"2026-12-24T03:08:00.972000+00:00","b7eeab71e86738b71149ec27e1bcad58")
def attested_history(c,t,role=None):
    if role in ("v2shared14","bookseen139diag"):
        isseen=role=="bookseen139diag";ds,rid,rsha=SEEN139_OLD if isseen else SHARED14_OLD;oldrole="bookcoursebid139eval"if isseen else "bookcoursebideval"
        oldtask=SEEN139_TASK if isseen else SHARED14_TASK;oldbody=SEEN139_BODY if isseen else SHARED14_BODY
        if not t or c.m["slot"]!="pending" or t.get("kind")!="ml02."+oldrole or t.get("phase")!="pending" or t.get("dispatch")!=ds or c.m.get("ml02Attempts",{}).get(run_key(oldrole))!=ds or hashlib.sha256(json.dumps(t,sort_keys=True,separators=(",",":")).encode()).hexdigest()!=oldtask or list(map(tuple,c.data.db.execute("SELECT id,slot FROM attempts WHERE slot IS NOT NULL")))!=[(ds,1)]:return False
        a=c.data.get("attempts",ds);r=c.data.get("releases",rid);raw=c.data.db.execute("SELECT body FROM attempts WHERE id=?",(ds,)).fetchone()
        return bool(a and r and raw and digest(raw[0].encode())==oldbody and a.get("endedAt") and a.get("phase")=="pending" and a.get("reasonCode")=="RELEASE_UNKNOWN" and a.get("releaseId")==rid and a.get("taskId")==t["taskId"]==r["taskId"] and c.m.get("release")==r and r.get("process")is False and r.get("locks")is True and r.get("gpu")=="released" and r.get("pendingReasons")==["process"] and hashlib.sha256(json.dumps(r,sort_keys=True,separators=(",",":")).encode()).hexdigest()==rsha)

    isbook=role=="bookg0";ds,rid,rsha=BOOK_OLD if isbook else AA_OLD
    if isbook and (not t or t.get("artifactSHA256")!="08c269fc5961b1b3a7598a5c8b34b9f2e78a3a9ac236e1701f41474f752e0753" or
        hashlib.sha256(json.dumps(t,sort_keys=True,separators=(",",":")).encode()).hexdigest()!="fa2052785478f9c9d8e20eda20ee52f8452a8e097f51d33b72815ae6b82ca2d6" or
        list(map(tuple,c.data.db.execute("SELECT id,slot FROM attempts WHERE slot IS NOT NULL")))!=[(ds,1)]):return False
    if not t or c.m["slot"]!="pending" or t.get("kind")!=("ml02.v5microfocus" if isbook else "ml02.gzeroreopen") or t.get("phase")!="pending" or t.get("dispatch")!=ds or c.m.get("ml02Attempts",{}).get(run_key("v5microfocus" if isbook else AA_ROLES[1]))!=ds:return False
    a=c.data.get("attempts",ds);r=c.data.get("releases",rid)
    return bool(a and r and a.get("endedAt") and a.get("reasonCode")=="RELEASE_UNKNOWN" and a.get("releaseId")==rid and a.get("taskId")==t["taskId"]==r["taskId"] and c.m.get("release")==r and hashlib.sha256(json.dumps(r,sort_keys=True,separators=(",",":")).encode()).hexdigest()==rsha)
def current_clearance(c,t,role=None):
    import win32api,pywintypes
    from .platform_win import recovered_process,stamp
    history=SEEN139_OLD if role=="bookseen139diag" else SHARED14_OLD if role=="v2shared14" else BOOK_OLD if role=="bookg0" else AA_OLD
    if not attested_history(c,t,role):raise Denied("RELEASE_PENDING")
    a=c.data.get("attempts",history[0]); pid=a.get("pid");birth=a.get("birth")
    if not pid or not birth:raise Denied("RELEASE_PENDING")
    try:h=win32api.OpenProcess(0x1000,False,pid)
    except pywintypes.error as exc:
        if exc.winerror!=87:raise Denied("RELEASE_PENDING") from None
    else:
        try:
            if stamp(h)==birth:raise Denied("RELEASE_PENDING")
        finally:h.Close()
    if role in ("v2shared14","bookseen139diag"):
        oldpid,oldbirth,oldinstance=SEEN139_OLD_CENTER if role=="bookseen139diag"else SHARED14_OLD_CENTER
        if c.instance==oldinstance:raise Denied("RELEASE_PENDING")
        try:h=win32api.OpenProcess(0x1000,False,oldpid)
        except pywintypes.error as exc:
            if exc.winerror!=87:raise Denied("RELEASE_PENDING")from None
        else:
            try:
                if stamp(h)==oldbirth:raise Denied("RELEASE_PENDING")
            finally:h.Close()
    p=c.lock_path(t)
    if not p.is_file() or not lock_free(p) or not recovered_process(a["dispatch"]):raise Denied("RELEASE_PENDING")
    current=idle_snapshot(8,role=role) if role=="bookseen139diag"else idle_snapshot(8)
    return dict(historicalRelease=history[1],historicGPU="released"if role in ("v2shared14","bookseen139diag")else "unknown",**({"historicProcess":"unknown","priorJobNowEmptyOrGone":True}if role in ("v2shared14","bookseen139diag")else {}),verifiedNow=now(),instance=c.instance,
                ownerVersion=c.m["control"],currentActive=len(current["active"]),device=current["adapter"],usedMiB=current["used"])
def bound_inputs():
    data=checked(BIND_FILE).read_bytes()
    if hashlib.sha256(data).hexdigest()!=BINDING: raise Denied("VERSION")
    rec=json.loads(data)
    for leaf, expected in rec["sealedDevelopmentInputs"].items():
        if digest(checked(ROOT/leaf).read_bytes())!=expected: raise Denied("VERSION")
    doc=ROOT/"models/md/维多利加模型训练中心_ML02双模型训练与LoRA迁移开发实施方案_v1.1.md"
    if digest(checked(doc).read_bytes())!=rec["referenceDocumentSHA256"] or digest(checked(ROOT/"config/ml02-d2.json").read_bytes())!=rec["protocolSHA256"]:
        raise Denied("VERSION")
    return rec
ACTS={f"ml02.{k}.{verb}":(k,verb) for k in STAGES if k!="v2" for verb in ("window","build")}
def adapter_suffix():
    # Enumerates DXGI adapters only; never creates a GPU device/context.
    import ctypes as c, os, uuid
    from ctypes import wintypes as w
    u=w.UINT; vp=c.c_void_p; pt=c.POINTER
    class Desc(c.Structure):
        _fields_=[("name",w.WCHAR*128),("vendor",u),("device",u),("subsystem",u),("revision",u),
                  ("vram",c.c_size_t),("system",c.c_size_t),("shared",c.c_size_t),
                  ("low",w.DWORD),("high",w.LONG),("flags",u)]
    def method(obj,slot,ret,*args):
        addr=c.cast(obj,pt(pt(vp))).contents[slot]
        return c.WINFUNCTYPE(ret,vp,*args)(addr)
    iid=(c.c_ubyte*16).from_buffer_copy(uuid.UUID("770aae78-f26f-4dba-a829-253c83d1b387").bytes_le)
    lib=c.WinDLL(str(Path(os.environ["SystemRoot"])/"System32/dxgi.dll"))
    factory=vp();f=lib.CreateDXGIFactory1;f.restype=w.LONG;f.argtypes=[vp,pt(vp)]
    if f(c.byref(iid),c.byref(factory))!=0:raise Denied("UNAVAILABLE",resource_reason="DEVICE_ID")
    matches=[]
    try:
        for idx in range(16):
            adapter=vp();rc=method(factory,12,w.LONG,u,pt(vp))(factory,idx,c.byref(adapter)) & 0xffffffff
            if rc==0x887a0002:break
            if rc:raise Denied("UNAVAILABLE",resource_reason="DEVICE_ID")
            try:
                desc=Desc()
                if method(adapter,10,w.LONG,pt(Desc))(adapter,c.byref(desc)):raise Denied("UNAVAILABLE",resource_reason="DEVICE_ID")
                if desc.vendor==0x10de and not desc.flags&2:
                    matches.append(f"luid_0x{desc.high&0xffffffff:08x}_0x{desc.low:08x}_phys_0")
            finally:method(adapter,2,u)(adapter)
    finally:method(factory,2,u)(factory)
    if len(matches)!=1:raise Denied("UNAVAILABLE",resource_reason="DEVICE_ID")
    return matches[0]

def measurements(memory_io=False):
    """Existing Windows performance counters; return only device aggregates/PIDs, never process arguments."""
    import pythoncom,win32com.client,subprocess,os,re
    target=adapter_suffix()
    pythoncom.CoInitialize()
    try:
        w=win32com.client.GetObject(r"winmgmts:root\cimv2")
        gpu={}
        for row in w.ExecQuery("SELECT Name,DedicatedUsage FROM Win32_PerfFormattedData_GPUPerformanceCounters_GPUProcessMemory"):
            if target not in str(row.Name).casefold():continue
            match=re.match(r"pid_(\d+)_",str(row.Name))
            if match:gpu[int(match.group(1))]=gpu.get(int(match.group(1)),0)+int(row.DedicatedUsage or 0)
        active=set(); desktop_active=set(); unclassified_active=False; active_began=time.time_ns()//100+116444736000000000
        for row in w.ExecQuery("SELECT Name,UtilizationPercentage FROM Win32_PerfFormattedData_GPUPerformanceCounters_GPUEngine"):
            name=str(row.Name)
            if target not in name.casefold():continue
            if int(row.UtilizationPercentage or 0)>0:
                match=re.match(r"pid_(\d+)_",name)
                if re.search(r"engtype_(?:Compute|Cuda|Video)",name,re.I):
                    if match:active.add(int(match.group(1)))
                    else:unclassified_active=True
                elif re.search(r"engtype_(?:3D|Copy|Graphics)$",name,re.I) and match:
                    desktop_active.add(int(match.group(1)))
                else:unclassified_active=True
        # Keep the aggregate read adjacent to its WDDM attribution read; no threshold or attribution rule changes.
        smi=Path(os.environ["SystemRoot"])/"System32/nvidia-smi.exe"
        values=subprocess.check_output([str(smi),"--query-gpu=memory.used,memory.free,utilization.gpu","--format=csv,noheader,nounits"],text=True,timeout=3,creationflags=subprocess.CREATE_NO_WINDOW).strip().splitlines()
        if len(values)!=1:raise Denied("UNAVAILABLE",resource_reason="DEVICE_ID")
        used,free,util=map(int,values[0].split(","))
        births={int(x.ProcessId):str(x.CreationDate) for x in w.ExecQuery("SELECT ProcessId,CreationDate FROM Win32_Process WHERE Name='basalt.exe'")}
        basalt=set(births)
        pages=None
        if memory_io:
            mm=next(iter(w.ExecQuery("SELECT PagesInputPersec,PagesOutputPersec FROM Win32_PerfFormattedData_PerfOS_Memory")))
            pages=int(mm.PagesInputPersec)+int(mm.PagesOutputPersec)
        del row,w
    finally:pythoncom.CoUninitialize()
    return dict(gpu=gpu,active=active,basalt=basalt,basaltBorn=births,activeQueryBeganFT=active_began,used=used,free=free,util=util,adapter=target,pagingPages=pages,desktopActive=desktop_active,unclassifiedActive=unclassified_active)
def idle_snapshot(quiet_seconds=0,*,role=None,not_after=None):
    # No process is created while waiting. A foreign compute worker, uncertain device accounting,
    # changing allocation or insufficient VRAM still ends the operation immediately.
    import math
    bounded_build=role in ("bookfactg80pairgraph",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross") and quiet_seconds==30 and type(not_after) in (int,float) and math.isfinite(not_after)
    if quiet_seconds not in (0,8,45) and not bounded_build or not_after is not None and not bounded_build:raise ValueError("fixed startup observation")
    end=time.monotonic()+quiet_seconds
    if bounded_build:end=min(end,not_after)
    consecutive=0
    # The owner authorized this exact sealed CPU-only evaluation, not a general CPU/GPU override.
    cpu_eval=role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix")
    while True:
        if bounded_build and time.monotonic()>=end:raise Denied("UNAVAILABLE",resource_reason="GPU_NOT_QUIET")
        readings=[measurements(),measurements()]
        for r in readings:
            if r["basalt"] or r["active"]:raise Denied("UNAVAILABLE",resource_reason="FOREIGN_ENGINE")
            if not r["gpu"]:raise Denied("UNAVAILABLE",resource_reason="GPU_ACCOUNTING")
            if r["free"]<10496:raise Denied("UNAVAILABLE",resource_reason="GPU_VRAM")
            if max(r["gpu"].values(),default=0)>512*1024**2:raise Denied("UNAVAILABLE",resource_reason="GPU_PROCESS_MEMORY")
        if abs(readings[0]["used"]-readings[-1]["used"])>128:raise Denied("UNAVAILABLE",resource_reason="GPU_MEMORY_CHANGE")
        # The specified GPU training role still requires all six readings below 35.
        # A high reading with no recognized desktop or any unknown/compute ownership is an immediate refusal.
        # A recognized desktop burst only resets the existing streak; it never authorizes GPU work.
        if cpu_eval or role in ("bookfactg80pairgraph",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross"):
            for r in readings:cpu_eval_device_guard(readings[0],set(),r)
        consecutive=consecutive+1 if cpu_eval or all(r["util"]<35 for r in readings) else 0
        if bounded_build and time.monotonic()>=end:raise Denied("UNAVAILABLE",resource_reason="GPU_NOT_QUIET")
        if consecutive>=(3 if quiet_seconds else 1):return readings[-1]
        if time.monotonic()>=end:raise Denied("UNAVAILABLE",resource_reason="GPU_NOT_QUIET")
        time.sleep(.25)

def cpu_eval_device_guard(base,pids,r):
    """Actual Job ownership/healthy GPU counters remain mandatory even when the CPU path does not use the GPU."""
    if not base.get("adapter") or r.get("adapter")!=base["adapter"]:raise Denied("UNAVAILABLE",resource_reason="DEVICE_ID")
    gpu=r.get("gpu")
    if not isinstance(gpu,dict) or not gpu or any(type(v)is not int or v<0 for v in gpu.values()):raise Denied("UNAVAILABLE",resource_reason="GPU_ACCOUNTING")
    if not isinstance(r.get("active"),set) or not isinstance(r.get("basalt"),set):raise Denied("UNAVAILABLE",resource_reason="GPU_ACCOUNTING")
    active=r["active"]|r["basalt"]
    if active:raise Denied("UNAVAILABLE",resource_reason="FOREIGN_ENGINE" if active-pids else "GPU_CPU_ROLE_COMPUTE")
    desktop=r.get("desktopActive");util=r.get("util")
    # Preserve every refusal, but distinguish counter health from unclassified engines or an unmatched high aggregate.
    if not isinstance(desktop,set) or type(util)is not int or not 0<=util<=100:raise Denied("UNAVAILABLE",resource_reason="GPU_ACCOUNTING")
    if r.get("unclassifiedActive")is not False:raise Denied("UNAVAILABLE",resource_reason="GPU_ENGINE_UNCLASSIFIED")
    if util>=35 and not desktop:raise Denied("UNAVAILABLE",resource_reason="GPU_ENGINE_UNOBSERVED")
    if any(gpu.get(pid,0) for pid in pids):raise Denied("UNAVAILABLE",resource_reason="GPU_PROCESS_MEMORY")
    if desktop&pids:raise Denied("UNAVAILABLE",resource_reason="GPU_CPU_ROLE_GRAPHICS")

def record_frozen_cpu_resource_refusal(a,role,position,exc):
    # One fixed CPU scope only; existing terminal reasonCode and history are unchanged.
    if role not in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix"):return
    cause=exc.resource_reason
    if cause in ("DEVICE_ID","GPU_ACCOUNTING","FOREIGN_ENGINE","GPU_VRAM","GPU_PROCESS_MEMORY","GPU_MEMORY_CHANGE","GPU_NOT_QUIET","HOST_MEMORY","GPU_JOB_OWNERSHIP","GPU_CPU_ROLE_COMPUTE","GPU_CPU_ROLE_GRAPHICS","GPU_ENGINE_UNCLASSIFIED","GPU_ENGINE_UNOBSERVED"):
        a["resourceReason"]=cause
    elif cause is None and position=="verify_gpu_job_membership":
        a["resourceReason"]="GPU_JOB_OWNERSHIP"

def own_pids(handle):
    import ctypes
    from ctypes import wintypes as W
    k=ctypes.WinDLL("kernel32",use_last_error=True)
    buf=ctypes.create_string_buffer(8+256*ctypes.sizeof(ctypes.c_size_t));needed=W.DWORD()
    if not k.QueryInformationJobObject(W.HANDLE(int(handle)),3,buf,len(buf),ctypes.byref(needed)):raise OSError("job pid accounting")
    n=int.from_bytes(buf.raw[4:8],"little")
    if n>256:raise OSError("job count")
    return set((ctypes.c_size_t*n).from_buffer_copy(buf.raw[8:8+n*ctypes.sizeof(ctypes.c_size_t)]))

def account_gpu_members(job,before,seen):
    """Count a late process only if its live handle belongs to this exact Job and matches the observation."""
    import ctypes,datetime,re,win32api,win32job,pywintypes
    from ctypes import wintypes as W
    active=seen["active"];native=seen["basalt"];late=active|native
    if not late:return before|own_pids(job)
    after=own_pids(job)
    if not late<=after:raise Denied("UNAVAILABLE",resource_reason="FOREIGN_ENGINE")
    kernel=ctypes.WinDLL("kernel32",use_last_error=True);owned=set()
    for pid in late:
        try:h=win32api.OpenProcess(0x1000|0x100000,False,pid)
        except pywintypes.error:raise Denied("UNAVAILABLE",resource_reason="GPU_JOB_OWNERSHIP") from None
        try:
            times=[W.FILETIME() for _ in range(4)]
            if (not win32job.IsProcessInJob(h,job) or kernel.WaitForSingleObject(W.HANDLE(int(h)),0)!=258 or
                not kernel.GetProcessTimes(W.HANDLE(int(h)),*[ctypes.byref(f) for f in times])):raise Denied("UNAVAILABLE",resource_reason="GPU_JOB_OWNERSHIP")
            born=(times[0].dwHighDateTime<<32)|times[0].dwLowDateTime
            if pid in native:
                w=seen["basaltBorn"].get(pid,"")
                if not re.fullmatch(r"\d{14}\.\d{6}[+-]\d{3}",w):raise Denied("UNAVAILABLE",resource_reason="GPU_JOB_OWNERSHIP")
                obs=datetime.datetime.strptime(w[:21],"%Y%m%d%H%M%S.%f").replace(tzinfo=datetime.timezone(datetime.timedelta(minutes=int(w[21:]))))
                us=obs-datetime.datetime(1601,1,1,tzinfo=datetime.timezone.utc)
                if born//10!=us.days*86400000000+us.seconds*1000000+us.microseconds:raise Denied("UNAVAILABLE",resource_reason="GPU_JOB_OWNERSHIP")
            if pid in active and born>seen["activeQueryBeganFT"]:raise Denied("UNAVAILABLE",resource_reason="GPU_JOB_OWNERSHIP")
            owned.add(pid)
        finally:h.Close()
    return before|after


def job_memory(job,pids):
    import win32api,win32job,win32process,pywintypes
    rss=commit=0
    for pid in pids:
        try:
            h=win32api.OpenProcess(0x410,False,pid)
        except pywintypes.error:
            if pid in own_pids(job):raise Denied("UNAVAILABLE")
            continue
        try:
            if not win32job.IsProcessInJob(h,job):raise Denied("UNAVAILABLE")
            m=win32process.GetProcessMemoryInfo(h);rss+=m["WorkingSetSize"];commit+=m["PagefileUsage"]
        finally:h.Close()
    return rss,commit

def scoped_disk_reserve(role,c_free,d_free,*,admission=False,start_d=None):
    if role not in SINGLE_FACT_ROLES:
        return c_free>=97_000_000_000 and d_free>=97_000_000_000
    # This one bounded synthetic diagnostic consumes at most 916 MB over three
    # separate one-shot roles; maintain C's original floor and old 95 GB D.
    # Only the fixed five-epoch follow-up roles use the owner-authorized 92 GB D reserve.
    # During execution the physical floor AND actual write budget are checked.
    budget=SINGLE_FACT_WRITE[role]
    return (c_free>=97_000_000_000 and d_free>=single_fact_floor(role)+(budget if admission else 0)
            and (start_d is None or start_d-d_free<=budget))

def params(action):
    role,verb=ACTS[action]
    base=dict(scope=STAGES[role][0],inputs=BINDING)
    if verb=="window":base.update(seconds=1200 if role in AA_ROLES else 1800 if role in ("bookfactg80pairgraph","v2shared14","v5microfocus","bookseen","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob") else 2400,margin=600,exclusive=True)
    return base
def validate_params(action,p):
    if encode(p)!=encode(params(action)):raise Denied("SCOPE_DENIED",403)
def ml02_time_limit(role,scope,inputs,*,first_seconds=None):
    if role in SINGLE_FACT_ROLES:
        if scope!=STAGES[role][0] or inputs!=BINDING:raise Denied("VERSION")
        try:return single_fact_pin(role)["maximumSeconds"]
        except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
    if role=="bookcontrastgroupmix":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_GROUPMIX_FILE).read_bytes())!=CONTRAST_GROUPMIX:raise Denied("VERSION")
        return CONTRAST_GROUPMIX_LIMIT
    if role=="bookcontrastg80route":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_G80_ROUTE_FILE).read_bytes())!=CONTRAST_G80_ROUTE:raise Denied("VERSION")
        return CONTRAST_G80_ROUTE_LIMIT
    if role=="bookcontrastcrosstail":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_CROSS_DIR/CONTRAST_CROSS_TAIL_FILE).read_bytes())!=CONTRAST_CROSS_TAIL:raise Denied("VERSION")
        return CONTRAST_CROSS_TAIL_LIMIT
    if role=="bookcontrast80tail":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_EVAL80_TAIL_FILE).read_bytes())!=CONTRAST_EVAL80_TAIL:raise Denied("VERSION")
        return CONTRAST_EVAL80_TAIL_LIMIT
    if role=="bookcontrastpairtail":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_PAIR_TAIL_FILE).read_bytes())!=CONTRAST_PAIR_TAIL:raise Denied("VERSION")
        return CONTRAST_PAIR_TAIL_LIMIT
    if role=="bookcontrastpairprob":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_PAIR_FILE).read_bytes())!=CONTRAST_PAIR:raise Denied("VERSION")
        return CONTRAST_PAIR_LIMIT
    if role=="bookcontrastsemantic88eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_SEMANTIC_EVAL_FILE).read_bytes())!=CONTRAST_SEMANTIC_EVAL:raise Denied("VERSION")
        return CONTRAST_SEMANTIC_EVAL_LIMIT
    if role=="bookcontrastcomp88eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_COMP_EVAL_FILE).read_bytes())!=CONTRAST_COMP_EVAL:raise Denied("VERSION")
        return CONTRAST_COMP_EVAL_LIMIT
    if role=="bookcontrastcrosseval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_CROSS_DIR/CONTRAST_CROSS_EVAL_FILE).read_bytes())!=CONTRAST_CROSS_EVAL:raise Denied("VERSION")
        return CONTRAST_CROSS_EVAL_LIMIT
    if role=="bookcontrast96eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_EVAL96_FILE).read_bytes())!=CONTRAST_EVAL96:raise Denied("VERSION")
        return CONTRAST_EVAL96_LIMIT
    if role=="bookcontrast80eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_EVAL80_FILE).read_bytes())!=CONTRAST_EVAL80:raise Denied("VERSION")
        return CONTRAST_EVAL80_LIMIT
    if role=="bookcontrast64eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_EVAL64_FILE).read_bytes())!=CONTRAST_EVAL64:raise Denied("VERSION")
        return CONTRAST_EVAL64_LIMIT
    if role=="bookcontrast48eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_EVAL48_FILE).read_bytes())!=CONTRAST_EVAL48:raise Denied("VERSION")
        return CONTRAST_EVAL48_LIMIT
    if role=="bookcontrast32eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_EVAL2_FILE).read_bytes())!=CONTRAST_EVAL2:raise Denied("VERSION")
        return CONTRAST_EVAL2_LIMIT
    if role=="bookcontrast139eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_EVAL_FILE).read_bytes())!=CONTRAST_EVAL:raise Denied("VERSION")
        return CONTRAST_EVAL_LIMIT
    if role=="bookcontrastteacher2":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_TEACHER2_FILE).read_bytes())!=CONTRAST_TEACHER2:raise Denied("VERSION")
        return CONTRAST_TEACHER2_LIMIT
    if role=="bookcontrastteacher":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_TEACHER_FILE).read_bytes())!=CONTRAST_TEACHER:raise Denied("VERSION")
        return CONTRAST_TEACHER_LIMIT
    if role=="bookcontrastg0":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_G0_FILE).read_bytes())!=CONTRAST_G0:raise Denied("VERSION")
        return CONTRAST_G0_LIMIT
    if role=="bookseen139diag":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(GDN_BID_DIR/SEEN139_DIAG_FILE).read_bytes())!=SEEN139_DIAG:raise Denied("VERSION")
        return SEEN139_DIAG_LIMIT
    if role=="bookcoursebid139eval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(GDN_BID_DIR/SHARED139_EVAL_FILE).read_bytes())!=SHARED139_EVAL:raise Denied("VERSION")
        return SHARED139_EVAL_LIMIT
    if role=="bookcoursebideval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(GDN_BID_DIR/GDN_BID_EVAL_FILE).read_bytes())!=GDN_BID_EVAL:raise Denied("VERSION")
        return GDN_BID_EVAL_LIMIT
    if role=="bookcourseexpliciteval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_EXPLICIT_EVAL_FILE).read_bytes())!=GDN_EXPLICIT_EVAL:raise Denied("VERSION")
        return GDN_EXPLICIT_EVAL_LIMIT
    if role=="bookcoursememfteval2":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_COURSE_MEMFT_EVAL2_FILE).read_bytes())!=GDN_COURSE_MEMFT_EVAL2:raise Denied("VERSION")
        return GDN_COURSE_MEMFT_EVAL2_LIMIT
    if role=="bookcoursememfteval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_COURSE_MEMFT_EVAL_FILE).read_bytes())!=GDN_COURSE_MEMFT_EVAL:raise Denied("VERSION")
        return GDN_COURSE_MEMFT_EVAL_LIMIT
    if role=="bookfitpublic":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_PUBLIC_FILE).read_bytes())!=GDN_FIT_PUBLIC:raise Denied("VERSION")
        return GDN_FIT_PUBLIC_LIMIT
    if role=="bookfitmemfteval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_MEMFT_EVAL_FILE).read_bytes())!=GDN_FIT_MEMFT_EVAL:raise Denied("VERSION")
        return GDN_FIT_MEMFT_EVAL_LIMIT
    if role=="bookfitfocuseval3":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_FOCUS_EVAL3_FILE).read_bytes())!=GDN_FIT_FOCUS_EVAL3:raise Denied("VERSION")
        return GDN_FIT_FOCUS_EVAL3_LIMIT
    if role=="bookfitfocuseval2":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_FOCUS_EVAL2_FILE).read_bytes())!=GDN_FIT_FOCUS_EVAL2:raise Denied("VERSION")
        return GDN_FIT_FOCUS_EVAL2_LIMIT
    if role=="bookfitfocuseval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_FOCUS_EVAL_FILE).read_bytes())!=GDN_FIT_FOCUS_EVAL:raise Denied("VERSION")
        return GDN_FIT_FOCUS_EVAL_LIMIT
    if role=="bookcontrast139cross":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_CROSS_DIR/CONTRAST_CROSS_FILE).read_bytes())!=CONTRAST_CROSS:raise Denied("VERSION")
        return CONTRAST_CROSS_LIMIT
    if role=="bookcontrast139semantic":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_SEMANTIC_FILE).read_bytes())!=CONTRAST_SEMANTIC:raise Denied("VERSION")
        return CONTRAST_SEMANTIC_LIMIT
    if role=="bookcontrast139competition":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_COMPETITION_FILE).read_bytes())!=CONTRAST_COMPETITION:raise Denied("VERSION")
        return CONTRAST_COMPETITION_LIMIT
    if role=="bookcontrast139sixth":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_SIXTH_FILE).read_bytes())!=CONTRAST_SIXTH:raise Denied("VERSION")
        return CONTRAST_SIXTH_LIMIT
    if role=="bookcontrast139fifth":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_FIFTH_FILE).read_bytes())!=CONTRAST_FIFTH:raise Denied("VERSION")
        return CONTRAST_FIFTH_LIMIT
    if role=="bookcontrast139fourth":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_FOURTH_FILE).read_bytes())!=CONTRAST_FOURTH:raise Denied("VERSION")
        return CONTRAST_FOURTH_LIMIT
    if role=="bookcontrast139last":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_LAST_FILE).read_bytes())!=CONTRAST_LAST:raise Denied("VERSION")
        return CONTRAST_LAST_LIMIT
    if role=="bookcontrast139mid":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_MID_FILE).read_bytes())!=CONTRAST_MID:raise Denied("VERSION")
        return CONTRAST_MID_LIMIT
    if role=="bookcontrast139third":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_THIRD_FILE).read_bytes())!=CONTRAST_THIRD:raise Denied("VERSION")
        return CONTRAST_THIRD_LIMIT
    if role=="bookcontrast139continue":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_SECOND_FILE).read_bytes())!=CONTRAST_SECOND:raise Denied("VERSION")
        return CONTRAST_SECOND_LIMIT
    if role=="bookcontrast139train":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_FIRST_FILE).read_bytes())!=CONTRAST_FIRST:raise Denied("VERSION")
        return CONTRAST_FIRST_LIMIT
    if role=="bookcoursebid139":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(GDN_BID_DIR/SHARED139_FILE).read_bytes())!=SHARED139:raise Denied("VERSION")
        return SHARED139_LIMIT
    if role=="bookcoursebidirectional":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(GDN_BID_DIR/GDN_BID_FILE).read_bytes())!=GDN_BID:raise Denied("VERSION")
        return GDN_BID_LIMIT
    if role=="bookcourseexplicit":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_EXPLICIT_COURSE_FILE).read_bytes())!=GDN_EXPLICIT_COURSE:raise Denied("VERSION")
        return GDN_EXPLICIT_COURSE_LIMIT
    if role=="bookcoursememft":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_COURSE_MEMFT_FILE).read_bytes())!=GDN_COURSE_MEMFT:raise Denied("VERSION")
        return GDN_COURSE_MEMFT_LIMIT
    if role=="bookfitmemft":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_MEMFT_FILE).read_bytes())!=GDN_FIT_MEMFT:raise Denied("VERSION")
        return GDN_FIT_MEMFT_LIMIT
    if role=="bookfitfocus":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_FOCUS_FILE).read_bytes())!=GDN_FIT_FOCUS:raise Denied("VERSION")
        return GDN_FIT_FOCUS_LIMIT
    if role=="bookfitcpuprob":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_CPU_FILE).read_bytes())!=GDN_FIT_CPU:raise Denied("VERSION")
        return GDN_FIT_CPU_LIMIT
    if role=="bookfitnative":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_NATIVE_FILE).read_bytes())!=GDN_FIT_NATIVE:raise Denied("VERSION")
        return GDN_FIT_NATIVE_LIMIT
    if role=="bookcontrastg80native":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(CONTRAST_DIR/CONTRAST_G80_NATIVE_FILE).read_bytes())!=CONTRAST_G80_NATIVE:raise Denied("VERSION")
        return CONTRAST_G80_NATIVE_LIMIT
    if role=="booknativeprob2":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_NATIVE_PROB2_FILE).read_bytes())!=GDN_NATIVE_PROB2:raise Denied("VERSION")
        return GDN_NATIVE_PROB2_LIMIT
    if role=="booknativeprob":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_NATIVE_PROB_FILE).read_bytes())!=GDN_NATIVE_PROB:raise Denied("VERSION")
        return GDN_NATIVE_PROB_LIMIT
    if role=="bookfiteval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_EVAL_FILE).read_bytes())!=GDN_FIT_EVAL:raise Denied("VERSION")
        return GDN_FIT_EVAL_LIMIT
    if role=="bookcourseeval":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_COURSE_EVAL_FILE).read_bytes())!=GDN_COURSE_EVAL:raise Denied("VERSION")
        return GDN_COURSE_EVAL_LIMIT
    if role=="booklrseen2":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_LR_SEEN2_FILE).read_bytes())!=GDN_LR_SEEN2:raise Denied("VERSION")
        return GDN_LR_SEEN2_LIMIT
    if role=="booklrseen":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_LR_SEEN_FILE).read_bytes())!=GDN_LR_SEEN:raise Denied("VERSION")
        return GDN_LR_SEEN_LIMIT
    if role=="bookg130lr":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_LR_CLOSED_FILE).read_bytes())!=GDN_LR_CLOSED:raise Denied("VERSION")
        return GDN_LR_CLOSED_LIMIT
    if role=="bookg130":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_CLOSED_FILE).read_bytes())!=GDN_CLOSED:raise Denied("VERSION")
        return GDN_CLOSED_LIMIT
    if role=="bookfit":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_FIT_FILE).read_bytes())!=GDN_FIT:raise Denied("VERSION")
        return GDN_FIT_LIMIT
    if role=="booktraincourse":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_COURSE_FILE).read_bytes())!=GDN_COURSE:raise Denied("VERSION")
        return GDN_COURSE_LIMIT
    if role=="booktrain130lr":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_LR_TRAIN_FILE).read_bytes())!=GDN_LR_TRAIN:raise Denied("VERSION")
        return GDN_LR_TRAIN_LIMIT
    if role=="booktrain130":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/GDN_TRAIN_FILE).read_bytes())!=GDN_TRAIN:raise Denied("VERSION")
        return GDN_TRAIN_LIMIT
    if role=="v2shared14":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(ROOT/"reports/ML02/D4"/SHARED14_FILE).read_bytes())!=SHARED14:raise Denied("VERSION")
        return SHARED14_LIMIT
    if role=="v2probe130":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(ROOT/"reports/ML02/D4"/GDN_PROBE_FILE).read_bytes())!=GDN_PROBE:raise Denied("VERSION")
        return GDN_PROBE_LIMIT
    if role=="bookcompare2":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/BOOK_COMPARE_FILE).read_bytes())!=BOOK_COMPARE:raise Denied("VERSION")
        return BOOK_COMPARE_LIMIT
    if role=="booktrain2":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/BOOK_SECOND_FILE).read_bytes())!=BOOK_SECOND:raise Denied("VERSION")
        return 21333
    if role=="bookseen":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/BOOK_SEEN_FILE).read_bytes())!=BOOK_SEEN:raise Denied("VERSION")
        return 20571
    if role=="bookg1":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/BOOK_G1_FILE).read_bytes())!=BOOK_G1:raise Denied("VERSION")
        return 20465
    if role=="booktrain":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/BOOK_TRAIN_FILE).read_bytes())!=BOOK_TRAIN:raise Denied("VERSION")
        return 20106
    if role=="bookg0":
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(checked(BOOK_DIR/"G0六答预核_一次冻结.json").read_bytes())!=BOOK_SPEC:raise Denied("VERSION")
        return 19413
    if role in ("grelation","grelationv2"):
        f=checked(ROOT/"reports/ML02/D4"/REL_FILE)
        if scope!=STAGES[role][0] or inputs!=BINDING or digest(f.read_bytes())!=REL_SHA:raise Denied("VERSION")
        return 19235
    if role in AA_ROLES:
        import math
        path=checked(ROOT/"reports/ML02/D4"/AA_FILE);raw=path.read_bytes()
        if digest(raw)!=AA_SHA or inputs!=BINDING or scope!=STAGES[role][0]:raise Denied("VERSION")
        b=json.loads(raw)["budget"]
        if (b["first"],b["second"],b["firstMaximum"],b["secondMaximum"],b["activeSeconds"],b["admissionSeconds"],b["exitSeconds"])!=(*AA_ROLES[:2],17091,17691,600,1800,600):raise Denied("VERSION")
        if role==AA_ROLES[2]:return 18635
        if role==AA_ROLES[0]:return b["firstMaximum"]
        if type(first_seconds) not in (int,float) or not 0<first_seconds<=600:raise Denied("EXIT_MARGIN_LOW")
        return min(b["secondMaximum"],math.ceil(b["historySeconds"]+first_seconds+b["admissionSeconds"]))
    # The archived four-hour V0 budget remains the default. The two distinct,
    # once-only registered actions are the only independently amended operations.
    if role in MICRO_SPECS:
        sha,name,limit=MICRO_SPECS[role];p=checked(ROOT/"reports/ML02/D4"/name)
        if digest(p.read_bytes())!=sha or inputs!=BINDING or scope!=STAGES[role][0]:raise Denied("VERSION")
        b=json.loads(p.read_bytes())["budget"]
        if [b[k] for k in ("normalSeconds","increaseSeconds","maximumTotalSeconds","requiredAdmissionSeconds","maxActiveThisOperation","exitMarginSeconds","operationCount")]!=[14400,limit-14400,limit,1800,1200,600,1]:raise Denied("VERSION")
        return b["maximumTotalSeconds"]
    if role not in ("v5aligned","galigned"):return 14400
    seal=checked(ROOT/"reports/ML02/D4/对齐同一任务说明_仅两项技术验证冻结.json")
    if digest(seal.read_bytes())!=ALIGN_RULE or inputs!=BINDING or scope!=STAGES[role][0]:raise Denied("VERSION")
    spec=json.loads(seal.read_bytes())["externalDecision"]
    if (spec["durationBaseSeconds"],spec["additionalSeconds"],spec["maximumSeconds"],spec["minimumWindowAllowance"],spec["maximumRoleCounts"])!=(14400,3600,18000,1800,{"v5aligned":1,"galigned":1}):raise Denied("VERSION")
    return spec["maximumSeconds"]

def run_key(role):
    if role in SINGLE_FACT_ROLES:return BINDING+":"+role+":"+single_fact_identity(role)
    if role=="bookcontrastgroupmix":return BINDING+":"+role+":"+CONTRAST_GROUPMIX
    if role=="bookcontrastg80route":return BINDING+":"+role+":"+CONTRAST_G80_ROUTE
    if role=="bookcontrastcrosstail":return BINDING+":"+role+":"+CONTRAST_CROSS_TAIL
    if role=="bookcontrast80tail":return BINDING+":"+role+":"+CONTRAST_EVAL80_TAIL
    if role=="bookcontrastpairtail":return BINDING+":"+role+":"+CONTRAST_PAIR_TAIL
    if role=="bookcontrastpairprob":return BINDING+":"+role+":"+CONTRAST_PAIR
    if role=="bookcontrastsemantic88eval":return BINDING+":"+role+":"+CONTRAST_SEMANTIC_EVAL
    if role=="bookcontrastcomp88eval":return BINDING+":"+role+":"+CONTRAST_COMP_EVAL
    if role=="bookcontrastcrosseval":return BINDING+":"+role+":"+CONTRAST_CROSS_EVAL
    if role=="bookcontrast96eval":return BINDING+":"+role+":"+CONTRAST_EVAL96
    if role=="bookcontrast80eval":return BINDING+":"+role+":"+CONTRAST_EVAL80
    if role=="bookcontrast64eval":return BINDING+":"+role+":"+CONTRAST_EVAL64
    if role=="bookcontrast48eval":return BINDING+":"+role+":"+CONTRAST_EVAL48
    if role=="bookcontrast32eval":return BINDING+":"+role+":"+CONTRAST_EVAL2
    if role=="bookcontrast139eval":return BINDING+":"+role+":"+CONTRAST_EVAL
    if role=="bookcontrastteacher2":return BINDING+":"+role+":"+CONTRAST_TEACHER2
    if role=="bookcontrastteacher":return BINDING+":"+role+":"+CONTRAST_TEACHER
    if role=="bookcontrastg0":return BINDING+":"+role+":"+CONTRAST_G0
    if role=="bookseen139diag":return BINDING+":"+role+":"+SEEN139_DIAG
    if role=="bookcoursebid139eval":return BINDING+":"+role+":"+SHARED139_EVAL
    if role=="bookcoursebideval":return BINDING+":"+role+":"+GDN_BID_EVAL
    if role=="bookcourseexpliciteval":return BINDING+":"+role+":"+GDN_EXPLICIT_EVAL
    if role=="bookcoursememfteval2":return BINDING+":"+role+":"+GDN_COURSE_MEMFT_EVAL2
    if role=="bookcoursememfteval":return BINDING+":"+role+":"+GDN_COURSE_MEMFT_EVAL
    if role=="bookfitpublic":return BINDING+":"+role+":"+GDN_FIT_PUBLIC
    if role=="bookfitmemfteval":return BINDING+":"+role+":"+GDN_FIT_MEMFT_EVAL
    if role=="bookfitfocuseval3":return BINDING+":"+role+":"+GDN_FIT_FOCUS_EVAL3
    if role=="bookfitfocuseval2":return BINDING+":"+role+":"+GDN_FIT_FOCUS_EVAL2
    if role=="bookfitfocuseval":return BINDING+":"+role+":"+GDN_FIT_FOCUS_EVAL
    if role=="bookcontrast139cross":return BINDING+":"+role+":"+CONTRAST_CROSS
    if role=="bookcontrast139semantic":return BINDING+":"+role+":"+CONTRAST_SEMANTIC
    if role=="bookcontrast139competition":return BINDING+":"+role+":"+CONTRAST_COMPETITION
    if role=="bookcontrast139sixth":return BINDING+":"+role+":"+CONTRAST_SIXTH
    if role=="bookcontrast139fifth":return BINDING+":"+role+":"+CONTRAST_FIFTH
    if role=="bookcontrast139fourth":return BINDING+":"+role+":"+CONTRAST_FOURTH
    if role=="bookcontrast139last":return BINDING+":"+role+":"+CONTRAST_LAST
    if role=="bookcontrast139mid":return BINDING+":"+role+":"+CONTRAST_MID
    if role=="bookcontrast139third":return BINDING+":"+role+":"+CONTRAST_THIRD
    if role=="bookcontrast139continue":return BINDING+":"+role+":"+CONTRAST_SECOND
    if role=="bookcontrast139train":return BINDING+":"+role+":"+CONTRAST_FIRST
    if role=="bookcoursebid139":return BINDING+":"+role+":"+SHARED139
    if role=="bookcoursebidirectional":return BINDING+":"+role+":"+GDN_BID
    if role=="bookcourseexplicit":return BINDING+":"+role+":"+GDN_EXPLICIT_COURSE
    if role=="bookcoursememft":return BINDING+":"+role+":"+GDN_COURSE_MEMFT
    if role=="bookfitmemft":return BINDING+":"+role+":"+GDN_FIT_MEMFT
    if role=="bookfitfocus":return BINDING+":"+role+":"+GDN_FIT_FOCUS
    if role=="bookfitcpuprob":return BINDING+":"+role+":"+GDN_FIT_CPU
    if role=="bookfitnative":return BINDING+":"+role+":"+GDN_FIT_NATIVE
    if role=="bookcontrastg80native":return BINDING+":"+role+":"+CONTRAST_G80_NATIVE
    if role=="booknativeprob2":return BINDING+":"+role+":"+GDN_NATIVE_PROB2
    if role=="booknativeprob":return BINDING+":"+role+":"+GDN_NATIVE_PROB
    if role=="bookfiteval":return BINDING+":"+role+":"+GDN_FIT_EVAL
    if role=="bookcourseeval":return BINDING+":"+role+":"+GDN_COURSE_EVAL
    if role=="booklrseen2":return BINDING+":"+role+":"+GDN_LR_SEEN2
    if role=="booklrseen":return BINDING+":"+role+":"+GDN_LR_SEEN
    if role=="bookg130lr":return BINDING+":"+role+":"+GDN_LR_CLOSED
    if role=="bookg130":return BINDING+":"+role+":"+GDN_CLOSED
    if role=="bookfit":return BINDING+":"+role+":"+GDN_FIT
    if role=="booktraincourse":return BINDING+":"+role+":"+GDN_COURSE
    if role=="booktrain130lr":return BINDING+":"+role+":"+GDN_LR_TRAIN
    if role=="booktrain130":return BINDING+":"+role+":"+GDN_TRAIN
    if role=="v2shared14":return BINDING+":"+role+":"+SHARED14
    if role=="v2probe130":return BINDING+":"+role+":"+GDN_PROBE
    if role=="bookcompare2":return BINDING+":"+role+":"+BOOK_COMPARE
    if role=="booktrain2":return BINDING+":"+role+":"+BOOK_SECOND
    if role=="bookseen":return BINDING+":"+role+":"+BOOK_SEEN
    if role=="bookg1":return BINDING+":"+role+":"+BOOK_G1
    if role=="booktrain":return BINDING+":"+role+":"+BOOK_TRAIN
    if role=="bookg0":return BINDING+":"+role+":"+BOOK_SPEC
    if role in ("grelation","grelationv2"):return BINDING+":"+role+":"+REL_SHA
    if role in AA_ROLES:return BINDING+":"+role+":"+AA_SHA
    if role in MICRO_SPECS:return BINDING+":"+role+":"+MICRO_SPECS[role][0]
    if role in ("v5aligned","galigned"):return BINDING+":"+role+":"+ALIGN_RULE
    # The executable action is unchanged. Bind this single dispatch to the external owner decision;
    # the original BINDING:os ledger and directory remain read-only and count toward total budget.
    if role=="v5reformresume":return BINDING+":"+role+":"+REFORM_RESUME
    if role=="greform":return BINDING+":"+role+":"+REFORM_PANEL
    if role=="v5reform":return BINDING+":"+role+":"+EXPLORATORY
    if role=="gunit":return BINDING+":"+role+":"+UNIT_PANEL
    if role=="gmap":return BINDING+":"+role+":"+MAP_PANEL
    if role=="gtask":return BINDING+":"+role+":"+TASK_PANEL
    if role=="gbrief":return BINDING+":"+role+":"+BRIEF
    if role=="gsuperbase":return BINDING+":"+role+":"+SUPER_BASE
    if role=="gtrainprob":return BINDING+":"+role+":"+TRAIN_READ
    if role in ("v5second","gsecond"):return BINDING+":"+role+":"+SECOND
    if role=="gprob":return BINDING+":"+role+":"+G_PROB
    if role=="gdev192":return BINDING+":"+role+":"+G_CPU_192
    if role=="gdevcpu":return BINDING+":"+role+":"+G_CPU_PANEL
    if role=="g0cpu":return BINDING+":"+role+":"+G_CPU
    if role=="g0panel":return BINDING+":"+role+":"+G_PANEL
    if role in ("g0eager","g1eager"):return BINDING+":"+role+":"+G_GRAPH
    return BINDING+":"+role+(":"+O_ONCE if role=="os" else (":"+QUIET_POLICY if role=="hc1r" else (":"+V5_DEFER if role=="v5" else (":"+TRAIN_CP if role=="v4" else ""))))

def fixed80_baseline_verified(c):
    # This one controller failure remains failed. Only its exact, earlier
    # complete worker artifacts qualify the fixed80 diagnostic baseline.
    try:
        z=single_fact_fresh_baseline_evidence();ds=z["attempt"]
        if c.m.get("ml02Attempts",{}).get(run_key("bookfactnewg0"))!=ds:return False
        row=c.data.db.execute("SELECT body,slot FROM attempts WHERE id=?",(ds,)).fetchone()
        if not row or row[1]is not None or digest(row[0].encode())!=z["historicalLedger"]["attempts"]:return False
        a=c.data.get("attempts",ds);t=c.data.get("tasks",z["task"]);r=c.data.get("releases",z["release"])
        if not(a and t and r and a.get("dispatch")==ds and a.get("taskId")==t.get("taskId")==r.get("taskId")==z["task"]and a.get("releaseId")==r.get("releaseId")==z["release"] and t.get("kind")=="ml02.bookfactnewg0" and a.get("phase")==t.get("phase")=="failed" and a.get("reasonCode")=="UNAVAILABLE" and a.get("resourceReason")=="GPU_ENGINE_UNOBSERVED" and a.get("lastSupervisorPhase")=="verify_frozen_CPU_no_GPU" and a.get("endedAt")==z["historicalEndedAt"] and round(a["endedAt"]-a["at"],3)==z["actualSeconds"] and r.get("process")is True and r.get("locks")is True and r.get("gpu")=="released" and r.get("pendingReasons")==[] and r.get("deviceEvidence",{}).get("verified")is True and r["deviceEvidence"].get("peakObservedOwnDedicatedBytes")==0 and r.get("processEvidence",{}).get("activeProcesses")==0):return False
        for table,key in (("tasks",z["task"]),("releases",z["release"])):
            body=c.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
            if not body or digest(body[0].encode())!=z["historicalLedger"][table]:return False
        return True
    except (ValueError,KeyError,TypeError,OSError):return False

def previous_verified(c,role):
    prev=STAGES[role][2]
    if not prev:return True
    if role in AA_ROLES:
        if not role_verified(c,prev):return False
        a=c.data.get("attempts",c.m["ml02Attempts"][run_key(prev)]);r=c.data.get("releases",a["releaseId"])
        if not (r and r.get("gpu")=="released" and r.get("process") and r.get("locks") and r.get("deviceEvidence",{}).get("verified") and not r.get("pendingReasons")):return False
        if role in AA_ROLES[1:]:
            prior=json.loads(checked(STAGES[prev][1]/"build-receipt.json").read_bytes())
            return prior.get("repeatStable") is True and prior.get("specSHA256")==AA_SHA and prior.get("traceSHA256")==digest(checked(STAGES[prev][1]/"native-abba-slices.json").read_bytes()) and 0<a["endedAt"]-a["at"]<=600
        return True
    if role in ("v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative",*MICRO_SPECS) and not all(role_verified(c,r) for r in ("v2g","hc1","oh","hc1r")):return False
    if role=="hc1r" and not role_verified(c,"oh"):return False
    if role=="hr" and not role_verified(c,"hc"):return False
    if role=="n0r" and not role_verified(c,"os"):return False  # O remains mandatory for the real matched comparison.
    if role in SINGLE_FACT_RESUME_ROLES and prev=="bookfactnewg0":return fixed80_baseline_verified(c)
    return role_verified(c,prev)

def role_verified(c,prev):
    d=c.m.get("ml02Attempts",{}).get(run_key(prev))
    if not d:return False
    a=c.data.get("attempts",d)
    if not a or a.get("phase")!="completed" or not a.get("releaseId"):return False
    t=c.data.get("tasks",a["taskId"])
    if not t or t.get("phase")!="completed" or t.get("kind")!="ml02."+prev:return False
    ref=checked(STAGES[prev][1]/"build-receipt.json")
    p=c.data.get("checkpoints",t["checkpointRef"]) if t.get("checkpointRef") else None
    if not p or not p.get("valid") or not ref.is_file() or digest(ref.read_bytes())!=t.get("artifactSHA256"):return False
    try:c.data.verify(p["id"],t,p["fingerprint"])
    except (KeyError,ValueError,OSError,TypeError):return False
    j=json.loads(ref.read_bytes());return j.get("scope")==STAGES[prev][0] and j.get("inputs")==BINDING and j.get("identity",[None,None,None])[2]==d
def progress_rows(proofs, jobs, slot, valid, steps, conditional, titles):
    # Read-only status projection for the existing ML02 card. No dispatch, new ledger or score.
    rows=[]
    def row(label,state,detail):rows.append(dict(label=label,state=state,detail=detail))
    dual=steps[2]["state"]=="通过" and steps[3]["state"]=="通过"
    row("D2 / V0–V1 · 两个底座","条件通过" if conditional and "v2g" in proofs else "未验证",
        "按本人决定仅验证这两个固定版本能否配合；不能证明它们历史上出自相同原始权重。" if conditional else "尚未核准条件兼容试验。")
    row("D3 / V2–V3 · 能否装配和运行","通过" if dual else "未验证",
        "40 个位置核对通过，原版与无增量对照包均已实际运行。" if dual else "尚缺全部实际装配与运行回执。")
    training=proofs.get("v5")
    if training:
        v=training[2];n=v.get("effectiveSteps");samples=v.get("consumedTrainingRows");saved=v.get("restoredOptimizerAndSchedulerAt")
        detail=f"本次有效训练 {n}/16 步" if type(n) is int else "有效步数未记录"
        detail+=f"，累计 {len(samples)} 条合成样本" if isinstance(samples,list) else "，样本数未记录"
        detail+=f"；从第 {saved} 步恢复后训练至第 {n} 步。" if type(saved) is int and v.get("nativeRNGReadback") and type(n) is int else "；断点恢复尚未核实。"
        row("D4 / V4–V5 · 试训和断点","训练成功",detail+"尚未证明模型在新题上学会；不是正式人格训练。")
    else:row("D4 / V4–V5 · 试训和断点","未验证","还没有完整的试训与恢复回执。")
    if "v5second" in proofs:
        v=proofs["v5second"][2];n=v.get("effectiveSteps");q=v.get("updatedSteps")
        if n==32 and q==list(range(17,33)):row("追加一轮合成试训","训练成功","从第16步原断点恢复，再做16步；同一批64条练习累计使用128次，不能代替新题效果。")
    if "gsecond" in proofs and proofs["gsecond"][2].get("requests")==24 and proofs["gsecond"][2].get("stopCounts")==[2,2,2]:
        row("三方新题对照","已记录","原底座、第16步和第32步各作答8题。三个版本都仅2题自然结束；截断不计错。公开对照未证学习改善，停止同一配方加步。")
    current=next(((a,t) for a,t in reversed(jobs) if a.get("endedAt") is None and t.get("phase") in ("starting","running","reserved") and slot not in IDLE),None)
    last=next(((a,t) for a,t in reversed(jobs) if type(a.get("endedAt")) in (float,int)),None)
    if current:
        a,t=current;k=t["kind"].split(".",1)[1];label=titles.get(k,k);row("现在在做什么","进行中",label+"。这是当前独占任务；逐题进度未在本控制账本登记，不显示估算值。")
    elif last:
        a,t=last;k=t["kind"].split(".",1)[1];state=t.get("phase")
        row("最近一次任务","已结束" if state=="completed" else "未通过" if state in ("failed","invalid","cancelled","stopped") else "待核",titles.get(k,k)+"。"+("进程、锁、计算资源已交还。" if slot=="released" else "资源状态以本页 ML01 为准。"))
    else:row("现在在做什么","未启动" if valid else "待核","尚无已登记的本机技术任务。" if valid else "本次不能核实执行记录。")
    if "gdev192" in proofs:
        v=proofs["gdev192"][2];n=v.get("stopCounts");den=v.get("armCounts")
        if isinstance(n,list) and isinstance(den,list) and len(n)==len(den)==2:
            row("最近的公开对照","已记录",f"最多192个词元时，裸模型 {n[0]}/{den[0]} 个、训练后 {n[1]}/{den[1]} 个回答自然结束。只统计是否答完，不是准确率，也不是盲考。")
    elif "gdevcpu" in proofs:
        v=proofs["gdevcpu"][2];n=v.get("lengthDev");m=v.get("publicDev")
        if type(n) is int and type(m) is int:
            row("最近的公开对照","未通过",f"8题各做两次，{m} 次中有 {n} 次写满64个词元；截断不算答错，不能据此证明学习。")
    if "gprob" in proofs:
        v=proofs["gprob"][2];n=v.get("matchedPrompts");m=v.get("completeCandidateScores")
        if type(n) is int and type(m) is int:row("条件概率诊断","已记录",f"两种模型比较了 {n} 条合成输入，取得 {m} 个候选完整概率分数。不是自由作答，不计独立成绩。")
    blind=0 if valid and all(t["kind"].split(".",1)[1] in STAGES for a,t in jobs) and not any("blind" in k or "holdout" in k for k in STAGES) else None
    row("独立考试 · 未见题","未验证",f"本控制账本已登记 {blind}/82 次作答（裸模型与训练后各41次）。公开题不计入。" if blind is not None else "独立作答数尚未核实；不把缺失字段当作0。")
    row("D5 / V6–V7 · 迁移与回退；D6 · 本人验收","未验证","学习效果未通过前不能宣布迁移成功；目前不可开始正式训练。")
    if valid and jobs:
        closed=[(a["at"],a["endedAt"]) for a,t in jobs if a.get("endedAt") is not None]
        if all(type(v) in (float,int) and v>=0 for p in closed for v in p) and all(y>=x for x,y in closed):
            secs=int(sum(y-x for x,y in closed));row("实际技术占用","已记录",f"已结束的任务累计 {secs//3600} 小时 {secs%3600//60} 分 {secs%60} 秒；包含失败，用时不含当前尚未结束的任务。")
    return rows

def reason(c,sid,action,p,t):
    m=c.m; role,verb=ACTS[action]; scope=STAGES[role][0]
    if c.unsafe or c.closing:return "STORAGE_UNSAFE"
    if role in ("grelation","o","g0dev","g1dev","g0warm","g1warm"):return "UNAVAILABLE"  # Archived ordinary-CLI failure is not a fresh request.
    if role in SINGLE_FACT_ROLES and single_fact_identity(role)=="0"*64:return "UNAVAILABLE"
    if m["restored"]:return "RECOVERY_REQUIRED"
    if m.get("run")!=sid:return "SCOPE_DENIED" # ML01 owner must actually take the run scope
    special=role in (AA_ROLES[2],"grelation","grelationv2","bookg0","v2shared14","bookseen139diag")
    if special and not attested_history(c,t,role):return "RELEASE_PENDING"
    if (m["slot"] not in IDLE and not special) or (c.thread and c.thread.is_alive()):return "RELEASE_PENDING"
    if special:
        witness=m.get("ml02Seen139Clearance" if role=="bookseen139diag" else "ml02Shared14Clearance" if role=="v2shared14" else "ml02BookG0Clearance" if role=="bookg0" else "ml02AtomicRelationClearance" if role=="grelationv2" else "ml02RelationClearance" if role=="grelation" else "ml02CurrentClearance")
        if verb=="window" and witness:return "DUPLICATE"
        if verb=="build" and (not witness or witness.get("instance")!=c.instance or witness.get("ownerVersion")!=m["control"]
            or (m.get("window") or {}).get("clearance")!=witness or not 0<=now()-witness.get("verifiedNow",0)<600):return "RELEASE_PENDING"
    if run_key(role) in m.get("ml02Attempts",{}):return "DUPLICATE" # unknown/failure is not a new permit
    if t and t["phase"] not in ("completed","cancelled","failed","invalid") and not special:return "ACTIVE_TASK"
    if not previous_verified(c,role):return "UNAVAILABLE"
    if verb=="window":
        return "EXIT_MARGIN_LOW" if role!=AA_ROLES[1] and local_day(now())!=local_day(now()+params(action)["seconds"]) else None
    w=m.get("window")
    if not w or w.get("scope")!=scope or w.get("inputBinding")!=BINDING:return "WINDOW_UNKNOWN"
    return c.window_reason()

class ML02Center(Center):
    def clock_bad(self):
        # Only the second sealed ABBA child may finish across local midnight. This
        # never extends either absolute deadline or clears the global one-shot ledger.
        w=self.m.get("window") or {}
        if (self.window_clock and w.get("scope")==STAGES[AA_ROLES[1]][0] and w.get("inputBinding")==BINDING
            and w.get("margin")==600 and w.get("exclusive") is True):
            wall,until,offset=self.window_clock; t=time.time();tick=time.monotonic()
            if w.get("start")==wall and w.get("end")==wall+1200 and abs(until+offset-w["end"])<.001:
                return not (wall<=t<w["end"] and tick<until and abs(t-tick-offset)<=1.5)
        return super().clock_bad()
    def present_ml02(self,x,sid,ml01):
        attempts=self.m.get("ml02Attempts",{})
        titles={"bookfactg80pairgraph":"G80同原生梯度图兼容（零更新）","bookfactg80pairgrad":"G80一组原生串行偏好梯度兼容（零更新）","bookfactbalanceg96causal":"仅G96原教材同8候选CPU因果分数","bookfactbalanceg80":"配平前G80新独立八题","bookfactbalance96":"仅一次原G80恢复16步配平曝光","bookfactbalance96rest":"配平原16步未完成部分恢复84到96","bookfactbalanceg96":"配平后G96同独立八题","bookfactg80causal":"单事实G80原教材近名CPU因果评分（非闭卷）","bookfactg80native":"单事实G80同输入原生因果评分（非闭卷）","bookfactg0":"独立单事实八题未训练G0基线","bookfact139train":"独立单事实合成课程第1至16步","bookfactg1":"独立单事实同八题16步候选","bookfactnewg0":"固定80步新独立八题G0","bookfactepoch2":"原生恢复16到32（固定五轮）","bookfactepoch3":"原生恢复32到48（固定五轮）","bookfactepoch4":"原生恢复48到64（固定五轮）","bookfactepoch5":"原生恢复64到80（固定五轮）","bookfactg80":"固定80步新八题最终候选","bookcontrastgroupmix":"原G96仅90 GDN回退G80的隔离适配器八题（不训练）","bookcontrastg80route":"G80反转格式四教材首词预填（零训练零生成）","bookcontrastg80native":"G80原生训练图与旧CPU同四教材因果诊断（零训练）","bookcontrastcrosstail":"独立交叉新课96未尝试D02至08唯一尾证（D01不重发）","bookcontrastcrosseval":"独立交叉新课96唯一新臂开发八题","bookcontrast139cross":"G80原生恢复独立交叉新课程一轮","bookcontrastteacher2":"开卷G0教师全新四问192资格（零训练）","bookcontrastteacher":"开卷原始G0教师四问技术资格（零训练）","bookcontrastsemantic88eval":"逐语义字段88唯一新臂开发八题","bookcontrast139semantic":"同80母本逐语义字段竞争至88（独立候选）","bookcontrast80tail":"第五轮80原失败后仅三个未尝试尾项（不重发D05）","bookcontrastpairtail":"80与96仅从未尝试三完整教材条件因果诊断","bookcontrastpairprob":"最终80与96同教材四题三候选因果诊断（零首答）","bookcontrastcomp88eval":"80母本显式竞争88开发八题唯一新臂","bookcontrast96eval":"第六最终96已验工件开发八题唯一新臂","bookcontrast80eval":"第五轮80已验工件开发八题唯一新臂","bookcontrast64eval":"第四轮64已验工件开发八题唯一新臂","bookcontrast48eval":"第三轮48已验工件开发八题唯一新臂","bookcontrast32eval":"第二轮32独立回读原工件开发八题唯一新臂（原SAVE_FAILED保留）","bookcontrast139competition":"G80母本显式竞争单变量两块80至88","bookcontrast139sixth":"双事件对照复习原生最后第六轮80→96（同教学64条）","bookcontrast139fifth":"双事件对照复习原生第五轮64→80（同教学64条）","bookcontrast139fourth":"双事件对照复习原生第四轮48→64（同教学64条）","bookcontrast139last":"双事件对照复习最后44→48原生接续（第三轮末16条）","bookcontrast139mid":"双事件对照复习第三轮原生36→48（保持同一第三曝光）","bookcontrast139third":"双事件对照复习原生续训第三轮（32→48；原失败保留）","bookcontrast139continue":"双事件对照复习原生续训第二轮（16→32）","bookcontrast139eval":"双事件对照复习首16开发八题唯一新臂","bookcontrast139train":"双事件对照复习首轮139位置合成试训（最多16步）","bookcontrastg0":"双事件对照复习新课程开发8题G0基线（不训练）","bookseen139diag":"同教材首次自然叙述三臂因果诊断（不训练、不验收）","bookcoursebid139eval":"139位同独立15题唯一新臂（旧两臂不重发）","bookcoursebid139":"同双向课程139位（仅增九共享专家位置）16步合成试训","v2shared14":"L14共享专家三位置原生装配与保存预检（不训练）","bookcoursebideval":"独立四事件新问15题两臂探索性评估（非原D4验收）","bookcoursebidirectional":"四事件双向知识64条合成试训（16步，非D4验收）","bookcourseexpliciteval":"显式事实SFT两检查点原公开八问（四臂，非D4验收）","bookcoursememfteval2":"完整课程四臂八问；保留检查点拒绝后独立一次","bookcoursememfteval":"完整课程等权16及MemFT16/32公开八问（非D4验收）","bookfitpublic":"两种损失原公开新问三臂小对照（非D4验收）","bookfitmemfteval":"MemFT-OT原四条CPU同载评价（非泛化）","bookfitfocuseval3":"原四条加权CPU评价；断连结算后独立一次（非泛化）","bookfitfocuseval2":"原四条加权CPU评价；上次运行保护拒绝后带原因记录的独立一次（非泛化）","bookfitfocuseval":"判别位置加权后同四条已见自然答案CPU对照（非泛化）","bookcourseexplicit":"原64条同输入、28册源事实式SFT；原生16/32步（非D4验收）","bookcoursememft":"原64条完整课程MemFT-OT；原生16/32步依时间安全决定（非D4验收）","bookfitmemft":"原四条MemFT-OT动态低置信词元损失的刻意拟合（不算泛化）","bookfitfocus":"原四条仅改变判别词元相对损失权重的刻意拟合（不算泛化）","bookfitcpuprob":"已保存四条拟合权重CPU逐词只读核验（不生成，不训练）","bookfitnative":"已保存四条拟合权重原生逐词只读核验（不作答、不训练）","bookfiteval":"原四条刻意拟合后同载G0与适配器，各四条已见自由回答（仅记忆，不验泛化）","bookfit":"仅原四册来源组的刻意记忆诊断：4唯一×16曝光、16步（不是新题或人格训练）","booknativeprob2":"原生因果只读诊断作用域修复后独立一次（旧真实单条失败保留）","booknativeprob":"130位原课程LR4训练原生图与CPU同词元因果对照，零→启用→零，不训练不作答","bookcourseeval":"独立核实的新课程实存适配器四册闭卷及前两个公开配对（不是正式验收）","booktraincourse":"130位恒2e-4，同一来源规则的全新64行来源先答、一次16步（非人格训练）","booklrseen2":"原已见来源竞争断连后独立一次，同原问题同CPU参数（非新题）","booklrseen":"130位四倍学习率与裸底座同载原四条已见训练问句＋来源竞争（不是新题）","bookg130lr":"130位四倍学习率同四册同64词元闭卷学习对照","booktrain130lr":"130位同64条16步新零LoRA，唯一恒学习率2e-4（非人格训练）","bookg130":"130位16步新适配四册同64词元闭卷；仅核学习来源","booktrain130":"130位新零增量同一64合成练习首轮16步（不是人格训练）","v2probe130":"独立130位合成装配、真实逐投影梯度与保存（不训练、不作答）","bookcompare2":"同一原生模型对比第16步与第32步，8组已见/闭卷、来源竞争（不是独立考试）","booktrain2":"原第16步断点继续到第32步，同64条合成练习第二次曝光（不是新数据）","bookseen":"原训练四行：两臂自然回答及原目标分项，不是新题考试","bookg1":"同四册，16步适配器闭卷：只核四个资料来源","booktrain":"四个合成练习簿的消息来源；一次16步、64条，不是人格训练","bookg0":"新合成知识候选：四册来源闭卷＋两条明示正控，只测未训练底座","v5microfocus":"同四格：只改变首个区别代号的词元权重（非考试）","grelationv2":"原槽位所有权核实：两条事实，只测CPU关系判断","grelation":"只问事实顺序：两条已见情境、裸底座和8步适配器","gzeroattested":"独立核实现时空闲后，仅一次固定数字重开复算","gzerorep":"不作答不训练：同进程固定数字输入复算","gzeroreopen":"仅前次稳定后：新进程复算同一数字输入","v5microbare":"同四格，仅教代号：与原九词元目标对照（不算考试）","v5micro":"同四个旧练习：究竟学会规则还是只认第一个代号（不算考试）","v5aligned":"单变量试训：用同一任务说明教同64题，尚非验收","galigned":"等样本公开对比：原底座、原关系监督、任务说明对齐候选","greform":"公开新题：原底座、原16步与同64行新16步首答及因果概率","v5reformresume":"同配方从已存第12步继续最后4步（不是重新训练）","v5reform":"独立探索：同64条重新练16步，只改为关系＋代号，不代表学习验收","gunit":"独立预注册：给整次比对一个代号；开发公开两臂，不是独立盲考","gmap":"分开核登记代号和顺序；公共词汇同给两臂，不泄映射，非独立验收","gtask":"明确比较记录的公开诊断，不含类别名，不是盲考","gbrief":"另立公开单句诊断：两臂统一要求，非原独立验收","gsuperbase":"追加训练前，核原探索题及普通、未知保护能否评分","gtrainprob":"原训练图：同一材料只读判因（不训练、不作答）","v5second":"从第16步继续同一批64条合成练习，到第32步","gsecond":"原底座、第16步、第32步同八道公开题，不是盲考","gprob":"公开合成条件概率诊断（不生成回答、不训练）","gdev192":"仅公开开发：192个输出词元配对诊断，非盲考","gdevcpu":"原厂CPU两臂真实停止与裸底座冻结开发对照","g0cpu":"原GGUF/FP32增量原生CPU兼容，单条新开发输入","g0panel":"裸底座：八项固定开发对照及原样复测（非盲考）","g0eager":"裸底座原厂直接执行，公开非留出首答","g1eager":"已训练适配器原厂直接执行，公开非留出首答","g0warm":"裸底座原生预热、非留出真实终止","g1warm":"已训练适配器原生预热、非留出真实终止","g0dev":"训练底座公开非留出首答与终止验证","g1dev":"适配器公开非留出首答与终止验证","v4":"64条合成练习的第1至4步与完整断点","v5":"从第4步恢复至第16步，不重复练习","hc1":"厂商单副本构包（项目临时区）","hc1r":"单副本候选匹配推理","oh":"新同源分区对照：原包 O 一次新开发输入","hr":"新同源分区对照：候选一次匹配输入","hc":"仅用同一 RadixArk 生成官方超连接分区","v2g":"核原生换出的 40 项真实适配器","v2a":"核精确 40 项 QSA 与非零增量","v2w":"用受限内存的独立 SSD 模式核 40 个投影","v2s":"用原生独立 SSD 暂存核验 40 个投影","v2p":"用固定原生卸载计划核验 40 个投影","env":"核原监督进程到专用 Python 的纯 CPU 链路","v2":"核 40 个投影的实际加载与 LoRA 坐标","o":"原包 O 独立首答","n0":"只读构建无增量 N0","os":"原包 O 原生管道首答（不启服务）","n0r":"N0 同参数单次首答与正常退出"}
        x.update(experimentId="ML02-dual-20261223",revision=13,inputDigest=BINDING,
                 conditionalTrial=True,realExecution=any((self.data.get("attempts",d) or {}).get("phase")=="completed" for k,d in attempts.items() if k in (run_key("v2"),run_key("v2p"),run_key("v2s"),run_key("v2w"),run_key("v2a"),run_key("v2g"),run_key("o"),run_key("os"),run_key("n0"),run_key("n0r"))),accepted=False,personaTraining=False,
                 technicalVerdict="兼容性实测；历史同源未证，尚不可正式训练。",status="技术试验 · 未验收",
                 reasons=list(ml01["reasons"]),next="只在项目独占时段内执行当前可用的一步；每次尝试只有一个。")
        # Render only this original ML01 ledger's durable, file-bound completions. A build is not an inference.
        if self.data.root==ROOT/"state/ML01":
            proofs={}
            for role in ("v2g","n0","hc","os","n0r","oh","hr","hc1","hc1r","v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"gdevcpu","gdev192","gprob","gsecond","greform","galigned",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit"):
                if not role_verified(self,role):continue
                a=self.data.get("attempts",attempts[run_key(role)]);t=self.data.get("tasks",a["taskId"])
                rel=self.data.get("releases",a["releaseId"])
                if not(rel and rel.get("process") and rel.get("locks") and rel.get("gpu")==("unused" if role in ("n0","hc","hc1") else "released")):continue
                ref=t["artifactRef"];v=json.loads(checked(ROOT/ref).read_bytes())
                proofs[role]=(ref,a["endedAt"],v)
            if "v2g" in proofs:
                ref,at,v=proofs["v2g"]
                if v["resolved"]==40 and v["trainableAB"]==80 and v["knownDeltaVerified"]:
                    s=x["steps"][2];s.update(state="通过",missingEvidence=[],evidence=[dict(name="40项实际映射与已知增量",at=at,evidenceRef=ref,outcome="40/40 投影，80 个 A/B；未训练")],metric=dict(metricId="LoRA实际投影",value=40,unit="项",denominator=40,thresholdRef="v1.1 §6.1–6.2"))
            if "n0" in proofs or "os" in proofs:
                s=x["steps"][3];s["state"]="等待证据";s["missingEvidence"]=["实际加载","同参数实推","两条实际投影路径"]
                if "n0" in proofs:
                    ref,at,v=proofs["n0"];s["evidence"].append(dict(name="原样 N0 构建",at=at,evidenceRef=ref,outcome="CPU 构包及分区校验；本项没有推理"))
                    x["artifacts"].append(dict(name="N0",ref=ref,build=v["packSHA256"],loaded=None,inference="未验",release="已退出并释放",reason="无增量对照"))
                if "os" in proofs:
                    ref,at,v=proofs["os"];s["evidence"].append(dict(name="外部原包 O",at=at,evidenceRef=ref,outcome="独立首答已保存；不是 N0"))
                    x["artifacts"].append(dict(name="O",ref=ref,build="既有只读原包",loaded=v["modelSHA"],inference="1 次开发分区首答",release="已退出并释放",reason="外部参考，不是同底座迁移对照"))
                if "n0r" in proofs:
                    ref,at,v=proofs["n0r"];s["evidence"].append(dict(name="N0 同题原生实推",at=at,evidenceRef=ref,outcome="输入字节、首答、无缓存/草稿和正常退出已核"))
                    s["missingEvidence"]=["两条实际投影路径独核"]
                    n=next((a for a in x["artifacts"] if a["name"]=="N0"),None)
                    if n:n.update(loaded=v["modelSHA"],inference="1 次匹配首答",release="已退出并释放")
            if proofs:x["current"]="D3 / V3 无增量对照及真实推理；尚未正式训练"
            # A real failed N0 remains failed; never project a successful build or original O as a successful N0 answer.
            did=attempts.get(run_key("n0r"))
            if "n0r" not in proofs and did:
                fail=self.data.get("attempts",did);task=self.data.get("tasks",fail["taskId"]) if fail else None
                release=self.data.get("releases",fail["releaseId"]) if fail and fail.get("releaseId") else None
                if (fail and fail.get("phase")=="failed" and task and task.get("kind")=="ml02.n0r" and task.get("phase")=="failed"
                    and release and release.get("process") and release.get("locks") and release.get("gpu")=="released" and release.get("deviceEvidence",{}).get("verified")):
                    step=x["steps"][3];step.update(state="未通过",missingEvidence=["N0 实推未完成，不能进入 D4"])
                    x["current"]="D3 / V3：N0 实推失败并已释放，未开始训练"
                    n=next((row for row in x["artifacts"] if row["name"]=="N0"),None)
                    if n:n.update(inference="实推失败，无成功首答",release="失败已记录，进程、锁、显卡均已释放")

            if all(r in proofs for r in ("v2g","oh","hc1","hc1r")) and digest(checked(ROOT/"reports/ML02/D3/D3双模型条件兼容验收.json").read_bytes())=="6788e86ffa6404ff938105228d20da3c242a670f524aa65f0983f92ea6123903":
                ref,at,v=proofs["hc1r"];_,_,b=proofs["hc1"]
                if v["modelSHA"]==b["packSHA256"] and v["inputWireSHA256"]==proofs["oh"][2]["inputWireSHA256"] and b["all40TargetsAndScalesUnchanged"]:
                    s=x["steps"][3];s.update(state="通过",missingEvidence=[],evidence=[*s["evidence"],dict(name="原厂单副本同参数一答及实际投影路径",at=at,evidenceRef=ref,outcome="40/40核值；50输入，64生成；匹配O，无缓存、正常退出。旧候选失败保留。")])
                    x["artifacts"].append(dict(name="N0-单副本",ref=ref,build=b["packSHA256"],loaded=v["modelSHA"],inference="独立实推一次",release="已退出并释放",reason="条件兼容技术基线；C暂存已释放，下次原方重建须完整摘要一致"))
                    x["current"]="D4 / V4–V5：D3已通过，准备合成试训及恢复"
            for role in ("v4","v5"):
                if role in proofs:
                    ref,at,v=proofs[role];s=x["steps"][4 if role=="v4" else 5]
                    s.update(state="等待证据",missingEvidence=["独立学习效果","保存后真实重载和对照"],evidence=[dict(name="合成训练真实检查点",at=at,evidenceRef=ref,outcome=str(v["effectiveSteps"])+"次优化，80个A/B；未证明人格或留出效果")])
            if "v5" in proofs:
                x["steps"][5]["missingEvidence"]=["独立 G0/G1 学习效果"]
                x["current"]="D4 / V5：训练与原生保存恢复已证；独立未见题的学习效果未证"
                x["steps"][4]["missingEvidence"]=["独立 G0/G1 学习效果"]
                x["next"]="独立效果须核同输入两臂首答与独立计分；没有成绩不能晋级。"
                # This remains the technical trial ledger, not a change to D0/D1 owner acceptance.
                if role_verified(self,"g0eager") and role_verified(self,"g1eager"):
                    x["next"]="G0/G1 非留出终止已实测；独立效果尚无回执，不得晋级。"
                    test=attempts.get(run_key("g0panel"))
                    a=self.data.get("attempts",test) if test else None
                    if a and a.get("phase")=="failed" and a.get("lastSupervisorPhase")=="dedicated_python_exit_73":
                        x["next"]="开发题首次回答到60秒仍未结束，未得分；待核推理速度。独立考试尚无回执，不得晋级。"
            public192=proofs.get("gdev192")
            if public192:
                x["next"]="按完整的公开首答判断当前方案还有哪些缺口。192词元只是公开诊断；原64词元独立考试尚无得分。"
            elif "gdevcpu" in proofs:
                x["next"]="先核清公开题被64词元截断的影响，再决定能否独立评估；不把截断算作答错。"
            if "gprob" in proofs:x["next"]="在相同配置下，核续训是否改善配对新题、未知及普通答复；不以概率代替正确作答。"
            if "v5second" in proofs:x["next"]="第32步已保存，核初始、第16步和第32步在同一批公开新题上的原始回答。"
            if "gsecond" in proofs:x["next"]="额外16步未证改善；在训练器和CPU上对齐同一份公开材料，核差异是否来自推理实现，不再加步。"
            if "gtrainprob" in proofs:x["next"]="原训练器在4条公开规则输入上也未首选正确标签；先核原协议是否有可评分的基线，不继续盲加训练步。"
            if "gsuperbase" in proofs:x["next"]="两组所有原探索主任务都被截断；原协议不可判。仅另做公开一句话对照，不是原盲考，也不花训练步。"
            if "gbrief" in proofs:x["next"]="统一一句话后，两臂自然作答7/8与6/8，但两组相反条件仍未得到可计分的一对；单独核实任务交付是否清楚，不是正式盲考。"
            if "gtask" in proofs:x["next"]="裸模型在可判的三条顺序主任务都已正确，无法证明训练提升；另立公开技术测量，分开登记代号学习和顺序比较。原独立考试未开。"
            if "gmap" in proofs:x["next"]="此前两版都没有给整次比对选一个代号；用独立方事先固定的任务单位，分别看登记对象、代号选择和截断，不将它们混作答错。"
            valid=True;jobs=[]
            for di in dict.fromkeys(attempts.values()):
                a=self.data.get("attempts",di);t=self.data.get("tasks",a["taskId"]) if a and a.get("taskId") else None
                if not(a and t and a.get("dispatch")==t.get("dispatch")==di and str(t.get("kind","")).startswith("ml02.") and type(a.get("at")) in (int,float)):
                    valid=False;continue
                jobs.append((a,t))
            jobs.sort(key=lambda pair:pair[0]["at"])
            x["progressSummary"]=progress_rows(proofs,jobs,self.m.get("slot"),valid,x["steps"],x["conditionalTrial"],titles)
        for role,(scope,out,prev) in STAGES.items():
            if role not in ("env","v2g","v2probe130",'v2shared14',"os","n0","n0r","hc","oh","hr","hc1","hc1r","v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit"):continue
            page=11
            for verb in ("window","build"):
                a=f"ml02.{role}.{verb}";p=params(a)
                x["actions"].append(dict(page=page,action=a,params=p,title=(("设置 %d 分钟独占时段（留 10 分钟退出）：" % (p["seconds"]//60)) if verb=="window" else "执行：")+titles[role],
                        reason=self.reason(sid,a,p,self.task()) if ml01["accepted"] else "FEATURE_OFF"))
        x["releaseState"]=(self.m.get("release") or {}).get("gpu","未执行")
    def args(self,action,p):
        if action in ACTS:return validate_params(action,p)
        return super().args(action,p)
    def reason(self,sid,action,p,t):
        if action in ACTS:return reason(self,sid,action,p,t)
        if (self.m.get("window") or {}).get("scope") in {v[0] for v in STAGES.values()} and action in ("selfcheck.start","task.resume"):
            return "SCOPE_DENIED"
        if t and t.get("kind","").startswith("ml02.") and t.get("phase") not in ("completed","failed","cancelled","invalid") and action in ("task.pause","task.continue","task.save_exit","task.resume"):
            return "UNAVAILABLE"  # This converter has no mid-pack durable checkpoint
        return super().reason(sid,action,p,t)
    def check_files(self,action,t):
        if action not in ACTS:return super().check_files(action,t)
        super().check_files("window.set",None)
        from .evidence import status
        from .ml02 import prior_review
        if not status()["accepted"] or not prior_review()["completed"]: raise Denied("FEATURE_OFF",403)
        inputs=bound_inputs()
        role,verb=ACTS[action]
        if role=="grelationv2":
            from .storage import pack
            prior=self.data.get("operations","198e3f19b7cc580e205284cd08ea549e")
            if not prior or digest(pack(prior).encode())!="039c81f13c15881687cdce67e131c2ee62a6dfd39e7c313e2a51287e74d58d6c" or run_key("grelation") in self.m.get("ml02Attempts",{}) or STAGES["grelation"][1].exists() or not self.m.get("ml02RelationClearance"):raise Denied("RELEASE_PENDING")
            if list(map(tuple,self.data.db.execute("SELECT id,slot FROM attempts WHERE slot IS NOT NULL")))!=[(AA_OLD[0],1)]:raise Denied("RELEASE_PENDING")
        if role in (AA_ROLES[2],"grelation","grelationv2","bookg0","v2shared14","bookseen139diag"):current_clearance(self,t,role)
        if self.data.root==ROOT/"state/ML01":
            for key,prior in inputs["priorFailedOperations"].items():
                if self.m.get("ml02Attempts",{}).get(key)!=prior["dispatch"]:raise Denied("VERSION")
                old=self.data.get("attempts",prior["dispatch"]);task=self.data.get("tasks",prior["task"]);rel=self.data.get("releases",prior["release"])
                if not(old and task and rel and old.get("phase")=="failed" and old.get("releaseId")==prior["release"]
                      and old.get("taskId")==prior["task"] and task.get("observedStep")==0
                      and rel.get("process") and rel.get("locks") and rel.get("gpu")=="released"
                      and rel.get("deviceEvidence",{}).get("verified") and not rel.get("pendingReasons")):raise Denied("UNAVAILABLE")
        if verb=="build":
            if role in SINGLE_FACT_ROLES:
                import win32api
                try:
                    if role in SINGLE_FACT_BALANCE_EVAL_ROLES:q,_=single_fact_balance_evaluation_identity(role)
                    elif role in SINGLE_FACT_CAUSAL_ROLES:
                        q,_,_,_=single_fact_causal_identity(role)
                        if role=="bookfactg80native":shared139_spec()
                    elif role=="bookfact139train":
                        q,_,_,_=single_fact_course();shared139_spec()
                    elif role in SINGLE_FACT_RESUME_ROLES:
                        q,_,_,_=single_fact_resume_course(role);shared139_spec()
                    else:q,_=single_fact_followup_evaluation_identity(role)if role in SINGLE_FACT_FOLLOWUP_ROLES else single_fact_evaluation_identity(role)
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if role=="bookfact139train":
                    if not all(role_verified(self,r)for r in ("bookfactg0","bookseen139diag","bookcoursebid139","bookcoursebidirectional","v2shared14")):raise Denied("VERSION")
                    prior=self.data.get("attempts",self.m.get("ml02Attempts",{}).get(run_key("bookfactg0")));release=self.data.get("releases",prior["releaseId"])if prior else None
                    if not(prior and release and prior["dispatch"]==q["actualG0Attempt"] and prior["releaseId"]==q["actualG0Release"] and release["process"] and release["locks"] and release["gpu"]=="released" and not release.get("pendingReasons") and round(prior["endedAt"]-prior["at"],3)==q["actualG0Seconds"]):raise Denied("VERSION")
                if role in SINGLE_FACT_RESUME_ROLES:
                    previous=q["previousRole"]
                    if not fixed80_baseline_verified(self) or not all(role_verified(self,r)for r in (previous,"bookseen139diag","bookcoursebid139","v2shared14")):raise Denied("VERSION")
                    prior=self.data.get("attempts",self.m.get("ml02Attempts",{}).get(run_key(previous)));release=self.data.get("releases",prior["releaseId"])if prior else None
                    if not(prior and release and prior["dispatch"]==q["actualPreviousAttempt"] and prior["releaseId"]==q["actualPreviousRelease"] and release["process"] and release["locks"] and release["gpu"]=="released" and not release.get("pendingReasons")):raise Denied("VERSION")
                if role=="bookfactg1" and not all(role_verified(self,r)for r in ("bookfactg0","bookfact139train")):raise Denied("VERSION")
                if role=="bookfactg80" and (not fixed80_baseline_verified(self) or not role_verified(self,q["finalRole"])):raise Denied("VERSION")
                if role in SINGLE_FACT_BALANCE_EVAL_ROLES and (not role_verified(self,"bookfactg80") or role=="bookfactbalanceg96" and not all(role_verified(self,x)for x in ("bookfactbalanceg80","bookfactbalance96",q["finalRole"]))):raise Denied("VERSION")
                if role in ("bookfactbalance96","bookfactbalance96rest") and not role_verified(self,"bookfactbalanceg80"):raise Denied("VERSION")
                if role in ("bookfactg80pairgrad","bookfactg80pairgraph") and not role_verified(self,"bookfactg80causal"):raise Denied("VERSION")
                if role=="bookfactg80pairgraph":
                    old=self.data.get("attempts",q["previousPairgradAttempt"]);task=self.data.get("tasks",q["previousPairgradTask"]);rel=self.data.get("releases",q["previousPairgradRelease"])
                    if not(old and task and rel and self.m["ml02Attempts"].get(run_key("bookfactg80pairgrad"))==q["previousPairgradAttempt"] and old["phase"]==task["phase"]=="failed" and old["reasonCode"]=="SAVE_FAILED" and task["observedStep"]==0 and old["taskId"]==q["previousPairgradTask"] and old["releaseId"]==q["previousPairgradRelease"] and rel["process"]and rel["locks"]and rel["gpu"]=="released"and not rel["pendingReasons"] and rel["processEvidence"]["activeProcesses"]==0):raise Denied("VERSION")
                    for table,key in (("attempts",q["previousPairgradAttempt"]),("tasks",q["previousPairgradTask"]),("releases",q["previousPairgradRelease"])):
                        body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not body or digest(body[0].encode())!=q["previousPairgradLedger"][table]:raise Denied("VERSION")
                if role=="bookfactbalanceg96causal" and not all(role_verified(self,x)for x in ("bookfactg80causal","bookfactbalanceg96")):raise Denied("VERSION")
                if role in SINGLE_FACT_CAUSAL_ROLES and (not all(role_verified(self,x)for x in ("bookfactepoch5","bookfactg80")) or role=="bookfactg80native" and not role_verified(self,"bookfactg80causal")):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<(18 if role in ("bookfact139train","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph",*SINGLE_FACT_RESUME_ROLES)else 16)*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if not scoped_disk_reserve(role,shutil.disk_usage(Path.home()).free,shutil.disk_usage(ROOT).free,admission=True):raise Denied("DISK")
            if role=="bookcontrastgroupmix":
                import win32api
                try:q,_,_,_=contrast_groupmix_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139fifth","bookcontrast139sixth","bookcontrast80tail","bookcontrastg80route")) or any(role_verified(self,r)for r in ("bookcontrast80eval","bookcontrast96eval")):raise Denied("VERSION")
                for old_role in ("bookcontrast139fifth","bookcontrast139sixth","bookcontrast80eval","bookcontrast80tail","bookcontrast96eval","bookcontrastg80route"):
                    v=q["historicalLedger"][old_role];d=v["dispatch"];oa=self.data.get("attempts",d);ot=self.data.get("tasks",v["task"]);orr=self.data.get("releases",v["release"]);slot=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                    if not(oa and ot and orr and slot and slot[0]is None and self.m.get("ml02Attempts",{}).get(run_key(old_role))==d and oa["taskId"]==ot["taskId"]==orr["taskId"]==v["task"] and oa["releaseId"]==v["release"] and oa["phase"]==ot["phase"]==v["phase"] and oa.get("reasonCode")==v["reason"] and orr["process"] and orr["locks"] and orr["gpu"]=="released" and orr["processEvidence"]["activeProcesses"]==0 and not orr["pendingReasons"]):raise Denied("VERSION")
                    for table,key in (("attempts",d),("tasks",v["task"]),("releases",v["release"])):
                        body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not body or digest(body[0].encode())!=v["ledger"][table]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if shutil.disk_usage(ROOT).free-q["packBytes"]<97_000_000_000 or shutil.disk_usage(Path.home()).free<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrastg80route":
                import win32api
                try:q,_,_=contrast_g80_route_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139fifth","bookcontrastpairtail","bookcontrastg80native")) or role_verified(self,"bookcontrastpairprob"):raise Denied("VERSION")
                z=json.loads(checked(CONTRAST_DIR/CONTRAST_G80_NATIVE_RESULT_FILE).read_bytes());d=z["actualDispatch"];old=self.data.get("attempts",d);task=self.data.get("tasks",z["task"]);release=self.data.get("releases",z["release"]);slot=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and slot and slot[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrastg80native"))==d and old["phase"]==task["phase"]=="completed" and old["taskId"]==task["taskId"]==release["taskId"]==z["task"] and old["releaseId"]==z["release"] and task["artifactSHA256"]==q["nativeReceipt"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                for table,key in (("attempts",d),("tasks",z["task"]),("releases",z["release"])):
                    body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                    if not body or digest(body[0].encode())!=z["newLedgerSHA"][table]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrastcrosstail":
                import win32api
                try:q,_,_,_=contrast_cross_tail_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139cross","bookcontrast80tail","bookcontrast139fifth","bookcontrast64eval","bookcontrast139fourth","bookcontrast48eval","bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139eval","bookcontrastg0")):raise Denied("VERSION")
                d=q["oldDispatch"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["oldTask"]);release=self.data.get("releases",q["oldRelease"]);body=self.data.db.execute("SELECT body,slot FROM attempts WHERE id=?",(d,)).fetchone();tb=self.data.db.execute("SELECT body FROM tasks WHERE id=?",(q["oldTask"],)).fetchone();rb=self.data.db.execute("SELECT body FROM releases WHERE id=?",(q["oldRelease"],)).fetchone()
                if not(old and task and release and body and tb and rb and body[1]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrastcrosseval"))==d and old["phase"]==task["phase"]=="failed" and old["reasonCode"]==task["reasonCode"]=="UNAVAILABLE" and old["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and old["releaseId"]==q["oldRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["oldTask"] and digest(body[0].encode())==q["oldAttemptBodySHA"] and digest(tb[0].encode())==q["oldTaskBodySHA"] and digest(rb[0].encode())==q["oldReleaseBodySHA"] and round(old["endedAt"]-old["at"],3)==q["oldActualSeconds"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast80tail":
                import win32api
                try:q,_,_,_=contrast_eval80_tail_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139fifth","bookcontrast64eval","bookcontrast139fourth","bookcontrast48eval")):raise Denied("VERSION")
                d=q["oldDispatch"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["oldTask"]);release=self.data.get("releases",q["oldRelease"]);body=self.data.db.execute("SELECT body,slot FROM attempts WHERE id=?",(d,)).fetchone();tb=self.data.db.execute("SELECT body FROM tasks WHERE id=?",(q["oldTask"],)).fetchone();rb=self.data.db.execute("SELECT body FROM releases WHERE id=?",(q["oldRelease"],)).fetchone()
                if not(old and task and release and body and tb and rb and body[1]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast80eval"))==d and old["phase"]==task["phase"]=="failed" and old["reasonCode"]==task["reasonCode"]=="UNAVAILABLE" and old["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and old["releaseId"]==q["oldRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["oldTask"] and digest(body[0].encode())==q["oldAttemptBodySHA"] and digest(tb[0].encode())==q["oldTaskBodySHA"] and digest(rb[0].encode())==q["oldReleaseBodySHA"] and round(old["endedAt"]-old["at"],3)==q["oldActualSeconds"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("bookcontrastpairprob","bookcontrastpairtail"):
                import win32api
                try:q,_,_=contrast_pair_tail_identity()if role=="bookcontrastpairtail"else contrast_pair_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139sixth","bookcontrast139fifth","bookcontrast80tail")) or any(role_verified(self,r)for r in ("bookcontrast80eval","bookcontrast96eval")):raise Denied("VERSION")
                v=q["adapters"]["G96"];d=v["historicAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",v["historicTask"]);release=self.data.get("releases",v["historicRelease"])
                if not(old and task and release and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast96eval"))==d and old["taskId"]==task["taskId"]==release["taskId"]==v["historicTask"] and old["releaseId"]==v["historicRelease"] and old["phase"]==task["phase"]=="failed" and old["reasonCode"]==task["reasonCode"]=="INTERRUPTED" and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                for table,key in (("attempts",d),("tasks",v["historicTask"]),("releases",v["historicRelease"])):
                    body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                    if not body or digest(body[0].encode())!=v["historicLedger"][table]:raise Denied("VERSION")
                original=json.loads(checked(CONTRAST_DIR/CONTRAST_EVAL80_TAIL_FILE).read_bytes());d=original["oldDispatch"];old=self.data.get("attempts",d);task=self.data.get("tasks",original["oldTask"]);release=self.data.get("releases",original["oldRelease"])
                if not(old and task and release and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast80eval"))==d and old["taskId"]==task["taskId"]==release["taskId"]==original["oldTask"] and old["releaseId"]==original["oldRelease"] and old["phase"]==task["phase"]=="failed" and old["reasonCode"]==task["reasonCode"]=="UNAVAILABLE" and old["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and release["process"] and release["locks"] and release["gpu"]=="released" and not release["pendingReasons"]):raise Denied("VERSION")
                for table,key,h in (("attempts",d,"oldAttemptBodySHA"),("tasks",original["oldTask"],"oldTaskBodySHA"),("releases",original["oldRelease"],"oldReleaseBodySHA")):
                    body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                    if not body or digest(body[0].encode())!=original[h]:raise Denied("VERSION")
                if role=="bookcontrastpairtail":
                    proof=checked(CONTRAST_DIR/CONTRAST_PAIR_PARTIAL_FILE);z=json.loads(proof.read_bytes());d=z["dispatch"];old=self.data.get("attempts",d);task=self.data.get("tasks",z["task"]);release=self.data.get("releases",z["release"]);row=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                    if digest(proof.read_bytes())!=CONTRAST_PAIR_PARTIAL or q["partialProof"]!=CONTRAST_PAIR_PARTIAL or role_verified(self,"bookcontrastpairprob") or not(old and task and release and row and row[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrastpairprob"))==d and old["taskId"]==task["taskId"]==release["taskId"]==z["task"] and old["releaseId"]==z["release"] and old["phase"]==task["phase"]=="failed" and old["reasonCode"]==task["reasonCode"]=="UNAVAILABLE" and old["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and round(old["endedAt"]-old["at"],3)==z["actualElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and release["deviceEvidence"]["peakObservedOwnDedicatedBytes"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                    for table,key in (("attempts",d),("tasks",z["task"]),("releases",z["release"])):
                        body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not body or digest(body[0].encode())!=z["historicalLedger"][table]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("bookcontrastcomp88eval","bookcontrastsemantic88eval"):
                import win32api
                semantic=role=="bookcontrastsemantic88eval";source_role="bookcontrast139semantic"if semantic else "bookcontrast139competition"
                try:q,_,_=contrast_comp_eval_identity(semantic)
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in (source_role,"bookcontrastpairtail","bookcontrast139sixth","bookcontrast80tail","bookcontrast139fifth","bookcontrast64eval","bookcontrast139fourth","bookcontrast48eval","bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139eval","bookcontrastg0")):raise Denied("VERSION")
                if role_verified(self,"bookcontrast80eval") or role_verified(self,"bookcontrast96eval") or role_verified(self,"bookcontrastpairprob"):raise Denied("VERSION")
                d=q["sourceAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["sourceTask"]);release=self.data.get("releases",q["sourceRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key(source_role))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["sourceRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["sourceTask"] and task["artifactSHA256"]==q["trainingReceipt"] and round(old["endedAt"]-old["at"],3)==q["sourceActualElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("bookcontrast96eval","bookcontrastcrosseval"):
                import win32api
                cross=role=="bookcontrastcrosseval";source_role="bookcontrast139cross"if cross else "bookcontrast139sixth"
                try:q,_,_=contrast_eval96_identity(cross)
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in (source_role,"bookcontrast80tail","bookcontrast139fifth","bookcontrast64eval","bookcontrast139fourth","bookcontrast48eval","bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139eval","bookcontrastg0")):raise Denied("VERSION")
                d=q["sourceAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["sourceTask"]);release=self.data.get("releases",q["sourceRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key(source_role))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["sourceRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["sourceTask"] and task["artifactSHA256"]==q["trainingReceipt"] and round(old["endedAt"]-old["at"],3)==q["sourceActualElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast80eval":
                import win32api
                try:q,_,_=contrast_eval80_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139fifth","bookcontrast64eval","bookcontrast139fourth","bookcontrast48eval","bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139eval","bookcontrastg0")):raise Denied("VERSION")
                d=q["sourceAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["sourceTask"]);release=self.data.get("releases",q["sourceRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139fifth"))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["sourceRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["sourceTask"] and task["artifactSHA256"]==q["trainingReceipt"] and round(old["endedAt"]-old["at"],3)==q["sourceActualElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast64eval":
                import win32api
                try:q,_,_=contrast_eval64_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139fourth","bookcontrast48eval","bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139eval","bookcontrastg0")):raise Denied("VERSION")
                d=q["sourceAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["sourceTask"]);release=self.data.get("releases",q["sourceRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139fourth"))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["sourceRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["sourceTask"] and task["artifactSHA256"]==q["trainingReceipt"] and round(old["endedAt"]-old["at"],3)==q["sourceActualElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast48eval":
                import win32api
                try:q,_,_=contrast_eval48_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139eval","bookcontrastg0")):raise Denied("VERSION")
                d=q["sourceAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["sourceTask"]);release=self.data.get("releases",q["sourceRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139last"))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["sourceRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["sourceTask"] and task["artifactSHA256"]==q["trainingReceipt"] and round(old["endedAt"]-old["at"],3)==q["sourceActualElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast32eval":
                import win32api
                try:contrast_eval2_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139train","bookcontrast139eval","bookcontrastg0")):raise Denied("VERSION")
                f=checked(CONTRAST_DIR/CONTRAST_SECOND_PROOF_FILE);z=json.loads(f.read_bytes());d=z["dispatch"];old=self.data.get("attempts",d);task=self.data.get("tasks",z["task"]);release=self.data.get("releases",z["release"]);body=self.data.db.execute("SELECT body,slot FROM attempts WHERE id=?",(d,)).fetchone()
                canon=lambda x:digest(json.dumps(x,sort_keys=True,separators=(",",":")).encode())
                if digest(f.read_bytes())!=CONTRAST_SECOND_PROOF or not(old and task and release and body and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139continue"))==d and old["taskId"]==task["taskId"]==release["taskId"]==z["task"] and old["releaseId"]==z["release"] and old["phase"]==task["phase"]=="failed" and task["reasonCode"]=="SAVE_FAILED" and body[1] is None and digest(body[0].encode())==z["attemptBodySHA"] and canon(task)==z["taskSHA"] and canon(release)==z["releaseSHA"] and release["process"]and release["locks"]and release["gpu"]=="released" and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast139eval":
                import win32api
                try:contrast_eval_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139train","bookcontrastg0")):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("bookcontrastg0","bookcontrastteacher","bookcontrastteacher2"):
                import win32api
                teacher2=role=="bookcontrastteacher2";teacher=teacher2 or role=="bookcontrastteacher"
                try:q,_,_=contrast_teacher_identity(teacher2)if teacher else contrast_g0_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not role_verified(self,"bookseen139diag"):raise Denied("VERSION")
                if teacher:
                    if not all(role_verified(self,r)for r in ("bookcontrastg0","bookcontrast139semantic")):raise Denied("VERSION")
                    z=json.loads(checked(CONTRAST_DIR/CONTRAST_SEMANTIC_FAILURE_FILE).read_bytes());d=q["previousAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["previousTask"]);release=self.data.get("releases",q["previousRelease"]);slot=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                    if not(old and task and release and slot and slot[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrastsemantic88eval"))==d and old["phase"]==task["phase"]=="failed" and old["reasonCode"]==task["reasonCode"]=="UNAVAILABLE" and old["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and old["taskId"]==task["taskId"]==release["taskId"]==q["previousTask"] and old["releaseId"]==q["previousRelease"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["deviceEvidence"]["peakObservedOwnDedicatedBytes"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                    for table,key in (("attempts",d),("tasks",q["previousTask"]),("releases",q["previousRelease"])):
                        body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not body or digest(body[0].encode())!=z["historicalLedger"][table]:raise Denied("VERSION")
                    if teacher2:
                        z=json.loads(checked(CONTRAST_DIR/CONTRAST_TEACHER_FAILURE_FILE).read_bytes());d=q["firstTeacherAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["firstTeacherTask"]);release=self.data.get("releases",q["firstTeacherRelease"]);slot=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                        if not(old and task and release and slot and slot[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrastteacher"))==d and old["phase"]==task["phase"]=="failed" and old["reasonCode"]==task["reasonCode"]=="UNAVAILABLE" and old["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and old["taskId"]==task["taskId"]==release["taskId"]==q["firstTeacherTask"] and old["releaseId"]==q["firstTeacherRelease"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["deviceEvidence"]["peakObservedOwnDedicatedBytes"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                        for table,key in (("attempts",d),("tasks",q["firstTeacherTask"]),("releases",q["firstTeacherRelease"])):
                            body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                            if not body or digest(body[0].encode())!=z["historicalLedger"][table]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookseen139diag":
                import win32api
                try:seen139_diagnostic_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcoursebidirectional","bookcoursebid139")):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcoursebid139eval":
                import win32api
                try:shared139_evaluation_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not role_verified(self,"bookcoursebid139"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcoursebideval":
                import win32api
                try:bidirectional_evaluation_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not role_verified(self,"bookcoursebidirectional"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcourseexpliciteval":
                import win32api
                f=checked(BOOK_DIR/GDN_EXPLICIT_EVAL_FILE);q=json.loads(f.read_bytes());old=STAGES["booktraincourse"][1];proof=checked(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json");z=json.loads(proof.read_bytes());eq=q["equal16"]
                tr=STAGES["bookcourseexplicit"][1];receipt=checked(tr/"build-receipt.json");v=json.loads(receipt.read_bytes());pr={k:checked(STAGES[k][1]/"public-observations.jsonl")for k in ("bookcourseeval","bookfitpublic","bookcoursememfteval2")}
                if digest(f.read_bytes())!=GDN_EXPLICIT_EVAL or q["maximumSeconds"]!=GDN_EXPLICIT_EVAL_LIMIT or q["courseSpec"]!=GDN_COURSE or q["explicitCourseSpec"]!=GDN_EXPLICIT_COURSE or digest(receipt.read_bytes())!=q["explicitCourseReceipt"] or v["explicitFactSpec"]!=GDN_EXPLICIT_COURSE or not v["equalWeightNativeCE"] or v["effectiveSteps"]!=32 or v["completedEpochs"]!=2 or v["adapterTrainableTensors"]!=260 or v["courseDataset"]!=json.loads(checked(BOOK_DIR/GDN_EXPLICIT_COURSE_FILE).read_bytes())["trainingSHA"] or digest(proof.read_bytes())!=eq["artifactProof"] or eq["artifactProof"]!=GDN_COURSE_PROOF or z["originalControllerVerified"] or z["historicalPhase"]!="failed" or z["historicalReason"]!="SAVE_FAILED" or z["originalReceiptSHA"]!=eq["trainingReceipt"] or digest(checked(old/"build-receipt.json").read_bytes())!=eq["trainingReceipt"] or digest(checked(old/"checkpoint-16/adapter_model.safetensors").read_bytes())!=eq["adapter"] or eq["sixStateSHA"]!=z["sixStateSHA"] or len(eq["sixStateSHA"])!=6 or any(digest(checked(old/"checkpoint-16"/n).read_bytes())!=h for n,h in z["sixStateSHA"].items()) or digest(checked(GDN_COURSE_PACK).read_bytes())!=eq["pack"] or eq["pack"]!=GDN_COURSE_PACK_SHA or not role_verified(self,"bookcourseexplicit"):raise Denied("VERSION")
                for k,step,hashes in (("GFACT16",16,v["epoch1CheckpointSHA"]),("GFACT32",32,v["checkpointSHA256"])):
                    point=q["explicit"][k];cp=tr/("checkpoint-"+str(step))
                    if point["step"]!=step or point["adapter"]!=hashes["adapter_model.safetensors"] or point["sixStateSHA"]!=hashes or len(hashes)!=6 or any(digest(checked(cp/n).read_bytes())!=h for n,h in hashes.items()) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=step:raise Denied("VERSION")
                if digest(checked(BOOK_DIR/"development.json").read_bytes())!=q["publicSource"] or {k:digest(p.read_bytes())for k,p in pr.items()}!=q["priorPublicTraces"] or sorted({r["id"]for p in pr.values()for r in map(json.loads,p.read_text("utf8").splitlines())if r["id"][0]in("D","C","U")})!=q["excludedPreviousIDs"] or q["arms"]!=["G0","GEQUAL16","GFACT16","GFACT32"] or q["requests"]!=32 or q["minimumCoreRequests"]!=16 or q["outputCap"]!=128 or q["stopBeforeWholeRowReserve"]!=300 or len(q["rows"])!=8 or len(q["pairs"])!=2:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("bookcoursememfteval","bookcoursememfteval2"):
                import win32api
                retry=role=="bookcoursememfteval2";f=checked(BOOK_DIR/(GDN_COURSE_MEMFT_EVAL2_FILE if retry else GDN_COURSE_MEMFT_EVAL_FILE));q=json.loads(f.read_bytes())
                if retry:
                    orig=checked(BOOK_DIR/GDN_COURSE_MEMFT_EVAL_FILE);p=json.loads(orig.read_bytes());z=q["priorFailed"];folder=STAGES["bookcoursememfteval"][1]
                    aid=self.m.get("ml02Attempts",{}).get(run_key("bookcoursememfteval"));a=self.data.get("attempts",aid)if aid else {};task=self.data.get("tasks",a["taskId"])if a else {};rel=self.data.get("releases",a["releaseId"])if a.get("releaseId")else {}
                    if digest(orig.read_bytes())!=GDN_COURSE_MEMFT_EVAL or q["previousFailedSpec"]!=GDN_COURSE_MEMFT_EVAL or any(q[k]!=p[k]for k in set(p)-{"maximumSeconds","previousActualSeconds"}) or aid!=z["attempt"] or a.get("taskId")!=z["task"] or a.get("releaseId")!=z["release"] or task.get("operation")!=z["operation"] or a.get("phase")!="failed" or a.get("reasonCode")!="SAVE_FAILED" or a.get("lastSupervisorPhase")!="dedicated_python_exit_1" or task.get("observedStep")!=0 or task.get("durableStep")!=0 or not(a.get("endedAt")and rel.get("process")and rel.get("locks")and rel.get("gpu")=="released"and rel.get("deviceEvidence",{}).get("verified")and not rel.get("pendingReasons")) or rel["deviceEvidence"].get("peakObservedOwnDedicatedBytes")!=0 or z["requestsConsumed"]!=0 or set(x.name for x in checked(folder).iterdir())!={"build-status.txt"} or digest(checked(folder/"build-status.txt").read_bytes())!=z["logSHA"] or "ML02 public evaluation started"in checked(folder/"build-status.txt").read_text(errors="replace"):raise Denied("VERSION")
                    for table,key in (("attempts",aid),("tasks",z["task"]),("releases",z["release"]),("operations",z["operation"])):
                        body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not body or digest(body[0].encode())!=z["historical"][table]:raise Denied("VERSION")
                    events=list(self.data.db.execute("SELECT body FROM events WHERE json_extract(body,'$.taskId')=? ORDER BY id LIMIT ?",(z["task"],z["eventCount"])))
                    if len(events)!=z["eventCount"] or digest(b"".join(x[0].encode()for x in events))!=z["historical"]["events"]:raise Denied("VERSION")
                old=STAGES["booktraincourse"][1];proof=checked(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json");z=json.loads(proof.read_bytes());eq=q["equal16"]
                tr=STAGES["bookcoursememft"][1];receipt=checked(tr/"build-receipt.json");v=json.loads(receipt.read_bytes());pr={k:checked(STAGES[k][1]/"public-observations.jsonl")for k in ("bookcourseeval","bookfitpublic")}
                if digest(f.read_bytes())!=(GDN_COURSE_MEMFT_EVAL2 if retry else GDN_COURSE_MEMFT_EVAL) or q["maximumSeconds"]!=(GDN_COURSE_MEMFT_EVAL2_LIMIT if retry else GDN_COURSE_MEMFT_EVAL_LIMIT) or q["courseSpec"]!=GDN_COURSE or q["courseMemftSpec"]!=GDN_COURSE_MEMFT or digest(receipt.read_bytes())!=q["courseMemftReceipt"] or v["memftCourseSpec"]!=GDN_COURSE_MEMFT or v["effectiveSteps"]!=32 or v["completedEpochs"]!=2 or v["adapterTrainableTensors"]!=260 or v["courseDataset"]!=json.loads(checked(BOOK_DIR/GDN_COURSE_FILE).read_bytes())["trainingSHA"] or digest(proof.read_bytes())!=eq["artifactProof"] or eq["artifactProof"]!=GDN_COURSE_PROOF or z["originalControllerVerified"] or z["historicalPhase"]!="failed" or z["historicalReason"]!="SAVE_FAILED" or z["originalReceiptSHA"]!=eq["trainingReceipt"] or digest(checked(old/"build-receipt.json").read_bytes())!=eq["trainingReceipt"] or digest(checked(old/"checkpoint-16/adapter_model.safetensors").read_bytes())!=eq["adapter"] or eq["sixStateSHA"]!=z["sixStateSHA"] or len(eq["sixStateSHA"])!=6 or any(digest(checked(old/"checkpoint-16"/n).read_bytes())!=h for n,h in z["sixStateSHA"].items()) or digest(checked(GDN_COURSE_PACK).read_bytes())!=eq["pack"] or eq["pack"]!=GDN_COURSE_PACK_SHA or not role_verified(self,"bookcoursememft"):raise Denied("VERSION")
                for k,step,hashes in (("GMEMFT16",16,v["epoch1CheckpointSHA"]),("GMEMFT32",32,v["checkpointSHA256"])):
                    point=q["dynamic"][k];cp=tr/("checkpoint-"+str(step))
                    if point["step"]!=step or point["adapter"]!=hashes["adapter_model.safetensors"] or point["sixStateSHA"]!=hashes or len(hashes)!=6 or any(digest(checked(cp/n).read_bytes())!=h for n,h in hashes.items()) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=step:raise Denied("VERSION")
                if digest(checked(BOOK_DIR/"development.json").read_bytes())!=q["publicSource"] or {k:digest(p.read_bytes())for k,p in pr.items()}!=q["priorPublicTraces"] or sorted({r["id"]for p in pr.values()for r in map(json.loads,p.read_text("utf8").splitlines())if r["id"][0]in("D","C","U")})!=q["excludedPreviousIDs"] or q["arms"]!=["G0","GEQUAL16","GMEMFT16","GMEMFT32"] or q["requests"]!=32 or q["minimumCoreRequests"]!=16 or q["outputCap"]!=128 or q["stopBeforeWholeRowReserve"]!=300 or len(q["rows"])!=8 or len(q["pairs"])!=2:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookfitpublic":
                import win32api
                f=checked(BOOK_DIR/GDN_FIT_PUBLIC_FILE);q=json.loads(f.read_bytes());prior=checked(STAGES["bookcourseeval"][1]/"public-observations.jsonl")
                if digest(f.read_bytes())!=GDN_FIT_PUBLIC or q["maximumSeconds"]!=GDN_FIT_PUBLIC_LIMIT or q["previousFocusEvalSpec"]!=GDN_FIT_FOCUS_EVAL3 or q["previousMemftEvalSpec"]!=GDN_FIT_MEMFT_EVAL or digest(checked(BOOK_DIR/"development.json").read_bytes())!=q["publicSource"] or digest(prior.read_bytes())!=q["excludedPreviousPublicTrace"] or q["excludedPreviousIDs"]!=sorted({r["id"]for r in map(json.loads,prior.read_text("utf8").splitlines())if r["id"].startswith("D")}) or q["requests"]!=12 or q["outputCap"]!=128 or q["arms"]!=["G0","GFOCUS","GMEMFT"] or len(q["rows"])!=4:raise Denied("VERSION")
                for key,tr,ev,identity in (("focus","bookfitfocus","bookfitfocuseval3",GDN_FIT_FOCUS),("memft","bookfitmemft","bookfitmemfteval",GDN_FIT_MEMFT)):
                    v=q[key];rr=checked(STAGES[ev][1]/"build-receipt.json");old=json.loads(rr.read_bytes())
                    if v["trainSpec"]!=identity or not role_verified(self,tr) or not role_verified(self,ev) or digest(rr.read_bytes())!=v["evalReceipt"] or digest(checked(STAGES[ev][1]/"matched16-f32.gguf").read_bytes())!=v["packedAdapter"] or v["packedAdapter"]!=old["packedAdapterSHA"] or digest(checked(STAGES[tr][1]/"build-receipt.json").read_bytes())!=v["trainingReceipt"] or digest(checked(STAGES[tr][1]/"checkpoint-16/adapter_model.safetensors").read_bytes())!=v["adapter"] or v["adapter"]!=old["adapterSHA"]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookfitmemfteval":
                import win32api
                f=checked(BOOK_DIR/GDN_FIT_MEMFT_EVAL_FILE);q=json.loads(f.read_bytes());tr=STAGES["bookfitmemft"][1];cp=tr/"checkpoint-16";ev=STAGES["bookfitfocuseval3"][1]
                if digest(f.read_bytes())!=GDN_FIT_MEMFT_EVAL or q["maximumSeconds"]!=GDN_FIT_MEMFT_EVAL_LIMIT or q["memftOTSpec"]!=GDN_FIT_MEMFT or q["fitSpec"]!=GDN_FIT or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["sourceData"] or digest(checked(tr/"build-receipt.json").read_bytes())!=q["trainingReceipt"] or digest(checked(cp/"adapter_model.safetensors").read_bytes())!=q["adapter"] or len(q["sixStateSHA"])!=6 or any(digest(checked(cp/n).read_bytes())!=h for n,h in q["sixStateSHA"].items()) or q["rows"]!=json.loads(checked(BOOK_DIR/GDN_FIT_EVAL_FILE).read_bytes())["rows"] or q["requests"]!=8 or q["outputCap"]!=128 or q["arms"]!=["G0","GMEMFT"] or q["previousFocusEvalSpec"]!=GDN_FIT_FOCUS_EVAL3 or digest(checked(ev/"build-receipt.json").read_bytes())!=q["previousFocusEvalReceipt"] or digest(checked(ev/"public-observations.jsonl").read_bytes())!=q["previousFocusObservations"] or not role_verified(self,"bookfitmemft"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3"):
                import win32api
                again=role=="bookfitfocuseval2";after_interrupt=role=="bookfitfocuseval3"
                f=checked(BOOK_DIR/(GDN_FIT_FOCUS_EVAL3_FILE if after_interrupt else GDN_FIT_FOCUS_EVAL2_FILE if again else GDN_FIT_FOCUS_EVAL_FILE));q=json.loads(f.read_bytes());tr=STAGES["bookfitfocus"][1];cp=tr/"checkpoint-16"
                if after_interrupt:
                    orig=checked(BOOK_DIR/GDN_FIT_FOCUS_EVAL2_FILE);older=json.loads(orig.read_bytes());z=q["priorInterrupted"];old=STAGES["bookfitfocuseval2"][1]
                    aid=self.m.get("ml02Attempts",{}).get(run_key("bookfitfocuseval2"));a=self.data.get("attempts",aid) if aid else {};t=self.data.get("tasks",a["taskId"]) if a else {};r=self.data.get("releases",a["releaseId"]) if a.get("releaseId")else {}
                    if digest(orig.read_bytes())!=GDN_FIT_FOCUS_EVAL2 or q["previousInterruptedSpec"]!=GDN_FIT_FOCUS_EVAL2 or any(q[k]!=older[k]for k in set(older)-{"maximumSeconds","previousActualSeconds"}) or aid!=z["attempt"] or a.get("taskId")!=z["task"] or a.get("releaseId")!=z["release"] or t.get("operation")!=z["operation"] or a.get("phase")!="failed" or a.get("reasonCode")!="INTERRUPTED" or a.get("lastSupervisorPhase") is not None or t.get("observedStep")!=0 or t.get("durableStep")!=0 or not(a.get("endedAt") and r.get("process")and r.get("locks")and r.get("gpu")=="unused"and not r.get("pendingReasons")) or "deviceEvidence"in r or z.get("historicalExecutionUnknown") is not True or z.get("normalHistoricalReleaseUnproven")is not True or set(x.name for x in checked(old).iterdir())!={"build-status.txt"} or checked(old/"build-status.txt").stat().st_size!=0 or digest(checked(old/"build-status.txt").read_bytes())!=z["logSHA"]:raise Denied("VERSION")
                    for table,key in (("attempts",aid),("tasks",z["task"]),("releases",z["release"]),("operations",z["operation"])):
                        body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not body or digest(body[0].encode())!=z["historical"][table]:raise Denied("VERSION")
                    event_rows=list(self.data.db.execute("SELECT body FROM events WHERE json_extract(body,'$.taskId')=? ORDER BY id LIMIT ?",(z["task"],z["eventCount"])))
                    if len(event_rows)!=z["eventCount"] or digest(b"".join(x[0].encode()for x in event_rows))!=z["historical"]["events"]:raise Denied("VERSION")
                if again:
                    orig=checked(BOOK_DIR/GDN_FIT_FOCUS_EVAL_FILE);older=json.loads(orig.read_bytes());z=q["priorFailed"];old=STAGES["bookfitfocuseval"][1]
                    aid=self.m.get("ml02Attempts",{}).get(run_key("bookfitfocuseval"));a=self.data.get("attempts",aid) if aid else {};t=self.data.get("tasks",a["taskId"]) if a else {};r=self.data.get("releases",a["releaseId"]) if a.get("releaseId")else {}
                    if digest(orig.read_bytes())!=GDN_FIT_FOCUS_EVAL or q["previousFailedSpec"]!=GDN_FIT_FOCUS_EVAL or any(q[k]!=older[k]for k in set(older)-{"maximumSeconds","previousActualSeconds"}) or aid!=z["attempt"] or a.get("taskId")!=z["task"] or a.get("releaseId")!=z["release"] or t.get("operation")!=z["operation"] or a.get("phase")!="failed" or a.get("reasonCode")!="UNAVAILABLE" or a.get("lastSupervisorPhase")!="verify_frozen_CPU_no_GPU" or t.get("observedStep")!=0 or t.get("durableStep")!=0 or not(a.get("endedAt") and r.get("process") and r.get("locks") and r.get("gpu")=="released" and r.get("deviceEvidence",{}).get("verified") and not r.get("pendingReasons")) or r["deviceEvidence"].get("peakObservedOwnDedicatedBytes")!=0 or set(x.name for x in checked(old).iterdir())!={"build-status.txt"} or digest(checked(old/"build-status.txt").read_bytes())!=z["logSHA"]:raise Denied("VERSION")
                    for table,key in (("attempts",aid),("tasks",z["task"]),("releases",z["release"]),("operations",z["operation"])):
                        body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not body or digest(body[0].encode())!=z["historical"][table]:raise Denied("VERSION")
                    # Prior operation has 42 sealed task events; current ordinary control/window events may append afterward.
                    event_rows=list(self.data.db.execute("SELECT body FROM events WHERE json_extract(body,'$.taskId')=? ORDER BY id LIMIT 42",(z["task"],)))
                    if len(event_rows)!=42 or digest(b"".join(x[0].encode()for x in event_rows))!=z["historical"]["events"]:raise Denied("VERSION")
                if digest(f.read_bytes())!=(GDN_FIT_FOCUS_EVAL3 if after_interrupt else GDN_FIT_FOCUS_EVAL2 if again else GDN_FIT_FOCUS_EVAL) or q["maximumSeconds"]!=(GDN_FIT_FOCUS_EVAL3_LIMIT if after_interrupt else GDN_FIT_FOCUS_EVAL2_LIMIT if again else GDN_FIT_FOCUS_EVAL_LIMIT) or q["fitFocusSpec"]!=GDN_FIT_FOCUS or q["fitSpec"]!=GDN_FIT or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["sourceData"] or digest(checked(tr/"build-receipt.json").read_bytes())!=q["trainingReceipt"] or digest(checked(cp/"adapter_model.safetensors").read_bytes())!=q["adapter"] or len(q["sixStateSHA"])!=6 or any(digest(checked(cp/n).read_bytes())!=h for n,h in q["sixStateSHA"].items()) or q["rows"]!=json.loads(checked(BOOK_DIR/GDN_FIT_EVAL_FILE).read_bytes())["rows"] or q["requests"]!=8 or q["outputCap"]!=128 or q["arms"]!=["G0","GFOCUS"] or not role_verified(self,"bookfitfocus"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross"):
                import win32api
                try:q,_,_,_=contrast_cross_course()if role=="bookcontrast139cross"else contrast_competition_course(role=="bookcontrast139semantic")if role in ("bookcontrast139competition","bookcontrast139semantic")else contrast_sixth_course();shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast80tail","bookcontrast139fifth","bookcontrast64eval","bookcontrast139fourth","bookcontrast48eval","bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139train","bookcontrast139eval","bookcontrastg0","bookcoursebid139","v2shared14")):raise Denied("VERSION")
                if role in ("bookcontrast139competition","bookcontrast139semantic") and (not role_verified(self,"bookcontrastpairtail") or not role_verified(self,"bookcontrast139sixth") or role_verified(self,"bookcontrastpairprob") or role_verified(self,"bookcontrast96eval","bookcontrastcrosseval")):raise Denied("VERSION")
                if role=="bookcontrast139semantic" and not all(role_verified(self,r)for r in ("bookcontrast139competition","bookcontrastcomp88eval")):raise Denied("VERSION")
                if role=="bookcontrast139cross":
                    z=json.loads(checked(CONTRAST_DIR/CONTRAST_TEACHER2_FAILURE_FILE).read_bytes());d=q["priorTeacherAttempt"];historic=self.data.get("attempts",d);htask=self.data.get("tasks",q["priorTeacherTask"]);rel=self.data.get("releases",q["priorTeacherRelease"]);slot=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                    if not(historic and htask and rel and slot and slot[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrastteacher2"))==d and historic["phase"]==htask["phase"]=="failed" and historic["reasonCode"]==htask["reasonCode"]=="UNAVAILABLE" and historic["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and historic["taskId"]==htask["taskId"]==rel["taskId"]==q["priorTeacherTask"] and historic["releaseId"]==q["priorTeacherRelease"] and rel["process"] and rel["locks"] and rel["gpu"]=="released" and rel["deviceEvidence"]["peakObservedOwnDedicatedBytes"]==0 and not rel["pendingReasons"]):raise Denied("VERSION")
                    for table,key in (("attempts",d),("tasks",q["priorTeacherTask"]),("releases",q["priorTeacherRelease"])):
                        raw=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not raw or digest(raw[0].encode())!=z["historicalLedger"][table]:raise Denied("VERSION")
                d=q["priorAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["priorTask"]);release=self.data.get("releases",q["priorRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139fifth"))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["priorRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["priorTask"] and task["artifactSHA256"]==q["priorReceipt"] and round(old["endedAt"]-old["at"],3)==q["priorElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast139fifth":
                import win32api
                try:q,_,_,_=contrast_fifth_course();shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast64eval","bookcontrast139fourth","bookcontrast48eval","bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139train","bookcontrast139eval","bookcontrastg0","bookcoursebid139","v2shared14")):raise Denied("VERSION")
                d=q["priorAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["priorTask"]);release=self.data.get("releases",q["priorRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139fourth"))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["priorRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["priorTask"] and task["artifactSHA256"]==q["priorReceipt"] and round(old["endedAt"]-old["at"],3)==q["priorElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast139fourth":
                import win32api
                try:q,_,_,_=contrast_fourth_course();shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast48eval","bookcontrast139last","bookcontrast139mid","bookcontrast139third","bookcontrast139train","bookcontrast139eval","bookcontrastg0","bookcoursebid139","v2shared14")):raise Denied("VERSION")
                d=q["priorAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["priorTask"]);release=self.data.get("releases",q["priorRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139last"))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["priorRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["priorTask"] and task["artifactSHA256"]==q["priorReceipt"] and round(old["endedAt"]-old["at"],3)==q["priorElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast139last":
                import win32api
                try:q,_,_,_=contrast_last_course();shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139mid","bookcontrast139third","bookcontrast139train","bookcontrast139eval","bookcontrastg0","bookcoursebid139","v2shared14")):raise Denied("VERSION")
                d=q["priorAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["priorTask"]);release=self.data.get("releases",q["priorRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139mid"))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["priorRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["priorTask"] and task["artifactSHA256"]==q["priorReceipt"] and round(old["endedAt"]-old["at"],3)==q["priorElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                # Exact final four-step continuation only: same 139/34 SSD route actually peaked at 14.07GiB RSS and 14.46GiB private commit. 17GiB retains the 2GiB runtime stop reserve plus 0.54GiB conservative margin; no other gate is changed.
                memory=win32api.GlobalMemoryStatusEx()
                if min(memory["AvailPhys"],memory["AvailPageFile"])<17408*1024**2:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast139mid":
                import win32api
                try:q,_,_,_=contrast_mid_course();shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139third","bookcontrast139train","bookcontrast139eval","bookcontrastg0","bookcoursebid139","v2shared14")):raise Denied("VERSION")
                d=q["priorAttempt"];old=self.data.get("attempts",d);task=self.data.get("tasks",q["priorTask"]);release=self.data.get("releases",q["priorRelease"]);body=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                if not(old and task and release and body and body[0]is None and self.m.get("ml02Attempts",{}).get(run_key("bookcontrast139third"))==d and old["phase"]==task["phase"]=="completed" and old["releaseId"]==q["priorRelease"] and old["taskId"]==task["taskId"]==release["taskId"]==q["priorTask"] and task["artifactSHA256"]==q["priorReceipt"] and round(old["endedAt"]-old["at"],3)==q["priorElapsed"] and release["process"] and release["locks"] and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast139third":
                import win32api
                try:contrast_third_course();shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139train","bookcontrast139eval","bookcontrastg0","bookcoursebid139","v2shared14")):raise Denied("VERSION")
                for prior,file,pin,why,ascii_only in (("bookcontrast139continue",CONTRAST_SECOND_PROOF_FILE,CONTRAST_SECOND_PROOF,"SAVE_FAILED",True),("bookcontrast32eval",CONTRAST_EVAL2_PROOF_FILE,CONTRAST_EVAL2_PROOF,"UNAVAILABLE",False)):
                    f=checked(CONTRAST_DIR/file);z=json.loads(f.read_bytes());d=z["dispatch"];old=self.data.get("attempts",d);task=self.data.get("tasks",z["task"]);release=self.data.get("releases",z["release"]);body=self.data.db.execute("SELECT body,slot FROM attempts WHERE id=?",(d,)).fetchone()
                    canon=lambda x:digest(json.dumps(x,sort_keys=True,ensure_ascii=ascii_only,separators=(",",":")).encode())
                    if digest(f.read_bytes())!=pin or not(old and task and release and body and self.m.get("ml02Attempts",{}).get(run_key(prior))==d and old["taskId"]==task["taskId"]==release["taskId"]==z["task"] and old["releaseId"]==z["release"] and old["phase"]==task["phase"]=="failed" and old["reasonCode"]==task["reasonCode"]==why and body[1] is None and digest(body[0].encode())==z["attemptBodySHA"] and canon(task)==z["taskSHA"] and canon(release)==z["releaseSHA"] and release["process"]and release["locks"]and release["gpu"]=="released" and release["processEvidence"]["activeProcesses"]==0 and not release["pendingReasons"] and (why!="UNAVAILABLE" or old.get("resourceReason")=="GPU_ENGINE_UNOBSERVED")):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast139continue":
                import win32api
                try:contrast_second_course();shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrast139train","bookcontrast139eval","bookcontrastg0","bookcoursebid139","v2shared14")):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcontrast139train":
                import win32api
                try:contrast_exec,_,_,_=contrast_first_course();shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not all(role_verified(self,r)for r in ("bookcontrastg0","bookseen139diag","bookcoursebid139","bookcoursebidirectional","v2shared14")):raise Denied("VERSION")
                prior=self.data.get("attempts",self.m.get("ml02Attempts",{}).get(run_key("bookcontrastg0")));release=self.data.get("releases",prior["releaseId"]) if prior else None
                if not(prior and release and prior["dispatch"]==contrast_exec["actualG0Attempt"] and prior["releaseId"]==contrast_exec["actualG0Release"] and release["process"] and release["locks"] and release["gpu"]=="released" and round(prior["endedAt"]-prior["at"],3)==contrast_exec["actualG0Seconds"]):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcoursebid139":
                try:shared139_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not role_verified(self,"bookcoursebidirectional") or not role_verified(self,"v2shared14"):raise Denied("VERSION")
            if role=="bookcoursebidirectional":
                try:bidirectional_course()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not role_verified(self,"bookcourseexpliciteval"):raise Denied("VERSION")
            if role=="bookcourseexplicit":
                from workers.ml02_tech import explicit_fact_rows
                f=checked(BOOK_DIR/GDN_EXPLICIT_COURSE_FILE);q=json.loads(f.read_bytes());old=checked(BOOK_DIR/GDN_COURSE_FILE);ori=json.loads(old.read_bytes());src=checked(GDN_COURSE_DIR/"training.json");var=checked(GDN_EXPLICIT_COURSE_DIR/"training.json");ev=checked(STAGES["bookcoursememfteval2"][1]/"build-receipt.json")
                proof=checked(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json");z=json.loads(proof.read_bytes());receipt=checked(STAGES["booktraincourse"][1]/"build-receipt.json")
                if digest(f.read_bytes())!=GDN_EXPLICIT_COURSE or q["maximumSeconds"]!=GDN_EXPLICIT_COURSE_LIMIT or digest(old.read_bytes())!=GDN_COURSE or q["courseSpec"]!=GDN_COURSE or digest(src.read_bytes())!=ori["trainingSHA"] or q["originalTrainingSHA"]!=ori["trainingSHA"] or q["courseStatic"]!=ori["staticValidation"] or q["originalInputOverlapProof"]!=ori["staticValidation"] or digest(checked(GDN_COURSE_DIR/"原生课程静态核验.json").read_bytes())!=q["originalInputOverlapProof"] or q["exactOverlap"] or q["nearOverlap"] or digest(var.read_bytes())!=q["trainingSHA"] or q["trainingSHA"]!=q["sourceData"] or digest(proof.read_bytes())!=q["oldCourseArtifactProof"] or q["oldCourseArtifactProof"]!=GDN_COURSE_PROOF or z["originalControllerVerified"] or z["originalReceiptSHA"]!=q["oldCourseReceipt"] or digest(receipt.read_bytes())!=q["oldCourseReceipt"] or q["previousCourseMemftSpec"]!=GDN_COURSE_MEMFT or q["previousEvalSpec"]!=GDN_COURSE_MEMFT_EVAL2 or digest(ev.read_bytes())!=q["previousEvalReceipt"] or json.loads(ev.read_bytes())["observationsSHA"]!=q["previousEvalObservations"] or q["dataIndexOrders"][0]!=ori["dataIndexOrder"] or [q[k]for k in ("seed","rank","alpha","learningRate","accum","adapterMatrices","numParams","zeroDelta","plannedSteps","minimumDurableSteps","uniqueRows","plannedConsumptions","plannedEpochs","method","noCPT","noExtraForward","blind","requests","saveEvery","modifiedVisibleAnswers","unmodifiedVisibleAnswers","originalNativeInputsIdentical","sourceAndFactUnchanged","controlsUnchanged")]!=[42,16,16,2e-4,4,260,14254080,True,32,16,64,128,2,"native ordinary equal-weight completion-only CE",True,True,0,0,4,28,36,64,28,8] or not role_verified(self,"bookcoursememfteval2"):raise Denied("VERSION")
                try:explicit_fact_rows(json.loads(src.read_bytes()),json.loads(var.read_bytes()),q["modifiedIDs"])
                except (ValueError,KeyError,TypeError):raise Denied("VERSION")
                if q["estimatedFullSeconds"]>=q["workerActivityPlanningCeil"] or q["workerActivityPlanningCeil"]>=1800 or q["saveAndReadbackAllowance"]!=120 or not q["allowStep16Stop"]:raise Denied("VERSION")
            if role=="bookcoursememft":
                f=checked(BOOK_DIR/GDN_COURSE_MEMFT_FILE);q=json.loads(f.read_bytes());old=checked(BOOK_DIR/GDN_COURSE_FILE);ori=json.loads(old.read_bytes());ev=STAGES["bookfitpublic"][1]
                tr=STAGES["booktraincourse"][1];proof=checked(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json");z=json.loads(proof.read_bytes());receipt=checked(tr/"build-receipt.json")
                if digest(f.read_bytes())!=GDN_COURSE_MEMFT or q["maximumSeconds"]!=GDN_COURSE_MEMFT_LIMIT or digest(old.read_bytes())!=GDN_COURSE or q["courseSpec"]!=GDN_COURSE or q["courseStatic"]!=ori["staticValidation"] or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["sourceData"] or q["sourceData"]!=ori["trainingSHA"] or q["nativeOrders"][0]!=ori["nativeOrder"] or q["originalCourseReceipt"]!=digest(receipt.read_bytes()) or digest(proof.read_bytes())!=q["originalCourseArtifactProof"] or q["originalCourseArtifactProof"]!=GDN_COURSE_PROOF or z["historicalPhase"]!="failed" or z["historicalReason"]!="SAVE_FAILED" or z["originalControllerVerified"] or z["originalReceiptSHA"]!=q["originalCourseReceipt"] or len(z["sixStateSHA"])!=6 or any(digest(checked(tr/"checkpoint-16"/n).read_bytes())!=h for n,h in z["sixStateSHA"].items()) or q["previousMemFTSpec"]!=GDN_FIT_MEMFT or q["previousPublicSpec"]!=GDN_FIT_PUBLIC or digest(checked(ev/"build-receipt.json").read_bytes())!=q["previousPublicReceipt"] or digest(checked(ev/"public-observations.jsonl").read_bytes())!=q["previousPublicObservations"] or [q[k]for k in ("seed","rank","alpha","lr","accum","positions","zeroDelta","plannedSteps","minimumDurableSteps","uniqueRows","plannedConsumptions","plannedEpochs","method","threshold","positionWeight","maskDetached","noExtraForward","blind","requests","saveEvery")]!=[42,16,16,2e-4,4,130,True,32,16,64,128,2,"only_threshold",.5,False,True,True,0,0,4] or not role_verified(self,"bookfitpublic"):raise Denied("VERSION")
                if q["estimatedFullSeconds"]>=q["workerActivityPlanningCeil"] or q["workerActivityPlanningCeil"]>=1800 or q["saveAndReadbackAllowance"]!=120 or not q["allowStep16Stop"]:raise Denied("VERSION")
            if role=="bookfitmemft":
                f=checked(BOOK_DIR/GDN_FIT_MEMFT_FILE);q=json.loads(f.read_bytes());old=checked(BOOK_DIR/GDN_FIT_FILE);ori=json.loads(old.read_bytes());ev=STAGES["bookfitfocuseval3"][1]
                if digest(f.read_bytes())!=GDN_FIT_MEMFT or q["maximumSeconds"]!=GDN_FIT_MEMFT_LIMIT or digest(old.read_bytes())!=GDN_FIT or q["fitSpec"]!=GDN_FIT or q["fitStatic"]!=GDN_FIT_STATIC or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["sourceData"] or q["sourceData"]!=ori["trainingSHA"] or q["rowOrder"]!=ori["nativeOrder"] or digest(checked(STAGES["bookfit"][1]/"build-receipt.json").read_bytes())!=q["fitReceipt"] or digest(checked(STAGES["bookfitfocus"][1]/"build-receipt.json").read_bytes())!=q["focusReceipt"] or q["focusSpec"]!=GDN_FIT_FOCUS or q["focusEvalSpec"]!=GDN_FIT_FOCUS_EVAL3 or digest(checked(ev/"build-receipt.json").read_bytes())!=q["focusEvalReceipt"] or digest(checked(ev/"public-observations.jsonl").read_bytes())!=q["focusEvalObservations"] or [q[x]for x in ("seed","steps","accum","lr","rank","alpha","positions","consumptions","uniqueRows","repeats","zeroDelta","blind","requests","totalTargetsPerAccumulation","method","threshold","positionWeight","maskDetached","noExtraForward")]!=[42,16,4,2e-4,16,16,130,64,4,16,True,0,0,40,"only_threshold",.5,False,True,True] or not all(role_verified(self,r)for r in ("bookfit","bookfitfocus","bookfitfocuseval3")):raise Denied("VERSION")
            if role=="bookfitfocus":
                f=checked(BOOK_DIR/GDN_FIT_FOCUS_FILE);q=json.loads(f.read_bytes());old=checked(BOOK_DIR/GDN_FIT_FILE);ori=json.loads(old.read_bytes());native=STAGES["bookfitnative"][1];cpu=STAGES["bookfitcpuprob"][1]
                if digest(f.read_bytes())!=GDN_FIT_FOCUS or q["maximumSeconds"]!=GDN_FIT_FOCUS_LIMIT or digest(old.read_bytes())!=GDN_FIT or q["fitSpec"]!=GDN_FIT or q["fitStatic"]!=GDN_FIT_STATIC or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["sourceData"] or q["sourceData"]!=ori["trainingSHA"] or q["rowOrder"]!=ori["nativeOrder"] or digest(checked(BOOK_DIR/"独立方共享规则.json").read_bytes())!=q["sharedMapSHA"] or digest(checked(STAGES["bookfit"][1]/"build-receipt.json").read_bytes())!=q["trainReceipt"] or digest(checked(native/"build-receipt.json").read_bytes())!=q["nativeReceipt"] or digest(checked(cpu/"build-receipt.json").read_bytes())!=q["cpuReceipt"] or q["totalTargetsPerAccumulation"]!=40 or [q[x]for x in ("seed","steps","accum","lr","rank","alpha","positions","consumptions","uniqueRows","repeats","zeroDelta","blind","requests")]!=[42,16,4,2e-4,16,16,130,64,4,16,True,0,0] or not all(role_verified(self,r)for r in ("bookfit","bookfitnative","bookfitcpuprob")):raise Denied("VERSION")
            if role=="bookfitcpuprob":
                import win32api
                f=checked(BOOK_DIR/GDN_FIT_CPU_FILE);q=json.loads(f.read_bytes());native=STAGES["bookfitnative"][1];tr=STAGES["bookfit"][1];cpu=STAGES["bookfiteval"][1]
                if digest(f.read_bytes())!=GDN_FIT_CPU or q["maximumSeconds"]!=GDN_FIT_CPU_LIMIT or q["nativeSpec"]!=GDN_FIT_NATIVE or digest(checked(native/"build-receipt.json").read_bytes())!=q["nativeReceipt"] or digest(checked(native/"native-source-competition.jsonl").read_bytes())!=q["nativeTrace"] or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["trainingSHA"] or digest(checked(tr/"build-receipt.json").read_bytes())!=q["trainReceipt"] or digest(checked(tr/"checkpoint-16/adapter_model.safetensors").read_bytes())!=q["adapter"] or digest(checked(GDN_FIT_PACK).read_bytes())!=GDN_FIT_PACK_SHA or digest(checked(cpu/"build-receipt.json").read_bytes())!=q["fitEvalReceipt"] or digest(checked(cpu/"public-observations.jsonl").read_bytes())!=q["fitEvalRaw"] or q["paths"]!=8 or not all(role_verified(self,r)for r in ("bookfit","bookfiteval","bookfitnative")):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookfitnative":
                f=checked(BOOK_DIR/GDN_FIT_NATIVE_FILE);q=json.loads(f.read_bytes());tr=STAGES["bookfit"][1];cpu=STAGES["bookfiteval"][1]
                if digest(f.read_bytes())!=GDN_FIT_NATIVE or q["maximumSeconds"]!=GDN_FIT_NATIVE_LIMIT or q["fitSpec"]!=GDN_FIT or q["fitEvalSpec"]!=GDN_FIT_EVAL or q["fitStatic"]!=GDN_FIT_STATIC or digest(checked(GDN_COURSE_DIR/"首个四册来源组刻意拟合_原生静态核验.json").read_bytes())!=GDN_FIT_STATIC or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["trainingSHA"] or digest(checked(tr/"build-receipt.json").read_bytes())!=q["trainReceipt"] or digest(checked(tr/"checkpoint-16/adapter_model.safetensors").read_bytes())!=q["adapter"] or digest(checked(cpu/"build-receipt.json").read_bytes())!=q["fitEvalReceipt"] or digest(checked(cpu/"public-observations.jsonl").read_bytes())!=q["fitEvalRaw"] or q["paths"]!=9 or not(role_verified(self,"bookfit")and role_verified(self,"bookfiteval")):raise Denied("VERSION")
            if role=="bookcontrastg80native":
                try:q,_,_,_=contrast_g80_native_identity()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if not(role_verified(self,"bookcontrast139fifth")and role_verified(self,"bookcontrastpairtail")) or role_verified(self,"bookcontrastpairprob"):raise Denied("VERSION")
                for old_role in ("bookcontrast139fifth","bookcontrastpairprob","bookcontrastpairtail"):
                    v=q["historicalLedger"][old_role];d=v["dispatch"];oa=self.data.get("attempts",d);ot=self.data.get("tasks",v["task"]);orr=self.data.get("releases",v["release"]);slot=self.data.db.execute("SELECT slot FROM attempts WHERE id=?",(d,)).fetchone()
                    if not(oa and ot and orr and slot and slot[0]is None and self.m.get("ml02Attempts",{}).get(run_key(old_role))==d and oa["taskId"]==ot["taskId"]==orr["taskId"]==v["task"] and oa["releaseId"]==v["release"] and oa["phase"]==ot["phase"]==v["phase"] and oa.get("reasonCode")==v["reason"] and orr["process"] and orr["locks"] and orr["gpu"]=="released" and orr["processEvidence"]["activeProcesses"]==0 and not orr["pendingReasons"]):raise Denied("VERSION")
                    for table,key in (("attempts",d),("tasks",v["task"]),("releases",v["release"])):
                        body=self.data.db.execute("SELECT body FROM "+table+" WHERE id=?",(key,)).fetchone()
                        if not body or digest(body[0].encode())!=v["ledger"][table]:raise Denied("VERSION")
            if role in ("booknativeprob","booknativeprob2"):
                again=role=="booknativeprob2";f=checked(BOOK_DIR/(GDN_NATIVE_PROB2_FILE if again else GDN_NATIVE_PROB_FILE));q=json.loads(f.read_bytes());tr=STAGES["booktrain130lr"][1];cpu=STAGES["booklrseen2"][1]
                if again:
                    old=checked(BOOK_DIR/GDN_NATIVE_PROB_FILE);b=json.loads(old.read_bytes());keys=set(b)-{"maximumSeconds","previousActualSeconds"}
                    aid=self.m.get("ml02Attempts",{}).get(run_key("booknativeprob"));a0=self.data.get("attempts",aid) if aid else {};t0=self.data.get("tasks",a0["taskId"]) if a0 else {};r0=self.data.get("releases",a0["releaseId"]) if a0.get("releaseId")else {}
                    p0=checked(STAGES["booknativeprob"][1]/"native-source-competition.jsonl");partial=p0.read_bytes()
                    if digest(old.read_bytes())!=GDN_NATIVE_PROB or q["sameOriginalSpec"]!=GDN_NATIVE_PROB or any(q[k]!=b[k]for k in keys) or aid!=q["priorAttempt"] or a0.get("phase")!="failed" or a0.get("reasonCode")!="SAVE_FAILED" or a0.get("lastSupervisorPhase")!="dedicated_python_exit_1" or t0.get("taskId")!=q["priorTask"] or a0.get("endedAt")!=q["priorEndedAt"] or r0.get("releaseId")!=q["priorRelease"] or not(r0.get("process") and r0.get("locks") and r0.get("gpu")=="released" and r0.get("deviceEvidence",{}).get("verified") and not r0.get("pendingReasons")) or digest(partial)!=q["priorPartialSHA"] or len(partial.splitlines())!=q["priorActualPaths"] or q["priorActualPaths"]!=1 or (STAGES["booknativeprob"][1]/"build-receipt.json").exists():raise Denied("VERSION")
                if digest(f.read_bytes())!=(GDN_NATIVE_PROB2 if again else GDN_NATIVE_PROB) or q["maximumSeconds"]!=(GDN_NATIVE_PROB2_LIMIT if again else GDN_NATIVE_PROB_LIMIT) or q["source130Spec"]!=GDN_LR_TRAIN or digest(checked(tr/"build-receipt.json").read_bytes())!=q["adapterReceipt"] or digest(checked(tr/"checkpoint-16/adapter_model.safetensors").read_bytes())!=q["adapter"] or digest(checked(cpu/"build-receipt.json").read_bytes())!=q["cpuReceipt"] or digest(checked(cpu/"source-competition.jsonl").read_bytes())!=q["cpuScores"] or digest(checked(BOOK_DIR/BOOK_SECOND_EVAL_FILE).read_bytes())!=q["originalCompetition"] or digest(checked(STAGES["bookcourseeval"][1]/"build-receipt.json").read_bytes())!=q["failedCourseEval"] or q["paths"]!=27 or not(role_verified(self,"booktrain130lr")and role_verified(self,"booklrseen2")):raise Denied("VERSION")
            if role=="bookfiteval":
                import win32api
                f=checked(BOOK_DIR/GDN_FIT_EVAL_FILE);q=json.loads(f.read_bytes());tr=STAGES["bookfit"][1]
                if digest(f.read_bytes())!=GDN_FIT_EVAL or q["maximumSeconds"]!=GDN_FIT_EVAL_LIMIT or q["fitSpec"]!=GDN_FIT or digest(checked(GDN_COURSE_DIR/"首个四册来源组刻意拟合_原生静态核验.json").read_bytes())!=GDN_FIT_STATIC or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["sourceData"] or digest(checked(tr/"build-receipt.json").read_bytes())!=q["trainingReceipt"] or digest(checked(tr/"checkpoint-16/adapter_model.safetensors").read_bytes())!=q["adapter"] or digest(checked(GDN_FIT_PACK).read_bytes())!=GDN_FIT_PACK_SHA or not role_verified(self,"bookfit"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcourseeval":
                import win32api
                f=checked(BOOK_DIR/GDN_COURSE_EVAL_FILE);q=json.loads(f.read_bytes());p=checked(GDN_COURSE_DIR/"16步原工件独立只读验收_保留SAVE_FAILED.json");z=json.loads(p.read_bytes());out0=STAGES["booktraincourse"][1]
                aid=self.m.get("ml02Attempts",{}).get(run_key("booktraincourse"))
                aa=self.data.get("attempts",aid) if aid else {};tt=self.data.get("tasks",aa["taskId"]) if aa else {};rr=self.data.get("releases",aa["releaseId"]) if aa.get("releaseId")else {}
                def rowhash(table,identity):
                    body=self.data.db.execute(f"SELECT body FROM {table} WHERE id=?",(identity,)).fetchone()
                    return digest(body[0].encode("utf8")if isinstance(body[0],str)else body[0]) if body else None
                if digest(f.read_bytes())!=GDN_COURSE_EVAL or q["maximumSeconds"]!=GDN_COURSE_EVAL_LIMIT or digest(p.read_bytes())!=GDN_COURSE_PROOF or q["artifactProof"]!=GDN_COURSE_PROOF or q["courseSpec"]!=GDN_COURSE or aid!=z["originalAttempt"] or aa.get("phase")!="failed" or aa.get("reasonCode")!="SAVE_FAILED" or tt.get("taskId")!=z["taskId"] or tt.get("revoked") or tt.get("checkpointRef") or rr.get("releaseId")!=z["releaseId"] or not(rr.get("process") and rr.get("locks") and rr.get("gpu")=="released" and rr.get("deviceEvidence",{}).get("verified") and not rr.get("pendingReasons")) or rowhash("attempts",aid)!=z["originalAttemptHash"] or rowhash("tasks",tt["taskId"])!=z["originalTaskHash"] or rowhash("releases",rr["releaseId"])!=z["originalReleaseHash"] or digest(checked(out0/"build-receipt.json").read_bytes())!=q["trainingReceipt"] or q["trainingReceipt"]!=z["originalReceiptSHA"] or len(z["sixStateSHA"])!=6 or any(digest(checked(out0/"checkpoint-16"/n).read_bytes())!=h for n,h in z["sixStateSHA"].items()) or q["adapter"]!=z["sixStateSHA"]["adapter_model.safetensors"] or z["actualOptimizerSteps"]!=16 or z["actualUniqueTrainingRows"]!=64 or not z["sameNativeFrozenOrder"] or z["originalControllerVerified"] or role_verified(self,"booktraincourse") or digest(checked(GDN_COURSE_PACK).read_bytes())!=GDN_COURSE_PACK_SHA or digest(checked(BOOK_DIR/"development.json").read_bytes())!=q["publicSource"] or digest(checked(BOOK_DIR/"G0六答预核_一次冻结.json").read_bytes())!=q["closedSpec"]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("booklrseen","booklrseen2"):
                import win32api
                again=role=="booklrseen2";f=checked(BOOK_DIR/(GDN_LR_SEEN2_FILE if again else GDN_LR_SEEN_FILE));q=json.loads(f.read_bytes());trained=STAGES["booktrain130lr"][1];prev=STAGES["bookg130lr"][1]
                if again:
                    old=checked(BOOK_DIR/GDN_LR_SEEN_FILE);b=json.loads(old.read_bytes());keys=set(b)-{"maximumSeconds","previousActualSeconds"}
                    prev_id=self.m.get("ml02Attempts",{}).get(run_key("booklrseen"));old_attempt=self.data.get("attempts",prev_id) if prev_id else {};old_task=self.data.get("tasks",old_attempt["taskId"]) if old_attempt else {};old_release=self.data.get("releases",old_attempt["releaseId"]) if old_attempt.get("releaseId") else {}
                    if digest(old.read_bytes())!=GDN_LR_SEEN or q["sameOriginalSpec"]!=GDN_LR_SEEN or any(q[k]!=b[k]for k in keys) or not q["priorConsumedUnknown"] or prev_id!=q["priorInterruptedAttempt"] or old_attempt.get("phase")!="failed" or old_attempt.get("reasonCode")!="INTERRUPTED" or old_task.get("taskId")!=q["priorTask"] or old_attempt.get("endedAt")!=q["priorEndedAt"] or old_release.get("releaseId")!=q["priorRelease"] or old_task.get("observedStep")!=0 or not old_release.get("process") or not old_release.get("locks") or old_release.get("gpu")!="unused" or (STAGES["booklrseen"][1]/"build-receipt.json").exists():raise Denied("VERSION")
                if digest(f.read_bytes())!=(GDN_LR_SEEN2 if again else GDN_LR_SEEN) or q["maximumSeconds"]!=(GDN_LR_SEEN2_LIMIT if again else GDN_LR_SEEN_LIMIT) or q["originalCompetition"]!=BOOK_SECOND_EVAL or digest(checked(BOOK_DIR/BOOK_SECOND_EVAL_FILE).read_bytes())!=BOOK_SECOND_EVAL or digest(checked(BOOK_DIR/BOOK_SEEN_FILE).read_bytes())!=q["originalKnown"] or digest(checked(BOOK_DIR/"training.json").read_bytes())!=q["training"] or digest(checked(trained/"build-receipt.json").read_bytes())!=q["train130Receipt"] or digest(checked(prev/"build-receipt.json").read_bytes())!=q["closed130Receipt"] or digest(checked(trained/"checkpoint-16/adapter_model.safetensors").read_bytes())!=q["adapter"] or digest(checked(GDN_LR_CLOSED_PACK).read_bytes())!=q["packed"] or q["packed"]!=GDN_LR_CLOSED_PACK_SHA or not role_verified(self,"booktrain130lr"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("bookg130","bookg130lr"):
                import win32api
                high=role=="bookg130lr";f=checked(BOOK_DIR/(GDN_LR_CLOSED_FILE if high else GDN_CLOSED_FILE));q=json.loads(f.read_bytes());prev=STAGES["booktrain130lr" if high else "booktrain130"][1]
                if high and (q["baselineG130Binding"]!=GDN_CLOSED or digest(checked(STAGES["bookg130"][1]/"build-receipt.json").read_bytes())!=q["baselineG130Receipt"] or digest(checked(STAGES["bookg130"][1]/"public-observations.jsonl").read_bytes())!=q["baselineG130Raw"] or not role_verified(self,"bookg130")):raise Denied("VERSION")
                if digest(f.read_bytes())!=(GDN_LR_CLOSED if high else GDN_CLOSED) or q["maximumSeconds"]!=(GDN_LR_CLOSED_LIMIT if high else GDN_CLOSED_LIMIT) or digest(checked(GDN_LR_CLOSED_PACK if high else GDN_CLOSED_PACK).read_bytes())!=(GDN_LR_CLOSED_PACK_SHA if high else GDN_CLOSED_PACK_SHA) or digest(checked(BOOK_DIR/"G0六答预核_一次冻结.json").read_bytes())!=q["frozenProbe"] or digest(checked(prev/"build-receipt.json").read_bytes())!=q["trainingReceipt"] or digest(checked(prev/"checkpoint-16/adapter_model.safetensors").read_bytes())!=q["adapter"] or digest(checked(STAGES["bookg1"][1]/"public-observations.jsonl").read_bytes())!=q["G1raw"]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookfit":
                f=checked(BOOK_DIR/GDN_FIT_FILE);q=json.loads(f.read_bytes());cert=checked(GDN_COURSE_DIR/"首个四册来源组刻意拟合_原生静态核验.json");st=json.loads(cert.read_bytes())
                if digest(f.read_bytes())!=GDN_FIT or q["maximumSeconds"]!=GDN_FIT_LIMIT or digest(cert.read_bytes())!=GDN_FIT_STATIC or q["staticFit"]!=GDN_FIT_STATIC or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["trainingSHA"] or st["trainingSHA"]!=q["trainingSHA"] or q["sourceCourse"]!=GDN_COURSE or st["nativeSignaturesInConsumptionOrder"]!=q["nativeOrder"] or q["uniqueRows"]!=4 or q["consumptions"]!=64 or q["repetitionsEach"]!=16 or q["learningRate"]!=2e-4 or q["selectedIDs"]!=["N01","N02","N03","N04"] or digest(checked(STAGES["booknativeprob2"][1]/"build-receipt.json").read_bytes())!=q["priorNativeReceipt"] or not role_verified(self,"booknativeprob2"):raise Denied("VERSION")
            if role=="booktraincourse":
                f=checked(BOOK_DIR/GDN_COURSE_FILE);q=json.loads(f.read_bytes());cert=checked(GDN_COURSE_DIR/"原生课程静态核验.json");st=json.loads(cert.read_bytes());b=json.loads(checked(BOOK_DIR/GDN_LR_TRAIN_FILE).read_bytes())
                keys=("accum","adapterMatrices","alpha","directClosedProbe","numParams","oldG1Receipt","optimizer","originalBookSpec","plainCompletionOnly","probeReceipt","probeSpec","rank","seed","sourceTable","steps","zeroDelta","learningRate")
                if digest(f.read_bytes())!=GDN_COURSE or q["maximumSeconds"]!=GDN_COURSE_LIMIT or q["baselinePriorCourseSpec"]!=GDN_LR_TRAIN or digest(checked(BOOK_DIR/GDN_LR_TRAIN_FILE).read_bytes())!=GDN_LR_TRAIN or any(q[k]!=b[k]for k in keys) or q["learningRate"]!=2e-4 or digest(cert.read_bytes())!=q["staticValidation"] or digest(checked(GDN_COURSE_DIR/"training.json").read_bytes())!=q["trainingSHA"] or st["dataset"]!=q["trainingSHA"] or st["nativeSignaturesInConsumptionOrder"]!=q["nativeOrder"] or st["sourceFirst"]!=56 or st["validNativeLabels"]!=64 or st["distinctNative"]!=64 or st["nearOverlap"] or st["exactOverlap"] or digest(checked(STAGES["booktrain130lr"][1]/"build-receipt.json").read_bytes())!=q["baselinePriorCourseReceipt"] or digest(checked(STAGES["booklrseen2"][1]/"build-receipt.json").read_bytes())!=q["priorDiagnosticReceipt"] or not role_verified(self,"booktrain130lr"):raise Denied("VERSION")
            if role in ("booktrain130","booktrain130lr"):
                f=checked(BOOK_DIR/(GDN_LR_TRAIN_FILE if role=="booktrain130lr"else GDN_TRAIN_FILE));q=json.loads(f.read_bytes())
                if digest(f.read_bytes())!=(GDN_LR_TRAIN if role=="booktrain130lr"else GDN_TRAIN) or q["maximumSeconds"]!=(GDN_LR_TRAIN_LIMIT if role=="booktrain130lr"else GDN_TRAIN_LIMIT) or q["probeSpec"]!=GDN_PROBE or digest(checked(STAGES["v2probe130"][1]/"build-receipt.json").read_bytes())!=q["probeReceipt"] or digest(checked(STAGES["booktrain"][1]/"build-receipt.json").read_bytes())!=q["oldG1Receipt"] or digest(checked(BOOK_DIR/"training.json").read_bytes())!=q["trainingSHA"] or q["originalBookSpec"]!=BOOK_TRAIN or digest(checked(BOOK_DIR/BOOK_TRAIN_FILE).read_bytes())!=BOOK_TRAIN:raise Denied("VERSION")
            if role=="booktrain130lr":
                old=checked(BOOK_DIR/GDN_TRAIN_FILE);b=json.loads(old.read_bytes());keys=set(b)-{"scope","previousActualSeconds","maximumSeconds","learningRate"}
                if digest(old.read_bytes())!=GDN_TRAIN or q["baseline130Spec"]!=GDN_TRAIN or digest(checked(STAGES["booktrain130"][1]/"build-receipt.json").read_bytes())!=q["baseline130Receipt"] or digest(checked(STAGES["bookg130"][1]/"build-receipt.json").read_bytes())!=q["baselineClosedReceipt"] or any(q[k]!=b[k]for k in keys) or q["learningRate"]!=2e-4 or b["learningRate"]!=q["baselineLearningRate"] or not role_verified(self,"booktrain130"):raise Denied("VERSION")
            if role=="v2shared14":
                import win32api
                try:q=shared14_spec()
                except (ValueError,KeyError,TypeError,OSError):raise Denied("VERSION")
                if q["priorHistorical"]["attemptBody"]!=SHARED14_BODY or q["priorHistorical"]["taskSHA"]!=SHARED14_TASK or q["priorHistorical"]["releaseSHA"]!=SHARED14_OLD[2] or not role_verified(self,"v2probe130"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="v2probe130":
                import win32api
                root=ROOT/"reports/ML02/D4";f=checked(root/GDN_PROBE_FILE);q=json.loads(f.read_bytes())
                if digest(f.read_bytes())!=GDN_PROBE or q["maximumSeconds"]!=GDN_PROBE_LIMIT or digest(checked(root/GDN_MAP_FILE).read_bytes())!=q["table"] or digest(checked(STAGES["v2g"][1]/"build-receipt.json").read_bytes())!=q["priorV2"] or digest(checked(STAGES["bookcompare2"][1]/"build-receipt.json").read_bytes())!=q["priorDiagnostic"] or not role_verified(self,"v2g"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookcompare2":
                import win32api
                f=checked(BOOK_DIR/BOOK_COMPARE_FILE);q=json.loads(f.read_bytes());v=checked(STAGES["booktrain2"][1]);r=checked(v/"build-receipt.json")
                if digest(f.read_bytes())!=BOOK_COMPARE or q["maximumSeconds"]!=BOOK_COMPARE_LIMIT or q["evaluateSpec"]!=BOOK_SECOND_EVAL or digest(checked(BOOK_DIR/BOOK_SECOND_EVAL_FILE).read_bytes())!=BOOK_SECOND_EVAL or digest(r.read_bytes())!=q["G2receipt"] or digest(checked(v/"checkpoint-32/adapter_model.safetensors").read_bytes())!=q["adapterG2"] or digest(checked(STAGES["booktrain"][1]/"checkpoint-16/adapter_model.safetensors").read_bytes())!=q["adapterG1"]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookseen":
                import win32api
                f=checked(BOOK_DIR/BOOK_SEEN_FILE);q=json.loads(f.read_bytes());prev=STAGES["bookg1"][1]
                if digest(f.read_bytes())!=BOOK_SEEN or digest(checked(BOOK_DIR/"training.json").read_bytes())!=q["training"] or digest(checked(prev/"build-receipt.json").read_bytes())!=q["priorG1"] or digest(checked(prev/"matched16-f32.gguf").read_bytes())!=q["samePackedAdapter"] or digest(checked(prev/"四册闭卷_真实判读.json").read_bytes())!=q["previousJudgment"]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="bookg1":
                import win32api
                f=checked(BOOK_DIR/BOOK_G1_FILE);q=json.loads(f.read_bytes());prev=STAGES["booktrain"][1]
                if digest(f.read_bytes())!=BOOK_G1 or digest(checked(BOOK_DIR/"G0六答预核_一次冻结.json").read_bytes())!=q["frozenProbe"] or digest(checked(prev/"build-receipt.json").read_bytes())!=q["trainingReceipt"] or digest(checked(prev/"checkpoint-16/adapter_model.safetensors").read_bytes())!=q["adapter"]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role=="booktrain2":
                f=checked(BOOK_DIR/BOOK_SECOND_FILE);q=json.loads(f.read_bytes());prev=STAGES["booktrain"][1];cp=checked(prev/"checkpoint-16")
                if digest(f.read_bytes())!=BOOK_SECOND or digest(checked(BOOK_DIR/BOOK_SECOND_EVAL_FILE).read_bytes())!=BOOK_SECOND_EVAL or q["oldSpec"]!=BOOK_TRAIN or digest(checked(BOOK_DIR/"training.json").read_bytes())!=q["trainingSHA"] or digest(checked(prev/"build-receipt.json").read_bytes())!=q["oldReceipt"] or any(digest(checked(cp/n).read_bytes())!=h for n,h in q["oldCheckpoint"].items()):raise Denied("VERSION")
            if role=="booktrain":
                f=checked(BOOK_DIR/BOOK_TRAIN_FILE);q=json.loads(f.read_bytes())
                if digest(f.read_bytes())!=BOOK_TRAIN or digest(checked(BOOK_DIR/"training.json").read_bytes())!=q["trainingSHA"] or digest(checked(STAGES["bookg0"][1]/"build-receipt.json").read_bytes())!=q["G0precheck"] or digest(checked(STAGES["bookg0"][1]/"六答预检分项判读.json").read_bytes())!=q["G0semantic"] or digest(checked(ROOT/"reports/ML02/D4/同说明16步低内存入场_固定方案.json").read_bytes())!=ALIGNED_LOW:raise Denied("VERSION")
            if role=="bookg0":
                import win32api
                f=checked(BOOK_DIR/"G0六答预核_一次冻结.json");z=json.loads(f.read_bytes())
                if digest(f.read_bytes())!=BOOK_SPEC or any(digest(checked(BOOK_DIR/n).read_bytes())!=h for n,h in z["data_sha"].items()) or digest(checked(STAGES["v5microfocus"][1]/"build-receipt.json").read_bytes())!=self.task()["artifactSHA256"]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
                if min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("DISK")
            if role in ("grelation","grelationv2"):
                import win32api
                frozen=checked(ROOT/"reports/ML02/D4"/REL_FILE);z=json.loads(frozen.read_bytes());old=STAGES["v5microbare"][1]
                if digest(frozen.read_bytes())!=REL_SHA or digest(checked(old/"build-receipt.json").read_bytes())!=z["adapterReceipt"] or digest(checked(old/"checkpoint-8/adapter_model.safetensors").read_bytes())!=z["adapter"]:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<16*1024**3 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role in AA_ROLES:
                import win32api
                f=checked(ROOT/"reports/ML02/D4"/AA_FILE);spec=json.loads(f.read_bytes())
                if digest(f.read_bytes())!=AA_SHA or digest(checked(STAGES["v5microbare"][1]/"build-receipt.json").read_bytes())!=spec["referenceReceipt"] or digest(checked(ROOT/"reports/ML02/D4/四格仅改裸码监督_因果对照裁决.json").read_bytes())!=spec["referenceDiagnosis"] or not previous_verified(self,role):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<17408*2**20 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role in MICRO_SPECS:
                d=ROOT/"reports/ML02/D4";p=checked(d/MICRO_SPECS[role][1]);micro=json.loads(p.read_bytes())
                if role=="v5microfocus" and (not role_verified(self,"v5microbare") or digest(checked(STAGES["v5microbare"][1]/"build-receipt.json").read_bytes())!=micro["baselineBareReceipt"] or digest(checked(STAGES["v5microbare"][1]/"known-causal.jsonl").read_bytes())!=micro["baselineBareCausal"]):raise Denied("VERSION")
                if role in ("v5microbare","v5microfocus") and (not role_verified(self,"v5micro") or digest(checked(STAGES["v5micro"][1]/"build-receipt.json").read_bytes())!=micro["referenceReceipt"] or digest(checked(d/"四格同样本拟合诊断裁决.json").read_bytes())!=micro["referenceJudgment"]):raise Denied("VERSION")
                if digest(p.read_bytes())!=MICRO_SPECS[role][0] or digest(checked(STAGES["galigned"][1]/"任务说明对齐三臂裁决.json").read_bytes())!=json.loads(p.read_bytes())["alignedPreviousScore"] or digest(checked(d/"同说明16步低内存入场_固定方案.json").read_bytes())!=ALIGNED_LOW:raise Denied("VERSION")
                if not role_verified(self,"galigned"):raise Denied("UNAVAILABLE")
            if role in ("v5aligned","galigned"):
                import win32api
                d=ROOT/"reports/ML02/D4";sp=checked(d/"对齐同一任务说明_仅两项技术验证冻结.json");b=json.loads(sp.read_bytes());base=STAGES["greform"][1]
                if digest(sp.read_bytes())!=ALIGN_RULE or digest(checked(base/"build-receipt.json").read_bytes())!=b["priorEval"] or digest(checked(base/"等算力同题三臂裁决.json").read_bytes())!=b["priorConclusion"] or digest(checked(d/"同64样本等算力监督单变量_冻结规格.json").read_bytes())!=b["trainingDelta"]:raise Denied("VERSION")
                if not(all(role_verified(self,v)for v in ("gunit","v5","v5reformresume","greform")) and (role!="galigned" or role_verified(self,"v5aligned"))):raise Denied("UNAVAILABLE")
                if role=="v5aligned" and digest(checked(d/"同说明16步低内存入场_固定方案.json").read_bytes())!=ALIGNED_LOW:raise Denied("VERSION")
                if role=="galigned" and digest(checked(d/"对齐三臂同CPU只读_收紧驻留入场.json").read_bytes())!=ALIGNED_CPU_LOW:raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<(17408 if role=="v5aligned" else 16384)*2**20 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role=="greform":
                import win32api
                d=ROOT/"reports/ML02/D4";sp=checked(d/"探索16步实存后端三臂对照绑定.json");z=json.loads(sp.read_bytes());base=STAGES["v5reformresume"][1]
                if digest(sp.read_bytes())!=REFORM_PANEL or digest(checked(d/"等算力16步监督探索与三臂新题_冻结.json").read_bytes())!=z["sameComputePanelSHA"] or digest(checked(base/"build-receipt.json").read_bytes())!=z["priorReceiptSHA"] or digest(checked(base/"checkpoint-16"/"adapter_model.safetensors").read_bytes())!=z["adapter16Alt"]:raise Denied("VERSION")
                if not(role_verified(self,"v5reformresume")and role_verified(self,"v5")) or win32api.GlobalMemoryStatusEx()["AvailPhys"]<17920*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role=="v5reformresume":
                from .platform_win import recovered_process
                rp=checked(ROOT/"reports/ML02/D4/关系加代号第12步中断与原生恢复绑定.json")
                if digest(rp.read_bytes())!=REFORM_RESUME:raise Denied("VERSION")
                j=json.loads(rp.read_bytes());original=self.m.get("ml02Attempts",{}).get(run_key("v5reform"));at=self.data.get("attempts",original);rl=self.data.get("releases",j["release"]);cp=STAGES["v5reform"][1]/"checkpoint-12"
                if original!=j["interruptedDispatch"] or not (at and at.get("phase")=="failed" and at.get("reasonCode")=="INTERRUPTED" and at["taskId"]==j["task"] and at["releaseId"]==j["release"] and rl and rl["process"] and rl["locks"] and not rl.get("pendingReasons") and recovered_process(original)):raise Denied("UNAVAILABLE")
                if any(digest(checked(cp/n).read_bytes())!=v for n,v in j["checkpointSHA256"].items()):raise Denied("VERSION")
                # Canonical cold recovery does not contain a GPU witness; get a fresh independent
                # no-compute/VRAM/quiet measurement instead of treating its "unused" as one.
                idle_snapshot(8)
            if role in ("v5reform","v5reformresume","v5aligned"):
                import win32api
                d=ROOT/"reports/ML02/D4";p=checked(d/"等算力16步监督探索与三臂新题_冻结.json");z=json.loads(p.read_bytes());prior=STAGES["gunit"][1];rel=self.data.get("releases",z["priorRelease"]);at=self.data.get("attempts",z["priorDispatch"])
                if digest(p.read_bytes())!=EXPLORATORY or digest(checked(d/"同64样本等算力监督单变量_冻结规格.json").read_bytes())!=z["trainingDelta"] or digest(checked(prior/"build-receipt.json").read_bytes())!=z["priorReceipt"] or digest(checked(prior/"独立规约公开对照_同项配对与边界.json").read_bytes())!=z["priorAssessment"]:raise Denied("VERSION")
                if not(all(role_verified(self,r)for r in ("v4","v5","v5second","gunit")) and self.m.get("ml02Attempts",{}).get(run_key("gunit"))==z["priorDispatch"] and at and at["releaseId"]==z["priorRelease"] and rel and rel["gpu"]=="released" and rel["process"] and rel["locks"] and not rel.get("pendingReasons")):raise Denied("UNAVAILABLE")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*2**20 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role in ("gsuperbase","gbrief","gtask","gmap","gunit"):
                import win32api
                d=ROOT/"reports/ML02/D4";ref={"gunit":("独立冻结规约_整次比对单一登记_公开16项.json",UNIT_PANEL,"gmap","public-observations.jsonl"),"gmap":("习得登记代号与顺序分项_公开开发对照冻结.json",MAP_PANEL,"gtask","public-observations.jsonl"),"gtask":("明确交付的公开登记诊断_冻结8题.json",TASK_PANEL,"gbrief","public-observations.jsonl"),"gbrief":("新公开一句话协议可判率_冻结8题.json",BRIEF,"gsuperbase","public-observations.jsonl"),"gsuperbase":("同64个输入仅替换监督表达_先核已有探索的可测空间.json",SUPER_BASE,"gtrainprob","native-qualified-logprob.jsonl")}[role];f=checked(d/ref[0]);z=json.loads(f.read_bytes())
                frozen=z["sourceFiles"] if role in ("gbrief","gtask","gmap","gunit") else {n:z[k] for k,n in (("train","training"),("dev","development"),("explore","exploration"))}
                if digest(f.read_bytes())!=ref[1] or set(frozen)!={"training","development","exploration"} or any(digest(checked(FOLDER/(n+".json")).read_bytes())!=v for n,v in frozen.items()) or digest(checked(STAGES[ref[2]][1]/"build-receipt.json").read_bytes())!=z["priorReceipt"] or digest(checked(STAGES[ref[2]][1]/ref[3]).read_bytes())!=z["priorOutput" if role in ("gbrief","gtask","gmap","gunit") else "priorNumeric"]:raise Denied("VERSION")
                a=self.data.get("attempts",z["priorDispatch"]);r=self.data.get("releases",z["priorRelease"])
                if not(role_verified(self,ref[2]) and self.m.get("ml02Attempts",{}).get(run_key(ref[2]))==z["priorDispatch"] and a and a["releaseId"]==z["priorRelease"] and r and r["gpu"]=="released" and r["process"] and r["locks"] and not r.get("pendingReasons")):raise Denied("UNAVAILABLE")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<17920*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role=="gtrainprob":
                import win32api
                base=ROOT/"reports/ML02/D4";pin=checked(base/"第32步原训练消费图与CPU只读判因绑定.json");z=json.loads(pin.read_bytes())
                if digest(pin.read_bytes())!=TRAIN_READ or digest(checked(STAGES["gsecond"][1]/"build-receipt.json").read_bytes())!=z["prevReport"] or digest(checked(STAGES["gsecond"][1]/"public-observations.jsonl").read_bytes())!=z["prevOutputs"] or digest(checked(STAGES["v5second"][1]/"build-receipt.json").read_bytes())!=z["step32Receipt"] or digest(checked(STAGES["v5second"][1]/"checkpoint-32/adapter_model.safetensors").read_bytes())!=z["adapter"]:raise Denied("VERSION")
                a=self.data.get("attempts",z["prevDispatch"]);r=self.data.get("releases",z["prevRelease"])
                if not(all(role_verified(self,k) for k in ("v5second","gsecond")) and self.m.get("ml02Attempts",{}).get(run_key("gsecond"))==z["prevDispatch"] and a and a["releaseId"]==z["prevRelease"] and r and r["gpu"]=="released" and r["process"] and r["locks"] and not r.get("pendingReasons")):raise Denied("UNAVAILABLE")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role in ("v5second","gsecond"):
                import win32api
                base=ROOT/"reports/ML02/D4";p=checked(base/"同配方第17至32步单次授权与对照.json");z=json.loads(p.read_bytes())
                if digest(p.read_bytes())!=SECOND or (z["start"],z["end"],z["additionalRows"],z["totalChargedStepCap"])!=(16,32,64,36) or digest(checked(base/"追加一轮前冻结的公开评估条件.json").read_bytes())!=z["evaluationBefore"] or z["evaluationBefore"]!=PRE_EVAL:raise Denied("VERSION")
                if not all(role_verified(self,k) for k in ("v5","gprob")) or self.m.get("ml02Attempts",{}).get(run_key("gprob"))!=z["previousDispatch"]:raise Denied("UNAVAILABLE")
                a=self.data.get("attempts",z["previousDispatch"]);r=self.data.get("releases",z["previousRelease"])
                if not(a and a["releaseId"]==z["previousRelease"] and r and r["process"] and r["locks"] and r["gpu"]=="released" and not r.get("pendingReasons")):raise Denied("UNAVAILABLE")
                fd=STAGES["v5"][1];f=checked(fd/"build-receipt.json")
                if digest(f.read_bytes())!=z["priorStep16Receipt"] or digest(checked(STAGES["gprob"][1]/"build-receipt.json").read_bytes())!=z["lastPublicDiagnostic"]:raise Denied("VERSION")
                old=json.loads(f.read_bytes())
                if old["effectiveSteps"]!=16 or any(digest(checked(fd/"checkpoint-16"/k).read_bytes())!=h for k,h in old["checkpointSHA256"].items()) or old["checkpointSHA256"]["adapter_model.safetensors"]!=z["priorAdapter"]:raise Denied("VERSION")
                if role=="gsecond" and not role_verified(self,"v5second"):raise Denied("UNAVAILABLE")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role=="gprob":
                import win32api
                d=ROOT/"reports/ML02/D4";pin=checked(d/"原厂GPU零占用因果条件概率核验绑定.json");z=json.loads(pin.read_bytes())
                if digest(pin.read_bytes())!=G_PROB or any(digest(checked(FOLDER/(n+".json")).read_bytes())!=z["trainDevSHA"][n] for n in ("training","development")) or any(digest(checked(STAGES["gdev192"][1]/n).read_bytes())!=z[k] for n,k in (("build-receipt.json","previousReceipt"),("public-observations.jsonl","previousOutput"))):raise Denied("VERSION")
                a=self.data.get("attempts",z["previousDispatch"])
                if not(role_verified(self,"gdev192") and self.m.get("ml02Attempts",{}).get(run_key("gdev192"))==z["previousDispatch"] and a and a.get("releaseId")):raise Denied("UNAVAILABLE")
                r=self.data.get("releases",a["releaseId"])
                if not(r and r.get("process") and r.get("locks") and r.get("gpu")=="released" and not r.get("pendingReasons")):raise Denied("UNAVAILABLE")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role=="gdev192":
                import win32api
                d=ROOT/"reports/ML02/D4";pin=checked(d/"原厂CPU公开192诊断绑定.json");z=json.loads(pin.read_bytes())
                if digest(pin.read_bytes())!=G_CPU_192 or digest(checked(FOLDER/"development.json").read_bytes())!=z["development"] or any(digest(checked(STAGES["gdevcpu"][1]/n).read_bytes())!=z[k] for n,k in (("build-receipt.json","prediagnosisSource"),("public-observations.jsonl","previousOutput"))):raise Denied("VERSION")
                a=self.data.get("attempts",z["previousDispatch"]);r=self.data.get("releases",z["previousRelease"])
                if not(role_verified(self,"gdevcpu") and self.m.get("ml02Attempts",{}).get(run_key("gdevcpu"))==z["previousDispatch"] and a and a.get("releaseId")==z["previousRelease"] and r and r.get("process") and r.get("locks") and r.get("gpu")=="released" and not r.get("pendingReasons")):raise Denied("UNAVAILABLE")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role=="gdevcpu":
                import win32api
                d=ROOT/"reports/ML02/D4";spec=checked(d/"原厂CPU停止与开发集测量绑定.json");q=json.loads(spec.read_bytes())
                a=self.data.get("attempts",q["priorDispatch"]);r=self.data.get("releases",q["priorRelease"])
                if digest(spec.read_bytes())!=G_CPU_PANEL or digest(checked(d/"原厂GGUF两臂CPU技术对照绑定.json").read_bytes())!=q["engine"] or any(digest(checked(STAGES["g0cpu"][1]/name).read_bytes())!=q[k] for name,k in (("build-receipt.json","priorBuild"),("development-first-answer.json","priorOutput"))) or digest(checked(FOLDER/"development.json").read_bytes())!=q["development"]:raise Denied("VERSION")
                if self.m.get("ml02Attempts",{}).get(run_key("g0cpu"))!=q["priorDispatch"] or not(a and a.get("phase")=="failed" and a.get("releaseId")==q["priorRelease"] and r and r.get("process") and r.get("locks") and r.get("gpu")=="released" and not r.get("pendingReasons")):raise Denied("UNAVAILABLE")
                if not all(role_verified(self,r) for r in ("v5","g0eager","g1eager")) or win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role=="g0cpu":
                import win32api
                d=ROOT/"reports/ML02/D4";pin=checked(d/"原厂GGUF两臂CPU技术对照绑定.json");q=json.loads(pin.read_bytes())
                a=self.data.get("attempts",q["priorDispatch"]);r=self.data.get("releases",q["priorRelease"])
                if digest(pin.read_bytes())!=G_CPU or any(digest(checked(d/f).read_bytes())!=q[n] for f,n in (("GGUF原厂CPU运行库获取.json","portableReceipt"),("GGUF原厂ABI布局核对.json","abiReceipt"),("GGUF原适配器无损读回.json","fp32Receipt"),("G0固定开发对照/development-incomplete.json","priorPartial"))):raise Denied("VERSION")
                if self.m.get("ml02Attempts",{}).get(run_key("g0panel"))!=q["priorDispatch"] or not(a and a.get("phase")=="failed" and a.get("lastSupervisorPhase")=="dedicated_python_exit_73" and a.get("releaseId")==q["priorRelease"] and r and r.get("process") and r.get("locks") and r.get("gpu")=="released" and not r.get("pendingReasons")):raise Denied("UNAVAILABLE")
                if not all(role_verified(self,r) for r in ("v5","g0eager","g1eager")) or win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role=="g0panel":
                import win32api
                cfg=checked(ROOT/"reports/ML02/D4/G0开发对照预固定绑定.json").read_bytes()
                if digest(cfg)!=G_PANEL or not all(role_verified(self,r) for r in ("g0eager","g1eager")):raise Denied("VERSION")
                q=json.loads(cfg)
                if q["before"]!=[digest(checked(STAGES[r][1]/"build-receipt.json").read_bytes()) for r in ("g0eager","g1eager")] or q["development"]!=digest(checked(FOLDER/"development.json").read_bytes()):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if role in ("g0dev","g1dev","g0warm","g1warm","g0eager","g1eager"):
                from workers.ml02_tech import G_POLICY,G_WARM,G_EAGER
                import win32api
                eager=role in ("g0eager","g1eager");warm=eager or role in ("g0warm","g1warm");prior_role="g0warm" if eager else "g0dev";spec=checked(ROOT/"reports/ML02/D4"/("G0真实原生计算图读回补验绑定.json" if eager else "G0冷编译失败与原生算子预热绑定.json" if warm else "G0-G1非留出与盲侧接口绑定.json")).read_bytes()
                if warm:
                    q=json.loads(spec);prior_key=BINDING+":g0eager" if eager else run_key(prior_role);prior_log=ROOT/"reports/ML02/D4/G0原厂Eager非留出实推/build-status.txt" if eager else STAGES[prior_role][1]/"build-status.txt";old=self.data.get("attempts",q["parentDispatch"]);rel=self.data.get("releases",q["parentRelease"])
                    if not(old and old.get("phase")=="failed" and old.get("releaseId")==q["parentRelease"] and old.get("taskId")==q["parentTask"] and self.m["ml02Attempts"].get(prior_key)==q["parentDispatch"] and rel and rel.get("process") and rel.get("locks") and rel.get("gpu")=="released" and not rel.get("pendingReasons") and digest(checked(prior_log).read_bytes())==q["parentLog"]):raise Denied("UNAVAILABLE")
                if digest(spec)!=(G_GRAPH if eager else G_WARM if warm else G_POLICY) or not role_verified(self,"v5"):raise Denied("VERSION")
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2 or min(shutil.disk_usage(ROOT).free,shutil.disk_usage(Path.home()).free)<97_000_000_000:raise Denied("UNAVAILABLE")
            if self.data.root!=ROOT/"state/ML01":raise Denied("SCOPE_DENIED",403)
            if checked(STAGES[role][1]).exists():raise Denied("DUPLICATE")
            elapsed=0
            for recorded in self.m.get("ml02Attempts",{}).values():
                item=self.data.get("attempts",recorded)
                if not item or not item.get("endedAt"):raise Denied("UNAVAILABLE")
                elapsed+=max(0,item["endedAt"]-item["at"])
            first=self.data.get("attempts",self.m["ml02Attempts"][run_key(AA_ROLES[0])]) if role==AA_ROLES[1] else None
            if elapsed+1800>ml02_time_limit(role,STAGES[role][0],BINDING,first_seconds=(first["endedAt"]-first["at"]) if first else None):raise Denied("EXIT_MARGIN_LOW")
            if role in ("v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative",*MICRO_SPECS):
                cap=checked(ROOT/"reports/ML02/D4/V4容量归还后续验绑定.json").read_bytes()
                if digest(cap)!=TRAIN_RELEASE:raise Denied("VERSION")
                u=json.loads(cap);old=self.data.get("attempts",u["previousDispatch"]);rel=self.data.get("releases",u["previousRelease"])
                folder=checked(ROOT/u["previousFolder"]);witness=checked(ROOT/"reports/ML02/D4/D3临时包单件释放回执.json").read_bytes()
                if not(old and old["phase"]=="failed" and old["taskId"]==u["previousTask"] and old["releaseId"]==u["previousRelease"] and old.get("lastSupervisorPhase")=="yield_remaining_temporary_budget" and self.m.get("ml02Attempts",{}).get(BINDING+":v4")==u["previousDispatch"] and rel and rel.get("process") and rel.get("locks") and rel.get("gpu")=="released" and rel.get("deviceEvidence",{}).get("verified") and not rel.get("pendingReasons") and digest(checked(folder/"build-status.txt").read_bytes())==u["previousLogSHA256"] and not checked(folder/"checkpoint-4").exists() and not checked(folder/"build-receipt.json").exists() and digest(witness)==u["oldV3ScratchRelease"] and json.loads(witness)["verifiedFullSHA256"]=="b331ad3cf70253ebd6ca7fd4d186ee9278f9cc18cbe70e2f8fedbf2dab13394d" and not one_copy_path("65a70c05bd80a5b2a6dd86cef4eb6c03").exists()):raise Denied("UNAVAILABLE")
                batch=checked(ROOT/"reports/ML02/D4/V4原生训练批次续验绑定.json").read_bytes()
                if digest(batch)!=TRAIN_BATCH:raise Denied("VERSION")
                compiler=checked(ROOT/"reports/ML02/D4/V4原生编译缓存续验绑定.json").read_bytes()
                if digest(compiler)!=TRAIN_COMPILER:raise Denied("VERSION")
                edge=checked(ROOT/"reports/ML02/D4/V4同一前向梯度消费续验绑定.json").read_bytes()
                if digest(edge)!=TRAIN_EDGE:raise Denied("VERSION")
                for v in (json.loads(batch),json.loads(compiler),json.loads(edge)):
                    ba=self.data.get("attempts",v["previousDispatch"]);br=self.data.get("releases",v["previousRelease"]);bd=checked(ROOT/v["previousFolder"])
                    if not(ba and ba["phase"]=="failed" and ba["taskId"]==v["previousTask"] and ba.get("releaseId")==v["previousRelease"] and self.m.get("ml02Attempts",{}).get(v["previousKey"])==v["previousDispatch"] and br and br.get("locks") and br.get("process") and br.get("gpu")=="released" and not br.get("pendingReasons") and digest(checked(bd/"build-status.txt").read_bytes())==v["previousLogSHA256"] and not checked(bd/"checkpoint-4").exists() and not checked(bd/"build-receipt.json").exists()):raise Denied("UNAVAILABLE")
                extra=checked(ROOT/"reports/ML02/D4/V4原生断点一次补验及总步数裁决.json").read_bytes()
                if digest(extra)!=TRAIN_CP:raise Denied("VERSION")
                permit=json.loads(extra);raw=checked(ROOT/"reports/ML02/D4/V4真实四步与断点保存修复CPU回执.json").read_bytes()
                if digest(raw)!=permit["previousReceipt"] or (permit["approvedExtraEffectiveOptimizerSteps"],permit["aggregateEffectiveStepCap"],permit["aggregateRowConsumptionCap"])!=(4,20,80):raise Denied("SCOPE_DENIED")
                v=json.loads(raw);ba=self.data.get("attempts",v["previousDispatch"]);br=self.data.get("releases",v["previousRelease"]);bd=checked(ROOT/v["previousFolder"])
                if not(ba and ba["phase"]=="failed" and ba["taskId"]==v["previousTask"] and ba["releaseId"]==v["previousRelease"] and self.m.get("ml02Attempts",{}).get(v["previousKey"])==v["previousDispatch"] and br and br.get("locks") and br.get("process") and br.get("gpu")=="released" and not br.get("pendingReasons") and v["previousCompletedOptimizerSteps"]==4 and not v["checkpointValid"] and digest(checked(bd/"build-status.txt").read_bytes())==v["previousLogSHA256"] and all(digest(checked(bd/"checkpoint-4"/k).read_bytes())==h for k,h in v["previousPartialFiles"].items()) and all(not checked(bd/"checkpoint-4"/k).exists() for k in v["previousMissingCheckpointFiles"]) and not checked(bd/"build-receipt.json").exists()):raise Denied("UNAVAILABLE")
                if role in ("v5","v5second"):
                    defer=checked(ROOT/"reports/ML02/D4/V5原生延迟只列恢复映射补验绑定.json").read_bytes()
                    if digest(defer)!=V5_DEFER:raise Denied("VERSION")
                    u=json.loads(defer);old=self.data.get("attempts",u["previousDispatch"]);rel=self.data.get("releases",u["previousRelease"]);fd=checked(ROOT/u["previousFolder"])
                    if not(old and old["phase"]=="failed" and old["taskId"]==u["previousTask"] and old["releaseId"]==u["previousRelease"] and self.m.get("ml02Attempts",{}).get(u["previousKey"])==u["previousDispatch"] and rel and rel.get("process") and rel.get("locks") and rel.get("gpu")=="released" and not rel.get("pendingReasons") and digest(checked(fd/"build-status.txt").read_bytes())==u["previousLogSHA256"] and not checked(fd/"build-receipt.json").exists() and digest(checked(STAGES["v4"][1]/"build-receipt.json").read_bytes())==u["step4Receipt"]):raise Denied("UNAVAILABLE")
                if digest(checked(ROOT/"reports/ML02/D4/实际训练分桶数据边界CPU对照.json").read_bytes())!=json.loads(batch)["conditionalCPUControl"]:raise Denied("VERSION")
                pol=checked(ROOT/"reports/ML02/D4/V4-V5合成试训固定计划.json").read_bytes()
                if digest(pol)!=TRAIN_POLICY or digest(checked(ROOT/"reports/ML02/D3/D3双模型条件兼容验收.json").read_bytes())!=json.loads(pol)["stage3"]:raise Denied("VERSION")
                if not scoped_disk_reserve(role,shutil.disk_usage(Path.home()).free,shutil.disk_usage(ROOT).free,admission=True):raise Denied("DISK")
                import win32api
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<(17408 if role in ("v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',"booknativeprob","booknativeprob2","bookfitnative","bookcontrast139last",*MICRO_SPECS) else 18432)*1024**2:raise Denied("UNAVAILABLE",resource_reason="HOST_MEMORY")
            if role=="hc1r":
                quiet=checked(ROOT/"reports/ML02/D3/V3单副本空闲实测接续绑定.json").read_bytes()
                if digest(quiet)!=QUIET_POLICY:raise Denied("VERSION")
                u=json.loads(quiet);a=self.data.get("attempts",u["previousDispatch"]);r=self.data.get("releases",u["previousRelease"])
                if not(a and a["taskId"]==u["previousTask"] and a["phase"]=="failed" and a["releaseId"]==u["previousRelease"] and a.get("lastSupervisorPhase")=="reserved" and a.get("reasonCode")=="UNAVAILABLE" and self.m.get("ml02Attempts",{}).get(u["previousKey"])==u["previousDispatch"] and r and r.get("process") and r.get("locks") and r.get("gpu")=="unused" and not r.get("pendingReasons") and not checked(ROOT/"reports/ML02/D3/N0-RadixHC-one-copy-pair").exists() and digest(checked(STAGES["hc1"][1]/"build-receipt.json").read_bytes())==u["canonicalReceipt"]):raise Denied("UNAVAILABLE")
            if role in ("hc1","hc1r"):
                raw=checked(ROOT/"reports/ML02/D3/V3原厂单副本与临时预算绑定.json").read_bytes()
                if digest(raw)!=ONE_POLICY:raise Denied("VERSION")
                z=json.loads(raw);old=self.data.get("attempts",z["previousDispatch"]);rel=self.data.get("releases",z["previousRelease"])
                failed=STAGES["hr"][1]
                if not(old and old.get("phase")=="failed" and old["taskId"]==z["previousTask"] and old["releaseId"]==z["previousRelease"] and self.m.get("ml02Attempts",{}).get(run_key("hr"))==z["previousDispatch"] and rel and rel.get("process") and rel.get("locks") and rel.get("gpu")=="released" and rel.get("deviceEvidence",{}).get("verified") and not rel.get("pendingReasons")):raise Denied("UNAVAILABLE")
                if any(digest(checked(failed/n).read_bytes())!=h for n,h in z["rejectedFiles"].items()) or any(checked(failed/n).exists() for n in ("request-stdin.bin","technical-first-answer.json","build-receipt.json")):raise Denied("VERSION")
                if digest(checked(STAGES["oh"][1]/"build-receipt.json").read_bytes())!=z["referenceArmSHA256"] or digest(checked(STAGES["oh"][1]/"request-stdin.bin").read_bytes())!=z["wireSHA256"]:raise Denied("VERSION")
                if shutil.disk_usage(ROOT).free<97_000_000_000 or shutil.disk_usage(Path.home()).free<(137_000_000_000 if role=="hc1" else 97_000_000_000):raise Denied("DISK")
            if role in ("hc","oh","hr","hc1","hc1r"):
                param=checked(ROOT/"reports/ML02/D3/V3同源超连接单变量绑定.json").read_bytes()
                if digest(param)!=HC_POLICY:raise Denied("VERSION")
                plan=json.loads(param);old=self.data.get("attempts",plan["previousFailedDispatch"]);rel=self.data.get("releases",plan["previousRelease"])
                if not(old and old.get("phase")=="failed" and old.get("taskId")==plan["previousFailedTask"] and old.get("releaseId")==plan["previousRelease"]
                       and self.m.get("ml02Attempts",{}).get(run_key("n0r"))==plan["previousFailedDispatch"] and rel and rel.get("process") and rel.get("locks") and rel.get("gpu")=="released" and rel.get("deviceEvidence",{}).get("verified") and not rel.get("pendingReasons")
                       and digest(checked(ROOT/"reports/ML02/D3/N0同来源超连接兼容性CPU核验.json").read_bytes())==plan["staticProofSHA256"]):raise Denied("UNAVAILABLE")
            if role=="os":
                use=checked(ROOT/"reports/ML02/D3/V3原包O一次现场授权20261223T152314.json").read_bytes()
                if digest(use)!=O_ONCE:raise Denied("VERSION")
                u=json.loads(use);old=self.data.get("attempts",u["previousDispatch"]);rel=self.data.get("releases",u["previousRelease"])
                if not (u["role"]=="os" and u["uses"]==1 and self.m.get("ml02Attempts",{}).get(BINDING+":os:"+u["previousBinding"])==u["previousDispatch"]
                        and old and old.get("taskId")==u["previousTask"] and old.get("phase")=="failed"
                        and old.get("releaseId")==u["previousRelease"] and rel and rel.get("process") and rel.get("locks")
                        and rel.get("gpu")=="released" and rel.get("deviceEvidence",{}).get("verified") and not rel.get("pendingReasons")):raise Denied("UNAVAILABLE")
                archived=checked(ROOT/"reports/ML02/D3"/u["previousOutput"])
                if any(digest(checked(archived/n).read_bytes())!=d for n,d in u["previousFiles"].items()) or any(checked(archived/n).exists() for n in ("request-stdin.bin","technical-first-answer.json","build-receipt.json")):raise Denied("VERSION")
            if role in ("os","n0r","oh","hr","hc1r"):
                policy=checked(ROOT/"reports/ML02/D3/V3原生单次标准输入绑定.json").read_bytes()
                if digest(policy)!="cba77972156a10285b158d007cb18626022b5a4bee118a62a77c876692527dd3":raise Denied("VERSION")
                plan=json.loads(policy);old=self.data.get("attempts",plan["priorDispatch"]);rel=self.data.get("releases",plan["release"])
                if not(old and old.get("phase")=="failed" and old.get("releaseId")==plan["release"] and self.m.get("ml02Attempts",{}).get(run_key("o"))==plan["priorDispatch"] and rel and rel.get("process") and rel.get("locks") and rel.get("gpu")=="released" and rel.get("deviceEvidence",{}).get("verified")):raise Denied("UNAVAILABLE")
            if role=="v2p":
                f=checked(ROOT/"reports/ML02/D3/V2单变量加载补验绑定.json").read_bytes()
                if digest(f)!="282b1070750522325057b23520a27660235748351ae04603e1bdd48c1befe57e":raise Denied("VERSION")
                plan=json.loads(f);oid=self.m.get("ml02Attempts",{}).get(run_key("v2"));old=self.data.get("attempts",oid)
                release=self.data.get("releases",plan["release"])
                if not (oid==plan["previousAttempt"] and old and old.get("phase")=="failed" and old.get("releaseId")==plan["release"]
                        and release and release.get("process") and release.get("locks") and release.get("gpu")=="released"):raise Denied("UNAVAILABLE")
            if role in ("v2s","v2w","v2a","v2g"):
                filename,pin,previous={"v2s":("V2独立SSD补验绑定.json","0786f9ed84322a74c819ba5b04e492b57501844e3e147a4c8f185135ac9d97fe","v2p"),
                                       "v2w":("V2单进程工作集补验绑定.json","672f106aa90def9a656f3e9debd628e9a11a6f2d81deb43521d8512e12988f79","v2s"),
                                       "v2a":("V2精确适配位置绑定.json","2d51d895fcc3af8d0597c7812e7f30632bd805b5f1ffea1246b5a523f46be403","v2w"),
                                       "v2g":("V2原生检查点与模块驻留绑定.json","96e2acce03912f89e36ef6d12ea49e07c7c6b0f55de755b1a15b65b448bf9769","v2a")}[role]
                raw=checked(ROOT/"reports/ML02/D3"/filename).read_bytes()
                if digest(raw)!=pin:raise Denied("VERSION")
                plan=json.loads(raw);oid=self.m.get("ml02Attempts",{}).get(run_key(previous));old=self.data.get("attempts",oid)
                release=self.data.get("releases",plan["release"])
                if not (oid==plan["previousAttempt"] and old and old.get("phase")=="failed" and old.get("releaseId")==plan["release"] and old.get("taskId")==plan["task"]
                        and release and release.get("process") and release.get("locks") and release.get("gpu")=="released" and release.get("deviceEvidence",{}).get("verified") and not release.get("pendingReasons")):raise Denied("UNAVAILABLE")
                import win32api
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2:raise Denied("UNAVAILABLE")
            if role in ("os","n0r","oh","hr","hc1r"):
                import win32api
                if win32api.GlobalMemoryStatusEx()["AvailPhys"]<18432*1024**2:raise Denied("UNAVAILABLE")
            if role in ("bookfactg80pairgraph",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross"):
                # Both preflight and command admission run this original check under Center.lock.
                # Prior sealed roles retain their shared 30s deadline. Only the final sixth role
                # separates completed file verification from each fresh 30s observation, still bounded by the original exit margin.
                w=self.m.get("window")
                if self.m["slot"]not in IDLE or run_key(role)in self.m.get("ml02Attempts",{}) or (self.thread and self.thread.is_alive()):raise Denied("RELEASE_PENDING")
                why=self.window_reason()
                if why:raise Denied(why)
                if not w or w.get("scope")!=STAGES[role][0] or w.get("inputBinding")!=BINDING or w.get("exclusive")is not True or w.get("margin")!=600 or w["end"]-w["start"]!=(1800 if role=="bookfactg80pairgraph" else 2400) or self.window_clock[0]!=w["start"]:raise Denied("WINDOW_UNKNOWN")
                deadline=min(time.monotonic()+30,self.window_clock[1]-w["margin"]-self.delay) if role in ("bookfactg80pairgraph",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross") else self.window_clock[1]-2400+30
                idle_snapshot(30,role=role,not_after=deadline)
                why=self.window_reason()
                if why:raise Denied(why)
            elif role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix"):idle_snapshot(8,role=role)
            elif role in ("v2","v2p","v2s","v2w","v2a","v2g","v2probe130",'v2shared14',"o","os","n0r","oh","hr","hc1r","v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit"):idle_snapshot(8 if role in ("v2probe130",'v2shared14',"hc1r","v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit") else 0)
            if shutil.disk_usage(Path.home()).free<100_000_000_000:raise Denied("DISK")
            if not checked(WORKER).is_file():raise Denied("FEATURE_OFF",403)
            # N0 only, no training/GPU. Successful/partial N0 never overwrites an existing pack.
            if shutil.disk_usage(ROOT).free<(137_000_000_000 if role in ("n0","hc") else 50_000_000_000):raise Denied("DISK")
    def extension(self,cmd,signature):
        a=cmd["action"]; m=self.m
        if a not in ACTS:return super().extension(cmd,signature)
        role,verb=ACTS[a];scope=STAGES[role][0]
        if verb=="window":
            witness=current_clearance(self,self.task(),role) if role in (AA_ROLES[2],"grelation","grelationv2","bookg0","v2shared14","bookseen139diag") else None
            wall=time.time(); tick=time.monotonic(); duration=params(a)["seconds"]; end=wall+duration
            m.update(window=dict(start=wall,end=end,margin=WINDOW_PARAMS["margin"],exclusive=True,scope=scope,inputBinding=BINDING),
                     held=False,policy=m["policy"]+1,generation=m["generation"]+1)
            if witness:
                m["window"]["clearance"]=witness;m["ml02Seen139Clearance" if role=="bookseen139diag" else "ml02Shared14Clearance" if role=="v2shared14" else "ml02BookG0Clearance" if role=="bookg0" else "ml02AtomicRelationClearance" if role=="grelationv2" else "ml02RelationClearance" if role=="grelation" else "ml02CurrentClearance"]=witness
            self.window_clock=(wall,tick+duration,wall-tick);self.inhibit.clear()
            return self.receipt(cmd,signature,self.task())
        if role in (AA_ROLES[2],"grelation","grelationv2","bookg0","v2shared14","bookseen139diag"):
            rechecked=current_clearance(self,self.task(),role)
            if rechecked["device"]!=m["window"]["clearance"]["device"]:raise Denied("RELEASE_PENDING")
            m["window"]["admissionClearance"]=rechecked
            if role in ("grelationv2","bookg0","v2shared14","bookseen139diag"):
                # Inside Center.run's BEGIN IMMEDIATE: transfer the active uniqueness slot only.
                # Old task, receipt, immutable attempt body and times are never reclassified.
                db=self.data.db;ds=(SEEN139_OLD if role=="bookseen139diag" else SHARED14_OLD if role=="v2shared14" else BOOK_OLD if role=="bookg0" else AA_OLD)[0]
                if not db.in_transaction or list(map(tuple,db.execute("SELECT id,slot FROM attempts WHERE slot IS NOT NULL")))!=[(ds,1)]:raise Denied("RELEASE_PENDING")
                old_body=db.execute("SELECT body FROM attempts WHERE id=?",(ds,)).fetchone()[0]
                if digest(old_body.encode())!=(SEEN139_BODY if role=="bookseen139diag"else SHARED14_BODY if role=="v2shared14" else BOOK_BODY if role=="bookg0" else "c8bde11bfd958416e20e094e701701bb32739beb31bda33d78b23c989f14eb31"):raise Denied("RELEASE_PENDING")
                self.data.attempt(self.data.get("attempts",ds),ended=True)
                if tuple(db.execute("SELECT body,slot FROM attempts WHERE id=?",(ds,)).fetchone())!=(old_body,None):raise Denied("STORAGE_UNSAFE")
                m["window"]["admissionClearance"]["previousOccupancyOnly"]=ds
        # The controller's normal transaction owns all identities and the unique attempts(slot).
        t=dict(taskId=uid(),kind="ml02."+role,inputRef=BINDING,attemptId=1,taskRevision=0,checkpointRef=None,
               observedStep=0,durableStep=0,revoked=False,dispatch=uid(),phase="starting",heartbeatAt=None,
               reasonCode=None,operation=cmd["operationId"],progressUnit="one verified technical artifact",atomicReceiptVersion=1)
        m.update(current=t["taskId"],slot="reserved",release=None,ml02Attempts={**m.get("ml02Attempts",{}),run_key(role):t["dispatch"]})
        self.save_task(t,"reserved")
        attempt=dict(taskId=t["taskId"],attemptId=1,dispatch=t["dispatch"],generation=m["generation"],
                     policy=m["policy"],window=m["window"],startStep=1,at=now(),endedAt=None,heartbeatAt=None)
        self.data.attempt(attempt); op=self.receipt(cmd,signature,t,True); self.stop_at=None
        # Center.run holds its RLock across SQL commit. Worker checks the committed attempt
        # and receipt after acquiring that same lock, before it can create a process.
        self.thread=threading.Thread(target=self._unit,args=(attempt,cmd["operationId"],role),daemon=True)
        self.thread.start()
        return op
    def _unit(self,a,oid,role):
        scope,out,_=STAGES[role]
        child=None; fault=None; base_gpu=None;seen_pids=set();peak_gpu=0;peak_account=0;peak_rss=0;peak_private=0;samples=0;observed_limit=None;done=threading.Event()
        guard=threading.Thread(target=self.guard,args=(a,done),daemon=True)
        ident=[a["taskId"],a["attemptId"],a["dispatch"],a["generation"]]
        folder=self.data.runs/a["dispatch"]
        added=role in ("bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob","v2probe130",'v2shared14',"v5aligned","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative",*MICRO_SPECS,*AA_ROLES)
        before=0
        if added:
            for d in self.m.get("ml02Attempts",{}).values():
                if d==a["dispatch"]:continue
                old=self.data.get("attempts",d)
                if not old or not old.get("endedAt"):raise Denied("UNAVAILABLE")
                before+=max(0,old["endedAt"]-old["at"])
        aa_limit=None
        if role in AA_ROLES:
            first=self.data.get("attempts",self.m["ml02Attempts"][run_key(AA_ROLES[0])]) if role==AA_ROLES[1] else None
            aa_limit=ml02_time_limit(role,scope,BINDING,first_seconds=(first["endedAt"]-first["at"]) if first else None)
        single_fact_limit=ml02_time_limit(role,scope,BINDING) if role in SINGLE_FACT_ROLES else None
        def allowed():
            if single_fact_limit is not None and (time.time()-a["at"]>=(1800 if role in ("bookfact139train","bookfactg80native","bookfactg80pairgrad",*SINGLE_FACT_RESUME_ROLES) else 1200) or before+max(0,time.time()-a["at"])+600>=single_fact_limit):return False
            if aa_limit is not None and (time.time()-a["at"]>=600 or before+max(0,time.time()-a["at"])+600>=aa_limit):return False
            if role in MICRO_SPECS and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=MICRO_SPECS[role][2]):return False
            if role=="bookfitnative" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_NATIVE_LIMIT):return False
            if role=="bookcontrastg80native" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_G80_NATIVE_LIMIT):return False
            if role=="booknativeprob2" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_NATIVE_PROB2_LIMIT):return False
            if role=="booknativeprob" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_NATIVE_PROB_LIMIT):return False
            if role=="bookfitcpuprob" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_CPU_LIMIT):return False
            if role=="bookcontrastgroupmix" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_GROUPMIX_LIMIT):return False
            if role=="bookcontrastg80route" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_G80_ROUTE_LIMIT):return False
            if role=="bookcontrastcrosstail" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_CROSS_TAIL_LIMIT):return False
            if role=="bookcontrast80tail" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_EVAL80_TAIL_LIMIT):return False
            if role=="bookcontrastpairtail" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_PAIR_TAIL_LIMIT):return False
            if role=="bookcontrastpairprob" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_PAIR_LIMIT):return False
            if role in ("bookcontrastcomp88eval","bookcontrastsemantic88eval") and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=(CONTRAST_SEMANTIC_EVAL_LIMIT if role=="bookcontrastsemantic88eval" else CONTRAST_COMP_EVAL_LIMIT)):return False
            if role in ("bookcontrast96eval","bookcontrastcrosseval") and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=(CONTRAST_CROSS_EVAL_LIMIT if role=="bookcontrastcrosseval" else CONTRAST_EVAL96_LIMIT)):return False
            if role=="bookcontrast80eval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_EVAL80_LIMIT):return False
            if role=="bookcontrast64eval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_EVAL64_LIMIT):return False
            if role=="bookcontrast48eval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_EVAL48_LIMIT):return False
            if role=="bookcontrast32eval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_EVAL2_LIMIT):return False
            if role=="bookcontrast139eval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=CONTRAST_EVAL_LIMIT):return False
            if role in ("bookcontrastg0","bookcontrastteacher","bookcontrastteacher2") and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=(CONTRAST_TEACHER2_LIMIT if role=="bookcontrastteacher2" else CONTRAST_TEACHER_LIMIT if role=="bookcontrastteacher" else CONTRAST_G0_LIMIT)):return False
            if role=="bookseen139diag" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=SEEN139_DIAG_LIMIT):return False
            if role=="bookcoursebid139eval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=SHARED139_EVAL_LIMIT):return False
            if role=="bookcoursebideval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_BID_EVAL_LIMIT):return False
            if role=="bookcourseexpliciteval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_EXPLICIT_EVAL_LIMIT):return False
            if role=="bookcoursememfteval2" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_COURSE_MEMFT_EVAL2_LIMIT):return False
            if role=="bookcoursememfteval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_COURSE_MEMFT_EVAL_LIMIT):return False
            if role=="bookfitpublic" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_PUBLIC_LIMIT):return False
            if role=="bookfitmemfteval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_MEMFT_EVAL_LIMIT):return False
            if role=="bookfitfocuseval3" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_FOCUS_EVAL3_LIMIT):return False
            if role=="bookfitfocuseval2" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_FOCUS_EVAL2_LIMIT):return False
            if role=="bookfitfocuseval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_FOCUS_EVAL_LIMIT):return False
            if role=="bookfiteval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_EVAL_LIMIT):return False
            if role=="bookcourseeval" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_COURSE_EVAL_LIMIT):return False
            if role=="booklrseen2" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_LR_SEEN2_LIMIT):return False
            if role=="booklrseen" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_LR_SEEN_LIMIT):return False
            if role=="bookg130lr" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_LR_CLOSED_LIMIT):return False
            if role=="bookg130" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=GDN_CLOSED_LIMIT):return False
            if role in ("bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross") and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=(CONTRAST_CROSS_LIMIT if role=="bookcontrast139cross" else CONTRAST_SEMANTIC_LIMIT if role=="bookcontrast139semantic" else CONTRAST_COMPETITION_LIMIT)):return False
            if role=="bookcontrast139sixth" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_SIXTH_LIMIT):return False
            if role=="bookcontrast139fifth" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_FIFTH_LIMIT):return False
            if role=="bookcontrast139fourth" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_FOURTH_LIMIT):return False
            if role=="bookcontrast139last" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_LAST_LIMIT):return False
            if role=="bookcontrast139mid" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_MID_LIMIT):return False
            if role=="bookcontrast139third" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_THIRD_LIMIT):return False
            if role=="bookcontrast139continue" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_SECOND_LIMIT):return False
            if role=="bookcontrast139train" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=CONTRAST_FIRST_LIMIT):return False
            if role=="bookcoursebid139" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=SHARED139_LIMIT):return False
            if role=="bookcoursebidirectional" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_BID_LIMIT):return False
            if role=="bookcourseexplicit" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_EXPLICIT_COURSE_LIMIT):return False
            if role=="bookcoursememft" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_COURSE_MEMFT_LIMIT):return False
            if role=="bookfitmemft" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_MEMFT_LIMIT):return False
            if role=="bookfitfocus" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_FOCUS_LIMIT):return False
            if role=="bookfit" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_FIT_LIMIT):return False
            if role=="booktraincourse" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_COURSE_LIMIT):return False
            if role=="booktrain130lr" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_LR_TRAIN_LIMIT):return False
            if role=="booktrain130" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=GDN_TRAIN_LIMIT):return False
            if role=="v2shared14" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=SHARED14_LIMIT):return False
            if role=="v2probe130" and (time.time()-a["at"]>=600 or before+max(0,time.time()-a["at"])+600>=GDN_PROBE_LIMIT):return False
            if role=="bookcompare2" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=BOOK_COMPARE_LIMIT):return False
            if role=="booktrain2" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=21333):return False
            if role=="booktrain" and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=20106):return False
            if role=="bookseen" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=20571):return False
            if role=="bookg1" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=20465):return False
            if role=="bookg0" and (time.time()-a["at"]>=1200 or before+max(0,time.time()-a["at"])+600>=19413):return False
            if role in ("grelation","grelationv2") and (time.time()-a["at"]>=1800 or before+max(0,time.time()-a["at"])+600>=19235):return False
            if added and role not in ("bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob","v2probe130",'v2shared14',"grelation","grelationv2","v5microfocus","bookg0","bookg1","bookseen","bookcompare2","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative") and aa_limit is None and before+max(0,time.time()-a["at"])+600>=18000:return False  # preserve exit reserve even if a preceding tail was delayed
            t=self.task()
            return bool(t and t["dispatch"]==a["dispatch"] and t["kind"]=="ml02."+role and not t["revoked"]
                        and self.m["generation"]==a["generation"] and (self.m.get("window") or {}).get("scope")==scope
                        and not self.window_reason())
        with self.lock:
            if not self.data.get("operations",oid) or not self.data.get("attempts",a["dispatch"]):return
        low_since=None;stall_since=None;logsize=None;start_free=shutil.disk_usage(Path.home()).free;start_d=shutil.disk_usage(ROOT).free
        guard.start();position="reserved"
        try:
            checked(folder).mkdir()
            if role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix"):base_gpu=idle_snapshot(45,role=role)
            elif role in ("v2","v2p","v2s","v2w","v2a","v2g","v2probe130",'v2shared14',"o","os","n0r","oh","hr","hc1r","v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit"):base_gpu=idle_snapshot(45 if role in ("v2probe130",'v2shared14',"hc1r","v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit") else 0,role=role if role=="bookfactg80pairgraph" else None)
            with self.lock:
                if not allowed():raise Denied("REVOKED")
                position="create_bound_supervisor"
                child=self.worker=BoundChild(a["dispatch"],folder,script=WORKER)
                import win32job
                limits=win32job.QueryInformationJobObject(child.job,win32job.JobObjectExtendedLimitInformation)
                limits["BasicLimitInformation"]["LimitFlags"]|=win32job.JOB_OBJECT_LIMIT_JOB_MEMORY
                limits["JobMemoryLimit"]=24*1024**3
                win32job.SetInformationJobObject(child.job,win32job.JobObjectExtendedLimitInformation,limits)
                verifyLimit=win32job.QueryInformationJobObject(child.job,win32job.JobObjectExtendedLimitInformation)
                observed_limit=verifyLimit["JobMemoryLimit"]
                if observed_limit!=24*1024**3 or not (verifyLimit["BasicLimitInformation"]["LimitFlags"]&win32job.JOB_OBJECT_LIMIT_JOB_MEMORY):
                    raise Denied("UNAVAILABLE")
                a.update(pid=child.pid,birth=child.birth,jobLimitReadBack=observed_limit)
                with self.data.tx():self.data.attempt(a)
            with self.lock:
                if not allowed():raise Denied("REVOKED")
                permit=dict(command="bind",identity=ident,scope=scope,inputs=BINDING,until=a["window"]["end"],
                            budget=self.window_clock[1]-time.monotonic(),margin=a["window"]["margin"])
            position="bind"
            if child.ask(permit)!={"ready":ident} or lock_free(folder/"worker.lock"):raise Denied("START_FAILED")
            with self.lock:
                if not allowed():raise Denied("REVOKED")
                with self.data.tx():
                    self.m["slot"]="busy";t=self.task();t.update(phase="running",heartbeatAt=now())
                    self.save_task(t,"running");self.resolve(oid,"succeeded")
                position="start_dedicated_python"
                start=child.ask(dict(command="start",identity=ident))
                if start!={"started":ident}:raise Denied("START_FAILED")
            position="poll_dedicated_python"
            while True:
                with self.lock:
                    if not allowed():raise Denied("STOPPED")
                resp=child.ask(dict(command="poll",identity=ident))
                pids=own_pids(child.job);seen_pids.update(pids)
                limits=win32job.QueryInformationJobObject(child.job,win32job.JobObjectExtendedLimitInformation)
                peak_account=max(peak_account,int(limits["PeakJobMemoryUsed"]))
                rss,private=job_memory(child.job,pids);peak_rss=max(peak_rss,rss);peak_private=max(peak_private,private);samples+=1
                if max(peak_rss,peak_private)>24*1024**3:raise Denied("UNAVAILABLE")
                if role in ("v2s","v2w","v2a","v2g","v2probe130",'v2shared14',"n0","hc","hc1","os","n0r","oh","hr","hc1r","v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit"):
                    import win32api
                    avail=win32api.GlobalMemoryStatusEx()["AvailPhys"]
                    if role in ("v2probe130",'v2shared14',"v5aligned","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative",*MICRO_SPECS,*AA_ROLES) and avail<3*1024**3 and not a.get("lowMemoryPrewarned"):
                        with self.lock,self.data.tx():
                            a["lowMemoryPrewarned"]=True;self.data.event("memory_below_3GiB_warning",self.task())
                    low_since=(low_since or time.monotonic()) if avail<2*1024**3 else None
                    if (low_since and time.monotonic()-low_since>=10) or shutil.disk_usage(Path.home()).free<50_000_000_000 or start_free-shutil.disk_usage(Path.home()).free>50_000_000_000:
                        position="yield_resource_pressure";raise Denied("STOPPED")
                if role in ("v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit"):
                    free=shutil.disk_usage(Path.home()).free
                    if not scoped_disk_reserve(role,free,shutil.disk_usage(ROOT).free,start_d=start_d) or start_free-free>50_000_000_000:
                        position="yield_remaining_temporary_budget";raise Denied("STOPPED")
                if role in ("hc1","hc1r"):
                    free=shutil.disk_usage(Path.home()).free
                    if free<97_000_000_000 or start_free-free>40_000_000_000 or shutil.disk_usage(ROOT).free<97_000_000_000:
                        position="yield_disk_reserve";raise Denied("STOPPED")
                if role in ("n0","hc"):
                    disk=shutil.disk_usage(ROOT).free
                    if disk<97_000_000_000 or start_d-disk>40_000_000_000:
                        position="yield_disk_reserve";raise Denied("STOPPED")
                if base_gpu:
                    r=measurements(memory_io=(role in ("v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit")))
                    if role in ("v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit"):
                        # Aggregate system paging can include legitimate mapped reads. Require prolonged no progress too.
                        log=out/"build-status.txt";size=log.stat().st_size if log.exists() else None
                        stall_since=(stall_since or time.monotonic()) if size==logsize and r["pagingPages"]>=1024 else None
                        logsize=size
                        if stall_since and time.monotonic()-stall_since>=45:
                            position="yield_paging_without_progress";raise Denied("STOPPED")
                    # Own Windows GPU allocations, not total desktop use. Unidentified extra compute invalidates exclusivity.
                    position="verify_gpu_job_membership"
                    pids=account_gpu_members(child.job,pids,r);seen_pids.update(pids)
                    position="poll_dedicated_python"
                    peak_gpu=max(peak_gpu,sum(r["gpu"].get(i,0) for i in pids))
                    if role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix"):
                        position="verify_frozen_CPU_no_GPU"
                        cpu_eval_device_guard(base_gpu,pids,r)
                        position="poll_dedicated_python"
                    if peak_gpu>10*1024**3:
                        position="yield_gpu_budget";raise Denied("UNAVAILABLE")
                if resp.get("identity")!=ident:raise Denied("START_FAILED")
                if resp.get("state")=="error":
                    code=resp.get("exitCode")
                    if type(code) is int:position="dedicated_python_exit_"+str(code)
                    raise Denied("SAVE_FAILED")
                if resp.get("state")=="ready":
                    manifest=checked(out/"build-receipt.json");raw=manifest.read_bytes();v=json.loads(raw);h=resp.get("receipt")
                    if digest(raw)!=h or v.get("inputs")!=BINDING or v.get("scope")!=scope or v.get("identity")!=ident:
                        raise Denied("SAVE_FAILED")
                    if role=="env" and (v.get("sameJobAndEnvironment") is not True or v.get("cudaInitialized") is not False or v.get("modelLoads")!=0 or v.get("promptCalls")!=0):raise Denied("SAVE_FAILED")
                    if role=="hc1" and not(v.get("onlyVendorOneCopy") and v.get("all40TargetsAndScalesUnchanged") and v.get("headPayloadUnchanged") and v.get("physicalHcOverlaps")==0 and v.get("actualHcTensors")==168 and v.get("outputIsNotFinal") and v.get("temporaryPack")==str(one_copy_path(ident[2])) and 0<v["packBytes"]<=40_000_000_000 and one_copy_path(ident[2]).stat().st_size==v["packBytes"]):raise Denied("SAVE_FAILED")
                    if role in ("g0dev","g1dev","g0warm","g1warm","g0eager","g1eager"):
                        if not (v.get("arm")==role[:2].upper() and v.get("requests")==1 and v.get("blindCalls")==0 and v.get("optimizerSteps")==0 and v.get("actualAdapterTensors")==({"g0dev":0,"g1dev":80,"g0warm":0,"g1warm":80,"g0eager":0,"g1eager":80}[role]) and v.get("savedRawResultSha256")==digest(checked(out/"development-first-answer.json").read_bytes()) and v.get("stoppedNatively") and v.get("stopId") in (248044,248046) and not v.get("incomplete")):raise Denied("SAVE_FAILED")
                    if role=="gprob" and not(v.get("rows")==18 and v.get("completeCandidateScores")==54 and v.get("matchedPrompts")==9 and v.get("requests")==v.get("blindCalls")==v.get("optimizerSteps")==0 and v.get("maxRowSeconds",99)<60 and v.get("notFreeResponseAccuracy") is True and v.get("publicOutputSHA256")==digest(checked(out/"conditional-logprob.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="gdev192" and not(v.get("requests")==16 and v.get("armCounts")==[8,8] and v.get("matchedPrompts")==8 and v.get("outputCap")==192 and v.get("blindCalls")==v.get("optimizerSteps")==0 and v.get("maxSeconds",99)<60 and len(v.get("stopCounts",[]))==2 and v.get("original64Evaluation") is False and v.get("publicOutputSHA256")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="gdevcpu" and not (v.get("requests")==18 and v.get("blindCalls")==v.get("optimizerSteps")==0 and v.get("publicDev")==16 and len(v.get("stopIds",[]))==2 and all(x in (248044,248046) for x in v["stopIds"]) and v.get("maxSeconds",99)<60 and v.get("eosDev",-20)+v.get("lengthDev",-20)==16 and v.get("syntheticLogitDelta",0)>max(1e-6,10*v["baselineRepeatMax"]) and v.get("publicOutputSHA256")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="bookcompare2" and not(v.get("scopeSHA")==BOOK_COMPARE and v.get("frozenBeforeTraining")==BOOK_SECOND_EVAL and v.get("requests")==16 and v.get("causalReads")==32 and v.get("outputCap")==128 and v.get("actualAdapterTensors")==80 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeG2Change",0)>max(1e-6,10*v.get("nativeG1Return",100)) and v.get("nativeG1Final",100)<=1e-6 and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes()) and v.get("causalSHA")==digest(checked(out/"source-competition.jsonl").read_bytes()) and v.get("packedG2")==digest(checked(out/"checkpoint32-f32.gguf").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="bookseen" and not(v.get("scopeSHA")==BOOK_SEEN and v.get("requests")==v.get("causalReads")==8 and v.get("actualAdapterTensors")==80 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes()) and v.get("causalSHA")==digest(checked(out/"matched-original-targets.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="bookfitcpuprob" and not(v.get("scopeSHA")==GDN_FIT_CPU and v.get("nativeCPUForcedPaths")==8 and v.get("supervisedPositions")==80 and v.get("actualAdapterTensors")==260 and v.get("packedAdapterTensors")==200 and v.get("GDNCoordinateReadback")==90 and v.get("packedAdapterSHA")==GDN_FIT_PACK_SHA and v.get("adapterSHA")==json.loads(checked(BOOK_DIR/GDN_FIT_CPU_FILE).read_bytes())["adapter"] and v.get("sameNativeTraceSHA")==json.loads(checked(BOOK_DIR/GDN_FIT_CPU_FILE).read_bytes())["nativeTrace"] and v.get("nativeZeroFinal",100)<=1e-6 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==v.get("requests")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("observationsSHA")==digest(checked(out/"fit-target-competition.jsonl").read_bytes()) and v.get("noGeneralizationClaim")):raise Denied("SAVE_FAILED")
                    if role in ("bookfactg0","bookfactg1","bookfactnewg0","bookfactg80",*SINGLE_FACT_BALANCE_EVAL_ROLES):
                        q,_=single_fact_balance_evaluation_identity(role)if role in SINGLE_FACT_BALANCE_EVAL_ROLES else single_fact_followup_evaluation_identity(role)if role in SINGLE_FACT_FOLLOWUP_ROLES else single_fact_evaluation_identity(role);n=v.get("requests");obs=checked(out/"independent-observations.jsonl");att=checked(out/"independent-attempts.jsonl");ar=[json.loads(x)for x in obs.read_text("utf8").splitlines()];ai=[json.loads(x)for x in att.read_text("utf8").splitlines()]
                        trained=role in ("bookfactg1","bookfactg80",*SINGLE_FACT_BALANCE_EVAL_ROLES);adapter=q["adapter"]if trained else None;scopeid=single_fact_identity(role);arm=q["roleArm"]
                        identrow=lambda x:(x["ordinal"],x["arm"],x["adapter_sha256"],x["promptSHA256"],x["input_token_sha256"])
                        if not(type(n)is int and 0<=n<=8 and len(ar)==len(ai)==n and v.get("plannedRequests")==8 and v.get("completedOrdinals")==list(range(n)) and v.get("unattemptedOrdinals")==list(range(n,8)) and v.get("fullPanel")is(n==8) and [(x["ordinal"],x["arm"],x["adapter_sha256"])for x in ar]==[(i,arm,adapter)for i in range(n)] and [identrow(x)for x in ar]==[identrow(x)for x in ai] and len({x["input_token_sha256"]for x in ar})==n and all(len(x["raw_tokens"])<=128 and x["elapsed_s"]<60 for x in ar) and v.get("scopeSHA")==scopeid and v.get("inputSHA")==q["inputSHA"] and v.get("adapterSHA")==adapter and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"),v.get("sharedDirectPairs"))==((278,218,90,9)if trained else(0,0,0,0)) and v.get("outputCap")==128 and v.get("optimizerSteps")==v.get("originalHoldoutCalls")==v.get("peak_cuda_bytes")==peak_gpu==0 and v.get("blindCalls")==n and v.get("formalTraining")is False and v.get("noD4AcceptanceClaim")is True and v.get("observationsSHA")==digest(obs.read_bytes())and v.get("attemptsSHA")==digest(att.read_bytes()) and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and samples>0):raise Denied("SAVE_FAILED")
                        if role in SINGLE_FACT_BALANCE_EVAL_ROLES and n!=8:raise Denied("SAVE_FAILED")
                        if role=="bookfactbalanceg96":
                            prior=checked(STAGES["bookfactbalanceg80"][1]/"independent-attempts.jsonl")
                            if [(x["ordinal"],x["promptSHA256"],x["input_token_sha256"])for x in ai]!=[(x["ordinal"],x["promptSHA256"],x["input_token_sha256"])for x in map(json.loads,prior.read_text("utf8").splitlines())]:raise Denied("SAVE_FAILED")
                        if trained:
                            pack=checked(STAGES["bookfactg80"][1]/"checkpoint80-f32.gguf")if role=="bookfactbalanceg80"else checked(out/("checkpoint96-f32.gguf"if role=="bookfactbalanceg96"else "checkpoint80-f32.gguf"if role=="bookfactg80"else "matched16-f32.gguf"))
                            if pack.stat().st_size!=82_099_296 or digest(pack.read_bytes())!=v.get("packedAdapterSHA") or v.get("nativeChange",0)<=1e-6:raise Denied("SAVE_FAILED")
                        elif v.get("packedAdapterSHA")is not None or v.get("nativeChange")!=0:raise Denied("SAVE_FAILED")
                    if role=="bookcontrastgroupmix":
                        q,rows,refs,sources=contrast_groupmix_identity();ob=checked(out/"development-observations.jsonl");at=checked(out/"development-attempts.jsonl");pack=checked(out/"G96-only-GDN-from-G80-f32.gguf");obs=[json.loads(x)for x in ob.read_text("utf8").splitlines()];ats=[json.loads(x)for x in at.read_text("utf8").splitlines()]
                        want=[(r["id"],"G139",e["prefixSHA"],q["mixedPackSHA"])for r,e in zip(rows,refs)]
                        if [(r["id"],r["arm"],r["input_token_sha256"],r["adapter_sha256"])for r in obs]!=want or [(r["id"],r["arm"],r["inputSHA"],r["adapterSHA"])for r in ats]!=want or not all(len(x["raw_tokens"])<=128 and x["elapsed_s"]<60 for x in obs) or pack.stat().st_size!=q["packBytes"] or digest(pack.read_bytes())!=q["mixedPackSHA"]:raise Denied("SAVE_FAILED")
                        if not(v.get("scopeSHA")==CONTRAST_GROUPMIX and v.get("developmentSHA")==q["developmentSHA"] and v.get("requests")==v.get("plannedRequests")==len(obs)==len(ats)==8 and v.get("mixedIdentity")==v.get("packedAdapterSHA")==q["mixedPackSHA"] and v.get("packedAdapterTensors")==v.get("actualTensorReadbackCount")==218 and v.get("groupPhysicalFrom80")==120 and v.get("groupPhysicalFrom96")==98 and v.get("source80Pack")==q["sourceAdapters"]["G80"]["pack"] and v.get("source96Pack")==q["sourceAdapters"]["G96"]["pack"] and v.get("sourcesUnchanged") is True and v.get("wholeMixedReadback")is True and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==peak_gpu==0 and v.get("outputCap")==128 and samples>0 and v.get("observationsSHA")==digest(ob.read_bytes()) and v.get("attemptsSHA")==digest(at.read_bytes()) and v.get("developerOnly") is True and v.get("oldArmsNotResent") is True and v.get("old80D05NotScored") is True and v.get("noD4Acceptance") is True):raise Denied("SAVE_FAILED")
                    if role=="bookcontrastg80route":
                        import math
                        q,_,pack=contrast_g80_route_identity();ob=checked(out/"first-token-prefills.jsonl");at=checked(out/"first-token-attempts.jsonl");rows=[json.loads(x)for x in ob.read_text("utf8").splitlines()];ats=[json.loads(x)for x in at.read_text("utf8").splitlines()]
                        want=[(x["id"],x["prefixSHA"],q["adapter"],x["firstTarget"],x["alternative"])for x in q["rows"]];keys=("id","inputSHA","adapterSHA","correctToken","alternativeToken")
                        if [tuple(x[k]for k in keys)for x in rows]!=want or [tuple(x[k]for k in keys)for x in ats]!=want or not all(all(math.isfinite(x[k])for k in ("correctLogP","alternativeLogP","margin","seconds")) and abs(x["margin"]-(x["correctLogP"]-x["alternativeLogP"]))<1e-6 and 0<=x["argmaxId"]<248320 and 1<=x["correctRank"]<=248320 and 1<=x["alternativeRank"]<=248320 and x["seconds"]<60 for x in rows):raise Denied("SAVE_FAILED")
                        if not(v.get("scopeSHA")==CONTRAST_G80_ROUTE and v.get("semanticPrefills")==len(rows)==len(ats)==4 and v.get("requests")==v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==peak_gpu==0 and v.get("actualAdapterTensors")==278 and v.get("packedAdapterTensors")==218 and v.get("adapterSHA")==q["adapter"] and v.get("packedAdapterSHA")==q["cpuPack"]==digest(checked(pack).read_bytes()) and v.get("scopeNativeDiagnostic")==q["nativeConclusion"] and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and samples>0 and v.get("observationsSHA")==digest(ob.read_bytes()) and v.get("attemptsSHA")==digest(at.read_bytes()) and v.get("noGeneration") is True and v.get("noPack")is True and v.get("noD4Acceptance")is True):raise Denied("SAVE_FAILED")
                    if role=="bookcontrastcrosstail":
                        q,rows,refs,pack=contrast_cross_tail_identity();ob=checked(out/"development-observations.jsonl");at=checked(out/"development-attempts.jsonl")
                        obs=[json.loads(x)for x in ob.read_text("utf8").splitlines()];attempts=[json.loads(x)for x in at.read_text("utf8").splitlines()];want=[(r["id"],"G139",e["prefixSHA"],q["adapter"])for r,e in zip(rows,refs)]
                        if not(v.get("scopeSHA")==CONTRAST_CROSS_TAIL and v.get("developmentSHA")==q["developmentSHA"] and v.get("requests")==v.get("plannedRequests")==len(obs)==len(attempts)==7 and [(r["id"],r["arm"],r["input_token_sha256"],r["adapter_sha256"])for r in obs]==want and [(r["id"],r["arm"],r["inputSHA"],r["adapterSHA"])for r in attempts]==want and all(len(r["raw_tokens"])<=128 and r["elapsed_s"]<60 for r in obs) and v.get("packedAdapterTensors")==218 and v.get("packedAdapterSHA")==q["oldNativePackSHA"]==digest(checked(pack).read_bytes()) and v.get("adapterSHA")==q["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==peak_gpu==0 and v.get("outputCap")==128 and samples>0 and v.get("observationsSHA")==digest(ob.read_bytes()) and v.get("attemptsSHA")==digest(at.read_bytes()) and v.get("developerOnly") and v.get("oldAnyAttemptNotResent") and v.get("historicalFailureUnchanged") and v.get("reusedSameNativePack") and v.get("noFullEightClaim") and v.get("unknownAttemptNoAnswer")=="D01" and v.get("oldObservationsSHA")==q["oldObservationsSHA"] and v.get("oldAttemptsSHA")==q["oldAttemptsSHA"]):raise Denied("SAVE_FAILED")
                    if role=="bookcontrast80tail":
                        q,rows,refs,pack=contrast_eval80_tail_identity();ob=checked(out/"development-observations.jsonl");at=checked(out/"development-attempts.jsonl")
                        obs=[json.loads(x)for x in ob.read_text("utf8").splitlines()];attempts=[json.loads(x)for x in at.read_text("utf8").splitlines()];want=[(r["id"],"G139",e["prefixSHA"],q["adapter"])for r,e in zip(rows,refs)]
                        if not(v.get("scopeSHA")==CONTRAST_EVAL80_TAIL and v.get("developmentSHA")==q["developmentSHA"] and v.get("requests")==v.get("plannedRequests")==len(obs)==len(attempts)==3 and [(r["id"],r["arm"],r["input_token_sha256"],r["adapter_sha256"])for r in obs]==want and [(r["id"],r["arm"],r["inputSHA"],r["adapterSHA"])for r in attempts]==want and all(len(r["raw_tokens"])<=128 and r["elapsed_s"]<60 for r in obs) and v.get("packedAdapterTensors")==218 and v.get("packedAdapterSHA")==q["oldNativePackSHA"]==digest(checked(pack).read_bytes()) and v.get("adapterSHA")==q["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==peak_gpu==0 and v.get("outputCap")==128 and samples>0 and v.get("observationsSHA")==digest(ob.read_bytes()) and v.get("attemptsSHA")==digest(at.read_bytes()) and v.get("developerOnly") and v.get("oldAnyAttemptNotResent") and v.get("historicalFailureUnchanged") and v.get("reusedSameNativePack") and v.get("noFullEightClaim") and v.get("unknownAttemptNoAnswer")=="D05" and v.get("oldObservationsSHA")==q["oldObservationsSHA"] and v.get("oldAttemptsSHA")==q["oldAttemptsSHA"]):raise Denied("SAVE_FAILED")
                    if role in ("bookfactg80causal","bookfactbalanceg96causal"):
                        import math
                        q,_,_,_=single_fact_causal_identity(role);ob=checked(out/"paired-causal.jsonl");at=checked(out/"paired-attempts.jsonl");rows=list(map(json.loads,ob.read_text("utf8").splitlines()));ats=list(map(json.loads,at.read_text("utf8").splitlines()))
                        keys=("id","arm","candidate","inputSHA","adapterSHA");want=[(e["id"],"G96"if role=="bookfactbalanceg96causal"else "G80",o["source"],e["prefixSHA"],q["adapter"])for e in q["rows"]for o in e["choices"]];targets=[o["targetIds"]for e in q["rows"]for o in e["choices"]]
                        if [tuple(x[k]for k in keys)for x in rows]!=want or [tuple(x[k]for k in keys)for x in ats]!=want or any(x["targetIds"]!=t or len(x["logp"])!=len(t) or len(x["targetRanks"])!=len(t) or len(x["argmaxIds"])!=len(t) or not all(math.isfinite(y)for y in x["logp"]) or abs(x["total"]-sum(x["logp"]))>1e-8 or abs(x["body"]-sum(x["logp"][:-1]))>1e-8 for x,t in zip(rows,targets)):raise Denied("SAVE_FAILED")
                        if not(v.get("scopeSHA")==single_fact_identity(role) and v.get("requests")==0 and v.get("causalReads")==len(rows)==8 and v.get("supervisedPositions")==sum(map(len,targets))==80 and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"),v.get("sharedDirectPairs"))==(278,218,90,9) and v.get("packedAdapterSHA")==q["pack"] and v.get("adapterSHA")==q["adapter"] and v.get("nativeChange",0)>1e-6 and max(v.get("nativeZeroRepeat",2),v.get("nativeZeroFinal",2))<=1e-6 and v.get("causalSHA")==digest(ob.read_bytes()) and v.get("attemptsSHA")==digest(at.read_bytes()) and v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==peak_gpu==0 and v.get("formalTraining")is False and v.get("noD4Acceptance")is True):raise Denied("SAVE_FAILED")
                    if role in ("bookcontrastpairprob","bookcontrastpairtail"):
                        import math
                        q,_,_=contrast_pair_tail_identity()if role=="bookcontrastpairtail"else contrast_pair_identity();ob=checked(out/"paired-causal.jsonl");at=checked(out/"paired-attempts.jsonl")
                        rows=[json.loads(x)for x in ob.read_text("utf8").splitlines()];ats=[json.loads(x)for x in at.read_text("utf8").splitlines()]
                        want=[(e["id"],arm,o["id"],e["prefixSHA"],q["adapters"][arm]["adapter"])for e in q["rows"]for arm in q["arms"]for o in e["options"]]
                        keys=("id","arm","candidate","inputSHA","adapterSHA")
                        if len(rows)!=q["paths"] or len(ats)!=q["paths"] or [tuple(x[k]for k in keys)for x in rows]!=want or [tuple(x[k]for k in keys)for x in ats]!=want:raise Denied("SAVE_FAILED")
                        expected=[o["targetIds"]for e in q["rows"]for arm in q["arms"]for o in e["options"]]
                        if any(x["targetIds"]!=ids or len(x["logp"])!=len(ids) or len(x["targetRanks"])!=len(ids) or len(x["argmaxIds"])!=len(ids) or not all(math.isfinite(y)for y in x["logp"]) or abs(x["total"]-sum(x["logp"]))>1e-8 or abs(x["body"]-sum(x["logp"][:-1]))>1e-8 for x,ids in zip(rows,expected)):raise Denied("SAVE_FAILED")
                        if not(v.get("scopeSHA")== (CONTRAST_PAIR_TAIL if role=="bookcontrastpairtail"else CONTRAST_PAIR) and v.get("requests")==0 and v.get("causalReads")==q["paths"] and v.get("supervisedPositions")==sum(len(x)for x in expected)==q["supervisedPositions"] and v.get("sharedPrefixMaxLogPDelta")<=1e-5 and v.get("actualAdapterTensors")==v.get("secondaryActualAdapterTensors")==278 and v.get("packedAdapterTensors")==v.get("secondaryPackedAdapterTensors")==218 and v.get("GDNCoordinateReadback")==90 and v.get("sharedDirectPairs")==9 and v.get("adapterSHA")==q["adapters"]["G80"]["adapter"] and v.get("packedAdapterSHA")==q["adapters"]["G80"]["pack"] and v.get("secondaryAdapterSHA")==q["adapters"]["G96"]["adapter"] and v.get("secondaryPackedSHA")==q["adapters"]["G96"]["pack"] and min(v.get("nativeChange",0),v.get("secondaryNativeChange",0),v.get("adapterDifference",0))>1e-6 and max(v.get("nativeZeroRepeat",2),v.get("secondaryNativeZero",2),v.get("nativeZeroFinal",2))<=1e-6 and digest(ob.read_bytes())==v.get("causalSHA") and digest(at.read_bytes())==v.get("attemptsSHA") and v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==0 and v.get("formalTraining")is False and v.get("noD4Acceptance") is True and v.get("historicalFailuresUnchanged") is True):raise Denied("SAVE_FAILED")
                    if role in ("bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval"):
                        semantic_eval=role=="bookcontrastsemantic88eval";comp_eval=semantic_eval or role=="bookcontrastcomp88eval";cross_eval=role=="bookcontrastcrosseval";sixth_eval=cross_eval or role=="bookcontrast96eval";fifth_eval=role=="bookcontrast80eval";fourth_eval=role=="bookcontrast64eval";third_eval=role=="bookcontrast48eval";second_eval=role=="bookcontrast32eval";q,rows,refs=contrast_comp_eval_identity(semantic_eval)if comp_eval else contrast_eval96_identity(cross_eval)if sixth_eval else contrast_eval80_identity()if fifth_eval else contrast_eval64_identity()if fourth_eval else contrast_eval48_identity()if third_eval else contrast_eval2_identity()if second_eval else contrast_eval_identity();ob=checked(out/"development-observations.jsonl");at=checked(out/"development-attempts.jsonl")
                        obs=[json.loads(x)for x in ob.read_text("utf8").splitlines()];attempts=[json.loads(x)for x in at.read_text("utf8").splitlines()];want=[(r["id"],"G139",e["prefixSHA"],q["adapter"])for r,e in zip(rows,refs)]
                        if not(v.get("scopeSHA")== ((CONTRAST_SEMANTIC_EVAL if semantic_eval else CONTRAST_COMP_EVAL) if comp_eval else (CONTRAST_CROSS_EVAL if cross_eval else CONTRAST_EVAL96) if sixth_eval else CONTRAST_EVAL80 if fifth_eval else CONTRAST_EVAL64 if fourth_eval else CONTRAST_EVAL48 if third_eval else CONTRAST_EVAL2 if second_eval else CONTRAST_EVAL) and v.get("developmentSHA")==q["developmentSHA"] and v.get("requests")==v.get("plannedRequests")==len(obs)==len(attempts)==8 and [(r["id"],r["arm"],r["input_token_sha256"],r["adapter_sha256"])for r in obs]==want and [(r["id"],r["arm"],r["inputSHA"],r["adapterSHA"])for r in attempts]==want and all(len(r["raw_tokens"])<=128 and r["elapsed_s"]<60 for r in obs) and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"),v.get("sharedDirectPairs"))==(278,218,90,9) and v.get("packedAdapterSHA")==digest(checked(out/("checkpoint88-semantic-f32.gguf"if semantic_eval else "checkpoint88-competition-f32.gguf"if comp_eval else "checkpoint96-cross-f32.gguf"if cross_eval else "checkpoint96-f32.gguf"if sixth_eval else "checkpoint80-f32.gguf"if fifth_eval else "checkpoint64-f32.gguf"if fourth_eval else "checkpoint48-f32.gguf"if third_eval else "checkpoint32-f32.gguf"if second_eval else "matched16-f32.gguf")).read_bytes()) and v.get("adapterSHA")==q["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==peak_gpu==0 and v.get("outputCap")==128 and samples>0 and v.get("observationsSHA")==digest(ob.read_bytes()) and v.get("attemptsSHA")==digest(at.read_bytes()) and v.get("developerOnly") and v.get("oldG0NotResent") and (not second_eval or v.get("historicalSaveFailedUnchanged")and v.get("oldG0And16NotResent")and v.get("artifactProof")==CONTRAST_SECOND_PROOF) and (not third_eval or v.get("historicalFailuresUnchanged") and v.get("oldG0And16And32NotResent") and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF) and (not fourth_eval or v.get("historicalFailuresUnchanged") and v.get("oldG0And16And32And48NotResent") and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("prior48QualityResult")==CONTRAST_EVAL48_RESULT) and (not fifth_eval or v.get("historicalFailuresUnchanged") and v.get("oldG0And16And32And48And64NotResent") and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("prior64QualityResult")==CONTRAST_EVAL64_RESULT) and (not sixth_eval or v.get("historicalFailuresUnchanged") and v.get("oldG0And16And32And48And64And80NotResent") and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("prior80QualityResult")==CONTRAST_EVAL80_RESULT and v.get("prior80D05Unanswered") is True) and (not comp_eval or v.get("historicalFailuresUnchanged") and v.get("oldAllArmsNotResent") and v.get("sameDoseOrdinary88NotEvaluated") and v.get("competitionDiagnosticProof")==CONTRAST_PAIR_RESULT and v.get("previous96Quality")==CONTRAST_EVAL96_RESULT) and (not semantic_eval or v.get("semanticPriorFailure")==CONTRAST_COMP_FAILURE and v.get("semanticPriorEval")==CONTRAST_COMP_EVAL) and (not cross_eval or v.get("crossCourseSpec")==CONTRAST_CROSS and v.get("oldAllArmsNotResent") and v.get("crossCourseStaticSHA")==q["crossCourseStaticSHA"] and v.get("priorSemanticFailure")==CONTRAST_SEMANTIC_FAILURE)):raise Denied("SAVE_FAILED")
                    if role in ("bookcontrastg0","bookcontrastteacher","bookcontrastteacher2"):
                        teacher2=role=="bookcontrastteacher2";teacher=teacher2 or role=="bookcontrastteacher";q,rows,refs=contrast_teacher_identity(teacher2)if teacher else contrast_g0_identity();output_cap=q["outputCap"]if teacher else 128;ob=checked(out/"development-observations.jsonl");at=checked(out/"development-attempts.jsonl")
                        obs=[json.loads(x)for x in ob.read_text("utf8").splitlines()];attempts=[json.loads(x)for x in at.read_text("utf8").splitlines()]
                        want=[(r["id"],"G0",e["prefixSHA"],None)for r,e in zip(rows,refs)]
                        if not(v.get("scopeSHA")==((CONTRAST_TEACHER2 if teacher2 else CONTRAST_TEACHER) if teacher else CONTRAST_G0) and (v.get("factsSHA")==q["factsSHA"] and v.get("trainingSHA")==q["trainingSHA"] and v.get("teacherQualificationOnly") and v.get("noTeacherCache") if teacher else v.get("developmentSHA")==q["developmentSHA"]) and v.get("requests")==v.get("plannedRequests")==len(obs)==len(attempts)==(4 if teacher else 8) and [(r["id"],r["arm"],r["input_token_sha256"],r["adapter_sha256"])for r in obs]==want and [(r["id"],r["arm"],r["inputSHA"],None)for r in attempts]==want and all(len(r["raw_tokens"])<=output_cap and r["elapsed_s"]<60 for r in obs) and v.get("actualAdapterTensors")==v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==peak_gpu==0 and v.get("adapterSHA") is None and v.get("outputCap")==output_cap and samples>0 and v.get("observationsSHA")==digest(ob.read_bytes()) and v.get("attemptsSHA")==digest(at.read_bytes()) and v.get("developerOnly")):raise Denied("SAVE_FAILED")
                    if role=="bookseen139diag":
                        q,_=seen139_diagnostic_identity();n=len(v.get("completedRows",[]));rows=q["rows"][:n];want=[(e["id"],arm,e["prefixSHA"],None if arm=="G0"else q["adapters"][arm]["adapter"])for e in rows for arm in q["arms"]]
                        ob=checked(out/"seen-free.jsonl");co=checked(out/"seen-targets.jsonl");att=checked(out/"seen-attempts.jsonl")
                        fr=[json.loads(x)for x in ob.read_text("utf8").splitlines()];ca=[json.loads(x)for x in co.read_text("utf8").splitlines()];at=[json.loads(x)for x in att.read_text("utf8").splitlines()]
                        if not(0<=n<=4 and v.get("completedRows")==[e["id"]for e in rows] and v.get("scopeSHA")==SEEN139_DIAG and peak_gpu==0 and samples>0 and v.get("requests")==v.get("causalReads")==len(want)==len(fr)==len(ca)==3*n and v.get("supervisedPositions")==3*sum(len(e["target"])for e in rows) and [(r["id"],r["arm"],r["input_token_sha256"],r["adapter_sha256"])for r in fr]==want and [(r["id"],r["arm"],r["inputSHA"],r["adapterSHA"])for r in ca]==want and [(r["kind"],r["id"],r["arm"],r["inputSHA"],r["adapterSHA"])for r in at]==[(kind,*k)for k in want for kind in ("free","causal")] and all(len(f["raw_tokens"])<=128 and f["elapsed_s"]<60 and r["targetIds"]==e["target"] and [r[k]for k in ("source","fact","eot")]==[e[k]for k in ("source","fact","eot")] and len(r["logp"])==len(r["targetRanks"])==len(r["argmaxIds"])==len(e["target"])for j,(f,r)in enumerate(zip(fr,ca))for e in [rows[j//3]]) and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"),v.get("secondaryActualAdapterTensors"),v.get("secondaryPackedAdapterTensors"),v.get("sharedDirectPairs"))==(260,200,90,278,218,9) and v.get("packedAdapterSHA")==q["adapters"]["G130"]["pack"] and v.get("adapterSHA")==q["adapters"]["G130"]["adapter"] and v.get("secondaryPackedSHA")==q["adapters"]["G139"]["pack"] and v.get("secondaryAdapterSHA")==q["adapters"]["G139"]["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("secondaryNativeZero",100),v.get("nativeZeroFinal",100))<=1e-6 and min(v.get("nativeChange",0),v.get("secondaryNativeChange",0),v.get("adapterDifference",0))>1e-6 and v.get("optimizerSteps")==v.get("blindCalls")==v.get("peak_cuda_bytes")==0 and v.get("outputCap")==128 and v.get("observationsSHA")==digest(ob.read_bytes()) and v.get("causalSHA")==digest(co.read_bytes()) and v.get("attemptsSHA")==digest(att.read_bytes()) and v.get("noGeneralizationClaim")):raise Denied("SAVE_FAILED")
                    if role=="bookcoursebid139eval":
                        q,_=shared139_evaluation_identity();n=v.get("soloRows");obs=checked(out/"independent-observations.jsonl");atp=checked(out/"independent-attempts.jsonl");ar=[json.loads(s)for s in obs.read_text("utf8").splitlines()];ai=[json.loads(s)for s in atp.read_text("utf8").splitlines()]
                        fixed=[(i,"G139",q["adapter"])for i in range(n)]if type(n)is int and 0<=n<=15 else []
                        ident=lambda r:(r["ordinal"],r["arm"],r["adapter_sha256"],r["promptSHA256"],r["input_token_sha256"])
                        if not(type(n)is int and 0<=n<=15 and peak_gpu==0 and samples>0 and v.get("scopeSHA")==SHARED139_EVAL and v.get("inputSHA")==q["inputSHA"] and v.get("plannedRequests")==15 and v.get("requests")==v.get("blindCalls")==len(ar)==len(ai)==n and v.get("fullPanel")is(n==15) and v.get("completedOrdinals")==list(range(n)) and v.get("unattemptedOrdinals")==list(range(n,15)) and [(r["ordinal"],r["arm"],r["adapter_sha256"])for r in ar]==fixed and [ident(r)for r in ar]==[ident(r)for r in ai] and len({r["input_token_sha256"]for r in ar})==n and v.get("outputCap")==128 and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"),v.get("sharedDirectPairs"))==(278,218,90,9) and v.get("packedAdapterSHA")==q["expectedNativePack"]==digest(checked(out/"matched16-f32.gguf").read_bytes()) and v.get("adapterSHA")==q["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and v.get("optimizerSteps")==v.get("originalHoldoutCalls")==v.get("peak_cuda_bytes")==0 and v.get("observationsSHA")==digest(obs.read_bytes()) and v.get("attemptsSHA")==digest(atp.read_bytes()) and v.get("noD4AcceptanceClaim") and v.get("independentExplorationOnly") and v.get("priorG0And130NotResent") and all(len(r["raw_tokens"])<=128 and r["elapsed_s"]<60 for r in ar)):raise Denied("SAVE_FAILED")
                    if role=="bookcoursebideval":
                        q,_=bidirectional_evaluation_identity();n=v.get("pairedRows");obs=checked(out/"independent-observations.jsonl");atp=checked(out/"independent-attempts.jsonl");ar=[json.loads(s)for s in obs.read_text("utf8").splitlines()];ai=[json.loads(s)for s in atp.read_text("utf8").splitlines()]
                        fixed=[(i,arm,adapter)for i in range(n)for arm,adapter in (("G0",None),("G1",q["adapter"]))]if type(n)is int and 0<=n<=15 else []
                        ident=lambda r:(r["ordinal"],r["arm"],r["adapter_sha256"],r["promptSHA256"],r["input_token_sha256"])
                        if not(type(n)is int and 0<=n<=15 and peak_gpu==0 and samples>0 and v.get("scopeSHA")==GDN_BID_EVAL and v.get("inputSHA")==q["inputSHA"] and v.get("plannedRequests")==30 and v.get("requests")==v.get("blindCalls")==len(ar)==len(ai)==2*n and v.get("fullPanel")is (n==15) and v.get("completedOrdinals")==list(range(n)) and v.get("unattemptedOrdinals")==list(range(n,15)) and [(r["ordinal"],r["arm"],r["adapter_sha256"])for r in ar]==fixed and [ident(r)for r in ar]==[ident(r)for r in ai] and all(ar[i]["input_token_sha256"]==ar[i+1]["input_token_sha256"] and ar[i]["promptSHA256"]==ar[i+1]["promptSHA256"]for i in range(0,len(ar),2)) and len({r["input_token_sha256"]for r in ar})==n and v.get("outputCap")==128 and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"))==(260,200,90) and v.get("packedAdapterSHA")==q["expectedNativePack"]==digest(checked(out/"matched16-f32.gguf").read_bytes()) and v.get("adapterSHA")==q["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and v.get("optimizerSteps")==v.get("originalHoldoutCalls")==v.get("peak_cuda_bytes")==0 and v.get("observationsSHA")==digest(obs.read_bytes()) and v.get("attemptsSHA")==digest(atp.read_bytes()) and v.get("noD4AcceptanceClaim") and v.get("independentExplorationOnly") and all(len(r["raw_tokens"])<=128 and r["elapsed_s"]<60 for r in ar)):raise Denied("SAVE_FAILED")
                    if role=="bookcourseexpliciteval":
                        q=json.loads(checked(BOOK_DIR/GDN_EXPLICIT_EVAL_FILE).read_bytes());n=v.get("publicRows",0);obs=checked(out/"public-observations.jsonl");checks=v.get("additionalNativeChecks",[]);actual=[json.loads(s)for s in obs.read_text("utf8").splitlines()]
                        want=[(ref["id"],arm,ref["nativePrefix"],adapter)for ref in q["rows"][:n]for arm,adapter in (("G0",None),("GEQUAL16",q["equal16"]["adapter"]),("GFACT16",q["explicit"]["GFACT16"]["adapter"]),("GFACT32",q["explicit"]["GFACT32"]["adapter"]))]
                        if not(peak_gpu==0 and samples>0 and v.get("scopeSHA")==GDN_EXPLICIT_EVAL and v.get("plannedRequests")==32 and type(n)is int and 4<=n<=8 and v.get("requests")==len(actual)==len(want)==4*n and v.get("completedRows")==[r["id"]for r in q["rows"][:n]] and v.get("unattemptedRows")==[r["id"]for r in q["rows"][n:]] and [(a["id"],a["arm"],a["input_token_sha256"],a["adapter_sha256"])for a in actual]==want and v.get("outputCap")==128 and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"))==(260,200,90) and v.get("packedAdapterSHA")==q["equal16"]["pack"] and v.get("fact16PackedSHA")==digest(checked(out/"matched16-f32.gguf").read_bytes()) and v.get("fact32PackedSHA")==digest(checked(out/"checkpoint32-f32.gguf").read_bytes()) and v.get("adapterSHA")==q["equal16"]["adapter"] and v.get("fact16AdapterSHA")==q["explicit"]["GFACT16"]["adapter"] and v.get("fact32AdapterSHA")==q["explicit"]["GFACT32"]["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and len(checks)==2 and all(m["zero"]<=1e-6 and min(m["change"],m["difference"],m["equalDifference"])>1e-6 for m in checks) and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("observationsSHA")==digest(obs.read_bytes()) and v.get("noD4AcceptanceClaim")):raise Denied("SAVE_FAILED")
                    if role in ("bookcoursememfteval","bookcoursememfteval2"):
                        retry=role=="bookcoursememfteval2";q=json.loads(checked(BOOK_DIR/(GDN_COURSE_MEMFT_EVAL2_FILE if retry else GDN_COURSE_MEMFT_EVAL_FILE)).read_bytes());n=v.get("publicRows",0);obs=checked(out/"public-observations.jsonl");checks=v.get("additionalNativeChecks",[]);actual=[json.loads(s)for s in obs.read_text("utf8").splitlines()]
                        want=[(ref["id"],arm,ref["nativePrefix"],adapter)for ref in q["rows"][:n]for arm,adapter in (("G0",None),("GEQUAL16",q["equal16"]["adapter"]),("GMEMFT16",q["dynamic"]["GMEMFT16"]["adapter"]),("GMEMFT32",q["dynamic"]["GMEMFT32"]["adapter"]))]
                        if not(peak_gpu==0 and samples>0 and v.get("scopeSHA")==(GDN_COURSE_MEMFT_EVAL2 if retry else GDN_COURSE_MEMFT_EVAL) and v.get("plannedRequests")==32 and type(n)is int and 4<=n<=8 and v.get("requests")==len(actual)==len(want)==4*n and v.get("completedRows")==[r["id"]for r in q["rows"][:n]] and v.get("unattemptedRows")==[r["id"]for r in q["rows"][n:]] and [(a["id"],a["arm"],a["input_token_sha256"],a["adapter_sha256"])for a in actual]==want and v.get("outputCap")==128 and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"))==(260,200,90) and v.get("packedAdapterSHA")==q["equal16"]["pack"] and v.get("memft16PackedSHA")==digest(checked(out/"matched16-f32.gguf").read_bytes()) and v.get("memft32PackedSHA")==digest(checked(out/"checkpoint32-f32.gguf").read_bytes()) and v.get("adapterSHA")==q["equal16"]["adapter"] and v.get("memft16AdapterSHA")==q["dynamic"]["GMEMFT16"]["adapter"] and v.get("memft32AdapterSHA")==q["dynamic"]["GMEMFT32"]["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("nativeZeroFinal",100))<=1e-6 and v.get("nativeChange",0)>1e-6 and len(checks)==2 and all(m["zero"]<=1e-6 and min(m["change"],m["difference"],m["equalDifference"])>1e-6 for m in checks) and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("observationsSHA")==digest(obs.read_bytes()) and v.get("noD4AcceptanceClaim")):raise Denied("SAVE_FAILED")
                    if role=="bookfitpublic":
                        q=json.loads(checked(BOOK_DIR/GDN_FIT_PUBLIC_FILE).read_bytes())
                        if not(peak_gpu==0 and samples>0 and v.get("scopeSHA")==GDN_FIT_PUBLIC and v.get("requests")==12 and v.get("publicRows")==4 and v.get("outputCap")==128 and (v.get("actualAdapterTensors"),v.get("packedAdapterTensors"),v.get("GDNCoordinateReadback"))==(260,200,90) and v.get("packedAdapterSHA")==q["focus"]["packedAdapter"] and v.get("memftPackedAdapterSHA")==q["memft"]["packedAdapter"] and v.get("adapterSHA")==q["focus"]["adapter"] and v.get("memftAdapterSHA")==q["memft"]["adapter"] and max(v.get("nativeZeroRepeat",100),v.get("memftNativeZero",100),v.get("nativeZeroFinal",100))<=1e-6 and min(v.get("nativeChange",0),v.get("memftNativeChange",0),v.get("adapterDifference",0))>1e-6 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes()) and v.get("noD4AcceptanceClaim")):raise Denied("SAVE_FAILED")
                    if role=="bookfitmemfteval" and not(peak_gpu==0 and samples>0 and v.get("scopeSHA")==GDN_FIT_MEMFT_EVAL and v.get("requests")==8 and v.get("knownRows")==4 and v.get("outputCap")==128 and v.get("actualAdapterTensors")==260 and v.get("packedAdapterTensors")==200 and v.get("GDNCoordinateReadback")==90 and v.get("packedAdapterSHA")==digest(checked(out/"matched16-f32.gguf").read_bytes()) and v.get("nativeZeroFinal",100)<=1e-6 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("adapterSHA")==json.loads(checked(BOOK_DIR/GDN_FIT_MEMFT_EVAL_FILE).read_bytes())["adapter"] and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes()) and v.get("noGeneralizationClaim")):raise Denied("SAVE_FAILED")
                    if role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3") and not(peak_gpu==0 and samples>0 and v.get("scopeSHA")==(GDN_FIT_FOCUS_EVAL3 if role=="bookfitfocuseval3" else GDN_FIT_FOCUS_EVAL2 if role=="bookfitfocuseval2" else GDN_FIT_FOCUS_EVAL) and v.get("requests")==8 and v.get("knownRows")==4 and v.get("outputCap")==128 and v.get("actualAdapterTensors")==260 and v.get("packedAdapterTensors")==200 and v.get("GDNCoordinateReadback")==90 and v.get("packedAdapterSHA")==digest(checked(out/"matched16-f32.gguf").read_bytes()) and v.get("nativeZeroFinal",100)<=1e-6 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("adapterSHA")==json.loads(checked(BOOK_DIR/(GDN_FIT_FOCUS_EVAL3_FILE if role=="bookfitfocuseval3" else GDN_FIT_FOCUS_EVAL2_FILE if role=="bookfitfocuseval2" else GDN_FIT_FOCUS_EVAL_FILE)).read_bytes())["adapter"] and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes()) and v.get("noGeneralizationClaim")):raise Denied("SAVE_FAILED")
                    if role=="bookfiteval" and not(v.get("scopeSHA")==GDN_FIT_EVAL and v.get("requests")==8 and v.get("knownRows")==4 and v.get("outputCap")==128 and v.get("actualAdapterTensors")==260 and v.get("packedAdapterTensors")==200 and v.get("GDNCoordinateReadback")==90 and v.get("packedAdapterSHA")==GDN_FIT_PACK_SHA and v.get("nativeZeroFinal",100)<=1e-6 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("adapterSHA")==json.loads(checked(BOOK_DIR/GDN_FIT_EVAL_FILE).read_bytes())["adapter"] and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes()) and v.get("noGeneralizationClaim")):raise Denied("SAVE_FAILED")
                    if role=="bookcourseeval" and not(v.get("scopeSHA")==GDN_COURSE_EVAL and v.get("requests")==12 and v.get("closedCalls")==4 and v.get("publicCalls")==8 and v.get("closedCap")==64 and v.get("publicCap")==128 and v.get("actualAdapterTensors")==260 and v.get("packedAdapterTensors")==200 and v.get("GDNCoordinateReadback")==90 and v.get("packedAdapterSHA")==GDN_COURSE_PACK_SHA and v.get("nativeZeroFinal",100)<=1e-6 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("adapterSHA")==json.loads(checked(BOOK_DIR/GDN_COURSE_EVAL_FILE).read_bytes())["adapter"] and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role in ("booklrseen","booklrseen2") and not(v.get("scopeSHA")==(GDN_LR_SEEN2 if role=="booklrseen2"else GDN_LR_SEEN) and v.get("requests")==8 and v.get("causalReads")==32 and v.get("outputCap")==128 and v.get("actualAdapterTensors")==260 and v.get("packedAdapterTensors")==200 and v.get("GDNCoordinateReadback")==90 and v.get("packedAdapterSHA")==GDN_LR_CLOSED_PACK_SHA and v.get("nativeZeroFinal",100)<=1e-6 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("adapterSHA")==json.loads(checked(BOOK_DIR/(GDN_LR_SEEN2_FILE if role=="booklrseen2"else GDN_LR_SEEN_FILE)).read_bytes())["adapter"] and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes()) and v.get("causalSHA")==digest(checked(out/"source-competition.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role in ("bookg130","bookg130lr") and not(v.get("scopeSHA")== (GDN_LR_CLOSED if role=="bookg130lr"else GDN_CLOSED) and v.get("requests")==4 and v.get("actualAdapterTensors")==260 and v.get("packedAdapterTensors")==200 and v.get("GDNCoordinateReadback")==90 and v.get("packedAdapterSHA")== (GDN_LR_CLOSED_PACK_SHA if role=="bookg130lr"else GDN_CLOSED_PACK_SHA) and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("adapterSHA")==json.loads(checked(BOOK_DIR/(GDN_LR_CLOSED_FILE if role=="bookg130lr"else GDN_CLOSED_FILE)).read_bytes())["adapter"] and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="bookg1" and not(v.get("scopeSHA")==BOOK_G1 and v.get("requests")==4 and v.get("actualAdapterTensors")==80 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("nativeChange",0)>max(1e-6,10*v.get("nativeZeroRepeat",100)) and v.get("adapterSHA")==json.loads(checked(BOOK_DIR/BOOK_G1_FILE).read_bytes())["adapter"] and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role in ("bookfit","bookfitfocus","bookfitmemft") and not(v.get("intentionalOverfitOnly") and v.get("uniqueTrainingRows")==4 and v.get("eachTrainingExposures")==16 and v.get("fitStatic")==GDN_FIT_STATIC and v.get("fitSourceCourse")==GDN_COURSE and v.get("book130Spec")==v.get("bookTrainingSpec")==GDN_FIT and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*16 and not v.get("newCorpus") and v.get("noGeneralizationClaim") and v.get("expandedLocations")==130 and v.get("original130ZeroDelta") and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,17)) and v.get("optimizerStateMatrices")==260 and v.get("realFreeResponses")==0 and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("consumedTrainingRows")==json.loads(checked(BOOK_DIR/GDN_FIT_FILE).read_bytes())["nativeOrder"] and len(set(v["consumedTrainingRows"]))==4 and all(v["consumedTrainingRows"].count(k)==16 for k in set(v["consumedTrainingRows"])) and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and all(v.get("firstActualBGradientByFamily",{}).get(k,0)>0 and v.get("firstActualBUpdateByFamily",{}).get(k,0)>0 for k in ("self_attn","in_proj_qkv","in_proj_z","out_proj"))):raise Denied("SAVE_FAILED")
                    if role in ("bookcoursebidirectional","bookcoursebid139"):
                        new=role=="bookcoursebid139";q,_,_=bidirectional_course();marks=v.get("nativeCEBatches",[]);used=v.get("consumedTrainingRows",[])
                        if not(v.get("bidirectionalSpec")==v.get("bookTrainingSpec")==GDN_BID and v.get("book130Spec")==(SHARED139 if new else GDN_BID) and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticValidation"] and v.get("eventFactsSHA")==q["factSpec"] and v.get("equalWeightNativeCE") is True and v.get("uniqueTrainingRows")==64 and v.get("eachTrainingExposures")==v.get("completedEpochs")==1 and v.get("plannedSteps")==v.get("effectiveSteps")==16 and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,17)) and len(used)==len(set(used))==64 and used==q["nativeOrder"] and len(marks)==len(v.get("finiteMicrobatchLosses",[]))==64 and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrder"]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][i//4] and all(m["denominator"]==q["accumulationDenominators"][i//4]for m in marks[i:i+4])for i in range(0,64,4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*16 and v.get("optimizerStateMatrices")== (278 if new else 260) and v.get("original130ZeroDelta") and v.get("expandedLocations")== (139 if new else 130) and v.get("realFreeResponses")==0 and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("newCorpus") and v.get("noExtraForward") and v.get("noCPT") and not v.get("memftOTOnly") and all(v.get("firstActualBGradientByFamily",{}).get(k,0)>0 and v.get("firstActualBUpdateByFamily",{}).get(k,0)>0 for k in ("self_attn","in_proj_qkv","in_proj_z","out_proj"))):raise Denied("SAVE_FAILED")
                    if role=="bookcontrast139last":
                        execution,q,_,_=contrast_last_course();n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[])
                        if not(n==48 and v.get("contrastThirdSpec")==CONTRAST_THIRD and v.get("contrastMidSpec")==CONTRAST_MID and v.get("contrastLastSpec")==v.get("book130Spec")==CONTRAST_LAST and v.get("priorStep44Receipt")==execution["priorReceipt"] and v.get("finalRemainingRows")==16 and v.get("actualRemainingThirdEpoch") and v.get("contrastSecondSpec")==CONTRAST_SECOND and v.get("bookTrainingSpec")==CONTRAST_FIRST and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("thirdExposureNotNewData") and v.get("contrastFirstSpec")==CONTRAST_FIRST and v.get("preparedSHA")==CONTRAST_PREP and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==44 and v.get("plannedSteps")==48 and v.get("completedEpochs")==n//16 and v.get("updatedSteps")==list(range(45,n+1)) and len(used)==n*4 and used[:176]==q["nativeOrders"][0]+q["nativeOrders"][1]+q["nativeOrders"][2][:48] and used[176:]==q["nativeOrders"][2][48:] and len(used[176:])==len(set(used[176:]))==len(marks)==len(v.get("finiteMicrobatchLosses",[]))==(n-44)*4 and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][2][48:]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][2][12+i//4] and all(m["denominator"]==q["accumulationDenominators"][2][12+i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==v.get("restoredAdapterValuesChecked")==v.get("contrastResumeOptimizerReadback")==278 and v.get("restoredOptimizerAndSchedulerAt")==44 and v.get("nativeRNGReadback") and v.get("contrastResumeSchedulerReadback") and v.get("restoredExisting139") and v.get("secondExposureNotNewData") and v.get("original130ZeroDelta")is False and v.get("newCorpus")is False and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE") and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(48,n+1,4)) and all(0<r["actualActiveBlockSeconds"]<=r["elapsed"] for r in points) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==48 or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*(point["step"]-44) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                    if role=="bookcontrast139mid":
                        execution,q,_,_=contrast_mid_course();n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[])
                        if not(n in (40,44,48) and v.get("contrastThirdSpec")==CONTRAST_THIRD and v.get("contrastMidSpec")==v.get("book130Spec")==CONTRAST_MID and v.get("priorStep36Receipt")==execution["priorReceipt"] and v.get("actualRemainingThirdEpoch") and v.get("contrastSecondSpec")==CONTRAST_SECOND and v.get("bookTrainingSpec")==CONTRAST_FIRST and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("thirdExposureNotNewData") and v.get("contrastFirstSpec")==CONTRAST_FIRST and v.get("preparedSHA")==CONTRAST_PREP and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==36 and v.get("plannedSteps")==48 and v.get("completedEpochs")==n//16 and v.get("updatedSteps")==list(range(37,n+1)) and len(used)==n*4 and used[:144]==q["nativeOrders"][0]+q["nativeOrders"][1]+q["nativeOrders"][2][:16] and used[144:]==q["nativeOrders"][2][16:16+(n-36)*4] and len(used[144:])==len(set(used[144:]))==len(marks)==len(v.get("finiteMicrobatchLosses",[]))==(n-36)*4 and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][2][16:16+(n-36)*4]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][2][4+i//4] and all(m["denominator"]==q["accumulationDenominators"][2][4+i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==v.get("restoredAdapterValuesChecked")==v.get("contrastResumeOptimizerReadback")==278 and v.get("restoredOptimizerAndSchedulerAt")==36 and v.get("nativeRNGReadback") and v.get("contrastResumeSchedulerReadback") and v.get("restoredExisting139") and v.get("secondExposureNotNewData") and v.get("original130ZeroDelta")is False and v.get("newCorpus")is False and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE") and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(40,n+1,4)) and all(0<r["actualActiveBlockSeconds"]<=r["elapsed"] for r in points) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==48 or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*(point["step"]-36) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                    if role in ("bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross"):
                        cross=role=="bookcontrast139cross";semantic=role=="bookcontrast139semantic";competition=semantic or role=="bookcontrast139competition";competition_spec=CONTRAST_SEMANTIC if semantic else CONTRAST_COMPETITION;execution,q,_,_=contrast_cross_course()if cross else contrast_competition_course(semantic)if competition else contrast_sixth_course();bucket="crossActualBuckets"if cross else "competitionActualBuckets"if competition else "sixthActualBuckets";n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[])
                        if not(n in ((84,88)if competition else (84,88,92,96)) and ((v.get("contrastCrossSpec")==v.get("book130Spec")==CONTRAST_CROSS and v.get("referenceSixthSpec")==CONTRAST_SIXTH and v.get("priorOriginalTrainingSHA")==execution["priorOriginalTrainingSHA"] and v.get("bookTrainingSHA")==q["trainingSHA"] and v.get("historicalOriginalEpochs")==5 and v.get("historicalOriginalRows")==320 and v.get("newCourseCompletedRows")==4*(n-80) and v.get("newCourseCompletedEpochs")== (n-80)//16 and v.get("independentAudit")==execution["independentAudit"] and v.get("noTeacherCache") and v.get("noPreferenceTraining"))if cross else (v.get("contrastCompetitionSpec")==v.get("book130Spec")==competition_spec and v.get("referenceSixthSpec")==CONTRAST_SIXTH)if competition else v.get("contrastSixthSpec")==v.get("book130Spec")==CONTRAST_SIXTH) and v.get("contrastFifthSpec")==CONTRAST_FIFTH and v.get("contrastFourthSpec")==CONTRAST_FOURTH and v.get("contrastSecondSpec")==CONTRAST_SECOND and v.get("bookTrainingSpec")== (CONTRAST_CROSS if cross else CONTRAST_FIRST) and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("sixthExposureNotNewData")is (not cross) and v.get("priorStep80Receipt")==execution["priorReceipt"] and v.get(bucket)==execution["plannedNativeBuckets"][:(n-80)*4] and v.get("contrastFirstSpec")==CONTRAST_FIRST and v.get("preparedSHA")==CONTRAST_PREP and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==80 and v.get("plannedSteps")==execution["plannedStop"] and v.get("completedEpochs")==n//16 and v.get("updatedSteps")==list(range(81,n+1)) and len(used)==n*4 and used[:320]==[k for ep in q["nativeOrders"][:5]for k in ep] and used[320:]==q["nativeOrders"][5][:(n-80)*4] and len(used[320:])==len(set(used[320:]))==len(marks)==len(v.get("finiteMicrobatchLosses",[]))==(n-80)*4 and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][5][:(n-80)*4]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][5][i//4] and all(m["denominator"]==q["accumulationDenominators"][5][i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==v.get("restoredAdapterValuesChecked")==v.get("contrastResumeOptimizerReadback")==278 and v.get("restoredOptimizerAndSchedulerAt")==80 and v.get("nativeRNGReadback") and v.get("contrastResumeSchedulerReadback") and v.get("restoredExisting139") and v.get("secondExposureNotNewData")is (not cross) and v.get("original130ZeroDelta")is False and v.get("newCorpus")is cross and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE")is (not competition) and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(84,n+1,4)) and all(0<r["actualActiveBlockSeconds"]<=r["elapsed"]for r in points) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==execution["plannedStop"] or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*(point["step"]-80) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                        for j,point in enumerate(points):
                            if point["step"]==execution["plannedStop"]:continue
                            intervals=[x["actualActiveBlockSeconds"]for x in points[:j+1]]
                            observed=v[bucket][:point["consumedRows"]]
                            selected,steady=contrast_fourth_intervals(intervals,observed,execution["plannedNativeBuckets"],execution["estimateBlockSeconds"])
                            if point.get("actualIntervals")!=intervals or point.get("chosenIntervals")!=selected or point.get("steadyAfterRealInitial")is not steady or point.get("allRemainingNativeShapesCovered")!=(set(execution["plannedNativeBuckets"][len(observed):])<=set(observed[:16])) or point.get("nextBlockFits")!=contrast_next_checkpoint_fits(point["elapsed"],selected,execution["estimateBlockSeconds"],execution["activity"],execution["saveAllowance"],execution["conservativeFactor"]):raise Denied("SAVE_FAILED")
                        if competition:
                            comp=v.get("competitionRows",[]);paired={r["id"]:r for r in execution["pairedRows"]};ordered=execution["selectedActualIDs"][:(n-80)*4]
                            if not(v.get("nativeEqualWeightCEComponentPreserved") and v.get("explicitCompetitionOnly") and v.get("competitionDiagnosticProof")==CONTRAST_PAIR_RESULT and v.get("competitionWeight")==1.0 and len(comp)==len(marks) and [m["id"]for m in comp]==ordered and [m["signature"]for m in comp]==used[320:] and comp[0]["witness"] and all(m["targets"]==r["targets"] and m["denominator"]==r["denominator"]for m,r in zip(comp,marks)) and v.get("competitionPairedRows")==sum(x in paired for x in ordered) and v.get("competitionPositions")==sum(len(paired[x]["positions"])for x in ordered if x in paired) and v.get("competitionNegativeTerms")==sum(len(p["negative"])for x in ordered if x in paired for p in paired[x]["positions"]) and v.get("minimumCoverageReached")is (n==88)):raise Denied("SAVE_FAILED")
                            for m in comp:
                                row=paired.get(m["id"])
                                if row:
                                    if m["positions"]!=len(row["positions"]) or m["negativeTerms"]!=sum(len(e["negative"])for e in row["positions"]) or not m["addedLoss"]>0:raise Denied("SAVE_FAILED")
                                elif m["positions"]!=0 or m["negativeTerms"]!=0 or m["addedLoss"]!=0:raise Denied("SAVE_FAILED")
                            if n==88 and (v["competitionPairedRows"],v["competitionPositions"],v["competitionNegativeTerms"])!=((6,26,26)if semantic else (7,12,14)):raise Denied("SAVE_FAILED")
                            if semantic and not(v.get("semanticFieldCompetition")and v.get("semanticPriorFailure")==CONTRAST_COMP_FAILURE and v.get("semanticUnknownU03NativeCEOnly")and v.get("semanticActualMass")==sum(paired[x]["mass"]for x in ordered if x in paired) and v.get("semanticActualFields")=={k:sum(e["field"]==k for x in ordered if x in paired for e in paired[x]["positions"])for k in execution["semanticFieldCoverage"]}):raise Denied("SAVE_FAILED")
                    if role=="bookcontrast139fifth":
                        execution,q,_,_=contrast_fifth_course();n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[])
                        if not(n in (68,72,76,80) and v.get("contrastFifthSpec")==v.get("book130Spec")==CONTRAST_FIFTH and v.get("contrastFourthSpec")==CONTRAST_FOURTH and v.get("contrastSecondSpec")==CONTRAST_SECOND and v.get("bookTrainingSpec")==CONTRAST_FIRST and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("fifthExposureNotNewData") and v.get("priorStep64Receipt")==execution["priorReceipt"] and v.get("fifthActualBuckets")==execution["plannedNativeBuckets"][:(n-64)*4] and v.get("contrastFirstSpec")==CONTRAST_FIRST and v.get("preparedSHA")==CONTRAST_PREP and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==64 and v.get("plannedSteps")==80 and v.get("completedEpochs")==n//16 and v.get("updatedSteps")==list(range(65,n+1)) and len(used)==n*4 and used[:256]==[k for ep in q["nativeOrders"][:4]for k in ep] and used[256:]==q["nativeOrders"][4][:(n-64)*4] and len(used[256:])==len(set(used[256:]))==len(marks)==len(v.get("finiteMicrobatchLosses",[]))==(n-64)*4 and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][4][:(n-64)*4]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][4][i//4] and all(m["denominator"]==q["accumulationDenominators"][4][i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==v.get("restoredAdapterValuesChecked")==v.get("contrastResumeOptimizerReadback")==278 and v.get("restoredOptimizerAndSchedulerAt")==64 and v.get("nativeRNGReadback") and v.get("contrastResumeSchedulerReadback") and v.get("restoredExisting139") and v.get("secondExposureNotNewData") and v.get("original130ZeroDelta")is False and v.get("newCorpus")is False and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE") and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(68,n+1,4)) and all(0<r["actualActiveBlockSeconds"]<=r["elapsed"]for r in points) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==80 or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*(point["step"]-64) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                        for j,point in enumerate(points):
                            if point["step"]==80:continue
                            intervals=[x["actualActiveBlockSeconds"]for x in points[:j+1]]
                            observed=v["fifthActualBuckets"][:point["consumedRows"]]
                            selected,steady=contrast_fourth_intervals(intervals,observed,execution["plannedNativeBuckets"],execution["estimateBlockSeconds"])
                            if point.get("actualIntervals")!=intervals or point.get("chosenIntervals")!=selected or point.get("steadyAfterRealInitial")is not steady or point.get("allRemainingNativeShapesCovered")!=(set(execution["plannedNativeBuckets"][len(observed):])<=set(observed[:16])) or point.get("nextBlockFits")!=contrast_next_checkpoint_fits(point["elapsed"],selected,execution["estimateBlockSeconds"],execution["activity"],execution["saveAllowance"],execution["conservativeFactor"]):raise Denied("SAVE_FAILED")
                    if role=="bookcontrast139fourth":
                        execution,q,_,_=contrast_fourth_course();n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[])
                        if not(n in (52,56,60,64) and v.get("contrastFourthSpec")==v.get("book130Spec")==CONTRAST_FOURTH and v.get("contrastSecondSpec")==CONTRAST_SECOND and v.get("bookTrainingSpec")==CONTRAST_FIRST and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("fourthExposureNotNewData") and v.get("priorStep48Receipt")==execution["priorReceipt"] and v.get("fourthActualBuckets")==execution["plannedNativeBuckets"][:(n-48)*4] and v.get("contrastFirstSpec")==CONTRAST_FIRST and v.get("preparedSHA")==CONTRAST_PREP and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==48 and v.get("plannedSteps")==64 and v.get("completedEpochs")==n//16 and v.get("updatedSteps")==list(range(49,n+1)) and len(used)==n*4 and used[:192]==[k for ep in q["nativeOrders"][:3]for k in ep] and used[192:]==q["nativeOrders"][3][:(n-48)*4] and len(used[192:])==len(set(used[192:]))==len(marks)==len(v.get("finiteMicrobatchLosses",[]))==(n-48)*4 and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][3][:(n-48)*4]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][3][i//4] and all(m["denominator"]==q["accumulationDenominators"][3][i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==v.get("restoredAdapterValuesChecked")==v.get("contrastResumeOptimizerReadback")==278 and v.get("restoredOptimizerAndSchedulerAt")==48 and v.get("nativeRNGReadback") and v.get("contrastResumeSchedulerReadback") and v.get("restoredExisting139") and v.get("secondExposureNotNewData") and v.get("original130ZeroDelta")is False and v.get("newCorpus")is False and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE") and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(52,n+1,4)) and all(0<r["actualActiveBlockSeconds"]<=r["elapsed"]for r in points) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==64 or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*(point["step"]-48) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                        for j,point in enumerate(points):
                            if point["step"]==64:continue
                            intervals=[x["actualActiveBlockSeconds"]for x in points[:j+1]]
                            observed=v["fourthActualBuckets"][:point["consumedRows"]]
                            selected,steady=contrast_fourth_intervals(intervals,observed,execution["plannedNativeBuckets"],execution["estimateBlockSeconds"])
                            if point.get("actualIntervals")!=intervals or point.get("chosenIntervals")!=selected or point.get("steadyAfterRealInitial")is not steady or point.get("allRemainingNativeShapesCovered")!=(set(execution["plannedNativeBuckets"][len(observed):])<=set(observed[:16])) or point.get("nextBlockFits")!=contrast_next_checkpoint_fits(point["elapsed"],selected,execution["estimateBlockSeconds"],execution["activity"],execution["saveAllowance"],execution["conservativeFactor"]):raise Denied("SAVE_FAILED")
                    if role=="bookcontrast139third":
                        _,q,_,_=contrast_third_course();n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[])
                        if not(n in (36,40,44,48) and v.get("contrastThirdSpec")==v.get("book130Spec")==CONTRAST_THIRD and v.get("contrastSecondSpec")==CONTRAST_SECOND and v.get("bookTrainingSpec")==CONTRAST_FIRST and v.get("sourceArtifactProof")==CONTRAST_SECOND_PROOF and v.get("sourceEvaluationProof")==CONTRAST_EVAL2_PROOF and v.get("thirdExposureNotNewData") and v.get("contrastFirstSpec")==CONTRAST_FIRST and v.get("preparedSHA")==CONTRAST_PREP and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==32 and v.get("plannedSteps")==48 and v.get("completedEpochs")==n//16 and v.get("updatedSteps")==list(range(33,n+1)) and len(used)==n*4 and used[:128]==q["nativeOrders"][0]+q["nativeOrders"][1] and used[128:]==q["nativeOrders"][2][:(n-32)*4] and len(used[128:])==len(set(used[128:]))==len(marks)==len(v.get("finiteMicrobatchLosses",[]))==(n-32)*4 and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][2][:(n-32)*4]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][2][i//4] and all(m["denominator"]==q["accumulationDenominators"][2][i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==v.get("restoredAdapterValuesChecked")==v.get("contrastResumeOptimizerReadback")==278 and v.get("restoredOptimizerAndSchedulerAt")==32 and v.get("nativeRNGReadback") and v.get("contrastResumeSchedulerReadback") and v.get("restoredExisting139") and v.get("secondExposureNotNewData") and v.get("original130ZeroDelta")is False and v.get("newCorpus")is False and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE") and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(36,n+1,4)) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==48 or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*(point["step"]-32) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                    if role=="bookcontrast139continue":
                        _,q,_,_=contrast_second_course();n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[])
                        if not(n in (20,24,28,32) and v.get("contrastSecondSpec")==v.get("bookTrainingSpec")==v.get("book130Spec")==CONTRAST_SECOND and v.get("contrastFirstSpec")==CONTRAST_FIRST and v.get("preparedSHA")==CONTRAST_PREP and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==16 and v.get("plannedSteps")==32 and v.get("completedEpochs")==n//16 and v.get("updatedSteps")==list(range(17,n+1)) and len(used)==n*4 and used[:64]==q["nativeOrders"][0] and used[64:]==q["nativeOrders"][1][:(n-16)*4] and len(used[64:])==len(set(used[64:]))==len(marks)==len(v.get("finiteMicrobatchLosses",[]))==(n-16)*4 and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][1][:(n-16)*4]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][1][i//4] and all(m["denominator"]==q["accumulationDenominators"][1][i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==v.get("restoredAdapterValuesChecked")==v.get("contrastResumeOptimizerReadback")==278 and v.get("restoredOptimizerAndSchedulerAt")==16 and v.get("nativeRNGReadback") and v.get("contrastResumeSchedulerReadback") and v.get("restoredExisting139") and v.get("secondExposureNotNewData") and v.get("original130ZeroDelta")is False and v.get("newCorpus")is False and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE") and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(20,n+1,4)) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==32 or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*(point["step"]-16) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                    if role in SINGLE_FACT_RESUME_ROLES:
                        execution,q,_,_=single_fact_resume_course(role);first=execution["first"];end=execution["plannedStop"];n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[]);flat=[x for e in q["nativeOrders"]for x in e];offset=first%16;epoch=first//16;ran=(n-first)*4 if type(n)is int else -1
                        if not(n in range(first+4,end+1,4) and v.get("singleFactSpec")==single_fact_identity(role) and v.get("fixed80Plan")==SINGLE_FACT_FIXED80 and v.get("singleFactDiagnosticOnly")is True and v.get("book130Spec")==single_fact_identity(role) and v.get("bookTrainingSpec")==SINGLE_FACT_TRAIN and v.get("preparedSHA")==SINGLE_FACT_STATIC and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==first and v.get("plannedSteps")==end and v.get("completedEpochs")==n//16 and v.get("updatedSteps")==list(range(first+1,n+1)) and used==flat[:n*4] and len(marks)==len(v.get("finiteMicrobatchLosses",[]))==ran and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][epoch][offset*4:offset*4+ran]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][epoch][offset+i//4] and all(m["denominator"]==q["accumulationDenominators"][epoch][offset+i//4]for m in marks[i:i+4])for i in range(0,ran,4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==v.get("restoredAdapterValuesChecked")==v.get("contrastResumeOptimizerReadback")==278 and v.get("restoredOptimizerAndSchedulerAt")==first and v.get("nativeRNGReadback") and v.get("contrastResumeSchedulerReadback") and v.get("restoredExisting139") and v.get("original130ZeroDelta")is False and v.get("newCorpus")is False and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero")and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE") and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(first+4,n+1,4)) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==end or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*(point["step"]-first) or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                        if role in ("bookfactbalance96","bookfactbalance96rest"):
                            bv,_,dataset,_=single_fact_balance_plan();actual=bv["projectedSourceIndexOrder"][offset*4:offset*4+ran];cumulative=bv["projectedSourceIndexOrder"][:offset*4+ran];original=json.loads(dataset.read_bytes())
                            if not(v.get("balancedExposurePlan")==SINGLE_FACT_BALANCE_PLAN and v.get("original64RowsUnchanged")is True and v.get("actualExposureSourceIndices")==actual and v.get("uniqueTrainingRows")==len(set(actual)) and v.get("intentionalRepeatedExposure")==len(actual)-len(set(actual)) and v.get("actualExposureCounts")=={k:sum(original[i]["kind"]==k for i in actual)for k in ("positive","unseen","review")} and v.get("actualBalancedTotalExposureCounts")=={k:sum(original[i]["kind"]==k for i in cumulative)for k in ("positive","unseen","review")} and v.get("actualBalancedTotalUnique")==len(set(cumulative))):raise Denied("SAVE_FAILED")
                    if role in ("bookcontrast139train","bookfact139train"):
                        single=role=="bookfact139train";_,q,_,_=single_fact_course()if single else contrast_first_course();trainpin=SINGLE_FACT_TRAIN if single else CONTRAST_FIRST;preppin=SINGLE_FACT_STATIC if single else CONTRAST_PREP;n=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);marks=v.get("nativeCEBatches",[]);points=v.get("contrastCheckpoints",[])
                        if not(n in (4,8,12,16) and v.get("contrastFirstSpec")==v.get("bookTrainingSpec")==v.get("book130Spec")==trainpin and v.get("preparedSHA")==preppin and (not single or (v.get("singleFactSpec")==trainpin and v.get("singleFactDiagnosticOnly") is True and v.get("original130ZeroDelta")is True)) and v.get("courseDataset")==q["trainingSHA"] and v.get("courseStaticSHA")==q["staticSHA"] and v.get("previousStep")==0 and v.get("plannedSteps")==16 and v.get("completedEpochs")==int(n==16) and v.get("updatedSteps")==list(range(1,n+1)) and len(used)==len(set(used))==len(marks)==len(v.get("finiteMicrobatchLosses",[]))==n*4 and used==q["nativeOrders"][0][:n*4] and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for j in q["dataIndexOrders"][0][:n*4]] and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][0][i//4] and all(m["denominator"]==q["accumulationDenominators"][0][i//4]for m in marks[i:i+4])for i in range(0,n*4,4)) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*n and v.get("optimizerStateMatrices")==v.get("adapterTrainableTensors")==278 and v.get("expandedLocations")==139 and v.get("baseOptimizerParameters")==0 and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3 and v.get("realFreeResponses")==0 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("equalWeightNativeCE") and v.get("noExtraForward") and v.get("noCPT") and [r["step"]for r in points]==list(range(4,n+1,4)) and points[-1]["sixStateSHA"]==v.get("checkpointSHA256") and (n==16 or points[-1].get("nextBlockFits") is False)):raise Denied("SAVE_FAILED")
                        required={"rng_state.pth","optimizer.pt","scheduler.pt","trainer_state.json","adapter_model.safetensors","adapter_config.json"}
                        for point in points:
                            cp=checked(out/("checkpoint-"+str(point["step"])))
                            if set(point["sixStateSHA"])!=required or point["consumedRows"]!=4*point["step"] or json.loads(checked(cp/"trainer_state.json").read_bytes())["global_step"]!=point["step"] or any(digest(checked(cp/name).read_bytes())!=h for name,h in point["sixStateSHA"].items()):raise Denied("SAVE_FAILED")
                    if role in ("bookcoursebid139",*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross"):
                        z=shared139_spec();checks=v.get("sharedPlacementChecks",[]);physical=v.get("sharedPhysicalChecks",[])
                        if not(v.get("shared139Spec")==SHARED139 and v.get("originalBidirectionalCourse")== (None if role in (*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross")else GDN_BID) and v.get("sharedAddedLocations")==9 and v.get("sharedEffectiveGradA")==v.get("sharedEffectiveGradB")==v.get("sharedUpdatedA")==v.get("sharedUpdatedB")==9 and v.get("sharedAllOtherParametersFrozen") and v.get("firstActualBGradientByFamily",{}).get("shared_expert")==9 and v.get("firstActualBUpdateByFamily",{}).get("shared_expert")==9 and v.get("sharedPlacementReset") and v.get("sharedL14Prior")==z["shared14Receipt"] and len(checks)==len(physical)==6 and {x["independent"]for x in checks}=={r["target"]for r in z["rows"]if ".layers.14."not in r["target"]} and {x["target"]for x in physical}=={x["independent"]for x in checks} and all(x["correctBlocks"]==x["distinguishingBlocks"]==2 and x["how"]=="id"for x in physical) and v.get("sharedPlannerReserve")==z["planner"]["reserve"] and v.get("sharedPlannerLayers")==34):raise Denied("SAVE_FAILED")
                    if role=="bookcourseexplicit":
                        q=json.loads(checked(BOOK_DIR/GDN_EXPLICIT_COURSE_FILE).read_bytes());marks=v.get("nativeCEBatches",[]);step=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);ordered=[x for ep in q["nativeOrders"]for x in ep];cp16=out/"checkpoint-16";hs=v.get("epoch1CheckpointSHA",{})
                        if not(step in (16,32) and v.get("explicitFactSpec")==GDN_EXPLICIT_COURSE and v.get("book130Spec")==v.get("bookTrainingSpec")==GDN_EXPLICIT_COURSE and v.get("courseDataset")==q["trainingSHA"] and v.get("originalCourseReceipt")==q["oldCourseReceipt"] and v.get("explicitFactSFTOnly") is True and v.get("equalWeightNativeCE")is True and v.get("changedSourceOnlyRows")==28 and v.get("unchangedVisibleRows")==36 and v.get("originalInputIdenticalRows")==64 and v.get("uniqueTrainingRows")==64 and v.get("eachTrainingExposures")==v.get("completedEpochs")==step//16 and v.get("plannedSteps")==32 and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,step+1)) and len(used)==step*4 and used==ordered[:len(used)] and all(len(set(used[i:i+64]))==64 for i in range(0,len(used),64)) and v.get("secondEpochTimeDecision",{}).get("allowed")is (step==32) and len(hs)==6 and all(digest(checked(cp16/n).read_bytes())==h for n,h in hs.items()) and json.loads(checked(cp16/"trainer_state.json").read_bytes())["global_step"]==16 and len(marks)==len(v.get("finiteMicrobatchLosses",[]))==len(used) and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][i//4] and all(m["denominator"]==q["accumulationDenominators"][i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and [m["targets"]for m in marks]==[q["rowTargetLengths"][j]for ep in q["dataIndexOrders"]for j in ep][:len(marks)] and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*step and v.get("optimizerStateMatrices")==260 and v.get("original130ZeroDelta") and v.get("expandedLocations")==130 and v.get("realFreeResponses")==0 and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and not v.get("newCorpus") and v.get("noExtraForward") and v.get("noCPT") and not v.get("memftOTOnly") and all(v.get("firstActualBGradientByFamily",{}).get(k,0)>0 and v.get("firstActualBUpdateByFamily",{}).get(k,0)>0 for k in ("self_attn","in_proj_qkv","in_proj_z","out_proj"))):raise Denied("SAVE_FAILED")
                    if role=="bookcoursememft":
                        q=json.loads(checked(BOOK_DIR/GDN_COURSE_MEMFT_FILE).read_bytes());marks=v.get("memftOTRows",[]);step=v.get("effectiveSteps");used=v.get("consumedTrainingRows",[]);ordered=[x for ep in q["nativeOrders"]for x in ep];cp16=out/"checkpoint-16";hs=v.get("epoch1CheckpointSHA",{})
                        if not(step in (16,32) and v.get("memftCourseSpec")==GDN_COURSE_MEMFT and v.get("book130Spec")==v.get("bookTrainingSpec")==GDN_COURSE and v.get("courseStaticSHA")==q["courseStatic"] and v.get("courseDataset")==q["sourceData"] and v.get("originalCourseReceipt")==q["originalCourseReceipt"] and v.get("memftOTOnly") is True and v.get("memftThreshold")==.5 and v.get("uniqueTrainingRows")==64 and v.get("eachTrainingExposures")==v.get("completedEpochs")==step//16 and v.get("plannedSteps")==32 and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,step+1)) and len(used)==step*4 and used==ordered[:len(used)] and all(len(set(used[i:i+64]))==64 for i in range(0,len(used),64)) and v.get("secondEpochTimeDecision",{}).get("allowed") is (step==32) and len(hs)==6 and all(digest(checked(cp16/n).read_bytes())==h for n,h in hs.items()) and json.loads(checked(cp16/"trainer_state.json").read_bytes())["global_step"]==16 and len(marks)==len(v.get("unweightedNativeLoss",[]))==len(used) and all(type(m["targets"])is int and 4<=m["targets"]<=21 and type(m["selected"])is int and 0<=m["selected"]<=m["targets"] and m["fallback"] is (m["selected"]==0) and type(m["terminalSelected"])is bool and (not m["terminalSelected"] or m["selected"]>0) for m in marks) and all(sum(m["targets"]for m in marks[i:i+4])==q["accumulationDenominators"][i//4] and all(m["denominator"]==q["accumulationDenominators"][i//4]for m in marks[i:i+4])for i in range(0,len(marks),4)) and v.get("memftFallbackRows")==sum(m["fallback"]for m in marks) and v.get("memftSelectedPositions")==sum(m["selected"]for m in marks) and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*step and v.get("optimizerStateMatrices")==260 and v.get("original130ZeroDelta") and v.get("expandedLocations")==130 and v.get("realFreeResponses")==0 and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and not v.get("newCorpus") and v.get("originalFirstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("noExtraForward") and all(v.get("firstActualBGradientByFamily",{}).get(k,0)>0 and v.get("firstActualBUpdateByFamily",{}).get(k,0)>0 for k in ("self_attn","in_proj_qkv","in_proj_z","out_proj"))):raise Denied("SAVE_FAILED")
                    if role=="bookfitmemft":
                        q=json.loads(checked(BOOK_DIR/GDN_FIT_MEMFT_FILE).read_bytes());marks=v.get("memftOTRows",[])
                        if not(v.get("memftOTSpec")==GDN_FIT_MEMFT and v.get("memftOTOnly") is True and v.get("memftThreshold")==.5 and v.get("weightedAccumulationTargets")==40 and len(v.get("unweightedNativeLoss",[]))==64 and len(marks)==64 and all(type(m["targets"])is int and m["targets"]in(9,11) and type(m["selected"])is int and 0<=m["selected"]<=m["targets"] and m["fallback"] is (m["selected"]==0) and type(m["terminalSelected"])is bool and (not m["terminalSelected"] or m["selected"]>0) for m in marks) and sum(m["targets"]for m in marks)==640 and v.get("memftFallbackRows")==sum(m["fallback"]for m in marks) and v.get("memftSelectedPositions")==sum(m["selected"]for m in marks) and v.get("originalFitReceipt")==q["fitReceipt"] and v.get("originalFirstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("noExtraForward") and v.get("consumedTrainingRows")==q["rowOrder"]):raise Denied("SAVE_FAILED")
                    if role=="bookfitfocus" and not(v.get("fitFocusSpec")==GDN_FIT_FOCUS and v.get("sourceDiscriminationWeightedOnly") is True and v.get("weightedAccumulationTargets")==40 and v.get("sourceDistinctionGroupCount")==3 and len(v.get("unweightedNativeLoss",[]))==64 and v.get("sourceWeightRows")==json.loads(checked(BOOK_DIR/GDN_FIT_FOCUS_FILE).read_bytes())["rows"] and v.get("originalFitReceipt")==json.loads(checked(BOOK_DIR/GDN_FIT_FOCUS_FILE).read_bytes())["trainReceipt"] and v.get("originalFirstConsumer",{}).get("allOtherLogitGradientsZero") and v.get("noExtraForward") and v.get("consumedTrainingRows")==json.loads(checked(BOOK_DIR/GDN_FIT_FOCUS_FILE).read_bytes())["rowOrder"]):raise Denied("SAVE_FAILED")
                    if role=="booktraincourse" and not(v.get("courseStructureOnly") and v.get("courseStaticSHA")==json.loads(checked(BOOK_DIR/GDN_COURSE_FILE).read_bytes())["staticValidation"] and v.get("courseDataset")==json.loads(checked(BOOK_DIR/GDN_COURSE_FILE).read_bytes())["trainingSHA"] and v.get("book130Spec")==v.get("bookTrainingSpec")==GDN_COURSE and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*16 and v.get("newCorpus") and v.get("baselineCourse")==GDN_LR_TRAIN and v.get("expandedLocations")==130 and v.get("original130ZeroDelta") and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,17)) and v.get("optimizerStateMatrices")==260 and v.get("realFreeResponses")==0 and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and v.get("consumedTrainingRows")==json.loads(checked(BOOK_DIR/GDN_COURSE_FILE).read_bytes())["nativeOrder"] and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and all(v.get("firstActualBGradientByFamily",{}).get(k,0)>0 and v.get("firstActualBUpdateByFamily",{}).get(k,0)>0 for k in ("self_attn","in_proj_qkv","in_proj_z","out_proj"))):raise Denied("SAVE_FAILED")
                    if role=="booktrain130lr" and not(v.get("nativeLROnly") and v.get("actualLearningRate")==2e-4 and v.get("actualLearningRateEachStep")==[2e-4]*16 and v.get("baseline130Spec")==GDN_TRAIN and v.get("baseline130Receipt")==json.loads(checked(BOOK_DIR/GDN_LR_TRAIN_FILE).read_bytes())["baseline130Receipt"]):raise Denied("SAVE_FAILED")
                    if role in ("booktrain130","booktrain130lr") and not(v.get("book130Spec")==(GDN_LR_TRAIN if role=="booktrain130lr"else GDN_TRAIN) and v.get("bookTrainingSpec")==BOOK_TRAIN and v.get("expandedLocations")==130 and v.get("original130ZeroDelta") and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,17)) and v.get("optimizerStateMatrices")==260 and v.get("realFreeResponses")==0 and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and len(set(v.get("consumedTrainingRows",[])))==64 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW and all(v.get("firstActualBGradientByFamily",{}).get(k,0)>0 and v.get("firstActualBUpdateByFamily",{}).get(k,0)>0 for k in ("self_attn","in_proj_qkv","in_proj_z","out_proj"))):raise Denied("SAVE_FAILED")
                    if role=="booktrain2" and not(v.get("bookSecondSpec")==BOOK_SECOND and v.get("bookTrainingSpec")==BOOK_TRAIN and v.get("previousStep")==v.get("restoredOptimizerAndSchedulerAt")==16 and v.get("updatedSteps")==list(range(17,33)) and v.get("nativeRNGReadback") and v.get("restoredAdapterValuesChecked")==80 and v.get("secondExposureNotNewData") and v.get("bookEpoch2OrderVerified") and v.get("plainCompletionOnly") and v.get("realFreeResponses")==0 and len(v.get("consumedTrainingRows",[]))==128 and len(set(v["consumedTrainingRows"][:64]))==len(set(v["consumedTrainingRows"][64:]))==64 and set(v["consumedTrainingRows"][:64])==set(v["consumedTrainingRows"][64:]) and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW):raise Denied("SAVE_FAILED")
                    if role=="booktrain" and not(v.get("bookTrainingSpec")==BOOK_TRAIN and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,17)) and v.get("realFreeResponses")==0 and v.get("bookOriginalOrderVerified") and v.get("plainCompletionOnly") and len(set(v.get("consumedTrainingRows",[])))==64 and v.get("nativeHostPoolGiB")==2 and v.get("approvedMemoryProfile")==ALIGNED_LOW):raise Denied("SAVE_FAILED")
                    if role=="bookg0" and not(v.get("scopeSHA")==BOOK_SPEC and v.get("requests")==6 and v.get("actualAdapterTensors")==v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role in ("grelation","grelationv2") and not(v.get("scopeSHA")==REL_SHA and v.get("requests")==4 and v.get("scoredPaths")==8 and v.get("publicFacts")==2 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("peak_cuda_bytes")==0 and v.get("finalZeroExact") is True and v.get("observationsSHA")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="g0cpu" and not (v.get("requests")==1 and v.get("blindCalls")==v.get("optimizerSteps")==0 and v.get("model_id")=="b89b057a2bda7842247746af2b162217448abb0a0994cfc1f899c63ef6b9b653" and v.get("sourceAdapter")=="28ebd9ac78427df49342380cb4a173dd983a57373dc1351330533fb20058a1c8" and v.get("syntheticLogitDelta",0)>max(1e-6,10*v["baselineRepeatMax"]) and v.get("stopId") in (248044,248046) and v.get("elapsedSeconds",99)<60 and v.get("savedRawResultSha256")==digest(checked(out/"development-first-answer.json").read_bytes()) and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3):raise Denied("SAVE_FAILED")
                    if role=="g0panel" and not (v.get("requests")==16 and v.get("blindCalls")==v.get("optimizerSteps")==v.get("actualAdapterTensors")==0 and v.get("selection")=="8c69ae0a7a9e01a29cd03d0f53c8953c21188b53590b9a69515d962f3bbe66ae" and v.get("savedPanelSHA256")==digest(checked(out/"development-panel.jsonl").read_bytes()) and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3):raise Denied("SAVE_FAILED")
                    if role=="v5second" and not(v.get("updatedSteps")==list(range(17,33)) and v.get("previousStep")==v.get("restoredOptimizerAndSchedulerAt")==16 and v.get("nativeRNGReadback") and v.get("restoredAdapterValuesChecked")==80 and len(v["consumedTrainingRows"])==128 and len(set(v["consumedTrainingRows"][64:]))==len(set(v["consumedTrainingRows"][:64]))==64 and set(v["consumedTrainingRows"][64:])==set(v["consumedTrainingRows"][:64])):raise Denied("SAVE_FAILED")
                    if role in ("gsuperbase","gbrief","gtask","gmap","gunit") and not(v.get("armCounts")==([{"gmap":12,"gunit":16}.get(role,8)]*2) and v.get("requests")== (2*{"gmap":12,"gunit":16}.get(role,8)) and v.get("outputCap")==64 and v.get("noNewTraining") and v.get("optimizerSteps")==v.get("blindCalls")==0 and v.get("maxSeconds",99)<60 and v.get("publicOutputSHA256")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role in AA_ROLES and not(v.get("specSHA256")==AA_SHA and v.get("nativeCausalForwards")==v.get("rows")==4 and v.get("optimizerSteps")==v.get("requests")==v.get("blindCalls")==0 and v.get("BZeroCount")==40 and v.get("parameterCount")==80 and v.get("optimizerCreated") is False and type(v.get("repeatStable")) is bool and v.get("trainingMode") is True and v.get("nativeHostPoolGiB")==2 and v.get("cacheHandle")=="scratch-"+ident[2] and v.get("traceSHA256")==digest(checked(out/"native-abba-slices.json").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="bookfitnative" and not(v.get("scopeSHA")==GDN_FIT_NATIVE and v.get("nativeCausalForwards")==v.get("rows")==9 and v.get("firstSameSliceComparisons")==0 and v.get("actualAdapterTensors")==260 and v.get("actualAdapterSHA")==json.loads(checked(BOOK_DIR/GDN_FIT_NATIVE_FILE).read_bytes())["adapter"] and v.get("sameCPUInputSHA")==json.loads(checked(BOOK_DIR/GDN_FIT_NATIVE_FILE).read_bytes())["fitEvalRaw"] and v.get("trainingMode") is True and type(v.get("nativeZeroReturnMax"))in (float,int) and v.get("optimizerCreated") is False and v.get("optimizerSteps")==v.get("requests")==v.get("blindCalls")==0 and v.get("nativeHostPoolGiB")==2 and v.get("traceSHA256")==digest(checked(out/"native-source-competition.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role in ("bookfactg80pairgrad","bookfactg80pairgraph"):
                        import math
                        q,_,_,_=single_fact_causal_identity(role);ob=checked(out/"paired-native-gradients.jsonl");rows=list(map(json.loads,ob.read_text("utf8").splitlines()));paths=[(e["id"],o["source"],e["prefixSHA"],o["targetIds"])for e in q["rows"]for o in e["choices"]];keys=("id","candidate","inputSHA","targetIds")
                        want=[("G0",*paths[0])]+[(phase,*x)for phase in ("reference","recompute","serial-gradient")for x in paths]+[("G0Return",*paths[0])]
                        if [(r["phase"],*(r[k]for k in keys))for r in rows]!=want or any(not math.isfinite(r["nativeMeanCE"])or not math.isfinite(r["nativeLogpSum"])or not all(math.isfinite(x)for x in r["targetLogPs"])or len(r["targetLogPs"])!=len(r["targetIds"])or r["nllGap"]>.15 for r in rows):raise Denied("SAVE_FAILED")
                        same=("tensorSHA","nativeMeanCE","nativeLogpSum","targetLogPs")
                        if any(rows[a][k]!=rows[b][k]for a,b in [(0,13)]+[(i,i+4)for i in range(1,9)]for k in same):raise Denied("SAVE_FAILED")
                        for i,r in enumerate(rows[9:13]):
                            positive=r["id"]==r["candidate"];c=r["consumer"];sign=1 if positive else -1
                            if r["chosen"]is not positive or r["direction"]!=sign or r["scale"]*sign<=0 or r["gradientBefore"]==r["gradientAfter"]or (i and r["gradientBefore"]!=rows[8+i]["gradientAfter"])or not 0<r["nonzeroGradientTensors"]<=r["gradientTensors"]<=278 or c["targetTokenCount"]!=len(r["targetIds"])or not c["allOtherLogitGradientsZero"]or c["firstConsumedLogit"]!=c["firstTarget"]-1 or c["lastConsumedLogit"]!=c["lastTarget"]-1 or c["terminationID"]!=248046:raise Denied("SAVE_FAILED")
                        if not(v.get("scopeSHA")==single_fact_identity(role) and (v.get("nativeCausalForwards"),v.get("referencePaths"),v.get("recomputePaths"),v.get("gradientPaths"),v.get("baseControls"),v.get("serialBackwards"),v.get("supervisedPositions"),v.get("chosenTokens"),v.get("actualAdapterTensors"))==(14,4,4,4,2,4,44,22,278) and v.get("actualAdapterSHA")==q["adapter"]and v.get("originalBaseRestored")and v.get("adapterUnchanged")and v.get("allGradientsCleared")and v.get("optimizerCreated")is False and v.get("optimizerSteps")==v.get("requests")==v.get("blindCalls")==0 and v.get("formalTraining")is False and v.get("nativeHostPoolGiB")==2 and v.get("trainingMode")is True and v.get("noD4Acceptance")is True and v.get("ordinaryCERealNotTested")is True and 0<v.get("peakTorchAllocatedBytes",0)<=int(8.5*1024**3)and 0<v.get("peakTorchReservedBytes",0)<=int(8.5*1024**3)and v.get("traceSHA256")==digest(ob.read_bytes())):raise Denied("SAVE_FAILED")
                        if role=="bookfactg80pairgraph":
                            diff=checked(out/"same-graph-mode-differences.jsonl");dr=list(map(json.loads,diff.read_text("utf8").splitlines()))
                            if len(dr)!=12 or [x["comparison"]for x in dr]!=["previous-no-grad-vs-real-grad"]*4+["same-grad-reference-vs-current"]*4+["same-grad-current-vs-backward-input"]*4 or [(x["id"],x["candidate"])for x in dr]!=[(y[0],y[1])for y in paths]*3 or any(x.get("graphReleased")is not True for x in dr[:8])or any(x.get("graphReleased")is not True for x in rows[1:9])or any(not x["sameExact"]or not x["logitHashEqual"]or any(x[k]!=0.0 for k in ("nativeMeanCEAbs","nativeLogpSumAbs","targetLogpMaxAbs")) for x in dr[4:]) or v.get("sameGradMode")is not True or v.get("detachedGraphsReleased")!=8 or v.get("modeDifferenceSHA")!=digest(diff.read_bytes()):raise Denied("SAVE_FAILED")
                    if role=="bookfactg80native":
                        import math
                        q,_,_,_=single_fact_causal_identity(role);ob=checked(out/"native-source-competition.jsonl");rows=list(map(json.loads,ob.read_text("utf8").splitlines()));e=q["rows"][0];o=e["choices"][0]
                        keys=("id","arm","candidate","inputSHA","adapterSHA","targetIds");want=[(e["id"],"G0",o["source"],e["prefixSHA"],None,o["targetIds"])]+[(r["id"],"G80",c["source"],r["prefixSHA"],q["adapter"],c["targetIds"])for r in q["rows"]for c in r["choices"]]+[(e["id"],"G0Return",o["source"],e["prefixSHA"],None,o["targetIds"])]
                        if [tuple(x[k]for k in keys)for x in rows]!=want or any(len(x["logp"])!=len(x["targetIds"]) or len(x["targetRanks"])!=len(x["targetIds"]) or len(x["argmaxIds"])!=len(x["targetIds"]) or len(x["fullVocabSHA256"])!=len(x["targetIds"]) or not all(math.isfinite(y)for y in x["logp"]) or abs(x["total"]-sum(x["logp"]))>1e-8 or abs(x["body"]-sum(x["logp"][:-1]))>1e-8 or x["nllGap"]>.15 for x in rows):raise Denied("SAVE_FAILED")
                        if not(v.get("scopeSHA")==single_fact_identity(role) and v.get("nativeCausalForwards")==v.get("rows")==len(rows)==10 and v.get("activePaths")==8 and v.get("zeroControlPaths")==2 and v.get("supervisedPositions")==80 and v.get("firstSameSliceComparisons")==10 and v.get("actualAdapterTensors")==278 and v.get("actualAdapterSHA")==q["adapter"] and v.get("cpuTrace")==q["cpuTrace"] and v.get("cpuReceipt")==q["cpuReceipt"] and v.get("trainingMode")is True and v.get("nativeZeroReturnMax")==rows[-1]["restoreFullVocabMax"] and 0<=v["nativeZeroReturnMax"]<=1e-6 and v.get("optimizerCreated")is False and v.get("optimizerSteps")==v.get("requests")==v.get("blindCalls")==0 and v.get("nativeHostPoolGiB")==2 and v.get("traceSHA256")==digest(ob.read_bytes()) and v.get("noD4Acceptance")is True):raise Denied("SAVE_FAILED")
                    if role=="bookcontrastg80native":
                        import math
                        q,old,_,_=contrast_g80_native_identity();ob=checked(out/"native-source-competition.jsonl");rows=[json.loads(x)for x in ob.read_text("utf8").splitlines()];one=old["rows"][0];opt=one["options"][0]
                        want=[("P01","G0","F1",one["prefixSHA"],None,opt["targetIds"])]+[(e["id"],"G80",o["id"],e["prefixSHA"],q["adapter"],o["targetIds"])for e in old["rows"]for o in e["options"]]+[("P01","G0Return","F1",one["prefixSHA"],None,opt["targetIds"])]
                        if [(x["id"],x["arm"],x["candidate"],x["inputSHA"],x["adapterSHA"],x["targetIds"])for x in rows]!=want or any(len(x["logp"])!=len(x["targetIds"]) or len(x["targetRanks"])!=len(x["targetIds"]) or len(x["argmaxIds"])!=len(x["targetIds"]) or len(x["fullVocabSHA256"])!=len(x["targetIds"]) or not all(math.isfinite(y)for y in x["logp"]) or abs(x["total"]-sum(x["logp"]))>1e-8 or abs(x["body"]-sum(x["logp"][:-1]))>1e-8 or x["nllGap"]>.15 for x in rows):raise Denied("SAVE_FAILED")
                        if not(v.get("scopeSHA")==CONTRAST_G80_NATIVE and v.get("nativeCausalForwards")==v.get("rows")==len(rows)==14 and v.get("activePaths")==12 and v.get("zeroControlPaths")==2 and v.get("supervisedPositions")==364 and v.get("firstSameSliceComparisons")==28 and v.get("actualAdapterTensors")==278 and v.get("actualAdapterSHA")==q["adapter"] and v.get("partialCPUTrace")==q["partialCPUTrace"] and v.get("tailCPUTrace")==q["tailCPUTrace"] and v.get("trainingMode") is True and type(v.get("nativeZeroReturnMax"))in (float,int) and math.isfinite(v["nativeZeroReturnMax"]) and v["nativeZeroReturnMax"]==rows[-1]["restoreFullVocabMax"] and v.get("optimizerCreated")is False and v.get("optimizerSteps")==v.get("requests")==v.get("blindCalls")==0 and v.get("nativeHostPoolGiB")==2 and v.get("traceSHA256")==digest(ob.read_bytes()) and v.get("noNewCPU") is True and v.get("noD4Acceptance")is True):raise Denied("SAVE_FAILED")
                    if role in ("booknativeprob","booknativeprob2") and not(v.get("scopeSHA")==(GDN_NATIVE_PROB2 if role=="booknativeprob2"else GDN_NATIVE_PROB) and v.get("nativeCausalForwards")==v.get("rows")==27 and v.get("firstSameSliceComparisons")==81 and v.get("actualAdapterTensors")==260 and v.get("actualAdapterSHA")==json.loads(checked(BOOK_DIR/(GDN_NATIVE_PROB2_FILE if role=="booknativeprob2"else GDN_NATIVE_PROB_FILE)).read_bytes())["adapter"] and v.get("sameCPUInputSHA")==json.loads(checked(BOOK_DIR/(GDN_NATIVE_PROB2_FILE if role=="booknativeprob2"else GDN_NATIVE_PROB_FILE)).read_bytes())["cpuScores"] and v.get("trainingMode") is True and type(v.get("nativeZeroReturnMax"))in (float,int) and v.get("optimizerCreated") is False and v.get("optimizerSteps")==v.get("requests")==v.get("blindCalls")==0 and v.get("nativeHostPoolGiB")==2 and v.get("traceSHA256")==digest(checked(out/"native-source-competition.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="gtrainprob" and not(v.get("rows")==12 and v.get("nativeCausalForwards")==24 and v.get("sameDevInputsAsCPU")==4 and v.get("readbackTrainable")==80 and v.get("optimizerSteps")==v.get("requests")==v.get("blindCalls")==0 and v.get("publicOutputSHA256")==digest(checked(out/"native-qualified-logprob.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="gsecond" and not(v.get("armCounts")==[8,8,8] and v.get("requests")==24 and v.get("causalProbabilityPaths")==24 and v.get("blindCalls")==v.get("optimizerSteps")==0 and v.get("maxSeconds",99)<60 and digest(checked(out/"public-observations.jsonl").read_bytes())==v.get("publicOutputSHA256") and digest(checked(out/"checkpoint32-f32.gguf").read_bytes())==v.get("adapter32GGUF")):raise Denied("SAVE_FAILED")
                    if role=="v5" and (v.get("restoredAdapterValuesChecked"),v.get("restoredOptimizerAndSchedulerAt"),v.get("nativeRNGReadback"))!=(80,4,True):raise Denied("SAVE_FAILED")
                    if role in ("v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*MICRO_SPECS) and not(v.get("syntheticOnly") and v.get("firstUpdateChangedB") and v.get("baseOptimizerParameters")==0 and v.get("adapterTrainableTensors")==(278 if role=="bookcoursebid139" else 260 if role in ("booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139') else 80) and v.get("firstConsumer",{}).get("allOtherLogitGradientsZero") and (v.get("effectiveSteps") in (16,32) if role in ("bookcoursememft","bookcourseexplicit") else v.get("effectiveSteps")==({"v4":4,"v5":16,"v5second":32,"v5reform":16,"v5reformresume":16,"v5aligned":16,"booktrain":16,"booktrain2":32,"booktrain130":16,"booktrain130lr":16,"booktraincourse":16,"bookfit":16,"bookfitfocus":16,"bookfitmemft":16,"bookcoursebidirectional":16,"bookcoursebid139":16,**dict.fromkeys(MICRO_SPECS,8)}[role])) and v.get("noHoldoutRead") and not v.get("formalTraining") and v.get("ownHardRSSLimitReadbackBytes")==14*1024**3):raise Denied("SAVE_FAILED")
                    if role=="v5reformresume" and not(v.get("previousStep")==12 and v.get("updatedSteps")==[13,14,15,16] and v.get("matchedOriginalRowOrder") and v.get("supervisionOnly") and v.get("nativeTargetsPerAnswer")==v.get("firstConsumer",{}).get("targetTokenCount")==9 and v.get("restoredAdapterValuesChecked")==80 and v.get("restoredOptimizerAndSchedulerAt")==12 and v.get("nativeRNGReadback") and len(set(v.get("consumedTrainingRows",[])))==64):raise Denied("SAVE_FAILED")
                    if role=="v5microfocus" and not(len(v.get("unweightedNativeLoss",[]))==32 and v.get("originalFirstConsumer",{}).get("targetTokenCount")==3):raise Denied("SAVE_FAILED")
                    if role in MICRO_SPECS and not(v.get("specSHA256")==MICRO_SPECS[role][0] and v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("nativeHostPoolGiB")==2 and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,9)) and v.get("causalForwards")==len(v.get("consumedTrainingRows",[]))==32 and len(set(v.get("consumedTrainingRows",[])))==v.get("knownCells")==4 and v.get("freeResponses")==v.get("blindCalls")==0 and v.get("nativeTargetsPerAnswer")==v.get("firstConsumer",{}).get("targetTokenCount")==(3 if role in ("v5microbare","v5microfocus") else 9) and v.get("probeSHA256")==digest(checked(out/"known-causal.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="v5aligned" and not(v.get("approvedMemoryProfile")==ALIGNED_LOW and v.get("nativeHostPoolGiB")==2 and v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,17)) and v.get("taskInstructionOnly") and not v.get("supervisionOnly") and v.get("alignedProtocolSHA")==ALIGN_RULE and v.get("nativeTargetsPerAnswer")==v.get("firstConsumer",{}).get("targetTokenCount")==9 and len(set(v.get("consumedTrainingRows",[])))==64):raise Denied("SAVE_FAILED")
                    if role in ("galigned","greform") and not(v.get("armCounts")==[8,8,8] and v.get("causalProbabilityPaths")==24 and v.get("matchedPrompts")==8 and v.get("requests")==24 and v.get("blindCalls")==v.get("optimizerSteps")==0 and v.get("fp32FactorsReadBack")==80 and v.get("neutralVsOld16",0)>0 and v.get("maxSeconds",999)<60 and v.get("publicOutputSHA256")==digest(checked(out/"public-observations.jsonl").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="v5reform" and not(v.get("previousStep")==0 and v.get("updatedSteps")==list(range(1,17)) and v.get("matchedOriginalRowOrder") and v.get("supervisionOnly") and v.get("nativeTargetsPerAnswer")==v.get("firstConsumer",{}).get("targetTokenCount")==9 and len(set(v.get("consumedTrainingRows",[])))==64):raise Denied("SAVE_FAILED")
                    if role=="hc" and (v.get("unchangedSections")!=17 or not v.get("all40TargetsAndScalesUnchanged") or not v.get("onlyAddedOwnHcFp8")):raise Denied("SAVE_FAILED")
                    if role in ("n0","hc") and (not v.get("packSHA256") or checked(out/"N0.basalt").stat().st_size!=v.get("packBytes")):raise Denied("SAVE_FAILED")
                    if role=="v2shared14" and not(v.get("probeSpec")==SHARED14 and v.get("resolved")==3 and v.get("trainableAB")==v.get("adapterReadback")==v.get("sharedNativeFactors")==6 and v.get("params")==122880 and v.get("physicalCount")==v.get("gradientCount")==3 and v.get("plannerLayers")==34 and v.get("plannerReserve")==2164707495 and v.get("baseFrozen") and v.get("sharedRouterAndNonTargetsFrozen") and v.get("independentFactors") and v.get("knownDeltaVerified") and v.get("syntheticProbeOnly") and v.get("sharedIdentityNumeric")==[0.0]*3 and v.get("optimizerSteps")==v.get("promptCalls")==v.get("fullModelForward")==0 and v.get("syntheticAdapterSHA256")==digest(checked(out/"synthetic-placement-adapter/adapter_model.safetensors").read_bytes()) and v.get("syntheticAdapterConfigSHA256")==digest(checked(out/"synthetic-placement-adapter/adapter_config.json").read_bytes()) and v.get("sharedIdentityPortableSHA256")==digest(checked(out/"synthetic-shared14-f32.gguf").read_bytes())):raise Denied("SAVE_FAILED")
                    if role=="v2probe130" and not(v.get("probeSpec")==GDN_PROBE and v.get("resolved")==130 and v.get("trainableAB")==v.get("adapterReadback")==260 and v.get("params")==14254080 and v.get("physicalCount")==90 and v.get("gradientCount")==130 and v.get("plannerLayers")==34 and v.get("plannerReserve")==2164707495 and v.get("baseFrozen") and v.get("independentFactors") and v.get("knownDeltaVerified") and v.get("syntheticProbeOnly") and v.get("optimizerSteps")==v.get("promptCalls")==v.get("fullModelForward")==0 and v.get("syntheticAdapterSHA256")==digest(checked(out/"synthetic-placement-adapter/adapter_model.safetensors").read_bytes()) and v.get("syntheticAdapterConfigSHA256")==digest(checked(out/"synthetic-placement-adapter/adapter_config.json").read_bytes())):raise Denied("SAVE_FAILED")
                    if role in ("v2","v2p","v2s","v2w","v2a","v2g") and (v.get("resolved")!=40 or v.get("trainableAB")!=80 or not v.get("knownDeltaVerified")):raise Denied("SAVE_FAILED")
                    if role in ("v2w","v2a","v2g","v2probe130",'v2shared14',"v4","v5","v5second","v5reform","v5reformresume","v5aligned","booktrain","booktrain2","booktrain130","booktrain130lr","booktraincourse","bookfit","bookfitfocus","bookfitmemft","bookcoursememft","bookcourseexplicit",'bookcoursebidirectional','bookcoursebid139',*SINGLE_FACT_RESUME_ROLES,"bookfact139train","bookcontrast139train","bookcontrast139continue","bookcontrast139third","bookcontrast139mid","bookcontrast139last","bookcontrast139fourth","bookcontrast139fifth","bookcontrast139sixth","bookcontrast139competition","bookcontrast139semantic","bookcontrast139cross",*MICRO_SPECS,"g0dev","g1dev","g0warm","g1warm","g0eager","g1eager","g0panel","g0cpu","gdevcpu","gdev192","gprob","gsecond","greform","galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob",*AA_ROLES,"gtrainprob","booknativeprob","booknativeprob2","bookcontrastg80native","bookfactg80native","bookfactg80pairgrad","bookfactg80pairgraph","bookfitnative","gsuperbase","gbrief","gtask","gmap","gunit") and v.get("ownHardRSSLimitReadbackBytes")!=(12 if role in ("galigned","grelation","grelationv2","bookg0","bookg1","bookseen","bookcompare2","bookg130","bookg130lr","booklrseen","booklrseen2","bookcourseeval","bookfiteval","bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix","bookfitcpuprob") else 14)*1024**3:raise Denied("SAVE_FAILED")
                    if role in ("o","os","n0r","oh","hr","hc1r") and (v.get("calls")!=1 or v.get("successful")!=1 or not v.get("answerSaved")):raise Denied("SAVE_FAILED")
                    if role in ("n0r","hr","hc1r") and digest(checked(ROOT/"reports/ML02/D3/N0-static-readback-20261223/N0-no-adapter-int8.json").read_bytes())!=v.get("zeroAdapterWitness"):raise Denied("SAVE_FAILED")
                    if role in ("os","n0r","oh","hr","hc1r") and (not v.get("actualPromptCountVerified") or not v.get("stdoutPipeOnly") or not v.get("normalQUIT") or v["stats"]["reused"] or v["stats"]["draftOffered"] or v["stats"]["decodeWindows"]<=0):raise Denied("SAVE_FAILED")
                    with self.lock:
                        if not allowed():raise Denied("REVOKED")
                        with self.data.tx():
                            t=self.task();t.update(observedStep=1,artifactSHA256=h,artifactRef=str(manifest.relative_to(ROOT)),heartbeatAt=now())
                            point=self.data.publish_atomic(t);self.data.register(t,point)
                            self.save_task(t,"committed")
                    break
                if resp.get("state")!="busy": raise Denied("START_FAILED")
                with self.lock,self.data.tx():
                    t=self.task();t["heartbeatAt"]=now();a["heartbeatAt"]=t["heartbeatAt"];self.data.attempt(a)
                    self.save_task(t,"heartbeat",bump=False)
                time.sleep(.5)
        except Denied as e:
            fault=e.args[0];record_frozen_cpu_resource_refusal(a,role,position,e)
        except Exception as exc:
            fault="INTERRUPTED";a["failureType"]=type(exc).__name__
        finally:
            process=child is None;process_evidence=None
            try:
                if child:
                    try:child.send.write(encode(dict(command="exit",identity=ident))+b"\n")
                    except OSError:pass
                    # M17 binds BoundChild.finish byte-for-byte. Observe this ML02-owned
                    # Job after its supervisor exits, then invoke that original finish.
                    import win32event
                    from .platform_win import active
                    started=time.monotonic();count=None;classification="supervisor_wait_failed"
                    try:
                        waited=win32event.WaitForSingleObject(child.proc,800)
                        if waited==0:
                            deadline=time.monotonic()+1.2;classification="query_failed"
                            while True:
                                count=None;count=active(child.job)
                                if count==0 or time.monotonic()>=deadline:break
                                time.sleep(min(.05,max(0,deadline-time.monotonic())))
                            classification="normal_zero" if count==0 else "emergency_finish"
                        elif waited==258:
                            classification="supervisor_timeout"
                            child.terminate()  # original same-Job emergency ownership
                        else:raise OSError("supervisor wait")
                        process=child.finish();classification="normal_zero" if process and classification=="normal_zero" else "terminated_zero" if process else "active_after_deadline"
                        final_classification=classification;classification="query_failed"
                        count=None;count=active(child.job);classification=final_classification
                        if count!=0:process=False;classification="active_after_deadline"
                    except Exception:
                        process=False;count=None
                        if classification not in ("query_failed","supervisor_wait_failed"):classification="finish_failed"
                    finally:
                        process_evidence=dict(result=classification,activeProcesses=count,elapsedMs=int((time.monotonic()-started)*1000))
            except Exception:process=False
            finally:
                done.set();guard.join(.3);self.worker=None
                if child:child.close()
            try:
                device=None
                if base_gpu:
                    ok=False;after=None
                    for _ in range(4):
                        try:
                            r=measurements();after=r["used"]
                            if role in ("bookfitfocuseval","bookfitfocuseval2","bookfitfocuseval3","bookfitmemfteval","bookfitpublic","bookcoursememfteval","bookcoursememfteval2","bookcourseexpliciteval",'bookcoursebideval','bookcoursebid139eval',"bookseen139diag","bookfactnewg0","bookfactg80","bookfactbalanceg80","bookfactbalanceg96","bookfactg0","bookfactg1","bookcontrastg0","bookcontrastteacher","bookcontrastteacher2","bookcontrast139eval","bookcontrast32eval","bookcontrast48eval","bookcontrast64eval","bookcontrast80eval","bookcontrast96eval","bookcontrastcrosseval","bookcontrastcomp88eval","bookcontrastsemantic88eval","bookcontrastpairprob","bookfactg80causal","bookfactbalanceg96causal","bookcontrastpairtail","bookcontrast80tail","bookcontrastcrosstail","bookcontrastg80route","bookcontrastgroupmix") and (not r.get("gpu") or not base_gpu.get("adapter") or r.get("adapter")!=base_gpu["adapter"]):continue
                            if not any(r["gpu"].get(i,0) for i in seen_pids) and not (r["active"]&seen_pids) and after<=base_gpu["used"]+128:
                                ok=True;break
                        except Exception:pass
                    device=dict(verified=ok,originalGPUUsedMiB=base_gpu["used"],afterGPUUsedMiB=after,
                                peakObservedOwnDedicatedBytes=peak_gpu,peakJobAccountingBytesIncludingDeniedRequests=peak_account,jobLimitReadBack=observed_limit,
                                maxSampledJobRSSBytes=peak_rss,maxSampledJobPrivateCommitBytes=peak_private,
                                jobPIDsCount=len(seen_pids),samples=samples)
                with self.lock,self.data.tx():
                    a["lastSupervisorPhase"]=position;self.data.attempt(a)
                self.finish(a["dispatch"],process,lock_free(folder/"worker.lock"),fault,device=device,process_evidence=process_evidence)
            except Exception:self.fail_closed()
