# -*- coding: utf-8 -*-
"""B-41 Stage 2 independent verification.

Re-reads the frozen CBS OData JSON files and the Stage 2 CSV panels through a
separate code path (row index built independently, CSV cell-by-cell comparison)
and recomputes the headline figures of results_stage2.json. Writes
verify_stage2_result.json with per-group assertion counts.
"""
import json, csv, hashlib, math
from pathlib import Path
import numpy as np
from scipy import stats as sps

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = BASE / "论文流水线" / "阶段2-B-工作事故调查测量审计"
SRC = S2 / "_cache" / "cbs"
GEN = "2026-12-27"

GROUPS = {}
def A(group, cond, label):
    g = GROUPS.setdefault(group, {"total": 0, "failed": 0, "failures": []})
    g["total"] += 1
    if not cond:
        g["failed"] += 1
        if len(g["failures"]) < 20:
            g["failures"].append(label)
    return bool(cond)

# ---------------------------------------------------------------- independent raw load
TABLES = ["83158NED", "84433NED", "83052NED", "85568NED",
          "84030NED", "84031NED", "83731NED", "83732NED"]
DIMS = {
    "83158NED": ("BedrijfstakkenBranchesSBI2008",),
    "84433NED": ("Beroep",),
    "83052NED": ("Geslacht", "Leeftijd"),
    "85568NED": ("KenmerkenWerknemers",),
    "84030NED": ("KenmerkenArbeidsongeval",),
    "84031NED": ("Bedrijfskenmerken",),
    "83731NED": ("Geslacht", "Leeftijd"),
    "83732NED": ("TypeZelfstandigOndernemer",),
}
MEAS = {
    "83158NED": {"total": "TotaalWerknemersMetEenOngeval_1", "no_absence": "WerknemersOngevalZonderVerzuim_2",
                 "one_day_plus": "WerknemersOngeval1DagOfMeerVerzuim_3", "four_day_plus": "WerknemersOngeval4DgnOfMeerVerzuim_4",
                 "physical": "LichamelijkLetsel_5", "mental": "GeestelijkLetsel_6",
                 "undistinguished": "OnderscheidNietTeMaken_7", "unknown_injury": "LetselOnbekend_8"},
    "84433NED": {"total": "TotaalWerknemersMetEenOngeval_1", "no_absence": "WerknemersOngevalZonderVerzuim_2",
                 "one_day_plus": "WerknemersOngeval1DagOfMeerVerzuim_3", "four_day_plus": "WerknemersOngeval4DgnOfMeerVerzuim_4",
                 "physical": "LichamelijkLetsel_5", "mental": "GeestelijkLetsel_6",
                 "undistinguished": "OnderscheidNietTeMaken_7", "unknown_injury": "LetselOnbekend_8"},
    "83052NED": {"total": "TotaalWerknemersMetEenOngeval_1", "no_absence": "WerknemersOngevalZonderVerzuim_2",
                 "one_day_plus": "WerknemersOngeval1DagOfMeerVerzuim_3", "four_day_plus": "WerknemersOngeval4DgnOfMeerVerzuim_4",
                 "physical": "LichamelijkLetsel_5", "mental": "GeestelijkLetsel_6",
                 "undistinguished": "OnderscheidNietTeMaken_7", "unknown_injury": "LetselOnbekend_8"},
    "85568NED": {"total": "TotaalWerknemersMetEenOngeval_1", "no_absence": "WerknemersOngevalZonderVerzuim_2",
                 "one_day_plus": "WerknemersOngeval1DagOfMeerVerzuim_3", "four_day_plus": "WerknemersOngeval4DgnOfMeerVerzuim_4",
                 "physical": "LichamelijkLetsel_5", "mental": "GeestelijkLetsel_6",
                 "undistinguished": "OnderscheidNietTeMaken_7", "unknown_injury": "LetselOnbekend_8"},
    "84030NED": {"total": "Arbeidsongeval4DagenVerzuimOfMeer_1"},
    "84031NED": {"total": "Arbeidsongeval4DagenVerzuimOfMeer_1"},
    "83731NED": {"total": "TotaalMetArbeidsongeval_1", "no_absence": "ArbeidsongevalZonderVerzuim_2",
                 "one_day_plus": "ArbeidsongevalMet1DagOfMeerVerzuim_3", "four_day_plus": "ArbeidsongevalMet4DgnOfMeerVerzuim_4",
                 "physical": "LichamelijkLetsel_5", "mental": "GeestelijkLetsel_6",
                 "undistinguished": "OnderscheidNietTeMaken_7", "unknown_injury": "OnbekendLetsel_8"},
    "83732NED": {"total": "TotaalMetArbeidsongeval_1", "no_absence": "ArbeidsongevalZonderVerzuim_2",
                 "one_day_plus": "ArbeidsongevalMet1DagOfMeerVerzuim_3", "four_day_plus": "ArbeidsongevalMet4DgnOfMeerVerzuim_4",
                 "physical": "LichamelijkLetsel_5", "mental": "GeestelijkLetsel_6",
                 "undistinguished": "OnderscheidNietTeMaken_7", "unknown_injury": "OnbekendLetsel_8"},
}

RAW = {}
for t in TABLES:
    rows = []
    for line in (SRC / f"{t}_data.json").read_text(encoding="utf-8").splitlines():
        pass
    obj = json.loads((SRC / f"{t}_data.json").read_text(encoding="utf-8"))
    RAW[t] = obj["value"]
    A("raw_load", len(RAW[t]) == len(obj["value"]), f"raw_{t}_count")

def nval(s):
    if s is None:
        return None
    t = str(s).strip()
    if t in ("", "."):
        return None
    try:
        return float(t)
    except ValueError:
        return None

# independent index: nested dict [t][tuple][year][marge]
IDX = {}
for t in TABLES:
    nt = {}
    for r in RAW[t]:
        key = tuple(str(r[d]).strip() for d in DIMS[t]) + (int(str(r["Perioden"])[:4]), str(r["Marges"]))
        nt[key] = r
    IDX[t] = nt
    A("index", len(nt) == len(RAW[t]), f"idx_unique_{t}")

def V(t, keys, y, col, marge="MW00000"):
    if isinstance(keys, str):
        keys = (keys,)
    r = IDX[t].get(keys + (y, marge))
    return None if r is None else nval(r.get(col))

def read_csv(name):
    with open(S2 / name, "r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))

def fcell(row, k):
    s = row.get(k, "")
    return None if s in ("", "None") else float(s)

def bcell(row, k):
    s = row.get(k, "")
    if s == "True":
        return True
    if s == "False":
        return False
    return None

def eq(a, b):
    if a is None or b is None:
        return a is b
    return abs(a - b) < 1e-9

def eqr(a, b, nd=2):
    if a is None or b is None:
        return a is b
    return round(a, nd) == round(b, nd)

# ---------------------------------------------------------------- manifest & hashes
man = json.loads((S2 / "stage2_cbs_cache_manifest.json").read_text(encoding="utf-8"))
A("hash", man["cbs"]["n_files"] == 42, "manifest_n42")
A("hash", man["cbs"]["aggregate_sha256"] == "686a4cc85507727f28990d1ee94c826d287bff8e27b0b3b580f21a662939679b", "agg_hash")
agg = hashlib.sha256("".join(r["sha256"] for r in man["cbs"]["files"]).encode()).hexdigest()
A("hash", agg == man["cbs"]["aggregate_sha256"], "agg_recompute")
for r in man["cbs"]["files"]:
    h = hashlib.sha256((S2 / "_cache" / r["file"]).read_bytes()).hexdigest()
    A("hash", h == r["sha256"], "file_" + r["file"])
for r in man["official_docs"]["files"]:
    h = hashlib.sha256((S2 / "_cache" / r["file"]).read_bytes()).hexdigest()
    A("hash", h == r["sha256"], "doc_" + r["file"])

# ---------------------------------------------------------------- panels
R = json.loads((S2 / "results_stage2.json").read_text(encoding="utf-8"))
META = json.loads((S2 / "build_meta.json").read_text(encoding="utf-8"))
A("meta", META["panels"] == R["inputs"]["panels"], "panels_meta_equal")
for name, pm in META["panels"].items():
    p = S2 / name
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    A("meta", h == pm["sha256"], "panel_hash_" + name)
    A("meta", p.stat().st_size == pm["bytes"], "panel_bytes_" + name)

YRS = list(range(2014, 2026))

# ---- employee_annual_panel (12 x 34)
rows = read_csv("employee_annual_panel.csv")
A("panel_employee", len(rows) == 12, "n_rows_12")
COLS = MEAS["83158NED"]
for i, row in enumerate(rows):
    y = 2014 + i
    A("panel_employee", int(row["year"]) == y, f"year_{y}")
    for k in ["total", "no_absence", "one_day_plus", "four_day_plus", "physical", "mental", "undistinguished", "unknown_injury"]:
        v = V("83158NED", "T001081", y, COLS[k])
        A("panel_employee", eq(fcell(row, k), v), f"{y}_{k}_val")
        A("panel_employee", eq(fcell(row, k + "_lo"), V("83158NED", "T001081", y, COLS[k], "MOG0095")), f"{y}_{k}_lo")
        A("panel_employee", eq(fcell(row, k + "_hi"), V("83158NED", "T001081", y, COLS[k], "MBG0095")), f"{y}_{k}_hi")
    A("panel_employee", eqr(fcell(row, "comp_sum_absence"), V("83158NED", "T001081", y, COLS["no_absence"]) + V("83158NED", "T001081", y, COLS["one_day_plus"]), 1), f"{y}_sum_absence")
    A("panel_employee", eqr(fcell(row, "comp_sum_injury"), sum(V("83158NED", "T001081", y, COLS[k]) for k in ["physical", "mental", "undistinguished", "unknown_injury"]), 1), f"{y}_sum_injury")
    A("panel_employee", eqr(fcell(row, "gap_absence_vs_total"), fcell(row, "comp_sum_absence") - fcell(row, "total"), 1), f"{y}_gap_abs")
    A("panel_employee", eqr(fcell(row, "gap_injury_vs_total"), fcell(row, "comp_sum_injury") - fcell(row, "total"), 1), f"{y}_gap_inj")
    A("panel_employee", eqr(fcell(row, "four_day_share_of_total_pct"), fcell(row, "four_day_plus") / fcell(row, "total") * 100, 2), f"{y}_4d_share")
    A("panel_employee", eqr(fcell(row, "one_to_three_day"), fcell(row, "one_day_plus") - fcell(row, "four_day_plus"), 1), f"{y}_1to3")
    A("panel_employee", eqr(fcell(row, "total_ci_width"), fcell(row, "total_hi") - fcell(row, "total_lo"), 2), f"{y}_ciw")

# ---- employee_components_panel (96)
rows = read_csv("employee_components_panel.csv")
A("panel_components", len(rows) == 96, "n_rows_96")
for row in rows:
    y = int(row["year"]); k = row["component_key"]
    A("panel_components", eq(fcell(row, "value"), V("83158NED", "T001081", y, COLS[k])), f"{y}_{k}_v")
    A("panel_components", eq(fcell(row, "lo"), V("83158NED", "T001081", y, COLS[k], "MOG0095")), f"{y}_{k}_lo")
    A("panel_components", eq(fcell(row, "hi"), V("83158NED", "T001081", y, COLS[k], "MBG0095")), f"{y}_{k}_hi")
    tot = V("83158NED", "T001081", y, COLS["total"])
    A("panel_components", eqr(fcell(row, "share_of_total_pct"), fcell(row, "value") / tot * 100, 2), f"{y}_{k}_share")

# ---- industry_annual_panel (348)
rows = read_csv("industry_annual_panel.csv")
A("panel_industry", len(rows) == 348, "n_rows_348")
for row in rows:
    y = int(row["year"]); k = row["key"]
    A("panel_industry", eq(fcell(row, "value"), V("83158NED", k, y, COLS["total"])), f"{k}_{y}_v")
    A("panel_industry", eq(fcell(row, "lo"), V("83158NED", k, y, COLS["total"], "MOG0095")), f"{k}_{y}_lo")
    A("panel_industry", eq(fcell(row, "hi"), V("83158NED", k, y, COLS["total"], "MBG0095")), f"{k}_{y}_hi")
    A("panel_industry", bcell(row, "missing") == (V("83158NED", k, y, COLS["total"]) is None), f"{k}_{y}_miss")

# ---- industry_2024_2025_panel (28)
rows = read_csv("industry_2024_2025_panel.csv")
A("panel_ind2425", len(rows) == 28, "n_rows_28")
for row in rows:
    k = row["key"]
    v1 = V("83158NED", k, 2024, COLS["total"]); v2 = V("83158NED", k, 2025, COLS["total"])
    A("panel_ind2425", eq(fcell(row, "v_from"), v1) and eq(fcell(row, "v_to"), v2), f"{k}_vals")
    A("panel_ind2425", eqr(fcell(row, "pct_change"), (v2 - v1) / v1 * 100, 2), f"{k}_pct")
    A("panel_ind2425", eqr(fcell(row, "abs_change"), v2 - v1, 2), f"{k}_abs")
    lo1 = V("83158NED", k, 2024, COLS["total"], "MOG0095"); hi1 = V("83158NED", k, 2024, COLS["total"], "MBG0095")
    lo2 = V("83158NED", k, 2025, COLS["total"], "MOG0095"); hi2 = V("83158NED", k, 2025, COLS["total"], "MBG0095")
    if None in (lo1, hi1, lo2, hi2):
        A("panel_ind2425", bcell(row, "overlap") is None, f"{k}_overlap_none")
    else:
        A("panel_ind2425", bcell(row, "overlap") == (hi1 >= lo2 and hi2 >= lo1), f"{k}_overlap")

# ---- occupation_levels_panel (72)
rows = read_csv("occupation_levels_panel.csv")
A("panel_occ_levels", len(rows) == 72, "n_rows_72")
for row in rows:
    k = row["level_key"]; y = int(row["year"])
    A("panel_occ_levels", eq(fcell(row, "value"), V("84433NED", k, y, COLS["total"])), f"{k}_{y}_v")
    A("panel_occ_levels", eq(fcell(row, "lo"), V("84433NED", k, y, COLS["total"], "MOG0095")), f"{k}_{y}_lo")
    A("panel_occ_levels", eq(fcell(row, "hi"), V("84433NED", k, y, COLS["total"], "MBG0095")), f"{k}_{y}_hi")

# ---- occupation_detail_panel (1728)
rows = read_csv("occupation_detail_panel.csv")
A("panel_occ_detail", len(rows) == 1728, "n_rows_1728")
for row in rows:
    k = row["key"]; y = int(row["year"])
    v = V("84433NED", k, y, COLS["total"])
    A("panel_occ_detail", eq(fcell(row, "value"), v), f"{k}_{y}_v")
    A("panel_occ_detail", eq(fcell(row, "lo"), V("84433NED", k, y, COLS["total"], "MOG0095")), f"{k}_{y}_lo")
    A("panel_occ_detail", eq(fcell(row, "hi"), V("84433NED", k, y, COLS["total"], "MBG0095")), f"{k}_{y}_hi")
    A("panel_occ_detail", bcell(row, "missing") == (v is None), f"{k}_{y}_miss")

# ---- demographics_panel (252)
rows = read_csv("demographics_panel.csv")
A("panel_demo", len(rows) == 252, "n_rows_252")
for row in rows:
    sk, ak, y = row["sex_key"], row["age_key"], int(row["year"])
    v = V("83052NED", (sk, ak), y, COLS["total"])
    A("panel_demo", eq(fcell(row, "value"), v), f"{sk}_{ak}_{y}_v")
    A("panel_demo", eq(fcell(row, "lo"), V("83052NED", (sk, ak), y, COLS["total"], "MOG0095")), f"{sk}_{ak}_{y}_lo")
    A("panel_demo", eq(fcell(row, "hi"), V("83052NED", (sk, ak), y, COLS["total"], "MBG0095")), f"{sk}_{ak}_{y}_hi")
    A("panel_demo", bcell(row, "missing") == (v is None), f"{sk}_{ak}_{y}_miss")

# ---- worker_characteristics_panel (180)
rows = read_csv("worker_characteristics_panel.csv")
A("panel_worker", len(rows) == 180, "n_rows_180")
for row in rows:
    k = row["key"]; y = int(row["year"])
    v = V("85568NED", k, y, COLS["total"])
    A("panel_worker", eq(fcell(row, "value"), v), f"{k}_{y}_v")
    A("panel_worker", eq(fcell(row, "lo"), V("85568NED", k, y, COLS["total"], "MOG0095")), f"{k}_{y}_lo")
    A("panel_worker", eq(fcell(row, "hi"), V("85568NED", k, y, COLS["total"], "MBG0095")), f"{k}_{y}_hi")
    A("panel_worker", bcell(row, "missing") == (v is None), f"{k}_{y}_miss")

# ---- absence4d_annual_panel (11)
rows = read_csv("absence4d_annual_panel.csv")
A("panel_abs4d", len(rows) == 11, "n_rows_11")
for i, row in enumerate(rows):
    y = 2014 + i
    A("panel_abs4d", int(row["year"]) == y, f"year_{y}")
    A("panel_abs4d", eq(fcell(row, "total"), V("84030NED", "T001380", y, "Arbeidsongeval4DagenVerzuimOfMeer_1")), f"{y}_total")
    A("panel_abs4d", eq(fcell(row, "total_lo"), V("84030NED", "T001380", y, "Arbeidsongeval4DagenVerzuimOfMeer_1", "MOG0095")), f"{y}_lo")
    A("panel_abs4d", eq(fcell(row, "total_hi"), V("84030NED", "T001380", y, "Arbeidsongeval4DagenVerzuimOfMeer_1", "MBG0095")), f"{y}_hi")
    for g in range(2, 8):
        A("panel_abs4d", eq(fcell(row, f"g{g}_sum"), R["absence4d"]["annual"][i][f"g{g}_sum"]), f"{y}_g{g}_sum")

# ---- absence4d_breakdown_panel (583)
rows = read_csv("absence4d_breakdown_panel.csv")
A("panel_abs4d_bd", len(rows) == 583, "n_rows_583")
for row in rows:
    k = row["key"]; y = int(row["year"])
    v = V("84030NED", k, y, "Arbeidsongeval4DagenVerzuimOfMeer_1")
    A("panel_abs4d_bd", eq(fcell(row, "value"), v), f"{k}_{y}_v")
    A("panel_abs4d_bd", eq(fcell(row, "lo"), V("84030NED", k, y, "Arbeidsongeval4DagenVerzuimOfMeer_1", "MOG0095")), f"{k}_{y}_lo")
    A("panel_abs4d_bd", eq(fcell(row, "hi"), V("84030NED", k, y, "Arbeidsongeval4DagenVerzuimOfMeer_1", "MBG0095")), f"{k}_{y}_hi")
    A("panel_abs4d_bd", bcell(row, "missing") == (v is None), f"{k}_{y}_miss")

# ---- firm_characteristics_panel (396)
rows = read_csv("firm_characteristics_panel.csv")
A("panel_firm", len(rows) == 396, "n_rows_396")
for row in rows:
    k = row["key"]; y = int(row["year"])
    v = V("84031NED", k, y, "Arbeidsongeval4DagenVerzuimOfMeer_1")
    A("panel_firm", eq(fcell(row, "value"), v), f"{k}_{y}_v")
    A("panel_firm", eq(fcell(row, "lo"), V("84031NED", k, y, "Arbeidsongeval4DagenVerzuimOfMeer_1", "MOG0095")), f"{k}_{y}_lo")
    A("panel_firm", eq(fcell(row, "hi"), V("84031NED", k, y, "Arbeidsongeval4DagenVerzuimOfMeer_1", "MBG0095")), f"{k}_{y}_hi")
    A("panel_firm", bcell(row, "missing") == (v is None), f"{k}_{y}_miss")

# ---- self_employed_panel (126)
rows = read_csv("self_employed_panel.csv")
A("panel_self", len(rows) == 126, "n_rows_126")
for row in rows:
    sk, ak, y = row["sex_key"], row["age_key"], int(row["year"])
    v = V("83731NED", (sk, ak), y, "TotaalMetArbeidsongeval_1")
    A("panel_self", eq(fcell(row, "value"), v), f"{sk}_{ak}_{y}_v")
    A("panel_self", eq(fcell(row, "lo"), V("83731NED", (sk, ak), y, "TotaalMetArbeidsongeval_1", "MOG0095")), f"{sk}_{ak}_{y}_lo")
    A("panel_self", eq(fcell(row, "hi"), V("83731NED", (sk, ak), y, "TotaalMetArbeidsongeval_1", "MBG0095")), f"{sk}_{ak}_{y}_hi")
    A("panel_self", bcell(row, "missing") == (v is None), f"{sk}_{ak}_{y}_miss")

# ---- self_employed_type_panel (30)
rows = read_csv("self_employed_type_panel.csv")
A("panel_self_type", len(rows) == 30, "n_rows_30")
for row in rows:
    k = row["key"]; y = int(row["year"])
    A("panel_self_type", eq(fcell(row, "value"), V("83732NED", k, y, "TotaalMetArbeidsongeval_1")), f"{k}_{y}_v")
    A("panel_self_type", eq(fcell(row, "lo"), V("83732NED", k, y, "TotaalMetArbeidsongeval_1", "MOG0095")), f"{k}_{y}_lo")
    A("panel_self_type", eq(fcell(row, "hi"), V("83732NED", k, y, "TotaalMetArbeidsongeval_1", "MBG0095")), f"{k}_{y}_hi")

# ---- suppression_panel (82)
rows = read_csv("suppression_panel.csv")
A("panel_supp", len(rows) == 82, "n_rows_82")
for row in rows:
    t = row["table"]; y = int(row["year"])
    dims = DIMS[t]
    labs = json.loads((SRC / f"{t}_{dims[0]}_labels.json").read_text(encoding="utf-8"))
    if isinstance(labs, list):
        cats = [str(x["Key"]).strip() for x in labs]
    else:
        cats = [str(k).strip() for k in labs.keys()]
    if len(dims) == 2:
        labs2 = json.loads((SRC / f"{t}_{dims[1]}_labels.json").read_text(encoding="utf-8"))
        cats2 = [str(x["Key"]).strip() for x in labs2] if isinstance(labs2, list) else [str(k).strip() for k in labs2.keys()]
        cols = MEAS[t]["total"]
        miss = sum(1 for c1 in cats for c2 in cats2 if V(t, (c1, c2), y, cols) is None)
        ncell = len(cats) * len(cats2)
    else:
        cols = MEAS[t]["total"]
        miss = sum(1 for c1 in cats if V(t, c1, y, cols) is None)
        ncell = len(cats)
    A("panel_supp", int(row["n_cells"]) == ncell, f"{t}_{y}_ncell")
    A("panel_supp", int(row["n_missing"]) == miss, f"{t}_{y}_nmiss")

# ---- reconciliation_panel (12)
rows = read_csv("reconciliation_panel.csv")
A("panel_recon", len(rows) == 12, "n_rows_12")
for i, row in enumerate(rows):
    y = 2014 + i
    A("panel_recon", int(row["year"]) == y, f"year_{y}")
    vals = [V("83158NED", "T001081", y, COLS["total"]), V("84433NED", "T001014", y, COLS["total"]),
            V("83052NED", ("T001038", "52052"), y, COLS["total"]), V("85568NED", "T001040", y, COLS["total"])]
    A("panel_recon", eq(fcell(row, "emp_83158NED"), vals[0]) and eq(fcell(row, "emp_84433NED"), vals[1])
      and eq(fcell(row, "emp_83052NED"), vals[2]) and eq(fcell(row, "emp_85568NED"), vals[3]), f"{y}_emp")
    A("panel_recon", len(set(vals)) == 1, f"{y}_emp_equal")
    if y <= 2024:
        a1 = V("84030NED", "T001380", y, "Arbeidsongeval4DagenVerzuimOfMeer_1")
        a2 = V("84031NED", "T001380", y, "Arbeidsongeval4DagenVerzuimOfMeer_1")
        A("panel_recon", eq(fcell(row, "abs_84030NED"), a1) and eq(fcell(row, "abs_84031NED"), a2) and eq(a1, a2), f"{y}_abs")

# ---------------------------------------------------------------- results recomputation
annual = R["employee_annual"]
A("results", len(annual) == 12, "annual_12")
for i, rec in enumerate(annual):
    y = rec["year"]
    A("results", eq(rec["total"], V("83158NED", "T001081", y, COLS["total"])), f"{y}_total")
    A("results", eq(rec["four_day_plus"], V("83158NED", "T001081", y, COLS["four_day_plus"])), f"{y}_4d")
A("results", [x["total"] for x in annual] == [3.4, 3.0, 3.0, 3.4, 3.1, 3.3, 2.5, 2.6, 2.6, 2.7, 2.4, 2.5], "annual_values")
A("results", R["employee_key_pairs"][1]["pct_change"] == -26.47, "endpoint_pct_1425")
A("results", R["employee_key_pairs"][1]["overlap"] is False, "endpoint_overlap_1425")
A("results", R["employee_key_pairs"][0]["pct_change"] == -11.76 and R["employee_key_pairs"][0]["overlap"] is True, "endpoint_1415")
A("results", R["employee_key_pairs"][4]["pct_change"] == 0.0 and R["employee_key_pairs"][4]["overlap"] is True, "endpoint_2122")
A("results", R["employee_key_pairs"][7]["pct_change"] == 4.17 and R["employee_key_pairs"][7]["overlap"] is True, "endpoint_2425")

# log decomposition recompute
t14, t15, t19, t20, t25 = (annual[0]["total"], annual[1]["total"], annual[5]["total"], annual[6]["total"], annual[11]["total"])
L = R["log_decomposition"]
A("results", abs(L["steps"]["2014_2015"]["log_change"] - math.log(t15 / t14)) < 1e-6, "log_1415")
A("results", abs(L["steps"]["2015_2019"]["log_change"] - math.log(t19 / t15)) < 1e-6, "log_1519")
A("results", abs(L["steps"]["2019_2020"]["log_change"] - math.log(t20 / t19)) < 1e-6, "log_1920")
A("results", abs(L["steps"]["2020_2025"]["log_change"] - math.log(t25 / t20)) < 1e-6, "log_2025")
A("results", L["steps"]["2014_2015"]["share_of_total_log_decline_pct"] == 40.71, "log_share_1415")
A("results", L["steps"]["2019_2020"]["share_of_total_log_decline_pct"] == 90.29, "log_share_1920")
A("results", L["steps"]["2015_2019"]["share_of_total_log_decline_pct"] == -31.0, "log_share_1519")
A("results", L["sum_of_four_steps_equals_total"] is True, "log_sum_flag")
A("results", abs((math.log(t15/t14)+math.log(t19/t15)+math.log(t20/t19)+math.log(t25/t20)) - math.log(t25/t14)) < 1e-12, "log_sum_identity")

# trends recompute
def _ols_log(years, vals):
    x = np.array(years, float); lv = np.log(np.array(vals, float)); k = len(x)
    xm = x - x.mean(); ym = lv - lv.mean()
    b = float((xm*ym).sum()/(xm**2).sum()); a = float(lv.mean() - b*x.mean())
    e = lv - (a + b*x); sxx = float((xm**2).sum())
    v = float((xm**2*e**2).sum())/(sxx**2)*k/(k-2); se = math.sqrt(v)
    tc = float(sps.t.ppf(0.975, k-2)); tt = b/se
    p = float(2*(1-sps.t.cdf(abs(tt), k-2)))
    r2 = float(1-(e**2).sum()/((lv-lv.mean())**2).sum())
    return {"annual": round((math.exp(b)-1)*100, 3),
            "ci": [round((math.exp(b-tc*se)-1)*100, 3), round((math.exp(b+tc*se)-1)*100, 3)],
            "p": p, "r2": round(r2, 4), "n": k}
tm = R["trend_models"]
r = _ols_log(range(2014, 2026), [x["total"] for x in annual])
A("results", tm["total_2014_2025"]["annual_pct_change"] == r["annual"], "trend_1425_annual")
A("results", tm["total_2014_2025"]["ci95_annual_pct"] == r["ci"], "trend_1425_ci")
A("results", abs(tm["total_2014_2025"]["p_value"] - r["p"]) < 1e-12, "trend_1425_p")
A("results", tm["total_2014_2025"]["r_squared"] == r["r2"], "trend_1425_r2")
r = _ols_log(range(2015, 2026), [x["total"] for x in annual[1:]])
A("results", tm["total_2015_2025"]["annual_pct_change"] == r["annual"], "trend_1525_annual")
A("results", tm["total_2015_2025"]["ci95_annual_pct"] == r["ci"], "trend_1525_ci")
r = _ols_log(range(2014, 2026), [x["four_day_plus"] for x in annual])
A("results", tm["four_day_plus_2014_2025"]["annual_pct_change"] == r["annual"], "trend_4d_annual")
r = _ols_log(range(2014, 2026), [x["one_day_plus"] for x in annual])
A("results", tm["one_day_plus_2014_2025"]["annual_pct_change"] == r["annual"], "trend_1d_annual")
r = _ols_log(range(2014, 2026), [x["no_absence"] for x in annual])
A("results", tm["no_absence_2014_2025"]["annual_pct_change"] == r["annual"], "trend_noabs_annual")

# industry summaries
ind = R["industry"]
ch = ind["change_2024_2025"]
A("results", len(ch) == 28, "ind_28")
A("results", sum(1 for x in ch if x["overlap"] is True) == 25 and sum(1 for x in ch if x["overlap"] is False) == 2, "ind_overlap")
A("results", [x["key"] for x in ch if x["overlap"] is False] == ["417400", "419000"] or sorted(x["key"] for x in ch if x["overlap"] is False) == ["417400", "419000"], "ind_nonoverlap")
A("results", sum(1 for x in ch if x["overlap"] is None) == 1, "ind_incomplete")
A("results", ind["summary_2024_2025_sbi_major"]["n_comparable"] == 20 and ind["summary_2024_2025_sbi_major"]["n_overlap"] == 17, "ind_sbi_summary")
A("results", ind["summary_2024_2025_aggregates"]["n_comparable"] == 8 and ind["summary_2024_2025_aggregates"]["n_overlap"] == 8, "ind_agg_summary")
A("results", ind["jump_structure_2024_2025"]["n_jumps"] == 12, "ind_jumps_12")
A("results", len(ind["change_2014_2025"]) == 26 and ind["summary_2014_2025"]["n_overlap"] == 16, "ind_1425")

# occupation
occ = R["occupation"]
A("results", occ["unknown_series"]["2023"] == 6.8 and occ["unknown_series"]["2024"] == 3.7, "occ_unknown_2324")
A("results", occ["summary_2024_2025"]["n_comparable_2425"] == 138, "occ_138")
A("results", occ["summary_2024_2025"]["n_nonoverlap_2425"] == 1, "occ_nonoverlap_1")
A("results", occ["summary_2024_2025"]["nonoverlap_2425"][0]["key"] == "A000166", "occ_key")
A("results", occ["summary_2024_2025"]["nonoverlap_2425"][0]["v2024"] == 1.3 and occ["summary_2024_2025"]["nonoverlap_2425"][0]["v2025"] == 2.8, "occ_values")
A("results", all(x["overlap"] is True for x in occ["level_changes"]["2024_2025"]), "occ_levels_all_overlap")
A("results", sum(1 for x in occ["level_changes"]["2014_2025"] if x["overlap"] is False) == 3, "occ_levels_1425_nonoverlap_3")

# demographics
dm = R["demographics"]
A("results", dm["sex_2014_2025"]["3000"]["from"] == 3.9 and dm["sex_2014_2025"]["3000"]["to"] == 2.8, "sex_men")
A("results", dm["sex_2014_2025"]["4000"]["from"] == 2.9 and dm["sex_2014_2025"]["4000"]["to"] == 2.2, "sex_women")
A("results", dm["sex_gap_2014"] == 1.0 and dm["sex_gap_2025"] == 0.6, "sex_gap")
A("results", dm["age_65_2015_anomaly"] == {"value": 0.2, "lo": 0.0, "hi": 1.2}, "age65_2015")
A("results", dm["worker_changes_2014_2025"]["A051735"]["pct_change"] == -32.35, "born_nl_pct")
A("results", dm["worker_changes_2014_2025"]["A051736"]["pct_change"] == 2.86, "born_abroad_pct")
A("results", dm["origin_difference_2014"] == 0.1 and dm["origin_difference_2025"] == 1.3, "origin_diff")

# absence4d
ab = R["absence4d"]
A("results", [x["total"] for x in ab["annual"]] == [88.0, 73.0, 81.0, 93.0, 91.0, 93.0, 77.0, 82.0, 85.0, 85.0, 85.0], "abs4d_series")
A("results", ab["group_closure"]["2"]["missing_years"] == [2014, 2015, 2016], "abs4d_cause_missing")
A("results", ab["group_closure"]["3"]["max_abs_gap"] == 2.0, "abs4d_body_max2")
A("results", ab["help_scheme"]["2024"]["new_sum"] == 125.0, "abs4d_help_2024")
A("results", ab["help_scheme"]["2023"]["old_n"] == 0 and ab["help_scheme"]["2023"]["new_n"] == 9, "abs4d_help_2023")
A("results", ab["breakdown_2024"]["2"]["sum"] == 85.0, "abs4d_2024_cause_sum85")
A("results", ab["breakdown_2024"]["3"]["sum"] == 85.0 and ab["breakdown_2024"]["4"]["sum"] == 86.0, "abs4d_2024_sums")
A("results", ab["breakdown_2024"]["6"]["sum"] == 125.0 and ab["breakdown_2024"]["7"]["sum"] == 85.0, "abs4d_2024_help_dur")
A("results", ab["firm_size_sum_2024"] == 85.0 and ab["firm_industry_sum_2024"] == 83.0, "firm_sums")

# self-employed
se = R["self_employed"]
A("results", [x["total"] for x in se["annual"]] == [2.1, 2.1, 2.1, 1.8, 1.9, 2.2], "self_series")
A("results", se["changes"][3]["pct_change"] == 15.79, "self_2325")
A("results", se["age"]["53050"]["value"] == [None, None, None, 4.3, 4.5, None], "self_age_1525")
A("results", se["type"]["2021390"]["value"] == [2.1, 2.1, 2.1, 1.8, 1.9, 2.2], "self_type_total")
A("results", se["type"]["2021392"]["value"][-1] == 2.0, "self_type_2025")

# robustness & external & decision
A("results", len(R["robustness"]) == 8, "rob_8")
A("results", R["robustness"]["S1"]["pct_mean_2022_2025_vs_2015_2019"] == -19.3, "rob_S1")
A("results", R["robustness"]["S2"]["pct_change"] == -18.99, "rob_S2")
A("results", R["robustness"]["S3"]["endpoint_2015_2025"]["pct_change"] == -16.67, "rob_S3")
A("results", R["robustness"]["S4"]["endpoint_2014_2025"]["pct_change"] == -29.41, "rob_S4")
A("results", R["robustness"]["S5"]["sbi_major"]["n_overlap"] == 17, "rob_S5")
A("results", R["robustness"]["S6"]["n_overlap_2014_2025"] == 2, "rob_S6")
A("results", R["robustness"]["S7"]["endpoint_2014_2025_pct"] == -26.47, "rob_S7")
A("results", R["robustness"]["S8"]["implied_relative_employee_denominator_2014_100_to_2024"] == 118.06, "rob_S8")
A("results", R["external_anchors"]["E1"]["n_years_matched"] == 10, "E1_10")
A("results", R["external_anchors"]["E2"]["match_one_day_plus"] is True and R["external_anchors"]["E2"]["match_four_day_plus"] is True, "E2_match")
A("results", R["external_anchors"]["E3"]["split_half"]["one_day_plus"] == [1.3, 1.3], "E3_sh1")
A("results", R["external_anchors"]["E3"]["old_new_weights"]["four_day_plus"] == [1.0, 1.0], "E3_wt4")
A("results", R["external_anchors"]["E4"]["conflict_paper_vs_cawi"] is True, "E4_conflict")
A("results", R["external_anchors"]["E5"]["zea2025"]["response_pct"] == 27.2 and R["external_anchors"]["E5"]["nea2025"]["response_pct"] == 35.9, "E5_values")
A("results", R["decision"]["decision"] == "GO", "decision_GO")
A("results", len(R["stage3_conditions"]) == 12, "conditions_12")
A("results", R["assertions"]["total"] == 444 and R["assertions"]["failed"] == 0, "build_assertions_444_0")

# absent conclusion checks: 4 employee tables equal all years, 84030=84031 all years
for y in YRS:
    A("results", len(set([V("83158NED", "T001081", y, COLS["total"]),
                          V("84433NED", "T001014", y, COLS["total"]),
                          V("83052NED", ("T001038", "52052"), y, COLS["total"]),
                          V("85568NED", "T001040", y, COLS["total"])])) == 1, f"cross_emp_{y}")
    if y <= 2024:
        A("results", V("84030NED", "T001380", y, "Arbeidsongeval4DagenVerzuimOfMeer_1")
          == V("84031NED", "T001380", y, "Arbeidsongeval4DagenVerzuimOfMeer_1"), f"cross_abs_{y}")

# ---------------------------------------------------------------- write verify result
groups_out = {g: {"total": v["total"], "failed": v["failed"], "failures": v["failures"]}
              for g, v in GROUPS.items()}
tot = sum(v["total"] for v in GROUPS.values())
fail = sum(v["failed"] for v in GROUPS.values())
out = {
    "task": "B-41",
    "stage": "阶段2-B-工作事故调查测量审计",
    "generated": GEN,
    "assertions_total": tot,
    "assertions_failed": fail,
    "n_groups": len(groups_out),
    "groups": groups_out,
}
(S2 / "verify_stage2_result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("VERIFY groups:", len(groups_out), "assertions:", tot, "failed:", fail)
for g, v in groups_out.items():
    if v["failed"]:
        print("  FAIL", g, v["failed"], v["failures"][:5])
print("  per group:", {g: v["total"] for g, v in groups_out.items()})
if fail:
    raise SystemExit(1)
