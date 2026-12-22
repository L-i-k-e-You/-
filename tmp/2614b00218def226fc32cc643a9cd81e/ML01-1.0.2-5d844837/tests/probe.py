import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend.platform_win import *

base = restrict(ROOT / "tmp" / uid())
p = BoundChild(uid(), base)
try:
    token = [uid(), 1, uid(), 1]
    print(
        "bound",
        p.birth,
        active(p.job),
        p.ask(dict(command="bind", identity=token, step=0, delay=0.04, budget=8, until=time.time() + 8)),
    )
    print("step", p.ask(dict(command="next", identity=token, number=1)), lock_free(base / "worker.lock"))
    p.send.write(encode(dict(command="exit", identity=token)) + b"\n")
    print("exit", p.finish(), lock_free(base / "worker.lock"))
finally:
    p.close()
