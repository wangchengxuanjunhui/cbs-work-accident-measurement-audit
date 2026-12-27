# -*- coding: utf-8 -*-
"""Derived boundary metrics for stage 1 CBS audit (components, implied denominators, subgroup changes)."""
import json
from pathlib import Path
STAGE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")
D = json.loads((STAGE / "stage1_cbs_analysis.json").read_text(encoding="utf-8"))
A = {r["year"]: r for r in D["employee_annual"]}

def diff(a, b, k):
    return None if a.get(k) is None or b.get(k) is None else round(b[k] - a[k], 2)

def pct(a, b, k):
    return None if a.get(k) in (None, 0) or b.get(k) is None else round((b[k] - a[k]) / a[k] * 100, 2)

out = {}
# employee components changes for key pairs
pairs = [(2014, 2015), (2014, 2025), (2015, 2025), (2019, 2020), (2021, 2022), (2023, 2024), (2024, 2025)]
comp_changes = {}
for y1, y2 in pairs:
    a, b = A[y1], A[y2]
    rec = {}
    for k in ["total", "no_absence", "one_day_plus", "four_day_plus", "physical", "mental", "undistinguished", "unknown_injury"]:
        rec[k] = {"from": a[k], "to": b[k], "abs": diff(a, b, k), "pct": pct(a, b, k)}
    # 1-3 day absence as 1+ minus 4+ (derived; rounding applies)
    rec["one_to_three_days"] = {
        "from": round(a["one_day_plus"] - a["four_day_plus"], 2), "to": round(b["one_day_plus"] - b["four_day_plus"], 2),
        "abs": round((b["one_day_plus"] - b["four_day_plus"]) - (a["one_day_plus"] - a["four_day_plus"]), 2)}
    from_v = rec["one_to_three_days"]["from"]; to_v = rec["one_to_three_days"]["to"]
    rec["one_to_three_days"]["pct"] = round((to_v - from_v) / from_v * 100, 2) if from_v else None
    comp_changes[f"{y1}-{y2}"] = rec

out["component_changes"] = comp_changes
# severe share of total accidents
out["severe_share_of_total"] = {str(y): round(A[y]["four_day_plus"] / A[y]["total"] * 100, 2) for y in sorted(A)}
# non-severe (<4 days) share as no_absence + (1+ minus 4+), rounding
out["less_than_4_days_component_sum"] = {
    str(y): round(A[y]["no_absence"] + (A[y]["one_day_plus"] - A[y]["four_day_plus"]), 2) for y in sorted(A)
}
# implied employee denominator growth from 84030 counts and 83158 4+ share (illustrative, not official denominator)
C30 = {r["year"]: r["total"] for r in D["absence_4day"]["annual"]}
out["implied_denominator_index_4day"] = {
    "2014_base_100": round((C30[2014] / A[2014]["four_day_plus"]) / (C30[2014] / A[2014]["four_day_plus"]) * 100, 2),
    "2015": round((C30[2015] / A[2015]["four_day_plus"]) / (C30[2014] / A[2014]["four_day_plus"]) * 100, 2),
    "2019": round((C30[2019] / A[2019]["four_day_plus"]) / (C30[2014] / A[2014]["four_day_plus"]) * 100, 2),
    "2020": round((C30[2020] / A[2020]["four_day_plus"]) / (C30[2014] / A[2014]["four_day_plus"]) * 100, 2),
    "2024": round((C30[2024] / A[2024]["four_day_plus"]) / (C30[2014] / A[2014]["four_day_plus"]) * 100, 2),
    "note": "implied relative employee denominator = (count / 4+ share); illustrative only, rounding of one-decimal shares amplifies uncertainty",
}
# 4+ count vs share change
out["count_vs_share_4day"] = {
    "2014_to_2024_count_pct": round((C30[2024] - C30[2014]) / C30[2014] * 100, 2),
    "2014_to_2024_share_pct": round((A[2024]["four_day_plus"] - A[2014]["four_day_plus"]) / A[2014]["four_day_plus"] * 100, 2),
    "2014_to_2024_total_share_pct": round((A[2024]["total"] - A[2014]["total"]) / A[2014]["total"] * 100, 2),
    "2014_to_2015_count_pct": round((C30[2015] - C30[2014]) / C30[2014] * 100, 2),
    "2014_to_2015_share_pct": round((A[2015]["four_day_plus"] - A[2014]["four_day_plus"]) / A[2014]["four_day_plus"] * 100, 2),
    "2019_to_2020_count_pct": round((C30[2020] - C30[2019]) / C30[2019] * 100, 2),
    "2019_to_2020_share_pct": round((A[2020]["four_day_plus"] - A[2019]["four_day_plus"]) / A[2019]["four_day_plus"] * 100, 2),
}
# sex / origin / hours changes 2014->2025
def chg(vals, i=0, j=11):
    return {"from": vals[i], "to": vals[j], "abs": round(vals[j] - vals[i], 2) if None not in (vals[i], vals[j]) else None,
            "pct": round((vals[j] - vals[i]) / vals[i] * 100, 2) if vals[i] else None}
sex = D["demographics"]["sex"]
out["sex_changes_2014_2025"] = {k: chg(v["value"]) for k, v in sex.items()}
out["sex_gap_pp"] = {str(y): round(sex["men"]["value"][i] - sex["women"]["value"][i], 2) for i, y in enumerate(range(2014, 2026))}
origin = {k: v for k, v in D["demographics"]["worker_characteristics"].items() if k in ("A051735", "A051736", "2021209", "2021240")}
out["worker_characteristic_changes_2014_2025"] = {k: {"title": v["title"], **chg(v["value"])} for k, v in origin.items()}
out["age_2014_2025"] = {k: {"title": v["title"], **chg(v["value"])} for k, v in D["demographics"]["age"].items()}

# industry section-level (gid 3) vs aggregate (gid 4)
ind = D["industry"]["change_2024_2025"]
sections = [x for x in ind if x["gid"] == 3]
aggs = [x for x in ind if x["gid"] == 4]
def summarize(xs):
    return {"n": len(xs), "n_overlap": sum(1 for x in xs if x["overlap"] is True),
            "n_nonoverlap": sum(1 for x in xs if x["overlap"] is False),
            "n_upper_missing": sum(1 for x in xs if x["overlap"] is None),
            "increase": sum(1 for x in xs if x["abs_change"] > 0),
            "decrease": sum(1 for x in xs if x["abs_change"] < 0),
            "same": sum(1 for x in xs if x["abs_change"] == 0)}
out["industry_2024_2025_sections"] = summarize(sections)
out["industry_2024_2025_aggregates"] = summarize(aggs)
out["industry_2024_2025_all"] = summarize(ind)
gidmap = {r["key"]: r["gid"] for r in D["industry"]["rows"]}
sec1415 = [x for x in D["industry"]["change_2014_2025"] if gidmap.get(x["key"]) == 3]
out["industry_sections_2014_2025"] = {
    "n": len(sec1415),
    "n_overlap": sum(1 for x in sec1415 if x["overlap"] is True),
    "n_nonoverlap": sum(1 for x in sec1415 if x["overlap"] is False),
    "n_nonmissing_both": len(sec1415),
}
# occupation detailed summary
out["occupation_2024_2025"] = {
    "n_detailed": len(D["occupation"]["detail_2024_2025"]),
    "n_overlap": sum(1 for x in D["occupation"]["detail_2024_2025"] if x["overlap"] is True),
    "n_nonoverlap": sum(1 for x in D["occupation"]["detail_2024_2025"] if x["overlap"] is False),
}
# age 2015 outlier note
out["age_65_75_2015"] = {"value": D["demographics"]["age"]["53925"]["value"][1], "lo": D["demographics"]["age"]["53925"]["lo"][1], "hi": D["demographics"]["age"]["53925"]["hi"][1]}
# self-employed component gaps
out["self_employed_component_gaps"] = []
for r in D["self_employed"]["annual"]:
    out["self_employed_component_gaps"].append({
        "year": r["year"], "total": r["total"], "no_abs_plus_1plus": r["component_sum_absence"],
        "gap": round(r["component_sum_absence"] - r["total"], 2) if r["component_sum_absence"] is not None else None})
out["self_employed_2023_2025_change"] = {"from": 1.9, "to": 2.2, "abs": 0.3, "pct": 15.79,
                                         "ci_2023": [1.6, 2.4], "ci_2025": [1.8, 2.7], "overlap": True}
(STAGE / "stage1_cbs_boundary.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=2))
