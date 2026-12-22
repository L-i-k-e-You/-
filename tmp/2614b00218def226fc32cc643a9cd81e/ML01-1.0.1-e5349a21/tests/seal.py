"""Regenerate after an intentional release change. Never called by the launcher."""

import sys, sqlite3
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parents[1]))
from backend.platform_win import BUILD, ROOT, replace, checked, digest

files = [
    *sorted((ROOT / "backend").glob("*.py")),
    ROOT / "workers/selfcheck/number.py",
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
