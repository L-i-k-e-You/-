"""Real ML01 no-model intent/window tests. The isolated ledger is never a GPU permit."""
from pathlib import Path
import json,sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from backend.control import Denied
from backend.platform_win import ROOT,uid,restrict
from backend.ml02_exec import ML02Center,BINDING,OUT,params
WINDOW="ml02.env.window";BUILD="ml02.env.build";WINDOW_PARAMS=params(WINDOW);BUILD_PARAMS=params(BUILD);SCOPE=WINDOW_PARAMS["scope"]
def actual_job_membership_contract():
    """Non-model child and caller only; no service, device, training or app state writes."""
    import os,time,win32com.client
    from backend.platform_win import BoundChild
    from backend.ml02_exec import account_gpu_members,own_pids
    id=uid();scratch=restrict(ROOT/'tmp'/('ml02-job-identity-'+id));childfile=scratch/'owner.py'
    childfile.write_text("import sys,subprocess\nsys.stdin.buffer.readline()\np=subprocess.Popen([sys.executable,'-I','-S','-B','-c','import sys;sys.stdin.buffer.readline()'],stdin=subprocess.PIPE)\nprint(p.pid,flush=True)\nsys.stdin.buffer.readline()\np.stdin.write(b'q\\n');p.stdin.close();print(p.wait(timeout=3),flush=True)\n",encoding='utf8')
    c=BoundChild(id,scratch,script=childfile)
    try:
     w=win32com.client.GetObject(r"winmgmts:root\cimv2")
     def born(pid):return str(next(iter(w.ExecQuery(f'SELECT CreationDate FROM Win32_Process WHERE ProcessId={pid}'))).CreationDate)
     start=time.time_ns()//100+116444736000000000;before=own_pids(c.job)
     c.send.write(b'g\n');p=int(c.receive(10));b=born(p)
     after=time.time_ns()//100+116444736000000000
     def check(x,birth,ft):
      try:return x in account_gpu_members(c.job,before,dict(active={x},basalt={x},basaltBorn={x:birth},activeQueryBeganFT=ft))
      except Denied:return False
     marks={'old_snapshot_rejects_own_new_child':p not in before,'real_child_owned':check(p,b,after),'self_not_in_job':not check(os.getpid(),born(os.getpid()),after),'born_after_sample_not_authorized':not check(p,b,start),'mismatched_native_creation_rejected':not check(p,b[:20]+('0' if b[20]!='0' else '1')+b[21:],after),'normal_existing_member':check(c.pid,born(c.pid),after)}
     c.send.write(b'q\n');assert c.receive(10)==0;marks['exited_rejected']=not check(p,b,after);marks['normal_cleanup']=c.finish()
     assert all(marks.values()),marks
     return marks
    finally:c.close()

def native_quiet_contract():
    from unittest.mock import patch
    from backend.ml02_exec import idle_snapshot
    def probe(series,window,expected):
        std=dict(util=0,free=11225,used=927,gpu={1:1024},active=set(),basalt=set())
        with patch("backend.ml02_exec.measurements",side_effect=[{**std,**v} for v in series]) as m,patch("backend.ml02_exec.time.sleep"):
            try:idle_snapshot(window);ok=True
            except Denied:ok=False
            assert ok==expected
            return m.call_count
    assert probe([{"util":62},{}],0,False)==2
    assert probe([{"util":62},{}]+[{}]*6,45,True)==8
    assert probe([{},{"active":{7}}],45,False)==2
    assert probe([{"gpu":{}},{}],45,False)==2
    assert probe([{"free":10495},{}],45,False)==2
    assert probe([{},{"used":1100}],45,False)==2
    assert probe([{"gpu":{2:513*1024**2}},{}],45,False)==2
    return 7

def frozen_cpu_gpu_contract():
    """Only the uniquely frozen CPU evaluation may ignore the aggregate graphics utilization."""
    from unittest.mock import patch
    from backend.ml02_exec import idle_snapshot
    from workers.ml02_tech import job_env
    role="bookfitfocuseval"
    std=dict(util=62,free=11225,used=927,gpu={1:1024},active=set(),basalt=set(),adapter="fixture-device",desktopActive={1},unclassifiedActive=False)
    def probe(series,window,expect,selected=role):
        with patch("backend.ml02_exec.measurements",side_effect=[{**std,**v} for v in series]) as m,patch("backend.ml02_exec.time.sleep"):
            try:idle_snapshot(window,role=selected);ok=True
            except Denied as e:ok=e.resource_reason
            assert ok==expect,(selected,ok,expect)
            return m.call_count
    # Both dispatch/submit and supervisor must still require three consecutive pairs of all non-util guards.
    assert probe([{}]*6,8,True)==6
    assert probe([{}]*6,45,True)==6
    assert probe([{}]*6,8,True,"bookfitfocuseval2")==6
    assert probe([{}, {}, {}, {"active":{7}}],45,"FOREIGN_ENGINE","bookfitfocuseval2")==4
    assert probe([{}]*6,8,True,"bookfitfocuseval3")==6
    assert probe([{}, {}, {}, {"active":{7}}],45,"FOREIGN_ENGINE","bookfitfocuseval3")==4
    for window in (8,45):
        assert probe([{}]*6,window,True,"bookfitmemfteval")==6
        assert probe([{}]*6,window,True,"bookfitpublic")==6
        assert probe([{}]*6,window,True,"bookcoursememfteval")==6
        assert probe([{}]*6,window,True,"bookcoursememfteval2")==6
        assert probe([{}]*6,window,True,"bookcourseexpliciteval")==6
        assert probe([{}]*6,window,True,"bookcoursebideval")==6
        assert probe([{}]*6,window,True,"bookcoursebid139eval")==6
    for old in (None,"bookfiteval","bookfitfocus","bookfitmemft","v2g","unknown"):
        assert probe([{},{}],0,"GPU_NOT_QUIET",old)==2
    for window in (8,45):
        for fault,want in (({"active":{7}},"FOREIGN_ENGINE"),({"basalt":{7}},"FOREIGN_ENGINE"),({"gpu":{}},"GPU_ACCOUNTING"),({"free":10495},"GPU_VRAM"),({"gpu":{2:513*1024**2}},"GPU_PROCESS_MEMORY"),({"used":1100},"GPU_MEMORY_CHANGE"),({"adapter":"other-device"},"DEVICE_ID"),({"unclassifiedActive":True},"GPU_ENGINE_UNCLASSIFIED"),({"desktopActive":set()},"GPU_ENGINE_UNOBSERVED"),({"util":None},"GPU_ACCOUNTING")):
            # First pair safe, then second has one noncompliant sample, so it may not pass.
            assert probe([{}, {}, {},fault],window,want)==4
            assert probe([{}, {}, {},fault],window,want,"bookfitmemfteval")==4
            assert probe([{}, {}, {},fault],window,want,"bookfitpublic")==4
            assert probe([{}, {}, {},fault],window,want,"bookcoursememfteval")==4
            assert probe([{}, {}, {},fault],window,want,"bookcoursememfteval2")==4
            assert probe([{}, {}, {},fault],window,want,"bookcourseexpliciteval")==4
            assert probe([{}, {}, {},fault],window,want,"bookcoursebideval")==4
            assert probe([{}, {}, {},fault],window,want,"bookcoursebid139eval")==4
    from backend.ml02_exec import cpu_eval_device_guard
    assert cpu_eval_device_guard(std,{7},std) is None
    for v,want in (({"active":{7}},"GPU_CPU_ROLE_COMPUTE"),({"active":{8}},"FOREIGN_ENGINE"),({"basalt":{8}},"FOREIGN_ENGINE"),({"gpu":{1:1024,7:1}},"GPU_PROCESS_MEMORY"),({"gpu":{}},"GPU_ACCOUNTING"),({"adapter":"other-device"},"DEVICE_ID"),({"unclassifiedActive":True},"GPU_ENGINE_UNCLASSIFIED"),({"desktopActive":set()},"GPU_ENGINE_UNOBSERVED"),({"desktopActive":{7}},"GPU_CPU_ROLE_GRAPHICS"),({"util":None},"GPU_ACCOUNTING")):
        try:cpu_eval_device_guard(std,{7},{**std,**v})
        except Denied as e:assert e.resource_reason==want
        else:raise AssertionError("CPU conflict admitted")
    assert job_env(role,ROOT/"tmp"/"unused-scope")["CUDA_VISIBLE_DEVICES"]=="-1"
    assert job_env("bookfitfocuseval2",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    from backend.ml02_exec import run_key,ml02_time_limit
    next_window=params("ml02.bookfitfocuseval2.window")
    assert next_window["seconds"]==1800 and next_window["margin"]==600 and run_key("bookfitfocuseval2")!=run_key(role)
    assert ml02_time_limit("bookfitfocuseval2",next_window["scope"],next_window["inputs"])==28750
    assert job_env("bookfitfocuseval3",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    after=params("ml02.bookfitfocuseval3.window")
    assert after["seconds"]==1800 and after["margin"]==600 and run_key("bookfitfocuseval3")!=run_key("bookfitfocuseval2")
    assert ml02_time_limit("bookfitfocuseval3",after["scope"],after["inputs"])==29177
    assert job_env("bookfitfocus",ROOT/"tmp"/"unused-scope")["CUDA_VISIBLE_DEVICES"]=="0"
    assert job_env("bookfitmemfteval",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    mem=params("ml02.bookfitmemfteval.window");assert mem["seconds"]==1800 and mem["margin"]==600 and run_key("bookfitmemfteval")!=run_key("bookfitfocuseval3")
    assert ml02_time_limit("bookfitmemfteval",mem["scope"],mem["inputs"])==30186
    assert job_env("bookfitmemft",ROOT/"tmp"/"unused-scope")["CUDA_VISIBLE_DEVICES"]=="0"
    assert job_env("bookfitpublic",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    pub=params("ml02.bookfitpublic.window");assert pub["seconds"]==1800 and pub["margin"]==600 and run_key("bookfitpublic")!=run_key("bookfitmemfteval")
    assert ml02_time_limit("bookfitpublic",pub["scope"],pub["inputs"])==30282
    from workers.ml02_tech import secondary_native_arm
    assert secondary_native_arm("bookfitpublic","GMEMFT") and not secondary_native_arm("bookfitpublic","GFOCUS") and not secondary_native_arm("bookfitpublic","G0")
    assert not secondary_native_arm("bookfitmemfteval","GMEMFT") and secondary_native_arm("bookcompare2","G2") and secondary_native_arm("galigned","GA")
    assert job_env("bookcoursememfteval",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    four=params("ml02.bookcoursememfteval.window");assert four["seconds"]==1800 and four["margin"]==600 and run_key("bookcoursememfteval")!=run_key("bookfitpublic")
    assert ml02_time_limit("bookcoursememfteval",four["scope"],four["inputs"])==31684
    from workers.ml02_tech import third_native_arm
    assert secondary_native_arm("bookcoursememfteval","GMEMFT16") and not third_native_arm("bookcoursememfteval","GMEMFT16")
    assert third_native_arm("bookcoursememfteval","GMEMFT32") and not secondary_native_arm("bookcoursememfteval","GMEMFT32")
    assert not secondary_native_arm("bookcoursememfteval","GEQUAL16") and not third_native_arm("bookcoursememfteval","GEQUAL16") and not third_native_arm("bookfitpublic","GMEMFT32")
    assert job_env("bookcoursememfteval2",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    retry=params("ml02.bookcoursememfteval2.window");assert retry["seconds"]==1800 and retry["margin"]==600 and run_key("bookcoursememfteval2")!=run_key("bookcoursememfteval")
    assert ml02_time_limit("bookcoursememfteval2",retry["scope"],retry["inputs"])==31718
    assert secondary_native_arm("bookcoursememfteval2","GMEMFT16") and third_native_arm("bookcoursememfteval2","GMEMFT32") and not secondary_native_arm("bookcoursememfteval2","GMEMFT32")
    assert job_env("bookcourseexpliciteval",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    explicit=params("ml02.bookcourseexpliciteval.window");assert explicit["seconds"]==1800 and explicit["margin"]==600 and run_key("bookcourseexpliciteval")!=run_key("bookcoursememfteval2")
    assert ml02_time_limit("bookcourseexpliciteval",explicit["scope"],explicit["inputs"])==33269
    assert secondary_native_arm("bookcourseexpliciteval","GFACT16") and third_native_arm("bookcourseexpliciteval","GFACT32") and not secondary_native_arm("bookcourseexpliciteval","GFACT32") and not third_native_arm("bookcourseexpliciteval","GMEMFT32")
    assert job_env("bookcoursebideval",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    bid=params("ml02.bookcoursebideval.window");assert bid["seconds"]==1800 and bid["margin"]==600 and run_key("bookcoursebideval")!=run_key("bookcourseexpliciteval")
    assert ml02_time_limit("bookcoursebideval",bid["scope"],bid["inputs"])==34490
    assert not secondary_native_arm("bookcoursebideval","G1") and not third_native_arm("bookcoursebideval","G1")
    assert job_env("bookcoursebid139eval",ROOT/"tmp"/"unused-scope")==job_env(role,ROOT/"tmp"/"unused-scope")
    new139=params("ml02.bookcoursebid139eval.window");assert new139["seconds"]==1800 and new139["margin"]==600 and run_key("bookcoursebid139eval")!=run_key("bookcoursebideval")
    assert ml02_time_limit("bookcoursebid139eval",new139["scope"],new139["inputs"])==35855
    assert not secondary_native_arm("bookcoursebid139eval","G139") and not third_native_arm("bookcoursebid139eval","G139")
    return 234

def frozen_cpu_refusal_reason_contract():
    from backend.ml02_exec import record_frozen_cpu_resource_refusal,account_gpu_members
    from unittest.mock import patch
    # The same existing reasonCode remains UNAVAILABLE, and only a fixed safe code is stored.
    answers=("DEVICE_ID","GPU_ACCOUNTING","GPU_ENGINE_UNCLASSIFIED","GPU_ENGINE_UNOBSERVED","GPU_CPU_ROLE_COMPUTE","GPU_CPU_ROLE_GRAPHICS","GPU_PROCESS_MEMORY","FOREIGN_ENGINE")
    for answer in answers:
        a={"reasonCode":"UNAVAILABLE"}
        record_frozen_cpu_resource_refusal(a,"bookfitfocuseval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert a=={"reasonCode":"UNAVAILABLE","resourceReason":answer}
        new={"reasonCode":"UNAVAILABLE"};record_frozen_cpu_resource_refusal(new,"bookfitfocuseval2","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert new==a
        after={"reasonCode":"UNAVAILABLE"};record_frozen_cpu_resource_refusal(after,"bookfitfocuseval3","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert after==a
        mem={};record_frozen_cpu_resource_refusal(mem,"bookfitmemfteval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert mem=={"resourceReason":answer}
        pub={};record_frozen_cpu_resource_refusal(pub,"bookfitpublic","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert pub==mem
        four={};record_frozen_cpu_resource_refusal(four,"bookcoursememfteval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert four==mem
        retry={};record_frozen_cpu_resource_refusal(retry,"bookcoursememfteval2","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert retry==mem
        explicit={};record_frozen_cpu_resource_refusal(explicit,"bookcourseexpliciteval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert explicit==mem
        bid={};record_frozen_cpu_resource_refusal(bid,"bookcoursebideval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert bid==mem
        new139={};record_frozen_cpu_resource_refusal(new139,"bookcoursebid139eval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason=answer))
        assert new139==mem
        other={"reasonCode":"UNAVAILABLE"}
        record_frozen_cpu_resource_refusal(other,"bookfit","verify_gpu_job_membership",Denied("UNAVAILABLE",resource_reason=answer))
        assert other=={"reasonCode":"UNAVAILABLE"}
    a={};record_frozen_cpu_resource_refusal(a,"bookfitfocuseval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason="some external raw data"))
    assert a=={}
    record_frozen_cpu_resource_refusal(a,"bookfitfocuseval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE"))
    assert a=={}
    record_frozen_cpu_resource_refusal(a,"bookfitfocuseval","verify_gpu_job_membership",Denied("UNAVAILABLE"))
    assert a=={"resourceReason":"GPU_JOB_OWNERSHIP"}
    with patch("backend.ml02_exec.own_pids",return_value={7}):
        try:account_gpu_members(None,{7},dict(active={8},basalt=set()))
        except Denied as e:
            assert e.code=="UNAVAILABLE" and e.resource_reason=="FOREIGN_ENGINE"
        else:raise AssertionError("foreign compute allowed")
    return 92

def native_wire_contract():
    # Synthetic line streams only. No real model, GPU, port, ledger permit or user data.
    from workers.ml02_tech import stdio_first
    import io,tempfile
    class Native:
        def __init__(self,reply):
            self.stdin=io.BytesIO();self.stdout=io.BytesIO(reply);self.rc=None
        def poll(self):return self.rc
        def wait(self,timeout):self.rc=0;return self.rc
    ids=[5,6,7]
    good=b"READY 512 stop\nT 123\nT 234\nDONE 2 3 1.0 2.0 length 0 0 0 0 0 0 0 0 3 0 2 1.0\n"
    cases=dict(valid=good,noReady=good.replace(b"READY 512 stop\n",b""),wrongContext=good.replace(b"READY 512",b"READY 1024"),
               retainedHistory=good.replace(b"length 0 0 0",b"length 0 0 1"),draftEnabled=good.replace(b"length 0 0 0",b"length 0 1 0"),
               wrongTokenCount=good.replace(b"DONE 2 3",b"DONE 3 3"),wrongPromptCount=good.replace(b"DONE 2 3",b"DONE 2 4"),
               noDecode=good.replace(b" 3 0 2 1.0",b" 3 0 0 1.0"),requestRefused=b"READY 512 stop\nERR refused\n",
               earlyExit=b"INFO engine=fixture\n",doubleReady=good.replace(b"T 123",b"READY 512 stop\nT 123"))
    proven=0
    for key,answer in cases.items():
        with tempfile.TemporaryDirectory(dir=ROOT/"tmp") as root:
            loc=Path(root)
            try:
                toks,r=stdio_first(Native(answer),ids,time.monotonic()+2,loc)
            except ValueError:
                assert key!="valid"
                if key in ("noReady","wrongContext","earlyExit"):assert not (loc/"request-stdin.bin").exists()
            else:
                assert key=="valid" and toks==[123,234] and r["decodeWindows"]==2 and (loc/"request-stdin.bin").read_bytes()==b"GEN 64 5,6,7\n"
            proven+=1
    return proven

def checkpoint_contract():
    from unittest.mock import patch
    from backend.storage import Ledger
    from backend.platform_win import encode,digest
    from workers.ml02_tech import STAGES,BIND
    root=restrict(ROOT/"tmp"/("ml02-checkpoint-"+uid()));out=root/"CPU-fixture";out.mkdir()
    with patch.dict(STAGES,{"env":("ML02:V2:startup:cpuonly",out,None)}):
        db=Ledger(root)
        try:
            dispatch=uid();tid=uid();identity=[tid,1,dispatch,1]
            receipt=dict(scope=STAGES["env"][0],inputs=BIND,identity=identity,CPUOnly=True,modelLoads=0)
            raw=encode(receipt);(out/"build-receipt.json").write_bytes(raw)
            task=dict(taskId=tid,kind="ml02.env",inputRef=BIND,dispatch=dispatch,attemptId=1,atomicReceiptVersion=1,
                      artifactSHA256=digest(raw),checkpointRef=None,durableStep=0,observedStep=1,revoked=False,
                      phase="completed",taskRevision=1)
            with db.tx():
                db.save("tasks",tid,task);db.attempt(dict(taskId=tid,attemptId=1,dispatch=dispatch,generation=1,phase="completed"),True)
                cp=db.publish_atomic(task);db.register(task,cp);db.save("tasks",tid,task)
            db.db.close();db=Ledger(root);db.reconcile()
            assert db.get("tasks",tid)["phase"]=="completed" and db.verify(cp["id"],task,cp["fingerprint"])["step"]==1
            assert db.db.execute("SELECT count(*) FROM units WHERE task=?",(tid,)).fetchone()[0]==1
            for bad in (dict(task,revoked=True),dict(task,inputRef="0"*64),dict(task,dispatch=uid())):
                try:db.verify(cp["id"],bad,cp["fingerprint"])
                except ValueError:pass
                else:raise AssertionError("invalid proof accepted")
            (out/"build-receipt.json").write_bytes(encode(dict(receipt,identity=[uid(),1,uid(),1])))
            db.reconcile();assert db.get("tasks",tid)["phase"]=="invalid" and not db.get("checkpoints",cp["id"])["valid"]
            return True
        finally:db.db.close()

def run():
    root=restrict(ROOT/"tmp"/("ml02-d3-controls-"+uid()));c=ML02Center(root)
    result={}; before=OUT.exists()
    def act(a,p,s='operator'):return c.run(s,c.preflight(s,a,p))
    def reject(key,fn,want):
        try:fn()
        except Denied as exc:
            assert exc.code==want,(key,exc.code,want);result[key]=want
        else:raise AssertionError(key)
    try:
        reject("no_owned_scope",lambda:act(WINDOW,WINDOW_PARAMS),"SCOPE_DENIED")
        act("control.takeover",{"scope":"run"})
        # Verify the original actual dispatch/intent guard, not the fake GPU counter.
        cpu_window="ml02.bookfitfocuseval.window";cpu_build="ml02.bookfitfocuseval.build"
        saved_slot=c.m["slot"];c.m["slot"]="busy"
        try:
            reject("frozen_cpu_busy_window_refused",lambda:act(cpu_window,params(cpu_window)),"RELEASE_PENDING")
            reject("frozen_cpu_busy_build_refused",lambda:act(cpu_build,params(cpu_build)),"RELEASE_PENDING")
        finally:c.m["slot"]=saved_slot
        reject("frozen_cpu_cannot_forge_scope",lambda:act(cpu_window,dict(params(cpu_window),scope="other")),"SCOPE_DENIED")
        from unittest.mock import patch
        from types import SimpleNamespace
        from backend.ml02_exec import ml02_time_limit
        # Call the real file/resource gate directly on this isolated ledger. Only predecessor verification
        # is synthetic. Rejected calls never get a dispatch permit.
        with patch("backend.ml02_exec.role_verified",return_value=True):
            with patch("win32api.GlobalMemoryStatusEx",return_value={"AvailPhys":16*1024**3-1}):
                reject("frozen_cpu_insufficient_ram",lambda:c.check_files(cpu_build,None),"UNAVAILABLE")
            with patch("win32api.GlobalMemoryStatusEx",return_value={"AvailPhys":16*1024**3}),patch("backend.ml02_exec.shutil.disk_usage",return_value=SimpleNamespace(free=97_000_000_000-1)):
                reject("frozen_cpu_insufficient_disk",lambda:c.check_files(cpu_build,None),"DISK")
        cp=params(cpu_build)
        assert ml02_time_limit("bookfitfocuseval",cp["scope"],cp["inputs"])==28691
        reject("frozen_cpu_wrong_budget_binding",lambda:ml02_time_limit("bookfitfocuseval",cp["scope"],"0"*64),"VERSION")
        oldw,oldclock,oldheld,oldinhibit=c.m["window"],c.window_clock,c.m["held"],c.inhibit.is_set()
        wall,tick=time.time(),time.monotonic()
        c.m["window"]=dict(start=wall,end=wall+600,margin=600,exclusive=True,scope=cp["scope"],inputBinding=cp["inputs"])
        c.window_clock=(wall,tick+600,wall-tick);c.m["held"]=False;c.inhibit.clear()
        try:
            with patch("backend.ml02_exec.previous_verified",return_value=True):
                reject("frozen_cpu_exit_margin_not_waived",lambda:act(cpu_build,cp),"EXIT_MARGIN_LOW")
        finally:
            c.m["window"]=oldw;c.window_clock=oldclock;c.m["held"]=oldheld
            if oldinhibit:c.inhibit.set()
        reject("request_must_match_fixed_inputs",lambda:act(WINDOW,dict(WINDOW_PARAMS,inputs="0"*64)),"SCOPE_DENIED")
        reject("cannot_cut_exit_budget",lambda:act(WINDOW,dict(WINDOW_PARAMS,margin=60)),"SCOPE_DENIED")
        act("window.set",dict(seconds=120,margin=5,exclusive=True))
        reject("numeric_window_cannot_build",lambda:act(BUILD,BUILD_PARAMS),"WINDOW_UNKNOWN")
        reject("cannot_skip_environment_for_V2",lambda:act("ml02.v2p.window",params("ml02.v2p.window")),"UNAVAILABLE")
        reject("native_LoRA_cannot_skip_environment",lambda:act("ml02.v2g.window",params("ml02.v2g.window")),"UNAVAILABLE")
        reject("LoRA_cannot_skip_environment",lambda:act("ml02.v2a.window",params("ml02.v2a.window")),"UNAVAILABLE")
        reject("RSS_cannot_skip_environment",lambda:act("ml02.v2w.window",params("ml02.v2w.window")),"UNAVAILABLE")
        reject("SSD_cannot_skip_environment",lambda:act("ml02.v2s.window",params("ml02.v2s.window")),"UNAVAILABLE")
        for role in ("oh","hr"):
            reject("new_native_pair_needs_real_predecessor_"+role,lambda:act("ml02."+role+".window",params("ml02."+role+".window")),"UNAVAILABLE")
        reject("CPU_HC_requires_actual_N0_build",lambda:act("ml02.hc.window",params("ml02.hc.window")),"UNAVAILABLE")
        reject("cannot_skip_active_mapping_for_O",lambda:act("ml02.o.window",params("ml02.o.window")),"UNAVAILABLE")
        reject("stdio_O_needs_real_V2",lambda:act("ml02.os.window",params("ml02.os.window")),"UNAVAILABLE")
        reject("stdio_N0_needs_real_pack",lambda:act("ml02.n0r.window",params("ml02.n0r.window")),"UNAVAILABLE")
        reject("cpu_N0_still_needs_verified_mapping",lambda:act("ml02.n0.window",params("ml02.n0.window")),"UNAVAILABLE")
        from unittest.mock import patch
        from backend.ml02_exec import previous_verified
        for hasO,hasN0 in ((False,False),(False,True),(True,False),(True,True)):
            with patch("backend.ml02_exec.role_verified",side_effect=lambda cx,r: {"v2g":True,"os":hasO,"n0":hasN0}[r]):
                assert previous_verified(c,"n0") and previous_verified(c,"n0r")==bool(hasO and hasN0)
        result["CPU_pack_independent_but_comparison_requires_O_and_N0"]=True
        act(WINDOW,WINDOW_PARAMS);assert c.m["window"]["scope"]==SCOPE and c.m["window"]["margin"]==600
        result["new_scope_real_ML01_ledger"]=True
        reject("new_scope_cannot_selfcheck",lambda:act("selfcheck.start",{}),"SCOPE_DENIED")
        reject("other_session_cannot_build",lambda:act(BUILD,BUILD_PARAMS,"observer"),"SCOPE_DENIED")
        reject("isolated_fixture_never_dispatches",lambda:act(BUILD,BUILD_PARAMS),"SCOPE_DENIED")
        old=c.preflight("operator",WINDOW,WINDOW_PARAMS)
        act("window.revoke",{})
        reject("revocation_invalidates_old_intent",lambda:c.run("operator",old),"TARGET_CHANGED")
        reject("revoked_zero_work",lambda:act(BUILD,BUILD_PARAMS),"WINDOW_UNKNOWN")
        assert c.m["slot"] in ("free","released","idle") and c.worker is None and not c.data.rows("attempts",-1)
        assert OUT.exists()==before
        result.update(attempts=0,packageCreated=False,modelOrGPU=False)
        # A GPU job with a vanished process/lock but no device release evidence must remain pending.
        for ok in (False,True):
            sub=ML02Center(restrict(ROOT/"tmp"/("ml02-d3-release-"+uid())))
            try:
                t=dict(taskId=uid(),dispatch=uid(),attemptId=1,kind="ml02.v2",phase="running",taskRevision=0,
                       observedStep=0,durableStep=0,checkpointRef=None,revoked=False,reasonCode=None)
                attempt=dict(taskId=t["taskId"],attemptId=1,dispatch=t["dispatch"])
                with sub.data.tx():
                    sub.m.update(current=t["taskId"],slot="busy");sub.save_task(t,"synthetic");sub.data.attempt(attempt)
                sub.finish(t["dispatch"],True,True,"INTERRUPTED",device={"verified":ok})
                assert sub.m["slot"]==("released" if ok else "pending")
                assert sub.m["release"]["gpu"]==("released" if ok else "pending")
                result["gpu_fixture_"+str(ok)]=sub.m["release"]["gpu"]
            finally:sub.data.db.close()
        from backend.ml02_exec import progress_rows
        trial=[{"state":"未验证"}]*4;titles={"gdev192":"公开配对诊断"}
        active=({"at":1,"endedAt":None},{"phase":"running","kind":"ml02.gdev192"})
        failed=({"at":1,"endedAt":3},{"phase":"failed","kind":"ml02.gdev192"})
        prove={"v5":("public",3,{"effectiveSteps":16,"consumedTrainingRows":list(range(64)),"restoredOptimizerAndSchedulerAt":4,"nativeRNGReadback":True})}
        read=lambda proofs,jobs,slot,valid:progress_rows(proofs,jobs,slot,valid,trial,True,titles)
        rendered=read(prove,[active],"busy",True)
        assert any(x["state"]=="进行中" for x in rendered) and any("16/16" in x["detail"] and "64 条" in x["detail"] for x in rendered)
        assert any(x["state"]=="未通过" for x in read({},[failed],"released",True))
        assert any(x["state"]=="未启动" for x in read({},[],"free",True))
        assert any("不把缺失字段当作0" in x["detail"] for x in read({},[],"free",False))
        result["existing_ui18_progress_positive_negative"]=5
        result["real_job_observer_positive_negative"]=actual_job_membership_contract()
        result["no_model_native_stdio_positive_negative"]=native_wire_contract()
        result["native_idle_precreation_positive_negative"]=native_quiet_contract()
        result["frozen_CPU_GPU_gate_positive_negative"]=frozen_cpu_gpu_contract()
        result["frozen_CPU_refusal_reason_positive_negative"]=frozen_cpu_refusal_reason_contract()
        # Existing actual Ledger.finish preserves the per-attempt safe cause, does not rewrite phase/release.
        sub=ML02Center(restrict(ROOT/"tmp"/("ml02-cpu-refusal-"+uid())))
        try:
            from backend.ml02_exec import record_frozen_cpu_resource_refusal
            t=dict(taskId=uid(),dispatch=uid(),attemptId=1,kind="ml02.bookfitfocuseval",phase="running",taskRevision=0,observedStep=0,durableStep=0,checkpointRef=None,revoked=False,reasonCode=None)
            a=dict(taskId=t["taskId"],attemptId=1,dispatch=t["dispatch"])
            record_frozen_cpu_resource_refusal(a,"bookfitfocuseval","verify_frozen_CPU_no_GPU",Denied("UNAVAILABLE",resource_reason="GPU_ENGINE_UNOBSERVED"))
            with sub.data.tx():
                sub.m.update(current=t["taskId"],slot="busy");sub.save_task(t,"synthetic");sub.data.attempt(a)
            sub.finish(t["dispatch"],True,True,"UNAVAILABLE",device={"verified":True})
            r=sub.data.get("attempts",a["dispatch"])
            assert r["resourceReason"]=="GPU_ENGINE_UNOBSERVED" and r["reasonCode"]=="UNAVAILABLE" and r["phase"]=="failed" and sub.m["slot"]=="released"
            result["frozen_CPU_refusal_persists_existing_finish"]=True
        finally:sub.data.db.close()
        result["restart_preserves_verified_artifact_and_rejects_tamper"]=checkpoint_contract()
        return result
    finally:c.data.db.close()

def single_fact_disk_contract():
    from backend.ml02_exec import scoped_disk_reserve
    # Decimal bytes. Only three isolated new roles use the smaller D reserve;
    # all prior and unknown roles retain the original 97 GB floor.
    GB=1_000_000_000
    assert scoped_disk_reserve("bookfact139train",97*GB,96*GB,admission=True)
    assert not scoped_disk_reserve("bookfact139train",97*GB,95_799_999_999,admission=True)
    assert scoped_disk_reserve("bookfact139train",97*GB,95_800_000_000,admission=True)
    assert not scoped_disk_reserve("bookfact139train",96_999_999_999,140*GB,admission=True)
    assert scoped_disk_reserve("bookfact139train",97*GB,95*GB,start_d=95_800_000_000)
    assert not scoped_disk_reserve("bookfact139train",97*GB,94_999_999_999,start_d=95_800_000_000)
    assert not scoped_disk_reserve("bookfact139train",97*GB,96*GB,start_d=96_800_000_001)
    assert scoped_disk_reserve("bookfactg0",97*GB,95_016_000_000,admission=True)
    assert not scoped_disk_reserve("bookfactg1",97*GB,95_099_999_999,admission=True)
    assert not scoped_disk_reserve("bookcontrast139train",97*GB,96*GB,admission=True)
    assert not scoped_disk_reserve("unregistered",97*GB,96*GB,start_d=96*GB)
    assert scoped_disk_reserve("bookcontrast139train",97*GB,97*GB,admission=True)
    # Only the fixed follow-up scope may use 92 GB floor; the old single-fact roles remain 95 GB.
    assert scoped_disk_reserve("bookfactepoch2",97*GB,92_800_000_000,admission=True)
    assert not scoped_disk_reserve("bookfactepoch2",97*GB,92_799_999_999,admission=True)
    assert not scoped_disk_reserve("bookfactepoch2",96_999_999_999,100*GB,admission=True)
    assert scoped_disk_reserve("bookfactepoch2",97*GB,92*GB,start_d=92_800_000_000)
    assert not scoped_disk_reserve("bookfactepoch2",97*GB,91_999_999_999,start_d=92_800_000_000)
    assert not scoped_disk_reserve("bookfact139train",97*GB,92_800_000_000,admission=True)
    assert not scoped_disk_reserve("bookfactepoch6",97*GB,96*GB,admission=True)
    assert scoped_disk_reserve("bookfactnewg0",97*GB,92_016_000_000,admission=True)
    assert scoped_disk_reserve("bookfactg80",97*GB,92_100_000_000,admission=True)
    return 21

if __name__=="__main__":print(json.dumps({**run(),"single_fact_disk_positive_negative":single_fact_disk_contract()},ensure_ascii=False,indent=2))
