# -*- coding: utf-8 -*-
import json
from pathlib import Path
C = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_radar\_cache_r25\cbs")
for f in sorted(C.glob("*_labels.json")):
    d = json.loads(f.read_text(encoding="utf-8"))
    print("=" * 20, f.name, len(d), type(d).__name__)
    if isinstance(d, dict):
        items = list(d.items())
    else:
        items = [(x.get("Key", i), x) for i, x in enumerate(d)]
    for k, v in items[:220]:
        if isinstance(v, str):
            print(repr(k), "|", v)
        else:
            print(repr(k), "|", v.get("Title"), "| gid", v.get("CategoryGroupID"), "|", str(v.get("Description", ""))[:60].replace("\n", " "))
    print()
