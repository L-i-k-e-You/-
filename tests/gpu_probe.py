"""Run only during an explicitly confirmed short exclusive slot."""
import sys, json, subprocess, time, threading, win32pdh as pdh
from pathlib import Path
sys.path.insert(0,str(Path(__file__).absolute().parents[1]))
from backend.platform_win import *

def read(obj, prefix):
    names = pdh.EnumObjectItems(None,None,obj,100)[1]
    assert names
    q = pdh.OpenQuery()
    try:
        counters = {n:pdh.AddCounter(q,fr"\{obj}({n})\Dedicated Usage") for n in names if n.startswith(prefix)}
        sentinel = pdh.AddCounter(q,fr"\{obj}({names[0]})\Dedicated Usage")
        pdh.CollectQueryData(q)
        pdh.GetFormattedCounterValue(sentinel,pdh.PDH_FMT_LARGE)
        return {n:pdh.GetFormattedCounterValue(h,pdh.PDH_FMT_LARGE)[1] for n,h in counters.items()}
    finally:
        pdh.CloseQuery(q)

def sample(pid=None):
    args = [str(Path(os.environ["SystemRoot"])/"System32/nvidia-smi.exe"), "--query-gpu=memory.used,memory.free,utilization.gpu","--format=csv,noheader,nounits"]
    used,free,load = map(int,subprocess.check_output(args,timeout=1).decode().strip().split(","))
    adapters = read("GPU Adapter Memory","luid_")
    mine = read("GPU Process Memory",f"pid_{pid}_") if pid else {}
    row = dict(at=time.time(),usedMiB=used,freeMiB=free,load=load,adapters=adapters,mine=mine)
    samples.append(row)
    assert adapters and free>=4096 and (load<35 or observing) and time.time()<end-3 and time.monotonic()<deadline-3
    return row

def released(case):
    try:
        return check(case)
    except (KeyError,TypeError,ValueError):
        return False

def check(case):
    a = case["allocation"]["luid"]
    return bool(case["treeStopped"] and case["lockAfterClose"] and case["jobEmpty"] and case["lockFree"] and case["lockHeld"] and
        case["exit"] == (31 if case["mode"]=="crash" else 0) and
        case["peak"]>=case["allocation"]["size"] and len(case["after"])>=3 and
        all(a in obs["adapters"] and not obs["mine"] and
            obs["usedMiB"]<=case["baseline"]["usedMiB"]+8 and
            obs["adapters"][a]<=case["baseline"]["adapters"][a]+8*2**20 for obs in case["after"]))

def run(mode):
    folder=restrict(ROOT/"tmp"/uid())
    lock=folder/"worker.lock"
    baseline=sample()
    assert time.time()<end-15 and time.monotonic()<deadline-15
    dispatch=uid()
    child=BoundChild(dispatch,folder,ROOT/"tests/gpu_worker.py")
    case=dict(mode=mode,baseline=baseline,pid=child.pid,birth=child.birth,dispatch=dispatch,folder=folder.name,started=time.time())
    results.append(case)
    timer=threading.Timer(6,child.terminate)
    timer.start()
    try:
        info=case["allocation"]=child.ask(dict(end=end),3)
        case["members"]=active(child.job)
        assert info["pid"]==child.pid and case["members"]>=1 and job.IsProcessInJob(child.proc,child.job)
        case["lockHeld"]=not lock_free(lock)
        assert info["luid"] in baseline["adapters"]
        case["during"]=[]
        for i in range(6):
            obs=sample(child.pid)
            case["during"].append(obs)
            peak=obs["mine"].get(f'pid_{child.pid}_'+info["luid"],0)
            assert obs["usedMiB"]-baseline["usedMiB"]<512
            if peak>=info["size"]: break
            time.sleep(.07)
        case["peak"]=peak
        assert peak>=info["size"] and case["lockHeld"]
        if mode=="finish":
            time.sleep(.25)
            case["during"].append(sample(child.pid))
        t=time.monotonic()
        if mode=="crash":
            child.send.write(encode(dict(action=mode))+b"\n")
        else:
            case["ack"]=child.ask(dict(action=mode),1)
            assert case["ack"]==dict(action=mode,freed=True)
        case["jobEmpty"]=child.finish()
        case["exit"]=process.GetExitCodeProcess(child.proc)
        case["lockFree"]=lock_free(lock)
        case["exitMs"]=round((time.monotonic()-t)*1000,2)
    finally:
        timer.cancel()
        timer.join()
        if active(child.job): child.terminate()
        case["treeStopped"]=child.finish()
        child.close()
        case["lockAfterClose"]=lock_free(lock)
    case["after"]=[]
    for _ in range(30):
        case["after"].append(sample(case["pid"]))
        case["after"]=case["after"][-3:]
        if released(case):break
        time.sleep(.09)
    case["releaseMs"]=round((time.monotonic()-t)*1000,2)
    case["verified"]=released(case)
    case["missingRejected"]=not any(released(dict(case,**patch)) for patch in [dict(after=[]),dict(peak=None),dict(lockFree=None),dict(jobEmpty=None),dict(after=[{}]*3)])

    assert case["verified"] and case["missingRejected"]

if __name__=="__main__":
    end=float(sys.argv[1])
    assert not sys.flags.optimize and 20<end-time.time()<=300
    deadline=time.monotonic()+end-time.time()
    samples,results=[],[]
    out=ROOT/"reports/ML01"/("M17-"+uid()+".json")
    print(out,flush=True)
    record=dict(build=BUILD,at=time.time(),end=end,samples=samples,results=results,success=False,
        hashes={p.name:digest(p.read_bytes()) for p in [Path(__file__),ROOT/"tests/gpu_worker.py",ROOT/"backend/platform_win.py"]})
    try:
        with exclusive(ROOT/"tmp/M17.lock"):
            observing=True
            # Do not reserve GPU while waiting. Require a continuous quiet interval.
            while time.monotonic()<deadline-25:
                sample()
                recent=samples[-10:]
                if len(recent)==10 and max(r["load"] for r in recent)<35 and max(r["usedMiB"] for r in recent)-min(r["usedMiB"] for r in recent)<16:
                    break
                time.sleep(.2)
            else:
                raise TimeoutError("NO_SLOT")
            observing=False
            for i in range(7):
                sample()
                time.sleep(.05)
            assert max(x["usedMiB"] for x in samples[-17:])-min(x["usedMiB"] for x in samples[-17:])<128
            for mode in ("crash","yield","finish"):
                run(mode)
            record["success"]=True
            print([(c["mode"],c["peak"],c["releaseMs"]) for c in results])
    finally:
        put(out,record)
