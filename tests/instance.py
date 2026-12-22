"""Only a dedicated test installation can use the shorter tick."""

from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend.launcher import Instance, ROOT, restrict


def target(name):
    if not re.fullmatch("run-[a-f0-9]{32}", name):
        raise ValueError()
    return Instance(restrict(ROOT / "tmp" / name))


def entry(name):
    return [sys.executable, "-I", "-B", str(Path(__file__).absolute()), name]


if __name__ == "__main__":
    target(sys.argv[1]).serve(0.13)
