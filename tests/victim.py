import os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend.platform_win import *

folder = checked(ROOT / "tmp" / sys.argv[2])
p = BoundChild(sys.argv[1], folder, ROOT / "tests/descendant.py")
assert p.receive(3) and not lock_free(folder / "tree.lock") and active(p.job) >= 2
print(active(p.job), flush=True)
os._exit(71)
