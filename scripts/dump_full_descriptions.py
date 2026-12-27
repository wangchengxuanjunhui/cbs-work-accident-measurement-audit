# -*- coding: utf-8 -*-
import json
from pathlib import Path
C = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_radar\_cache_r25\cbs")
OUT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_cbs\full_meta")
OUT.mkdir(exist_ok=True)
for tid in ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]:
    ti = json.loads((C / f"{tid}_tableinfos.json").read_text(encoding="utf-8"))
    (OUT / f"{tid}_desc.txt").write_text(str(ti.get("Description", "")), encoding="utf-8")
    props = json.loads((C / f"{tid}_props.json").read_text(encoding="utf-8"))["value"]
    print("=" * 20, tid)
    for p in props:
        print(p.get("Identifier"), "|", p.get("Title"), "|", p.get("Unit"), "|", (p.get("Description") or "")[:160].replace("\n", " "), "|", p.get("DataType"))
