"""Exercise the shipped command bytes and launcher in an isolated state directory."""
import json, os, sys, time, subprocess, shutil, http.client, contextlib, io
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).absolute().parents[1]))
from backend import launcher as app, evidence
from backend.platform_win import ROOT, BUILD, restrict, uid, put, digest, lock_free

def harness(base):
    target = app.Instance(base / "isolated")
    app.restrict = lambda p: restrict(base / 'scratch' / p.name)
    original = target.start
    target.start = lambda: original([sys.executable,"-I","-B",__file__,str(base),"--serve"])
    app.Instance = lambda _:target
    if sys.argv[-1]=="--serve":
        sys.argv=[__file__,"--serve"]
        observed=dict(stack=[],bind=[],connect=[],writes=[],otherProcesses=0,reads=0)
        def audit(event,args):
            if event in ("socket.bind","socket.connect"):
                if event=="socket.connect":
                    f=sys._getframe(1)
                    while f is not None:
                        observed["stack"].append(Path(f.f_code.co_filename).name+"."+f.f_code.co_name)
                        f=f.f_back
                address=args[1]
                assert address[0]=="127.0.0.1"
                observed[event.split(".")[1]].append(address[0])
            if event=="subprocess.Popen":
                observed["otherProcesses"]+=1
            if event=="open" and isinstance(args[0],str):
                if args[2] & (os.O_WRONLY|os.O_RDWR|os.O_CREAT):
                    path=Path(args[0]).absolute()
                    assert path.is_relative_to(base), path
                    observed["writes"].append(str(path.relative_to(base)))
                else:
                    observed["reads"]+=1
        sys.addaudithook(audit)
        app.main()
        put(base/("audit-"+uid()+".json"),observed)
        return
    sys.argv=[__file__]
    start=time.monotonic()
    row={}
    def display(reply,cmd):
        if cmd!="open":return
        row["coldMs"]=round((time.monotonic()-start)*1000,2)
        origin=reply["url"].rstrip("/")
        assert origin.startswith("http://127.0.0.1:")
        def call(path,code=200,data=None,auth=None):
            client=http.client.HTTPConnection("127.0.0.1",int(origin.split(":")[-1]),timeout=5)
            headers={"X-ML01-Build":BUILD,"Origin":origin,"Content-Type":"application/json"}
            if auth:headers["Authorization"]="Bearer "+auth
            try:
                client.request("GET" if data is None else "POST",path,None if data is None else json.dumps(data),headers)
                r=client.getresponse()
                assert r.status==code,(path,r.status)
                return r.read()
            finally:
                client.close()
        assert b'<html' in call("/")
        payload=dict(code=reply["code"])
        token=json.loads(call("/api/v1/session/pair",data=payload))["token"]
        call("/api/v1/session/pair",401,payload)
        state=json.loads(call("/api/v1/bootstrap",auth=token))
        assert state["buildId"]==BUILD and len(state["capabilities"])==19
        row.update(home=200,pair=200,replay=401,bootstrap=200,cursor=state["cursor"])
    app.display=display
    with patch("builtins.input",side_effect=["2","4",""]),contextlib.redirect_stdout(io.StringIO()):
        app.main()
    assert row and lock_free(target.lock)
    put(base/("cold-"+uid()+".json"),row)

def test():
    app.verify_installation()
    base=restrict(ROOT/"tmp"/uid())
    src=ROOT/"启动维多利加研究中心.cmd"
    dst=base/src.name
    shutil.copyfile(src,dst)
    # The stub only forwards to this harness using the installed interpreter.
    for rel in ["runtime/venv/Scripts/python.exe","runtime/venv/pyvenv.cfg"]:
        (base/rel).parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(ROOT/rel,base/rel)
    (base/"backend").mkdir()
    (base/"tmp").mkdir()
    (base/"backend/launcher.py").write_text("import subprocess,sys\nsys.exit(subprocess.call("+repr([sys.executable,"-I","-B",__file__,str(base)])+"))")
    for i in range(2):
        proc=subprocess.run([os.environ["COMSPEC"],"/d","/c",dst.name],cwd=base,stdin=subprocess.DEVNULL,capture_output=True,timeout=30)
        if proc.returncode:
            raise RuntimeError(proc.stderr.decode("utf8","replace")[-1200:])
        assert src.read_bytes()==dst.read_bytes()
    cold=[json.loads(p.read_bytes()) for p in base.glob("cold-*.json")]
    audits=[json.loads(p.read_bytes()) for p in base.glob("audit-*.json")]
    assert len(cold)==len(audits)==2
    assert all(a["bind"] and set(a["bind"]+a["connect"])=={"127.0.0.1"} and not a["otherProcesses"] for a in audits)
    assert evidence.status()["gpuSource"] and evidence.status()["ownerSource"]
    assert evidence.status()["accepted"]
    read = evidence.read_record
    for bad in (None, {"decision":"accepted","build":"old"},dict(read(evidence.OWNER)["overall"],decision="pending")):
        with patch.object(evidence,"read_record",side_effect=lambda n:dict(read(n),overall=bad) if n==evidence.OWNER else read(n)):
            assert not evidence.status()["accepted"]
    for name in [evidence.GPU,evidence.OWNER]:
        with patch.dict(evidence.PINS,{name:"0"*64}):
            result=evidence.status()
            assert result["status"]=="证据待核" and not result["accepted"]
    with patch.object(evidence,"BUILD","other"):
        assert evidence.status()["status"]=="证据待核"
    with patch.object(evidence,"checked",side_effect=FileNotFoundError()):
        assert evidence.status()["status"]=="证据待核"
    out=ROOT/"reports/ML02/check-36ff7aabeb6d4c3fb91d0cea4c834895"/("startup-"+uid()+".json")
    put(out,dict(build=BUILD,cold=cold,audits=audits,launcher=digest(src.read_bytes()),decisionChecks=True,wrongVersion=True,missing=True,pinMismatch=True))
    print(out,cold)

if __name__=="__main__":
    if len(sys.argv)==1:test()
    else:harness(Path(sys.argv[1]))

