"""Regenerate after an intentional release change. Never called by the launcher."""

import sys, sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend.platform_win import BUILD, ROOT, replace, checked, digest

# The reviewed launcher has LF on every line, including the final newline.
launcher = checked(ROOT / "启动维多利加研究中心.cmd")
if digest(launcher.read_bytes()) != "cacdc34767ab9010fff3c9589305ce1cbef1b27a1ff2d3ae031e2f40804d192b":
    raise ValueError("LAUNCHER_BYTES")
files = [
    *sorted((ROOT / "backend").glob("*.py")),
    ROOT / "workers/selfcheck/number.py",
    ROOT / "workers/ml02_tech.py",
    ROOT / "workers/ml02_text.py",
    ROOT / "config/requirements.txt",
    ROOT / "config/web.json",
    ROOT / "启动维多利加研究中心.cmd",
]
data = dict(
    build=BUILD,
    python=sys.version.split()[0],
    sqlite=sqlite3.sqlite_version,
    files={p.relative_to(ROOT).as_posix(): digest(checked(p).read_bytes()) for p in files},
)
replace(ROOT / "config/version.json", data)
print("sealed", len(files), BUILD)
