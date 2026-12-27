# -*- coding: utf-8 -*-
import json, hashlib
from pathlib import Path

C = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_radar\_cache_r25\cbs")
for tid in ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]:
    ti = json.loads((C / f"{tid}_tableinfos.json").read_text(encoding="utf-8"))
    print("=" * 22, tid, ti.get("Title"), "|", ti.get("Period"), "|", ti.get("Modified"), "|", ti.get("Frequency"))
    print("SHORT:", ti.get("ShortDescription"))
    print("DESC LEN:", len(ti.get("Description", "")))
    print("DESC:", ti.get("Description", "")[:2500].replace("\n", " "))
    print()
