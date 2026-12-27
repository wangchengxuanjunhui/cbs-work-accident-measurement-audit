# -*- coding: utf-8 -*-
import json
from pathlib import Path
D = json.loads(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\stage1_cbs_analysis.json").read_text(encoding="utf-8"))
print("=== employee components")
for r in D["employee_annual"]:
    print(r["year"], r["total"], (r["total_lo"], r["total_hi"]), "abs", r["no_absence"], r["one_day_plus"], r["four_day_plus"], "inj", r["physical"], r["mental"], r["undistinguished"], r["unknown_injury"], "sumabs", r["component_sum_absence"], "suminj", r["component_sum_injury"], "gaps", r["gap_absence_vs_total"], r["gap_injury_vs_total"])
print("=== missingness summary")
for k, v in D["missingness"].items():
    if isinstance(v, dict) and "n_missing" in next(iter(v.values())):
        print(k, {y: x["n_missing"] for y, x in v.items()})
    else:
        print(k, {y: x["n_missing"] for y, x in v.items()})
print("=== 84030")
for r in D["absence_4day"]["annual"]:
    print(r)
print("=== help")
print(json.dumps(D["absence_4day"]["help_scheme"], ensure_ascii=False))
print("=== 2024 breakdown", len(D["absence_4day"]["breakdown_2024"]))
print(json.dumps(D["absence_4day"]["breakdown_2024"], ensure_ascii=False, indent=0)[:4000])
print("=== 84031 total", D["absence_4day_firm"]["annual_total"])
print("size2024", D["absence_4day_firm"]["size_2024"], "sum", D["absence_4day_firm"]["size_sum_2024"])
print("ind31_2024 sum", D["absence_4day_firm"]["industry_sum_2024"], D["absence_4day_firm"]["industry_2024"])
print("corr", D["absence_4day_firm"]["corrected_cells"])
print("=== demographics sex")
for k, v in D["demographics"]["sex"].items():
    print(k, v["value"], v["lo"], v["hi"])
print("=== age")
for k, v in D["demographics"]["age"].items():
    print(k, v["title"], v["value"])
print("=== workers")
for k, v in D["demographics"]["worker_characteristics"].items():
    print(k, v["title"], v["value"])
print("=== self sex/age/type")
print(json.dumps(D["self_employed"]["sex"], ensure_ascii=False))
print(json.dumps(D["self_employed"]["age"], ensure_ascii=False))
print(json.dumps(D["self_employed"]["type"], ensure_ascii=False)[:2000])
print("=== occ levels")
for r in D["occupation"]["levels"]:
    print(r["year"], [r[k] for k in ["T001014", "A000335", "A000336", "A000337", "A000338", "A000339"]])
print("=== occ level changes")
print(json.dumps(D["occupation"]["level_changes"], ensure_ascii=False, indent=0))
print("=== occ detail top")
print(json.dumps(D["occupation"]["summary"], ensure_ascii=False)[:2500])
