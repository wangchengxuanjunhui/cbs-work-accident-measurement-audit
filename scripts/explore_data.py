# -*- coding: utf-8 -*-
import json
from pathlib import Path

C = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_radar\_cache_r25\cbs")

def load(t):
    return json.loads((C / f"{t}_data.json").read_text(encoding="utf-8"))["value"]

def labels(t, dim):
    d = json.loads((C / f"{t}_{dim}_labels.json").read_text(encoding="utf-8"))
    if isinstance(d, dict):
        return {k: v for k, v in d.items()}
    return {x["Key"]: x for x in d}

def val(s):
    try:
        return float(str(s).strip())
    except Exception:
        return None

for t in ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]:
    r = load(t)
    print("=" * 30, t, len(r))
    keys = list(r[0].keys())
    print("cols:", keys)
    periods = sorted(set(x["Perioden"] for x in r))
    print("periods:", periods[:20], "n", len(periods))
    marges = sorted(set(x["Marges"] for x in r))
    print("marges:", marges)
    # dims
    dims = [k for k in keys if k not in ("Perioden", "Marges") and not k.endswith("_1") and not k.endswith("_2") and not k.endswith("_3") and not k.endswith("_4") and not k.endswith("_5") and not k.endswith("_6") and not k.endswith("_7") and not k.endswith("_8")]
    print("dims:", dims)
    for dm in dims:
        print("  dim", dm, "n", len(set(x[dm] for x in r)))
    print("first row:", r[0])
