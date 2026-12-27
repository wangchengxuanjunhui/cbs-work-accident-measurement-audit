# -*- coding: utf-8 -*-
"""Stage 1 analysis for CBS Netherlands employee and self-employed work accidents 2014-2025.
Recomputes every key figure from the frozen OData JSON caches."""
import json, csv, hashlib, math
from pathlib import Path

SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_radar\_cache_r25\cbs")
STAGE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")

TABLES = ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]
DATA = {t: json.loads((SRC / f"{t}_data.json").read_text(encoding="utf-8"))["value"] for t in TABLES}

def labels(t, dim):
    d = json.loads((SRC / f"{t}_{dim}_labels.json").read_text(encoding="utf-8"))
    if isinstance(d, dict):
        return d
    return {x["Key"]: x for x in d}

def ti(t):
    return json.loads((SRC / f"{t}_tableinfos.json").read_text(encoding="utf-8"))

def fnum(s):
    if s is None:
        return None
    try:
        return float(str(s).strip())
    except Exception:
        return None

def year(p):
    return int(str(p)[:4])

def get_row(t, dim, key, y, marges="MW00000", col="TotaalWerknemersMetEenOngeval_1"):
    for r in DATA[t]:
        if r.get(dim) == key and r.get("Marges") == marges and year(r["Perioden"]) == y:
            return r
    return None

def get_val(t, dim, key, y, marges="MW00000", col="TotaalWerknemersMetEenOngeval_1"):
    r = get_row(t, dim, key, y, marges, col)
    if r is None:
        return None
    return fnum(r.get(col))

def series(t, dim, key, years, col="TotaalWerknemersMetEenOngeval_1", marges="MW00000"):
    return [get_val(t, dim, key, y, marges, col) for y in years]

def pct_change(a, b):
    if a is None or b is None or a == 0:
        return None
    return (b - a) / a * 100.0

def r2(x):
    return None if x is None else round(x, 2)

def r4(x):
    return None if x is None else round(x, 4)

def overlap(lo1, hi1, lo2, hi2):
    if None in (lo1, hi1, lo2, hi2):
        return None
    return max(lo1, lo2) <= min(hi1, hi2)

# ---------------- employee annual + components ----------------
YRS = list(range(2014, 2026))
COLS = {
    "total": "TotaalWerknemersMetEenOngeval_1",
    "no_absence": "WerknemersOngevalZonderVerzuim_2",
    "one_day_plus": "WerknemersOngeval1DagOfMeerVerzuim_3",
    "four_day_plus": "WerknemersOngeval4DgnOfMeerVerzuim_4",
    "physical": "LichamelijkLetsel_5",
    "mental": "GeestelijkLetsel_6",
    "undistinguished": "OnderscheidNietTeMaken_7",
    "unknown_injury": "LetselOnbekend_8",
}
annual = []
for y in YRS:
    row = {"year": y}
    for k, c in COLS.items():
        row[k] = get_val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y, "MW00000", c)
    row["total_lo"] = get_val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y, "MOG0095", COLS["total"])
    row["total_hi"] = get_val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y, "MBG0095", COLS["total"])
    row["four_day_lo"] = get_val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y, "MOG0095", COLS["four_day_plus"])
    row["four_day_hi"] = get_val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y, "MBG0095", COLS["four_day_plus"])
    row["component_sum_absence"] = round(row["no_absence"] + row["one_day_plus"], 1)
    row["component_sum_injury"] = round(row["physical"] + row["mental"] + row["undistinguished"] + row["unknown_injury"], 1)
    row["gap_absence_vs_total"] = round(row["component_sum_absence"] - row["total"], 1)
    row["gap_injury_vs_total"] = round(row["component_sum_injury"] - row["total"], 1)
    annual.append(row)

annual_changes = []
for i in range(1, len(annual)):
    a, b = annual[i - 1], annual[i]
    annual_changes.append({
        "pair": f"{a['year']}-{b['year']}",
        "from": a["year"], "to": b["year"],
        "total_from": a["total"], "total_to": b["total"],
        "abs_change": r2(b["total"] - a["total"]),
        "pct_change": r2(pct_change(a["total"], b["total"])),
        "overlap_total_ci": overlap(a["total_lo"], a["total_hi"], b["total_lo"], b["total_hi"]),
    })

key_pairs = [(2014, 2015), (2014, 2025), (2015, 2025), (2019, 2020), (2021, 2022), (2022, 2023), (2023, 2024), (2024, 2025), (2014, 2019), (2015, 2019), (2021, 2025)]
key_pair_stats = []
for y1, y2 in key_pairs:
    a = next(x for x in annual if x["year"] == y1)
    b = next(x for x in annual if x["year"] == y2)
    key_pair_stats.append({
        "pair": f"{y1}-{y2}", "from": y1, "to": y2,
        "from_total": a["total"], "to_total": b["total"],
        "abs_change": r2(b["total"] - a["total"]),
        "pct_change": r2(pct_change(a["total"], b["total"])),
        "from_ci": [a["total_lo"], a["total_hi"]], "to_ci": [b["total_lo"], b["total_hi"]],
        "overlap_total_ci": overlap(a["total_lo"], a["total_hi"], b["total_lo"], b["total_hi"]),
    })

# log decomposition 2014->2015 vs 2015->2025 and 2014->2025
import math as _m
log_dec = {}
if all(annual[i]["total"] for i in [0, 1, 11]):
    l1415 = _m.log(annual[1]["total"] / annual[0]["total"])
    l1525 = _m.log(annual[11]["total"] / annual[1]["total"])
    l1425 = _m.log(annual[11]["total"] / annual[0]["total"])
    log_dec = {
        "log_2014_2015": round(l1415, 6), "log_2015_2025": round(l1525, 6), "log_2014_2025": round(l1425, 6),
        "share_2014_2015_of_log_decline_pct": round(l1415 / l1425 * 100, 2),
        "share_2015_2025_of_log_decline_pct": round(l1525 / l1425 * 100, 2),
        "abs_2014_2015_pp": round(annual[1]["total"] - annual[0]["total"], 2),
        "abs_2015_2025_pp": round(annual[11]["total"] - annual[1]["total"], 2),
        "abs_2014_2025_pp": round(annual[11]["total"] - annual[0]["total"], 2),
        "abs_share_2014_2015_of_total_decline_pct": round((annual[1]["total"] - annual[0]["total"]) / (annual[11]["total"] - annual[0]["total"]) * 100, 2),
    }

# means pre/post
def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None
means = {
    "mean_2015_2019": r2(mean([x["total"] for x in annual if 2015 <= x["year"] <= 2019])),
    "mean_2021_2025": r2(mean([x["total"] for x in annual if 2021 <= x["year"] <= 2025])),
    "mean_2014_2021": r2(mean([x["total"] for x in annual if 2014 <= x["year"] <= 2021])),
    "mean_2022_2025": r2(mean([x["total"] for x in annual if 2022 <= x["year"] <= 2025])),
    "mean_excl_2020_2014_2025": r2(mean([x["total"] for x in annual if x["year"] != 2020])),
}
means["pct_mean_2021_2025_vs_2015_2019"] = r2((means["mean_2021_2025"] - means["mean_2015_2019"]) / means["mean_2015_2019"] * 100)
means["pct_mean_2022_2025_vs_2014_2021"] = r2((means["mean_2022_2025"] - means["mean_2014_2021"]) / means["mean_2014_2021"] * 100)

# ---------------- suppression / missingness ----------------
def missing_counts(t, dim, year_list, col):
    cats = sorted(set(r[dim] for r in DATA[t]))
    out = {}
    for y in year_list:
        misses = []
        for k in cats:
            v = get_val(t, dim, k, y, "MW00000", col)
            if v is None:
                misses.append(k)
        out[str(y)] = {"n_missing": len(misses), "n_categories": len(cats), "missing_keys": misses}
    return out

miss_emp_ind = missing_counts("83158NED", "BedrijfstakkenBranchesSBI2008", YRS, COLS["total"])
miss_emp_occ = missing_counts("84433NED", "Beroep", YRS, COLS["total"])
miss_83052 = missing_counts("83052NED", "Geslacht", YRS, COLS["total"])
miss_85568 = missing_counts("85568NED", "KenmerkenWerknemers", YRS, COLS["total"])
# For multi-dim tables missing_counts would collapse; compute proper pair coverage:
def missing_2d(t, d1, d2):
    cats1 = sorted(set(r[d1] for r in DATA[t]))
    cats2 = sorted(set(r[d2] for r in DATA[t]))
    res = {}
    for y in YRS:
        miss = 0
        for c1 in cats1:
            for c2 in cats2:
                rr = [r for r in DATA[t] if r[d1] == c1 and r[d2] == c2 and r["Marges"] == "MW00000" and year(r["Perioden"]) == y]
                if not rr or fnum(rr[0]["TotaalWerknemersMetEenOngeval_1"]) is None:
                    miss += 1
        res[str(y)] = {"n_missing": miss, "n_cells": len(cats1) * len(cats2)}
    return res

miss_83052_2d = missing_2d("83052NED", "Geslacht", "Leeftijd")
miss_83731_2d = None

# 84030 / 84031 missing by category & year
miss_84030 = missing_counts("84030NED", "KenmerkenArbeidsongeval", list(range(2014, 2025)), "Arbeidsongeval4DagenVerzuimOfMeer_1")
miss_84031 = missing_counts("84031NED", "Bedrijfskenmerken", list(range(2014, 2025)), "Arbeidsongeval4DagenVerzuimOfMeer_1")
miss_83731 = missing_counts("83731NED", "Leeftijd", [2015, 2017, 2019, 2021, 2023, 2025], "TotaalMetArbeidsongeval_1")
miss_83732 = missing_counts("83732NED", "TypeZelfstandigOndernemer", [2015, 2017, 2019, 2021, 2023, 2025], "TotaalMetArbeidsongeval_1")

# ---------------- industry 83158 ----------------
ind_lab = labels("83158NED", "BedrijfstakkenBranchesSBI2008")
ind_cats = list(ind_lab.keys())
ind_rows = []
for k in ind_cats:
    if k == "T001081":
        continue
    lab = ind_lab[k]
    rec = {"key": k.strip(), "title": lab.get("Title"), "gid": lab.get("CategoryGroupID")}
    for y in YRS:
        rec[f"total_{y}"] = get_val("83158NED", "BedrijfstakkenBranchesSBI2008", k, y)
        rec[f"lo_{y}"] = get_val("83158NED", "BedrijfstakkenBranchesSBI2008", k, y, "MOG0095")
        rec[f"hi_{y}"] = get_val("83158NED", "BedrijfstakkenBranchesSBI2008", k, y, "MBG0095")
    ind_rows.append(rec)

# comparable industries 2024 & 2025 non-missing (any non-total category)
comp_ind = [r for r in ind_rows if r["total_2024"] is not None and r["total_2025"] is not None]
ind_change = []
for r in comp_ind:
    ind_change.append({
        "key": r["key"], "title": r["title"], "gid": r["gid"],
        "v2024": r["total_2024"], "v2025": r["total_2025"],
        "ci2024": [r["lo_2024"], r["hi_2024"]], "ci2025": [r["lo_2025"], r["hi_2025"]],
        "abs_change": r2(r["total_2025"] - r["total_2024"]),
        "pct_change": r2(pct_change(r["total_2024"], r["total_2025"])),
        "overlap": overlap(r["lo_2024"], r["hi_2024"], r["lo_2025"], r["hi_2025"]),
    })
ind_change_sorted = sorted(ind_change, key=lambda x: (x["pct_change"] if x["pct_change"] is not None else 9e9))
ind_summary = {
    "n_comparable": len(ind_change),
    "n_overlap": sum(1 for x in ind_change if x["overlap"] is True),
    "n_nonoverlap": sum(1 for x in ind_change if x["overlap"] is False),
    "n_increase": sum(1 for x in ind_change if x["abs_change"] > 0),
    "n_decrease": sum(1 for x in ind_change if x["abs_change"] < 0),
    "n_same": sum(1 for x in ind_change if x["abs_change"] == 0),
    "top_increases": [x for x in ind_change_sorted if x["pct_change"] is not None][-5:][::-1],
    "top_decreases": [x for x in ind_change_sorted if x["pct_change"] is not None][:5],
    "largest_abs": sorted(ind_change, key=lambda x: abs(x["abs_change"]), reverse=True)[:5],
}
# 2014->2025 for categories non-missing both
ind_2014_2025 = []
for r in comp_ind:
    if r["total_2014"] is not None:
        ind_2014_2025.append({"key": r["key"], "title": r["title"], "v2014": r["total_2014"], "v2025": r["total_2025"],
                              "pct_change": r2(pct_change(r["total_2014"], r["total_2025"])),
                              "overlap": overlap(r["lo_2014"], r["hi_2014"], r["lo_2025"], r["hi_2025"])})

# ---------------- occupation 84433 ----------------
occ_lab = labels("84433NED", "Beroep")
lvl_keys = ["T001014", "A000335", "A000336", "A000337", "A000338", "A000339"]
lvl_titles = {k: occ_lab[k]["Title"] for k in lvl_keys}
occ_levels = []
for y in YRS:
    row = {"year": y}
    for k in lvl_keys:
        row[k] = get_val("84433NED", "Beroep", k, y)
        row[k + "_lo"] = get_val("84433NED", "Beroep", k, y, "MOG0095")
        row[k + "_hi"] = get_val("84433NED", "Beroep", k, y, "MBG0095")
    occ_levels.append(row)
occ_level_changes = []
for y1, y2 in [(2014, 2025), (2021, 2022), (2022, 2023), (2023, 2024), (2024, 2025)]:
    a = next(x for x in occ_levels if x["year"] == y1)
    b = next(x for x in occ_levels if x["year"] == y2)
    rec = {"pair": f"{y1}-{y2}"}
    for k in lvl_keys:
        rec[k] = {"from": a[k], "to": b[k], "abs_change": r2(b[k] - a[k]) if None not in (a[k], b[k]) else None,
                  "pct_change": r2(pct_change(a[k], b[k])), "overlap": overlap(a[k + "_lo"], a[k + "_hi"], b[k + "_lo"], b[k + "_hi"])}
    occ_level_changes.append(rec)
# detailed occupations comparable 2024-2025
occ_detail = [k for k in occ_lab if k not in lvl_keys]
occ_2425 = []
for k in occ_detail:
    v24 = get_val("84433NED", "Beroep", k, 2024)
    v25 = get_val("84433NED", "Beroep", k, 2025)
    lo24 = get_val("84433NED", "Beroep", k, 2024, "MOG0095"); hi24 = get_val("84433NED", "Beroep", k, 2024, "MBG0095")
    lo25 = get_val("84433NED", "Beroep", k, 2025, "MOG0095"); hi25 = get_val("84433NED", "Beroep", k, 2025, "MBG0095")
    if None not in (v24, v25):
        occ_2425.append({"key": k, "title": occ_lab[k]["Title"], "v2024": v24, "v2025": v25,
                         "pct_change": r2(pct_change(v24, v25)), "overlap": overlap(lo24, hi24, lo25, hi25)})
occ_summary = {
    "n_detailed_total": len(occ_detail),
    "n_comparable_2425": len(occ_2425),
    "n_overlap_2425": sum(1 for x in occ_2425 if x["overlap"] is True),
    "n_nonoverlap_2425": sum(1 for x in occ_2425 if x["overlap"] is False),
    "top_increases_2425": sorted([x for x in occ_2425 if x["pct_change"] is not None], key=lambda x: x["pct_change"], reverse=True)[:5],
    "top_decreases_2425": sorted([x for x in occ_2425 if x["pct_change"] is not None], key=lambda x: x["pct_change"])[:5],
}

# ---------------- demographics 83052 + 85568 ----------------
sex_series = {}
for gk, gname in [("T001038", "total"), ("3000   ", "men"), ("4000   ", "women")]:
    sex_series[gname] = {
        "value": [get_val("83052NED", "Geslacht", gk, y) for y in YRS],
        "lo": [get_val("83052NED", "Geslacht", gk, y, "MOG0095") for y in YRS],
        "hi": [get_val("83052NED", "Geslacht", gk, y, "MBG0095") for y in YRS],
    }
# note: for sex series need Leeftijd=52052 total age; get_val ignores second dim, so fix:
def get2(t, d1, k1, d2, k2, y, marges="MW00000", col="TotaalWerknemersMetEenOngeval_1"):
    for r in DATA[t]:
        if r.get(d1) == k1 and r.get(d2) == k2 and r.get("Marges") == marges and year(r["Perioden"]) == y:
            return fnum(r.get(col))
    return None
for gk, gname in [("T001038", "total"), ("3000   ", "men"), ("4000   ", "women")]:
    sex_series[gname] = {
        "value": [get2("83052NED", "Geslacht", gk, "Leeftijd", "52052", y) for y in YRS],
        "lo": [get2("83052NED", "Geslacht", gk, "Leeftijd", "52052", y, "MOG0095") for y in YRS],
        "hi": [get2("83052NED", "Geslacht", gk, "Leeftijd", "52052", y, "MBG0095") for y in YRS],
    }
age_keys = ["53050", "53500", "53700", "53800", "53900", "53925"]
age_series = {k: {"title": labels("83052NED", "Leeftijd")[k]["Title"],
                  "value": [get2("83052NED", "Geslacht", "T001038", "Leeftijd", k, y) for y in YRS],
                  "lo": [get2("83052NED", "Geslacht", "T001038", "Leeftijd", k, y, "MOG0095") for y in YRS],
                  "hi": [get2("83052NED", "Geslacht", "T001038", "Leeftijd", k, y, "MBG0095") for y in YRS]} for k in age_keys}
kw_lab = labels("85568NED", "KenmerkenWerknemers")
worker_series = {}
for k in kw_lab:
    if k == "T001040":
        continue
    worker_series[k] = {"title": kw_lab[k]["Title"],
                        "value": [get_val("85568NED", "KenmerkenWerknemers", k, y) for y in YRS],
                        "lo": [get_val("85568NED", "KenmerkenWerknemers", k, y, "MOG0095") for y in YRS],
                        "hi": [get_val("85568NED", "KenmerkenWerknemers", k, y, "MBG0095") for y in YRS]}

# ---------------- 84030 absence 4+ days ----------------
lab30 = labels("84030NED", "KenmerkenArbeidsongeval")
YRS30 = list(range(2014, 2025))
g30 = {}
for gid in range(1, 8):
    g30[gid] = [k for k in lab30 if lab30[k].get("CategoryGroupID") == gid]
abs30_annual = []
for y in YRS30:
    rec = {"year": y, "total": get_val("84030NED", "KenmerkenArbeidsongeval", "T001380", y, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1"),
           "total_lo": get_val("84030NED", "KenmerkenArbeidsongeval", "T001380", y, "MOG0095", "Arbeidsongeval4DagenVerzuimOfMeer_1"),
           "total_hi": get_val("84030NED", "KenmerkenArbeidsongeval", "T001380", y, "MBG0095", "Arbeidsongeval4DagenVerzuimOfMeer_1")}
    for gid in range(2, 8):
        vals = []
        n = 0
        for k in g30[gid]:
            v = get_val("84030NED", "KenmerkenArbeidsongeval", k, y, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1")
            if v is not None:
                vals.append(v); n += 1
        rec[f"g{gid}_sum"] = round(sum(vals), 1) if vals else None
        rec[f"g{gid}_n"] = n
        rec[f"g{gid}_ncat"] = len(g30[gid])
    abs30_annual.append(rec)

abs30_changes = []
for y1, y2 in [(2014, 2015), (2014, 2024), (2019, 2020), (2020, 2021), (2021, 2022), (2022, 2023), (2023, 2024)]:
    a = next(x for x in abs30_annual if x["year"] == y1)
    b = next(x for x in abs30_annual if x["year"] == y2)
    abs30_changes.append({"pair": f"{y1}-{y2}", "abs_change": r2(b["total"] - a["total"]),
                          "pct_change": r2(pct_change(a["total"], b["total"])),
                          "overlap": overlap(a["total_lo"], a["total_hi"], b["total_lo"], b["total_hi"])})

abs30_2024 = []
for gid in range(2, 8):
    for k in g30[gid]:
        v = get_val("84030NED", "KenmerkenArbeidsongeval", k, 2024, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1")
        if v is not None:
            abs30_2024.append({"gid": gid, "key": k, "title": lab30[k]["Title"], "value_2024": v})
# help scheme overlap check
helpA = g30[5]; helpB = g30[6]
help_check = {}
for y in YRS30:
    help_check[str(y)] = {
        "A_nonmissing": sum(1 for k in helpA if get_val("84030NED", "KenmerkenArbeidsongeval", k, y, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1") is not None),
        "B_nonmissing": sum(1 for k in helpB if get_val("84030NED", "KenmerkenArbeidsongeval", k, y, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1") is not None),
        "A_sum": round(sum(v for v in [get_val("84030NED", "KenmerkenArbeidsongeval", k, y, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1") for k in helpA] if v is not None), 1),
        "B_sum": round(sum(v for v in [get_val("84030NED", "KenmerkenArbeidsongeval", k, y, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1") for k in helpB] if v is not None), 1),
    }

# ---------------- 84031 industry & size ----------------
lab31 = labels("84031NED", "Bedrijfskenmerken")
abs31_total = []
for y in YRS30:
    abs31_total.append({"year": y, "total": get_val("84031NED", "Bedrijfskenmerken", "T001380", y, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1")})
size_keys = [k for k in lab31 if k.startswith("WN")]
size_2024 = []
for k in size_keys:
    size_2024.append({"key": k, "title": lab31[k]["Title"],
                      "value_2024": get_val("84031NED", "Bedrijfskenmerken", k, 2024, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1")})
size_sum_2024 = round(sum(x["value_2024"] for x in size_2024 if x["value_2024"] is not None), 1)
# industry rows in 84031 (gid2)
ind31 = [k for k in lab31 if lab31[k].get("CategoryGroupID") == 2]
ind31_2024 = []
for k in ind31:
    v = get_val("84031NED", "Bedrijfskenmerken", k, 2024, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1")
    ind31_2024.append({"key": k.strip(), "title": lab31[k]["Title"], "value_2024": v})
ind31_sum_2024 = round(sum(x["value_2024"] for x in ind31_2024 if x["value_2024"] is not None), 1)
# corrected cells: Huishoudens 2021, Extraterritoriale 2022/2023
corr_cells = {
    "Huishoudens_2020": get_val("84031NED", "Bedrijfskenmerken", "440000 ", 2020, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1"),
    "Huishoudens_2021": get_val("84031NED", "Bedrijfskenmerken", "440000 ", 2021, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1"),
    "Extraterritoriale_2021": get_val("84031NED", "Bedrijfskenmerken", "440900 ", 2021, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1"),
    "Extraterritoriale_2022": get_val("84031NED", "Bedrijfskenmerken", "440900 ", 2022, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1"),
    "Extraterritoriale_2023": get_val("84031NED", "Bedrijfskenmerken", "440900 ", 2023, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1"),
    "Extraterritoriale_2024": get_val("84031NED", "Bedrijfskenmerken", "440900 ", 2024, "MW00000", "Arbeidsongeval4DagenVerzuimOfMeer_1"),
}

# ---------------- self-employed 83731 / 83732 ----------------
ZS = [2015, 2017, 2019, 2021, 2023, 2025]
def get2z(t, d1, k1, d2, k2, y, marges="MW00000", col="TotaalMetArbeidsongeval_1"):
    for r in DATA[t]:
        if r.get(d1) == k1 and r.get(d2) == k2 and r.get("Marges") == marges and year(r["Perioden"]) == y:
            return fnum(r.get(col))
    return None
z_cols = {
    "total": "TotaalMetArbeidsongeval_1", "no_absence": "ArbeidsongevalZonderVerzuim_2",
    "one_day_plus": "ArbeidsongevalMet1DagOfMeerVerzuim_3", "four_day_plus": "ArbeidsongevalMet4DgnOfMeerVerzuim_4",
    "physical": "LichamelijkLetsel_5", "mental": "GeestelijkLetsel_6", "undistinguished": "OnderscheidNietTeMaken_7", "unknown_injury": "OnbekendLetsel_8"}
self_annual = []
for y in ZS:
    rec = {"year": y}
    for k, c in z_cols.items():
        rec[k] = get2z("83731NED", "Geslacht", "T001038", "Leeftijd", "10000", y, "MW00000", c)
    rec["total_lo"] = get2z("83731NED", "Geslacht", "T001038", "Leeftijd", "10000", y, "MOG0095", z_cols["total"])
    rec["total_hi"] = get2z("83731NED", "Geslacht", "T001038", "Leeftijd", "10000", y, "MBG0095", z_cols["total"])
    rec["component_sum_absence"] = round(rec["no_absence"] + rec["one_day_plus"], 1) if None not in (rec["no_absence"], rec["one_day_plus"]) else None
    rec["component_sum_injury"] = round(sum(rec[x] for x in ["physical", "mental", "undistinguished", "unknown_injury"]), 1) if all(rec[x] is not None for x in ["physical", "mental", "undistinguished", "unknown_injury"]) else None
    self_annual.append(rec)
self_change = []
for y1, y2 in [(2015, 2025), (2015, 2023), (2021, 2023), (2023, 2025)]:
    a = next(x for x in self_annual if x["year"] == y1)
    b = next(x for x in self_annual if x["year"] == y2)
    self_change.append({"pair": f"{y1}-{y2}", "abs_change": r2(b["total"] - a["total"]),
                        "pct_change": r2(pct_change(a["total"], b["total"])),
                        "overlap": overlap(a["total_lo"], a["total_hi"], b["total_lo"], b["total_hi"])})
self_sex = {}
for gk, gn in [("T001038", "total"), ("3000   ", "men"), ("4000   ", "women")]:
    self_sex[gn] = {"value": [get2z("83731NED", "Geslacht", gk, "Leeftijd", "10000", y) for y in ZS]}
self_age = {}
for k in ["53050", "53500", "53700", "53800", "53900", "80200"]:
    self_age[k] = {"title": labels("83731NED", "Leeftijd")[k]["Title"],
                   "value": [get2z("83731NED", "Geslacht", "T001038", "Leeftijd", k, y) for y in ZS]}
ztype = {}
for k in labels("83732NED", "TypeZelfstandigOndernemer"):
    ztype[k] = {"title": labels("83732NED", "TypeZelfstandigOndernemer")[k]["Title"],
                "value": [get_val("83732NED", "TypeZelfstandigOndernemer", k, y, "MW00000", "TotaalMetArbeidsongeval_1") for y in ZS],
                "lo": [get_val("83732NED", "TypeZelfstandigOndernemer", k, y, "MOG0095", "TotaalMetArbeidsongeval_1") for y in ZS],
                "hi": [get_val("83732NED", "TypeZelfstandigOndernemer", k, y, "MBG0095", "TotaalMetArbeidsongeval_1") for y in ZS]}

# ---------------- cross-table total consistency ----------------
cross_totals = {}
for y in YRS:
    vals = {
        "83158NED": get_val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y),
        "84433NED": get_val("84433NED", "Beroep", "T001014", y),
        "83052NED": get2("83052NED", "Geslacht", "T001038", "Leeftijd", "52052", y),
        "85568NED": get_val("85568NED", "KenmerkenWerknemers", "T001040", y),
    }
    cross_totals[str(y)] = {"values": vals, "all_equal": len(set(vals.values())) == 1}

# ---------------- evidence-boundary notes from metadata ----------------
meta = {}
for t in TABLES:
    info = ti(t)
    meta[t] = {
        "title": info.get("Title"), "period": info.get("Period"), "modified": info.get("Modified"),
        "frequency": info.get("Frequency"), "short_description": info.get("ShortDescription"),
        "sha256_short_description": hashlib.sha256(info.get("ShortDescription", "").encode("utf-8")).hexdigest(),
    }
desc_checks = {
    "83158_states_2015_measurement_improvement": "Sinds 2015 is de meting van arbeidsongevallen verbeterd" in (ti("83158NED").get("Description") or ""),
    "83158_states_2022_collection_change": "Vanaf het verslagjaar 2022" in (ti("83158NED").get("Description") or "") and "niet in alle gevallen vergelijkbaar" in (ti("83158NED").get("Description") or ""),
    "83158_states_min_100_observations": "ten minste 100 waarnemingen" in (ti("83158NED").get("ShortDescription") or ""),
    "84433_states_2024_occupation_correction_20251210": "10 december 2025" in (ti("84433NED").get("Description") or "") and "onvolledig bestand" in (ti("84433NED").get("Description") or ""),
    "84030_units_x1000": "x 1 000" in json.dumps(json.loads((SRC / "84030NED_props.json").read_text(encoding="utf-8")), ensure_ascii=False),
    "84031_correction_extraterritoriale_huishoudens": "Extraterritoriale organisaties" in (ti("84031NED").get("ShortDescription") or "") and "Huishoudens" in (ti("84031NED").get("ShortDescription") or ""),
    "83731_2025_selectivity_correction_change": "selectiviteit in de respons" in (ti("83731NED").get("ShortDescription") or "") and "vanaf 2025" in (ti("83731NED").get("ShortDescription") or ""),
    "83731_min_obs_changed_200_to_100_in_2023": "van 200 naar 100" in (ti("83731NED").get("ShortDescription") or ""),
    "83731_2019_injury_item_stopped": "niet meer bevraagd" in (ti("83731NED").get("ShortDescription") or ""),
}

# ---------------- assemble ----------------
result = {
    "source": "CBS StatLine OData v4, 8 tables, cached 2026-12-27",
    "tables": TABLES,
    "employee_annual": annual,
    "employee_yoy": annual_changes,
    "employee_key_pairs": key_pair_stats,
    "employee_log_decomposition_2014_2015_2025": log_dec,
    "employee_period_means": means,
    "missingness": {
        "83158NED_industry": miss_emp_ind, "84433NED_occupation": miss_emp_occ,
        "83052NED_2d": miss_83052_2d, "85568NED": miss_85568,
        "84030NED": miss_84030, "84031NED": miss_84031,
        "83731NED": miss_83731, "83732NED": miss_83732,
    },
    "industry": {"rows": ind_rows, "change_2024_2025": ind_change, "summary_2024_2025": ind_summary,
                 "change_2014_2025": ind_2014_2025},
    "occupation": {"levels": occ_levels, "level_changes": occ_level_changes,
                   "detail_2024_2025": occ_2425, "summary": occ_summary,
                   "level_titles": lvl_titles},
    "demographics": {"sex": sex_series, "age": age_series, "worker_characteristics": worker_series},
    "absence_4day": {"annual": abs30_annual, "changes": abs30_changes, "breakdown_2024": abs30_2024,
                     "help_scheme": help_check, "group_categories": {str(k): v for k, v in g30.items()}},
    "absence_4day_firm": {"annual_total": abs31_total, "size_2024": size_2024, "size_sum_2024": size_sum_2024,
                          "industry_2024": ind31_2024, "industry_sum_2024": ind31_sum_2024,
                          "corrected_cells": corr_cells},
    "self_employed": {"annual": self_annual, "changes": self_change, "sex": self_sex, "age": self_age, "type": ztype},
    "cross_table_totals": cross_totals,
    "metadata": meta,
    "description_checks": desc_checks,
}
(STAGE / "stage1_cbs_analysis.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------------- derived CSVs ----------------
def write_csv(name, rows, fields=None):
    if not rows:
        return
    fields = fields or list(rows[0].keys())
    with open(STAGE / name, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)

write_csv("cbs_employee_annual_series.csv", annual)
write_csv("cbs_employee_yoy_changes.csv", annual_changes)
write_csv("cbs_industry_2024_2025_changes.csv", [{k: v for k, v in x.items() if k not in ("ci2024", "ci2025")} for x in ind_change])
write_csv("cbs_occupation_levels.csv", occ_levels)
write_csv("cbs_occupation_2024_2025_changes.csv", [{k: v for k, v in x.items() if k != "title"} for x in occ_2425])
write_csv("cbs_absence4d_annual.csv", abs30_annual)
write_csv("cbs_selfemployed_biennial.csv", self_annual)
write_csv("cbs_selfemployed_by_type.csv", [{"key": k, "title": v["title"], **{f"y{y}": v["value"][i] for i, y in enumerate(ZS)}, **{f"lo{y}": v["lo"][i] for i, y in enumerate(ZS)}, **{f"hi{y}": v["hi"][i] for i, y in enumerate(ZS)}} for k, v in ztype.items()])

print("ANALYSIS WRITTEN")
print("annual totals:", [(x["year"], x["total"], x["total_lo"], x["total_hi"]) for x in annual])
print("key pairs:", json.dumps(key_pair_stats, ensure_ascii=False))
print("log dec:", log_dec)
print("means:", means)
print("industry summary:", json.dumps({k: v for k, v in ind_summary.items() if k not in ("top_increases", "top_decreases", "largest_abs")}, ensure_ascii=False))
print("occ summary:", json.dumps({k: v for k, v in occ_summary.items() if not k.startswith("top_")}, ensure_ascii=False))
print("absence 4d changes:", json.dumps(abs30_changes, ensure_ascii=False))
print("self changes:", json.dumps(self_change, ensure_ascii=False))
print("desc checks:", json.dumps(desc_checks, ensure_ascii=False))
print("cross totals all equal:", all(v["all_equal"] for v in cross_totals.values()))
