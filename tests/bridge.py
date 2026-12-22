import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).absolute().parent))
from instance import target, entry
import json, sys

name, action = sys.argv[1:]
c = target(name)
result = c.start(entry(name)) if action == "start" else c.call(action)
print(json.dumps(result))
