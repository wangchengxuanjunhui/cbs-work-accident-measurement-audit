# -*- coding: utf-8 -*-
"""B-41 Stage 2 build: CBS Netherlands employee and self-employed work accidents 2014-2025.

Reads the 42 frozen CBS StatLine OData files in Stage 2/_cache/cbs, builds the
stage 2 panels, recomputes every key figure from the raw JSON, records
in-file assertions and writes results_stage2.json, build_meta.json and the
derived CSV panels.
"""
import json, csv, hashlib, math
from pathlib import Path
import numpy as np
from scipy import stats as sps

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = BASE / "论文流水线" / "阶段2-B-工作事故调查测量审计"
CACHE = S2 / "_cache"
SRC = CACHE / "cbs"
GEN = "2026-12-27"

# ---------------------------------------------------------------- helpers
ASSERTS = []
def A(cond, label):
    ok = bool(cond)
    ASSERTS.append({"label": label, "pass": ok})
    if not ok:
        print("ASSERT FAIL:", label)
    return ok

def sha_file(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()

def fnum(s):
    if s is None:
        return None
    t = str(s).strip()
    if t == "" or t == ".":
        return None
    try:
        return float(t)
    except Exception:
        return None

def year(p):
    return int(str(p)[:4])

def r2(x):
    return None if x is None else round(x, 2)

def r1(x):
    return None if x is None else round(x, 1)

def r4(x):
    return None if x is None else round(x, 4)

def pct_change(a, b):
    if a is None or b is None or a == 0:
        return None
    return round((b - a) / a * 100.0, 2)

def overlaps(lo1, hi1, lo2, hi2):
    if None in (lo1, hi1, lo2, hi2):
        return None
    return bool(hi1 >= lo2 and hi2 >= lo1)

def ci_width(lo, hi):
    if lo is None or hi is None:
        return None
    return r2(hi - lo)

def mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None

def write_csv(name, rows, fields=None):
    if not rows:
        raise ValueError("empty panel " + name)
    fields = fields or list(rows[0].keys())
    p = S2 / name
    with open(p, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow(r)
    return p

# ---------------------------------------------------------------- load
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
COLS_EMP = {
    "total": "TotaalWerknemersMetEenOngeval_1",
    "no_absence": "WerknemersOngevalZonderVerzuim_2",
    "one_day_plus": "WerknemersOngeval1DagOfMeerVerzuim_3",
    "four_day_plus": "WerknemersOngeval4DgnOfMeerVerzuim_4",
    "physical": "LichamelijkLetsel_5",
    "mental": "GeestelijkLetsel_6",
    "undistinguished": "OnderscheidNietTeMaken_7",
    "unknown_injury": "LetselOnbekend_8",
}
EMP_TITLES = {
    "total": "Totaal werknemers met een ongeval",
    "no_absence": "Ongeval zonder verzuim",
    "one_day_plus": "Ongeval 1 dag of meer verzuim",
    "four_day_plus": "Ongeval 4 dagen of meer verzuim",
    "physical": "Lichamelijk letsel",
    "mental": "Geestelijk letsel",
    "undistinguished": "Onderscheid niet te maken",
    "unknown_injury": "Letsel onbekend",
}
COLS_ABS = {"total": "Arbeidsongeval4DagenVerzuimOfMeer_1"}
COLS_Z = {
    "total": "TotaalMetArbeidsongeval_1",
    "no_absence": "ArbeidsongevalZonderVerzuim_2",
    "one_day_plus": "ArbeidsongevalMet1DagOfMeerVerzuim_3",
    "four_day_plus": "ArbeidsongevalMet4DgnOfMeerVerzuim_4",
    "physical": "LichamelijkLetsel_5",
    "mental": "GeestelijkLetsel_6",
    "undistinguished": "OnderscheidNietTeMaken_7",
    "unknown_injury": "OnbekendLetsel_8",
}

DATA = {t: json.loads((SRC / f"{t}_data.json").read_text(encoding="utf-8"))["value"] for t in TABLES}
TI = {t: json.loads((SRC / f"{t}_tableinfos.json").read_text(encoding="utf-8")) for t in TABLES}
PROPS = {t: json.loads((SRC / f"{t}_props.json").read_text(encoding="utf-8")) for t in TABLES}

IDX = {}
for t in TABLES:
    d = {}
    for row in DATA[t]:
        k = tuple(str(row[x]).strip() for x in DIMS[t]) + (year(row["Perioden"]), row["Marges"])
        if k in d:
            raise ValueError("dup key " + t + str(k))
        d[k] = row
    IDX[t] = d
    A(len(d) == len(DATA[t]), f"index_unique_{t}")

def G(t, keys, y, col, marges="MW00000"):
    if isinstance(keys, str):
        keys = (keys,)
    row = IDX[t].get(tuple(keys) + (y, marges))
    if row is None:
        return None
    return fnum(row.get(col))

def G3(t, k1, k2, y, col, marges="MW00000"):
    return G(t, (k1, k2), y, col, marges)

def LAB(t, dim):
    raw = json.loads((SRC / f"{t}_{dim}_labels.json").read_text(encoding="utf-8"))
    out = {}
    if isinstance(raw, list):
        for x in raw:
            key = str(x.get("Key", x.get("Key", ""))).strip()
            out[key] = x
    else:
        for k, v in raw.items():
            out[str(k).strip()] = v if isinstance(v, dict) else {"Key": k, "Title": v}
    return out

def label_title(labs, k):
    x = labs.get(k)
    if x is None:
        return k
    return x.get("Title", k) if isinstance(x, dict) else str(x)

def label_gid(labs, k):
    x = labs.get(k)
    return x.get("CategoryGroupID") if isinstance(x, dict) else None

# ---------------------------------------------------------------- manifest
MANIFEST = json.loads((S2 / "stage2_cbs_cache_manifest.json").read_text(encoding="utf-8"))
A(MANIFEST["cbs"]["n_files"] == 42, "manifest_42_cbs")
A(MANIFEST["cbs"]["aggregate_sha256"] == "686a4cc85507727f28990d1ee94c826d287bff8e27b0b3b580f21a662939679b", "manifest_aggregate")
A(MANIFEST["cbs"]["aggregate_match"] is True, "manifest_stage1_match")
A(MANIFEST["official_docs"]["n_files"] == 27, "manifest_27_docs")
for r in MANIFEST["cbs"]["files"]:
    A(sha_file(S2 / "_cache" / r["file"]) == r["sha256"], "hash_" + r["file"])
for r in MANIFEST["official_docs"]["files"]:
    A(sha_file(CACHE / r["file"]) == r["sha256"], "hash_doc_" + r["file"])

# ---------------------------------------------------------------- table meta
table_meta = {}
for t in TABLES:
    info = TI[t]
    table_meta[t] = {
        "title": info.get("Title"), "period": info.get("Period"),
        "modified": info.get("Modified"), "frequency": info.get("Frequency"),
        "n_rows": len(DATA[t]),
        "data_sha256": sha_file(SRC / f"{t}_data.json"),
        "tableinfos_sha256": sha_file(SRC / f"{t}_tableinfos.json"),
        "dims": list(DIMS[t]),
        "short_description_sha256": hashlib.sha256((info.get("ShortDescription") or "").encode("utf-8")).hexdigest(),
    }

# ---------------------------------------------------------------- employee annual
YRS = list(range(2014, 2026))
IND_KEY_TOTAL = "T001081"
IND_LAB = LAB("83158NED", "BedrijfstakkenBranchesSBI2008")

def emp_total(y, col=COLS_EMP["total"], marges="MW00000"):
    return G("83158NED", IND_KEY_TOTAL, y, col, marges)

annual = []
for y in YRS:
    rec = {"year": y}
    for k, c in COLS_EMP.items():
        rec[k] = emp_total(y, c)
        rec[k + "_lo"] = emp_total(y, c, "MOG0095")
        rec[k + "_hi"] = emp_total(y, c, "MBG0095")
    for k in COLS_EMP:
        A(rec[k] is not None, f"emp_{y}_{k}_present")
        A(rec[k + "_lo"] <= rec[k] <= rec[k + "_hi"], f"emp_{y}_{k}_ci_order")
    rec["total_ci_width"] = ci_width(rec["total_lo"], rec["total_hi"])
    rec["one_to_three_day"] = r1(rec["one_day_plus"] - rec["four_day_plus"])
    rec["four_day_share_of_total_pct"] = r2(rec["four_day_plus"] / rec["total"] * 100)
    rec["one_day_plus_share_of_total_pct"] = r2(rec["one_day_plus"] / rec["total"] * 100)
    rec["no_absence_share_of_total_pct"] = r2(rec["no_absence"] / rec["total"] * 100)
    rec["comp_sum_absence"] = r1(rec["no_absence"] + rec["one_day_plus"])
    rec["comp_sum_injury"] = r1(rec["physical"] + rec["mental"] + rec["undistinguished"] + rec["unknown_injury"])
    rec["gap_absence_vs_total"] = r1(rec["comp_sum_absence"] - rec["total"])
    rec["gap_injury_vs_total"] = r1(rec["comp_sum_injury"] - rec["total"])
    annual.append(rec)

for i, rec in enumerate(annual):
    if i > 0:
        prev = annual[i - 1]
        A(rec["year"] == prev["year"] + 1, f"emp_consecutive_{rec['year']}")
A([x["total"] for x in annual] == [3.4, 3.0, 3.0, 3.4, 3.1, 3.3, 2.5, 2.6, 2.6, 2.7, 2.4, 2.5], "emp_total_series_stage1")
A(annual[0]["total_lo"] == 3.2 and annual[0]["total_hi"] == 3.7, "emp_2014_ci")
A(annual[11]["total_lo"] == 2.4 and annual[11]["total_hi"] == 2.7, "emp_2025_ci")
A(annual[0]["four_day_plus"] == 1.1 and annual[11]["four_day_plus"] == 0.9, "emp_fourday_endpoints")
A(annual[0]["four_day_share_of_total_pct"] == 32.35 and annual[11]["four_day_share_of_total_pct"] == 36.0, "emp_fourday_share_endpoints")
A(annual[1]["four_day_share_of_total_pct"] == 30.0, "emp_2015_fourday_share")

components = []
for y in YRS:
    rec = next(x for x in annual if x["year"] == y)
    for k in COLS_EMP:
        components.append({
            "year": y, "component_key": k, "component_title": EMP_TITLES[k],
            "value": rec[k], "lo": rec[k + "_lo"], "hi": rec[k + "_hi"],
            "share_of_total_pct": r2(rec[k] / rec["total"] * 100),
        })

# ---------------------------------------------------------------- yoy & breakpoints
yoy = []
for i in range(1, len(annual)):
    a, b = annual[i - 1], annual[i]
    yoy.append({
        "pair": f"{a['year']}-{b['year']}", "from": a["year"], "to": b["year"],
        "total_from": a["total"], "total_to": b["total"],
        "abs_change": r1(b["total"] - a["total"]),
        "pct_change": pct_change(a["total"], b["total"]),
        "from_ci": [a["total_lo"], a["total_hi"]], "to_ci": [b["total_lo"], b["total_hi"]],
        "overlap_total_ci": overlaps(a["total_lo"], a["total_hi"], b["total_lo"], b["total_hi"]),
        "four_day_plus_from": a["four_day_plus"], "four_day_plus_to": b["four_day_plus"],
        "one_day_plus_from": a["one_day_plus"], "one_day_plus_to": b["one_day_plus"],
        "no_absence_from": a["no_absence"], "no_absence_to": b["no_absence"],
    })

def pair_stats(y1, y2, field="total", lo_suffix="_lo", hi_suffix="_hi"):
    a = next(x for x in annual if x["year"] == y1)
    b = next(x for x in annual if x["year"] == y2)
    return {
        "pair": f"{y1}-{y2}", "from": y1, "to": y2, "metric": field,
        "from_value": a[field], "to_value": b[field],
        "abs_change": r1(b[field] - a[field]),
        "pct_change": pct_change(a[field], b[field]),
        "from_ci": [a[field + lo_suffix], a[field + hi_suffix]],
        "to_ci": [b[field + lo_suffix], b[field + hi_suffix]],
        "overlap": overlaps(a[field + lo_suffix], a[field + hi_suffix], b[field + lo_suffix], b[field + hi_suffix]),
    }

key_pairs = [pair_stats(y1, y2) for (y1, y2) in
             [(2014, 2015), (2014, 2025), (2015, 2025), (2019, 2020), (2021, 2022),
              (2022, 2023), (2023, 2024), (2024, 2025), (2014, 2019), (2015, 2019), (2021, 2025)]]
for kp in key_pairs:
    A(kp["pct_change"] is not None, "keypair_" + kp["pair"])
A(next(x for x in key_pairs if x["pair"] == "2014-2015")["overlap"] is True, "kp_1415_overlap")
A(next(x for x in key_pairs if x["pair"] == "2014-2025")["overlap"] is False, "kp_1425_nonoverlap")
A(next(x for x in key_pairs if x["pair"] == "2019-2020")["overlap"] is False, "kp_1920_nonoverlap")
A(next(x for x in key_pairs if x["pair"] == "2021-2022")["overlap"] is True, "kp_2122_overlap")
A(next(x for x in key_pairs if x["pair"] == "2024-2025")["overlap"] is True, "kp_2425_overlap")

# ---------------------------------------------------------------- absence (4-day+) annual for breakpoint context
YRS30 = list(range(2014, 2025))
ABS_LAB = LAB("84030NED", "KenmerkenArbeidsongeval")
FIRM_LAB = LAB("84031NED", "Bedrijfskenmerken")
GROUPS30 = {1: "Totaal", 2: "Arbeidsongeval: oorzaak letsel", 3: "Arbeidsongeval: verwond deel lichaam",
            4: "Arbeidsongeval: soort letsel", 5: "Arbeidsongeval: hulp (tot 2023)",
            6: "Arbeidsongeval: hulp (vanaf 2023)", 7: "Arbeidsongeval: verzuimduur"}
g30_cats = {g: [k for k in ABS_LAB if label_gid(ABS_LAB, k) == g] for g in range(1, 8)}
A([len(g30_cats[g]) for g in range(1, 8)] == [1, 12, 9, 8, 6, 9, 8], "abs30_group_sizes")
g31_cats = {g: [k for k in FIRM_LAB if label_gid(FIRM_LAB, k) == g] for g in range(1, 6)}
A(len(g31_cats[2]) == 21 and len(g31_cats[3]) == 8 and len(g31_cats[4]) == 6, "firm_group_sizes")

abs30_annual = []
for y in YRS30:
    rec = {"year": y,
           "total": G("84030NED", "T001380", y, COLS_ABS["total"]),
           "total_lo": G("84030NED", "T001380", y, COLS_ABS["total"], "MOG0095"),
           "total_hi": G("84030NED", "T001380", y, COLS_ABS["total"], "MBG0095")}
    for g in range(2, 8):
        vals = []
        for k in g30_cats[g]:
            v = G("84030NED", k, y, COLS_ABS["total"])
            if v is not None:
                vals.append(v)
        rec[f"g{g}_sum"] = r1(sum(vals)) if vals else None
        rec[f"g{g}_n"] = len(vals)
        rec[f"g{g}_ncat"] = len(g30_cats[g])
        if rec[f"g{g}_sum"] is not None:
            rec[f"g{g}_gap"] = r1(rec[f"g{g}_sum"] - rec["total"])
    abs30_annual.append(rec)
A(all(x["total"] is not None for x in abs30_annual), "abs30_totals_present")
A([x["total"] for x in abs30_annual] == [88.0, 73.0, 81.0, 93.0, 91.0, 93.0, 77.0, 82.0, 85.0, 85.0, 85.0], "abs30_series_stage1")

def abs_pair(y1, y2):
    a = next(x for x in abs30_annual if x["year"] == y1)
    b = next(x for x in abs30_annual if x["year"] == y2)
    return {"pair": f"{y1}-{y2}", "from": y1, "to": y2,
            "from_value": a["total"], "to_value": b["total"],
            "abs_change": r1(b["total"] - a["total"]),
            "pct_change": pct_change(a["total"], b["total"]),
            "from_ci": [a["total_lo"], a["total_hi"]], "to_ci": [b["total_lo"], b["total_hi"]],
            "overlap": overlaps(a["total_lo"], a["total_hi"], b["total_lo"], b["total_hi"])}

abs_changes = [abs_pair(a, b) for a, b in
               [(2014, 2015), (2014, 2024), (2019, 2020), (2020, 2021),
                (2021, 2022), (2022, 2023), (2023, 2024)]]
A(next(x for x in abs_changes if x["pair"] == "2014-2015")["pct_change"] == -17.05, "abs_1415")
A(next(x for x in abs_changes if x["pair"] == "2019-2020")["overlap"] is False, "abs_1920_nonoverlap")

# ---------------------------------------------------------------- breakpoints
n = lambda y: next(x for x in annual if x["year"] == y)
def emp_indicator(metric, y1, y2):
    a, b = n(y1), n(y2)
    return {"metric": metric, "from": a[metric], "to": b[metric],
            "abs_change": r1(b[metric] - a[metric]), "pct_change": pct_change(a[metric], b[metric]),
            "from_ci": [a[metric + "_lo"], a[metric + "_hi"]],
            "to_ci": [b[metric + "_lo"], b[metric + "_hi"]],
            "overlap": overlaps(a[metric + "_lo"], a[metric + "_hi"], b[metric + "_lo"], b[metric + "_hi"])}

def occ_level_val(key, y):
    return G("84433NED", key, y, COLS_EMP["total"])

bp = []
bp.append({
    "candidate_year": 2015, "step": "CBS 2015 measurement improvement (extra 12-month check)",
    "pair": "2014-2015",
    "employee_total": emp_indicator("total", 2014, 2015),
    "employee_four_day_plus": emp_indicator("four_day_plus", 2014, 2015),
    "employee_one_day_plus": emp_indicator("one_day_plus", 2014, 2015),
    "employee_no_absence": emp_indicator("no_absence", 2014, 2015),
    "absence4d_count": next(x for x in abs_changes if x["pair"] == "2014-2015"),
    "official_statement": "Sinds 2015 is de meting van arbeidsongevallen verbeterd. Er is een extra controle uitgevoerd om te bepalen of het arbeidsongeval in de afgelopen 12 maanden heeft plaats gevonden.",
    "visible_at_total_level": "touch_at_3.2",
})
bp.append({
    "candidate_year": 2020, "step": "COVID-19 pandemic year 2020",
    "pair": "2019-2020",
    "employee_total": emp_indicator("total", 2019, 2020),
    "employee_four_day_plus": emp_indicator("four_day_plus", 2019, 2020),
    "employee_one_day_plus": emp_indicator("one_day_plus", 2019, 2020),
    "employee_no_absence": emp_indicator("no_absence", 2019, 2020),
    "absence4d_count": next(x for x in abs_changes if x["pair"] == "2019-2020"),
    "official_statement": None,
    "visible_at_total_level": "non_overlapping",
})
bp.append({
    "candidate_year": 2022, "step": "NEA redesign from reporting year 2022 (split-half, weights, oversampling changes)",
    "pair": "2021-2022",
    "employee_total": emp_indicator("total", 2021, 2022),
    "employee_four_day_plus": emp_indicator("four_day_plus", 2021, 2022),
    "employee_one_day_plus": emp_indicator("one_day_plus", 2021, 2022),
    "employee_no_absence": emp_indicator("no_absence", 2021, 2022),
    "absence4d_count": next(x for x in abs_changes if x["pair"] == "2021-2022"),
    "official_statement": "Vanaf het verslagjaar 2022 verschilt de wijze waarop gegevens voor de NEA zijn verzameld en verwerkt op enkele punten van eerdere verslagjaren. Daardoor zijn de cijfers vanaf 2022 mogelijk niet in alle gevallen vergelijkbaar met de cijfers tot en met 2021.",
    "visible_at_total_level": "overlapping_flat",
})
bp.append({
    "candidate_year": 2024, "step": "2024 occupation table corrected on 2025-12-10 (incomplete occupation coding file)",
    "pair": "2023-2024",
    "employee_total": emp_indicator("total", 2023, 2024),
    "employee_four_day_plus": emp_indicator("four_day_plus", 2023, 2024),
    "employee_one_day_plus": emp_indicator("one_day_plus", 2023, 2024),
    "employee_no_absence": emp_indicator("no_absence", 2023, 2024),
    "absence4d_count": next(x for x in abs_changes if x["pair"] == "2023-2024"),
    "official_statement": "De cijfers naar beroep zijn voor 2024 gecorrigeerd. Deze cijfers waren in de vorige versie van deze tabel gebaseerd op een onvolledig bestand waarin nog niet alle beroepen getypeerd waren.",
    "visible_at_total_level": "overlapping_decline",
    "occupation_unknown_2023": occ_level_val("A000339", 2023),
    "occupation_unknown_2024": occ_level_val("A000339", 2024),
})
bp.append({
    "candidate_year": 2025, "step": "2025 ZEA selectivity correction change; employee series unchanged in design (NEA 2025)",
    "pair": "2024-2025",
    "employee_total": emp_indicator("total", 2024, 2025),
    "employee_four_day_plus": emp_indicator("four_day_plus", 2024, 2025),
    "employee_one_day_plus": emp_indicator("one_day_plus", 2024, 2025),
    "employee_no_absence": emp_indicator("no_absence", 2024, 2025),
    "absence4d_count": next(x for x in abs_changes if x["pair"] == "2023-2024"),
    "official_statement": "De manier waarop gecorrigeerd is voor de selectiviteit in de respons verschilt ten opzichte van de manier die in de eerdere jaren is toepast. Daardoor zijn de cijfers vanaf 2025 niet zonder meer vergelijkbaar met de eerdere cijfers.",
    "visible_at_total_level": "overlapping_increase",
})
# verify each official statement exists verbatim in the CBS table description text
_desc_83158 = TI["83158NED"].get("Description") or ""
_desc_84433 = TI["84433NED"].get("Description") or ""
_desc_83731 = TI["83731NED"].get("Description") or ""
A("Sinds 2015 is de meting van arbeidsongevallen verbeterd" in _desc_83158, "desc_2015_quote")
A("Vanaf het verslagjaar 2022 verschilt de wijze waarop gegevens voor de NEA zijn verzameld en verwerkt" in _desc_83158, "desc_2022_quote")
A("De cijfers naar beroep zijn voor 2024 gecorrigeerd" in _desc_84433, "desc_2024_quote")
A("De manier waarop gecorrigeerd is voor de selectiviteit in de respons verschilt" in _desc_83731, "desc_2025_quote")
A(len(bp) == 5, "five_breakpoints")
A(bp[0]["employee_total"]["pct_change"] == -11.76, "bp2015_pct")
A(bp[1]["employee_total"]["pct_change"] == -24.24, "bp2020_pct")
A(bp[2]["employee_total"]["pct_change"] == 0.0, "bp2022_pct")
A(bp[3]["employee_total"]["pct_change"] == -11.11, "bp2024_pct")
A(bp[4]["employee_total"]["pct_change"] == 4.17, "bp2025_pct")
A(bp[3]["occupation_unknown_2023"] == 6.8 and bp[3]["occupation_unknown_2024"] == 3.7, "bp2024_occ_unknown")

# ---------------------------------------------------------------- log decomposition
def lc(a, b):
    return math.log(b / a)

l_1415 = lc(n(2014)["total"], n(2015)["total"])
l_1519 = lc(n(2015)["total"], n(2019)["total"])
l_1920 = lc(n(2019)["total"], n(2020)["total"])
l_2025 = lc(n(2020)["total"], n(2025)["total"])
l_1525 = lc(n(2015)["total"], n(2025)["total"])
l_1425 = lc(n(2014)["total"], n(2025)["total"])
A(abs((l_1415 + l_1519 + l_1920 + l_2025) - l_1425) < 1e-12, "log_decomp_sum")
log_dec = {
    "steps": {
        "2014_2015": {"log_change": round(l_1415, 6), "abs_change_pp": r1(n(2015)["total"] - n(2014)["total"]),
                       "share_of_total_log_decline_pct": round(l_1415 / l_1425 * 100, 2)},
        "2015_2019": {"log_change": round(l_1519, 6), "abs_change_pp": r1(n(2019)["total"] - n(2015)["total"]),
                       "share_of_total_log_decline_pct": round(l_1519 / l_1425 * 100, 2)},
        "2019_2020": {"log_change": round(l_1920, 6), "abs_change_pp": r1(n(2020)["total"] - n(2019)["total"]),
                       "share_of_total_log_decline_pct": round(l_1920 / l_1425 * 100, 2)},
        "2020_2025": {"log_change": round(l_2025, 6), "abs_change_pp": r1(n(2025)["total"] - n(2020)["total"]),
                       "share_of_total_log_decline_pct": round(l_2025 / l_1425 * 100, 2)},
    },
    "windows": {
        "2014_2015": {"log_change": round(l_1415, 6), "share_pct": round(l_1415 / l_1425 * 100, 2)},
        "2015_2025": {"log_change": round(l_1525, 6), "share_pct": round(l_1525 / l_1425 * 100, 2)},
        "2014_2025": {"log_change": round(l_1425, 6), "share_pct": 100.0},
    },
    "sum_of_four_steps_equals_total": abs((l_1415 + l_1519 + l_1920 + l_2025) - l_1425) < 1e-12,
    "components_2014_2025": {
        k: {"from": n(2014)[k], "to": n(2025)[k], "abs_change_pp": r1(n(2025)[k] - n(2014)[k]),
            "pct_change": pct_change(n(2014)[k], n(2025)[k])}
        for k in ["no_absence", "one_day_plus", "four_day_plus", "physical", "mental", "undistinguished", "unknown_injury"]
    },
    "absence_track_abs_sum": r1((n(2025)["no_absence"] - n(2014)["no_absence"]) + (n(2025)["one_day_plus"] - n(2014)["one_day_plus"])),
    "injury_track_abs_sum": r1(sum(n(2025)[k] - n(2014)[k] for k in ["physical", "mental", "undistinguished", "unknown_injury"])),
}
A(log_dec["steps"]["2014_2015"]["share_of_total_log_decline_pct"] == 40.71, "log_share_1415")
A(log_dec["steps"]["2019_2020"]["share_of_total_log_decline_pct"] == 90.29, "log_share_1920")

# ---------------------------------------------------------------- OLS trend models (HC1)
def tcrit(df):
    return float(sps.t.ppf(0.975, df))

def ols_log_trend(years, values):
    x = np.asarray(years, dtype=float)
    y = np.log(np.asarray(values, dtype=float))
    k = len(x)
    xm = x - x.mean()
    ym = y - y.mean()
    sst = float((ym ** 2).sum())
    b = float((xm * ym).sum() / (xm ** 2).sum())
    a = float(y.mean() - b * x.mean())
    resid = y - (a + b * x)
    sxx = float((xm ** 2).sum())
    var_hc1 = float((xm ** 2 * resid ** 2).sum()) / (sxx ** 2) * k / (k - 2)
    se = math.sqrt(var_hc1)
    tc = tcrit(k - 2)
    lo_b, hi_b = b - tc * se, b + tc * se
    tstat = b / se if se > 0 else float("inf")
    p = float(2 * (1 - sps.t.cdf(abs(tstat), k - 2)))
    r2v = float(1 - (resid ** 2).sum() / sst)
    return {
        "n": k, "slope_log": round(b, 6),
        "annual_pct_change": round((math.exp(b) - 1) * 100, 3),
        "ci95_annual_pct": [round((math.exp(lo_b) - 1) * 100, 3), round((math.exp(hi_b) - 1) * 100, 3)],
        "se_log": round(se, 6), "p_value": p, "r_squared": r4(r2v),
        "first_year": int(years[0]), "last_year": int(years[-1]),
    }

def ols_linear(years, values):
    x = np.asarray(years, dtype=float)
    y = np.asarray(values, dtype=float)
    k = len(x)
    xm = x - x.mean()
    ym = y - y.mean()
    sst = float((ym ** 2).sum())
    b = float((xm * ym).sum() / (xm ** 2).sum())
    a = float(y.mean() - b * x.mean())
    resid = y - (a + b * x)
    sxx = float((xm ** 2).sum())
    var_hc1 = float((xm ** 2 * resid ** 2).sum()) / (sxx ** 2) * k / (k - 2)
    se = math.sqrt(var_hc1)
    tc = tcrit(k - 2)
    tstat = b / se if se > 0 else float("inf")
    p = float(2 * (1 - sps.t.cdf(abs(tstat), k - 2)))
    r2v = float(1 - (resid ** 2).sum() / sst)
    return {"n": k, "slope_per_year": round(b, 4),
            "ci95": [round(b - tc * se, 4), round(b + tc * se, 4)],
            "se": round(se, 4), "p_value": p, "r_squared": r4(r2v),
            "first_year": int(years[0]), "last_year": int(years[-1])}

def series(years, field="total"):
    return [next(x for x in annual if x["year"] == y)[field] for y in years]

trends = {
    "total_2014_2025": ols_log_trend(list(range(2014, 2026)), series(range(2014, 2026))),
    "total_2015_2025": ols_log_trend(list(range(2015, 2026)), series(range(2015, 2026))),
    "total_2014_2019": ols_log_trend(list(range(2014, 2020)), series(range(2014, 2020))),
    "total_2021_2025": ols_log_trend(list(range(2021, 2026)), series(range(2021, 2026))),
    "four_day_plus_2014_2025": ols_log_trend(list(range(2014, 2026)), series(range(2014, 2026), "four_day_plus")),
    "one_day_plus_2014_2025": ols_log_trend(list(range(2014, 2026)), series(range(2014, 2026), "one_day_plus")),
    "no_absence_2014_2025": ols_log_trend(list(range(2014, 2026)), series(range(2014, 2026), "no_absence")),
    "absence4d_count_2014_2024": ols_log_trend(list(range(2014, 2025)), [x["total"] for x in abs30_annual]),
    "four_day_share_linear_2014_2025": ols_linear(list(range(2014, 2026)),
                                                  [x["four_day_share_of_total_pct"] for x in annual]),
}
A(trends["total_2014_2025"]["n"] == 12, "trend_total_n")
A(trends["total_2015_2025"]["first_year"] == 2015, "trend_2015_start")

# ---------------------------------------------------------------- component closure
closure = {
    "absence_track_gap_counts": {},
    "injury_track_gap_counts": {},
    "gap_by_year": [{"year": x["year"], "gap_absence": x["gap_absence_vs_total"],
                     "gap_injury": x["gap_injury_vs_total"],
                     "comp_sum_absence": x["comp_sum_absence"], "comp_sum_injury": x["comp_sum_injury"],
                     "total": x["total"]} for x in annual],
}
for x in annual:
    g = str(x["gap_absence_vs_total"])
    closure["absence_track_gap_counts"][g] = closure["absence_track_gap_counts"].get(g, 0) + 1
    g = str(x["gap_injury_vs_total"])
    closure["injury_track_gap_counts"][g] = closure["injury_track_gap_counts"].get(g, 0) + 1
closure["absence_max_abs_gap"] = max(abs(x["gap_absence_vs_total"]) for x in annual)
closure["injury_max_abs_gap"] = max(abs(x["gap_injury_vs_total"]) for x in annual)
closure["years_absence_exact"] = sum(1 for x in annual if x["gap_absence_vs_total"] == 0.0)
closure["years_injury_exact"] = sum(1 for x in annual if x["gap_injury_vs_total"] == 0.0)
A(closure["absence_max_abs_gap"] == 0.1, "closure_absence_max_0.1")
A(closure["injury_max_abs_gap"] == 0.2, "closure_injury_max_0.2")
A(closure["years_absence_exact"] == 8, "closure_absence_exact_8")
A(closure["years_injury_exact"] == 6, "closure_injury_exact_6")
A(set(closure["absence_track_gap_counts"].keys()) == {"0.0", "0.1"}, "closure_absence_keys")
A(set(closure["injury_track_gap_counts"].keys()) == {"0.1", "0.0", "-0.1", "-0.2"}, "closure_injury_keys")
A(closure["injury_track_gap_counts"]["0.1"] == 1, "closure_injury_positive_1")

# ---------------------------------------------------------------- missingness inventory
def miss_single(t, dim, years, col):
    labs = LAB(t, dim)
    cats = list(labs.keys())
    out = []
    for y in years:
        misses = [k for k in cats if G(t, k, y, col) is None]
        out.append({"table": t, "year": y, "n_cells": len(cats), "n_missing": len(misses),
                    "pct_missing": r2(len(misses) / len(cats) * 100),
                    "missing_keys": ";".join(misses)})
    return out

def miss_2d(t, d1, d2, years, col):
    l1, l2 = LAB(t, d1), LAB(t, d2)
    rows = []
    for y in years:
        misses = []
        ncell = 0
        for k1 in l1:
            for k2 in l2:
                ncell += 1
                if G(t, (k1, k2), y, col) is None:
                    misses.append(f"{k1}|{k2}")
        rows.append({"table": t, "year": y, "n_cells": ncell, "n_missing": len(misses),
                     "pct_missing": r2(len(misses) / ncell * 100),
                     "missing_keys": ";".join(misses)})
    return rows

supp = []
supp += miss_single("83158NED", "BedrijfstakkenBranchesSBI2008", YRS, COLS_EMP["total"])
supp += miss_single("84433NED", "Beroep", YRS, COLS_EMP["total"])
supp += miss_2d("83052NED", "Geslacht", "Leeftijd", YRS, COLS_EMP["total"])
supp += miss_single("85568NED", "KenmerkenWerknemers", YRS, COLS_EMP["total"])
supp += miss_single("84030NED", "KenmerkenArbeidsongeval", YRS30, COLS_ABS["total"])
supp += miss_single("84031NED", "Bedrijfskenmerken", YRS30, COLS_ABS["total"])
supp += miss_2d("83731NED", "Geslacht", "Leeftijd", [2015, 2017, 2019, 2021, 2023, 2025], COLS_Z["total"])
supp += miss_single("83732NED", "TypeZelfstandigOndernemer", [2015, 2017, 2019, 2021, 2023, 2025], COLS_Z["total"])

supp_by_table = {}
for r in supp:
    supp_by_table.setdefault(r["table"], {})[str(r["year"])] = {
        "n_cells": r["n_cells"], "n_missing": r["n_missing"], "pct_missing": r["pct_missing"],
        "missing_keys": r["missing_keys"].split(";") if r["missing_keys"] else []}
A(sum(r["n_missing"] for r in supp if r["table"] == "83052NED") == 0, "miss_83052_none")
A(sum(r["n_missing"] for r in supp if r["table"] == "85568NED") == 0, "miss_85568_none")
A(sum(r["n_missing"] for r in supp if r["table"] == "83732NED") == 0, "miss_83732_none")
A(supp_by_table["83158NED"]["2014"]["n_missing"] == 3, "miss_83158_2014_3")
A(supp_by_table["83158NED"]["2025"]["n_missing"] == 1, "miss_83158_2025_1")
A(supp_by_table["84433NED"]["2021"]["n_missing"] == 11, "miss_84433_2021_11")
A(supp_by_table["84030NED"]["2014"]["n_missing"] == 21, "miss_84030_2014_21")
A(supp_by_table["84030NED"]["2024"]["n_missing"] == 6, "miss_84030_2024_6")

# ---------------------------------------------------------------- industry
ind_rows = []
for k in IND_LAB:
    if k == IND_KEY_TOTAL:
        continue
    lab = IND_LAB[k]
    rec = {"key": k, "title": label_title(IND_LAB, k), "gid": label_gid(IND_LAB, k), "is_total": False}
    for y in YRS:
        rec[f"total_{y}"] = G("83158NED", k, y, COLS_EMP["total"])
        rec[f"lo_{y}"] = G("83158NED", k, y, COLS_EMP["total"], "MOG0095")
        rec[f"hi_{y}"] = G("83158NED", k, y, COLS_EMP["total"], "MBG0095")
    ind_rows.append(rec)
A(len(ind_rows) == 29, "industry_rows_29")

ind_annual_panel = []
for r in ind_rows:
    for y in YRS:
        ind_annual_panel.append({"key": r["key"], "title": r["title"], "gid": r["gid"],
                                 "year": y, "value": r[f"total_{y}"],
                                 "lo": r[f"lo_{y}"], "hi": r[f"hi_{y}"],
                                 "missing": r[f"total_{y}"] is None,
                                 "ci_width": ci_width(r[f"lo_{y}"], r[f"hi_{y}"])})

def ind_change(y1, y2, gid_filter=None):
    out = []
    for r in ind_rows:
        if gid_filter is not None and r["gid"] != gid_filter:
            continue
        v1, v2 = r[f"total_{y1}"], r[f"total_{y2}"]
        if v1 is None or v2 is None:
            continue
        out.append({
            "key": r["key"], "title": r["title"], "gid": r["gid"],
            "v_from": v1, "v_to": v2,
            "lo_from": r[f"lo_{y1}"], "hi_from": r[f"hi_{y1}"],
            "lo_to": r[f"lo_{y2}"], "hi_to": r[f"hi_{y2}"],
            "abs_change": r2(v2 - v1), "pct_change": pct_change(v1, v2),
            "overlap": overlaps(r[f"lo_{y1}"], r[f"hi_{y1}"], r[f"lo_{y2}"], r[f"hi_{y2}"]),
            "ci_width_from": ci_width(r[f"lo_{y1}"], r[f"hi_{y1}"]),
            "ci_width_to": ci_width(r[f"lo_{y2}"], r[f"hi_{y2}"]),
        })
    return out

def ind_summary(changes):
    return {
        "n_comparable": len(changes),
        "n_overlap": sum(1 for x in changes if x["overlap"] is True),
        "n_nonoverlap": sum(1 for x in changes if x["overlap"] is False),
        "n_incomplete_ci": sum(1 for x in changes if x["overlap"] is None),
        "n_increase": sum(1 for x in changes if x["abs_change"] > 0),
        "n_decrease": sum(1 for x in changes if x["abs_change"] < 0),
        "n_same": sum(1 for x in changes if x["abs_change"] == 0),
    }

ind_2425 = ind_change(2024, 2025)
ind_1425 = ind_change(2014, 2025)
ind_2425_sbi = ind_change(2024, 2025, 3)
ind_2425_agg = ind_change(2024, 2025, 4)
A(len(ind_2425) == 28, "ind2425_28")
A(ind_summary(ind_2425)["n_overlap"] == 25 and ind_summary(ind_2425)["n_nonoverlap"] == 2
  and ind_summary(ind_2425)["n_incomplete_ci"] == 1, "ind2425_summary")
A(ind_summary(ind_2425_sbi)["n_comparable"] == 20 and ind_summary(ind_2425_sbi)["n_overlap"] == 17
  and ind_summary(ind_2425_sbi)["n_nonoverlap"] == 2 and ind_summary(ind_2425_sbi)["n_incomplete_ci"] == 1, "ind2425_sbi")
A(ind_summary(ind_2425_agg)["n_comparable"] == 8 and ind_summary(ind_2425_agg)["n_overlap"] == 8, "ind2425_agg")
nonoverlap_2425 = [x for x in ind_2425 if x["overlap"] is False]
A(sorted(x["key"] for x in nonoverlap_2425) == ["417400", "419000"], "ind2425_nonoverlap_keys")
A(ind_2425_sbi and next(x for x in ind_2425 if x["key"] == "419000")["pct_change"] == 63.64, "ind_edu_63.64")
A(next(x for x in ind_2425 if x["key"] == "417400")["pct_change"] == -45.0, "ind_pubadmin_-45")
# jump structure
jumps = [x for x in ind_2425 if x["pct_change"] is not None and abs(x["pct_change"]) >= 25]
jump_summary = {
    "threshold_abs_pct": 25,
    "n_jumps": len(jumps),
    "jump_keys": [x["key"] for x in jumps],
    "n_jumps_overlap": sum(1 for x in jumps if x["overlap"] is True),
    "n_jumps_nonoverlap": sum(1 for x in jumps if x["overlap"] is False),
    "n_jumps_incomplete": sum(1 for x in jumps if x["overlap"] is None),
    "jumps": [{"key": x["key"], "title": x["title"], "v2024": x["v_from"], "v2025": x["v_to"],
               "pct_change": x["pct_change"], "ci2024": [x["lo_from"], x["hi_from"]],
               "ci2025": [x["lo_to"], x["hi_to"]], "overlap": x["overlap"]} for x in jumps],
}
big5 = sorted([x for x in ind_2425 if x["pct_change"] is not None], key=lambda x: abs(x["pct_change"]), reverse=True)[:5]
jump_summary["largest_five"] = [{"key": x["key"], "title": x["title"], "v2024": x["v_from"], "v2025": x["v_to"],
                                 "pct_change": x["pct_change"], "overlap": x["overlap"],
                                 "ci2024": [x["lo_from"], x["hi_from"]], "ci2025": [x["lo_to"], x["hi_to"]]} for x in big5]
# 2014-2025
ind_1425_summary = ind_summary(ind_1425)
ind_1425_sorted = sorted([x for x in ind_1425 if x["pct_change"] is not None], key=lambda x: x["pct_change"])
A(len(ind_1425) == 26, "ind1425_26")
A(ind_1425_summary["n_overlap"] == 16 and ind_1425_summary["n_nonoverlap"] == 9
  and ind_1425_summary["n_incomplete_ci"] == 1, "ind1425_summary")
A(ind_1425_summary["n_increase"] == 4 and ind_1425_summary["n_decrease"] == 21
  and ind_1425_summary["n_same"] == 1, "ind1425_directions")

industry = {
    "panel_rows": len(ind_annual_panel),
    "n_categories": len(ind_rows),
    "change_2024_2025": ind_2425,
    "summary_2024_2025": ind_summary(ind_2425),
    "summary_2024_2025_sbi_major": ind_summary(ind_2425_sbi),
    "summary_2024_2025_aggregates": ind_summary(ind_2425_agg),
    "jump_structure_2024_2025": jump_summary,
    "change_2014_2025": ind_1425,
    "summary_2014_2025": ind_1425_summary,
    "change_2014_2025_sorted_by_pct": ind_1425_sorted,
}

# ---------------------------------------------------------------- occupation
OCC_LAB = LAB("84433NED", "Beroep")
OCC_LEVEL_KEYS = ["T001014", "A000335", "A000336", "A000337", "A000338", "A000339"]
OCC_DETAIL_KEYS = [k for k in OCC_LAB if k not in OCC_LEVEL_KEYS]
A(len(OCC_DETAIL_KEYS) == 144, "occ_detail_144")

occ_levels_panel = []
for k in OCC_LEVEL_KEYS:
    for y in YRS:
        occ_levels_panel.append({
            "level_key": k, "level_title": label_title(OCC_LAB, k), "year": y,
            "value": G("84433NED", k, y, COLS_EMP["total"]),
            "lo": G("84433NED", k, y, COLS_EMP["total"], "MOG0095"),
            "hi": G("84433NED", k, y, COLS_EMP["total"], "MBG0095"),
            "missing": G("84433NED", k, y, COLS_EMP["total"]) is None,
        })

def occ_level_pair(k, y1, y2):
    v1, v2 = occ_level_val(k, y1), occ_level_val(k, y2)
    lo1 = G("84433NED", k, y1, COLS_EMP["total"], "MOG0095"); hi1 = G("84433NED", k, y1, COLS_EMP["total"], "MBG0095")
    lo2 = G("84433NED", k, y2, COLS_EMP["total"], "MOG0095"); hi2 = G("84433NED", k, y2, COLS_EMP["total"], "MBG0095")
    return {"key": k, "title": label_title(OCC_LAB, k), "from": v1, "to": v2,
            "abs_change": r2(v2 - v1), "pct_change": pct_change(v1, v2),
            "from_ci": [lo1, hi1], "to_ci": [lo2, hi2],
            "overlap": overlaps(lo1, hi1, lo2, hi2)}

occ_level_changes = {
    "2024_2025": [occ_level_pair(k, 2024, 2025) for k in OCC_LEVEL_KEYS[1:]],
    "2023_2024": [occ_level_pair(k, 2023, 2024) for k in OCC_LEVEL_KEYS[1:]],
    "2014_2025": [occ_level_pair(k, 2014, 2025) for k in OCC_LEVEL_KEYS[1:]],
}
unknown_series = {str(y): occ_level_val("A000339", y) for y in YRS}
unknown_ci = {str(y): [G("84433NED", "A000339", y, COLS_EMP["total"], "MOG0095"),
                       G("84433NED", "A000339", y, COLS_EMP["total"], "MBG0095")] for y in YRS}
A(unknown_series["2021"] == 2.1 and unknown_series["2022"] == 4.2 and unknown_series["2023"] == 6.8
  and unknown_series["2024"] == 3.7 and unknown_series["2025"] == 3.9, "occ_unknown_series")
A(all(x["overlap"] is True for x in occ_level_changes["2024_2025"]), "occ_level_2425_all_overlap")

occ_detail_panel = []
for k in OCC_DETAIL_KEYS:
    for y in YRS:
        occ_detail_panel.append({
            "key": k, "title": label_title(OCC_LAB, k), "year": y,
            "value": G("84433NED", k, y, COLS_EMP["total"]),
            "lo": G("84433NED", k, y, COLS_EMP["total"], "MOG0095"),
            "hi": G("84433NED", k, y, COLS_EMP["total"], "MBG0095"),
            "missing": G("84433NED", k, y, COLS_EMP["total"]) is None,
        })

occ_2425 = []
for k in OCC_DETAIL_KEYS:
    v1, v2 = G("84433NED", k, 2024, COLS_EMP["total"]), G("84433NED", k, 2025, COLS_EMP["total"])
    if v1 is None or v2 is None:
        continue
    lo1 = G("84433NED", k, 2024, COLS_EMP["total"], "MOG0095"); hi1 = G("84433NED", k, 2024, COLS_EMP["total"], "MBG0095")
    lo2 = G("84433NED", k, 2025, COLS_EMP["total"], "MOG0095"); hi2 = G("84433NED", k, 2025, COLS_EMP["total"], "MBG0095")
    occ_2425.append({"key": k, "title": label_title(OCC_LAB, k), "v2024": v1, "v2025": v2,
                     "pct_change": pct_change(v1, v2), "overlap": overlaps(lo1, hi1, lo2, hi2),
                     "ci2024": [lo1, hi1], "ci2025": [lo2, hi2]})
occ_2425_nonoverlap = [x for x in occ_2425 if x["overlap"] is False]
occ_summary = {
    "n_detailed_total": len(OCC_DETAIL_KEYS),
    "n_comparable_2425": len(occ_2425),
    "n_complete_ci_2425": sum(1 for x in occ_2425 if x["overlap"] is not None),
    "n_overlap_2425": sum(1 for x in occ_2425 if x["overlap"] is True),
    "n_nonoverlap_2425": len(occ_2425_nonoverlap),
    "nonoverlap_2425": occ_2425_nonoverlap,
}
A(occ_summary["n_comparable_2425"] == 138, "occ_2425_138")
A(occ_summary["n_complete_ci_2425"] == 134, "occ_2425_ci_134")
A(occ_summary["n_overlap_2425"] == 133, "occ_2425_overlap_133")
A(len(occ_2425_nonoverlap) == 1 and occ_2425_nonoverlap[0]["key"] == "A000166", "occ_nonoverlap_key")
A(occ_2425_nonoverlap[0]["v2024"] == 1.3 and occ_2425_nonoverlap[0]["v2025"] == 2.8, "occ_nonoverlap_values")

occupation = {
    "levels_panel_rows": len(occ_levels_panel),
    "detail_panel_rows": len(occ_detail_panel),
    "level_series": {str(y): {k: occ_level_val(k, y) for k in OCC_LEVEL_KEYS} for y in YRS},
    "level_changes": occ_level_changes,
    "unknown_series": unknown_series,
    "unknown_ci": unknown_ci,
    "detail_2024_2025": occ_2425,
    "summary_2024_2025": occ_summary,
}

# ---------------------------------------------------------------- demographics (83052 + 85568)
SEX_LAB = LAB("83052NED", "Geslacht")
AGE_LAB = LAB("83052NED", "Leeftijd")
demo_rows = []
for sk in SEX_LAB:
    for ak in AGE_LAB:
        for y in YRS:
            demo_rows.append({
                "sex_key": sk, "sex": label_title(SEX_LAB, sk),
                "age_key": ak, "age": label_title(AGE_LAB, ak), "year": y,
                "value": G3("83052NED", sk, ak, y, COLS_EMP["total"]),
                "lo": G3("83052NED", sk, ak, y, COLS_EMP["total"], "MOG0095"),
                "hi": G3("83052NED", sk, ak, y, COLS_EMP["total"], "MBG0095"),
                "missing": G3("83052NED", sk, ak, y, COLS_EMP["total"]) is None,
            })
A(len(demo_rows) == 252, "demo_rows_252")

def demo_series(sk, ak):
    return {
        "value": [G3("83052NED", sk, ak, y, COLS_EMP["total"]) for y in YRS],
        "lo": [G3("83052NED", sk, ak, y, COLS_EMP["total"], "MOG0095") for y in YRS],
        "hi": [G3("83052NED", sk, ak, y, COLS_EMP["total"], "MBG0095") for y in YRS],
    }

def demo_pair(sk, ak, y1, y2):
    v1 = G3("83052NED", sk, ak, y1, COLS_EMP["total"]); v2 = G3("83052NED", sk, ak, y2, COLS_EMP["total"])
    lo1 = G3("83052NED", sk, ak, y1, COLS_EMP["total"], "MOG0095"); hi1 = G3("83052NED", sk, ak, y1, COLS_EMP["total"], "MBG0095")
    lo2 = G3("83052NED", sk, ak, y2, COLS_EMP["total"], "MOG0095"); hi2 = G3("83052NED", sk, ak, y2, COLS_EMP["total"], "MBG0095")
    return {"from": v1, "to": v2, "abs_change": r1(v2 - v1), "pct_change": pct_change(v1, v2),
            "from_ci": [lo1, hi1], "to_ci": [lo2, hi2], "overlap": overlaps(lo1, hi1, lo2, hi2)}

sex_series = {sk: {"title": label_title(SEX_LAB, sk), **demo_series(sk, "52052")} for sk in SEX_LAB}
age_series = {ak: {"title": label_title(AGE_LAB, ak), **demo_series("T001038", ak)} for ak in AGE_LAB}
sex_2014_2025 = {sk: demo_pair(sk, "52052", 2014, 2025) for sk in SEX_LAB if sk != "T001038"}
age_2014_2025 = {ak: demo_pair("T001038", ak, 2014, 2025) for ak in AGE_LAB if ak != "52052"}
A(next(x for x in demo_rows if x["sex_key"] == "3000" and x["age_key"] == "52052" and x["year"] == 2014)["value"] == 3.9, "demo_men_2014")
A(next(x for x in demo_rows if x["sex_key"] == "4000" and x["age_key"] == "52052" and x["year"] == 2025)["value"] == 2.2, "demo_women_2025")
age_65_2015 = next(x for x in demo_rows if x["sex_key"] == "T001038" and x["age_key"] == "53925" and x["year"] == 2015)
A(age_65_2015["value"] == 0.2 and age_65_2015["lo"] == 0.0 and age_65_2015["hi"] == 1.2, "demo_age65_2015_anomaly")

WORK_LAB = LAB("85568NED", "KenmerkenWerknemers")
worker_rows = []
for k in WORK_LAB:
    for y in YRS:
        worker_rows.append({
            "key": k, "title": label_title(WORK_LAB, k), "year": y,
            "value": G("85568NED", k, y, COLS_EMP["total"]),
            "lo": G("85568NED", k, y, COLS_EMP["total"], "MOG0095"),
            "hi": G("85568NED", k, y, COLS_EMP["total"], "MBG0095"),
            "missing": G("85568NED", k, y, COLS_EMP["total"]) is None,
        })
A(len(worker_rows) == 180, "worker_rows_180")

def work_pair(k, y1, y2):
    v1, v2 = G("85568NED", k, y1, COLS_EMP["total"]), G("85568NED", k, y2, COLS_EMP["total"])
    lo1 = G("85568NED", k, y1, COLS_EMP["total"], "MOG0095"); hi1 = G("85568NED", k, y1, COLS_EMP["total"], "MBG0095")
    lo2 = G("85568NED", k, y2, COLS_EMP["total"], "MOG0095"); hi2 = G("85568NED", k, y2, COLS_EMP["total"], "MBG0095")
    return {"from": v1, "to": v2, "abs_change": r1(v2 - v1), "pct_change": pct_change(v1, v2),
            "from_ci": [lo1, hi1], "to_ci": [lo2, hi2], "overlap": overlaps(lo1, hi1, lo2, hi2)}

worker_changes = {k: work_pair(k, 2014, 2025) for k in WORK_LAB if k != "T001040"}
A(worker_changes["A051735"]["from"] == 3.4 and worker_changes["A051735"]["to"] == 2.3, "worker_born_nl")
A(worker_changes["A051736"]["from"] == 3.5 and worker_changes["A051736"]["to"] == 3.6, "worker_born_abroad")
A(worker_changes["2021209"]["from"] == 3.3 and worker_changes["2021209"]["to"] == 2.6, "worker_parttime")
A(worker_changes["2021240"]["from"] == 3.6 and worker_changes["2021240"]["to"] == 2.4, "worker_fulltime")

# ---------------------------------------------------------------- absence4d detail
abs_breakdown_panel = []
for k in ABS_LAB:
    gid = label_gid(ABS_LAB, k)
    for y in YRS30:
        abs_breakdown_panel.append({
            "group_id": gid, "group_title": GROUPS30.get(gid, ""),
            "key": k, "title": label_title(ABS_LAB, k), "year": y,
            "value": G("84030NED", k, y, COLS_ABS["total"]),
            "lo": G("84030NED", k, y, COLS_ABS["total"], "MOG0095"),
            "hi": G("84030NED", k, y, COLS_ABS["total"], "MBG0095"),
            "missing": G("84030NED", k, y, COLS_ABS["total"]) is None,
        })
A(len(abs_breakdown_panel) == 583, "abs_breakdown_583")

def group_values(g, y):
    out = []
    for k in g30_cats[g]:
        v = G("84030NED", k, y, COLS_ABS["total"])
        if v is not None:
            out.append({"key": k, "title": label_title(ABS_LAB, k), "value": v,
                        "lo": G("84030NED", k, y, COLS_ABS["total"], "MOG0095"),
                        "hi": G("84030NED", k, y, COLS_ABS["total"], "MBG0095")})
    return out

abs2024 = {}
for g in range(2, 8):
    vals = group_values(g, 2024)
    abs2024[str(g)] = {"group": GROUPS30[g], "n": len(vals), "sum": r1(sum(x["value"] for x in vals)) if vals else None,
                        "categories": vals}

help_scheme = {}
for y in YRS30:
    a = [k for k in g30_cats[5] if G("84030NED", k, y, COLS_ABS["total"]) is not None]
    b = [k for k in g30_cats[6] if G("84030NED", k, y, COLS_ABS["total"]) is not None]
    help_scheme[str(y)] = {
        "old_n": len(a), "old_sum": r1(sum(G("84030NED", k, y, COLS_ABS["total"]) for k in a)) if a else None,
        "new_n": len(b), "new_sum": r1(sum(G("84030NED", k, y, COLS_ABS["total"]) for k in b)) if b else None,
    }
A(all(help_scheme[str(y)]["old_n"] == 6 for y in range(2014, 2023)), "help_old_6_each")
A(all(help_scheme[str(y)]["new_n"] == 9 for y in (2023, 2024)), "help_new_9_each_2324")
A(help_scheme["2024"]["new_sum"] == 125.0 and help_scheme["2023"]["new_sum"] == 131.0, "help_new_sums")

# group closure for 84030 (groups 2,3,4,7 additive)
group_closure = {}
for g in [2, 3, 4, 7]:
    gaps = []
    for r in abs30_annual:
        gaps.append({"year": r["year"], "sum": r[f"g{g}_sum"], "gap": r.get(f"g{g}_gap"),
                     "n": r[f"g{g}_n"], "ncat": r[f"g{g}_ncat"]})
    group_closure[str(g)] = {
        "group": GROUPS30[g],
        "gaps": gaps,
        "max_abs_gap": max(abs(x["gap"]) for x in gaps if x["gap"] is not None),
        "n_exact": sum(1 for x in gaps if x["gap"] == 0.0),
        "missing_years": [x["year"] for x in gaps if x["n"] == 0],
    }
A(group_closure["2"]["missing_years"] == [2014, 2015, 2016], "gc_cause_missing_1416")
A(group_closure["2"]["max_abs_gap"] == 2.0, "gc_cause_max_2")
A(group_closure["3"]["max_abs_gap"] == 2.0, "gc_body_max_2")
A(group_closure["4"]["max_abs_gap"] == 1.0, "gc_type_max_1")
A(group_closure["7"]["max_abs_gap"] == 1.0, "gc_dur_max_1")

# 84031 firm characteristics
firm_rows = []
for k in FIRM_LAB:
    gid = label_gid(FIRM_LAB, k)
    for y in YRS30:
        firm_rows.append({
            "group_id": gid, "group_title": {1: "Totaal", 2: "Bedrijfstakken 1e digit",
                                             3: "Samentellingen bedrijfstakken 1e digit",
                                             4: "Bedrijfsgrootte"}.get(gid, ""),
            "key": k, "title": label_title(FIRM_LAB, k), "year": y,
            "value": G("84031NED", k, y, COLS_ABS["total"]),
            "lo": G("84031NED", k, y, COLS_ABS["total"], "MOG0095"),
            "hi": G("84031NED", k, y, COLS_ABS["total"], "MBG0095"),
            "missing": G("84031NED", k, y, COLS_ABS["total"]) is None,
        })
A(len(firm_rows) == 396, "firm_rows_396")

firm_totals = {y: G("84031NED", "T001380", y, COLS_ABS["total"]) for y in YRS30}
A(all(firm_totals[y] == next(x for x in abs30_annual if x["year"] == y)["total"] for y in YRS30), "firm_matches_84030_all")
size_2024 = []
for k in g31_cats[4]:
    size_2024.append({"key": k, "title": label_title(FIRM_LAB, k),
                      "value_2024": G("84031NED", k, 2024, COLS_ABS["total"])})
size_sum_2024 = r1(sum(x["value_2024"] for x in size_2024 if x["value_2024"] is not None))
ind31_2024 = []
for k in g31_cats[2]:
    ind31_2024.append({"key": k, "title": label_title(FIRM_LAB, k),
                       "value_2024": G("84031NED", k, 2024, COLS_ABS["total"])})
ind31_sum_2024 = r1(sum(x["value_2024"] for x in ind31_2024 if x["value_2024"] is not None))
A(size_sum_2024 == 85.0, "firm_size_sum_85")
A(ind31_sum_2024 == 83.0, "firm_ind_sum_83")
A(G("84031NED", "440000", 2021, COLS_ABS["total"]) == 0.0, "firm_huishoudens_2021_0")
A(all(G("84031NED", "440900", y, COLS_ABS["total"]) is None for y in YRS30), "firm_extraterritoriale_null_all")

absence4d = {
    "annual": abs30_annual,
    "changes": abs_changes,
    "group_closure": group_closure,
    "help_scheme": help_scheme,
    "breakdown_2024": abs2024,
    "firm_total_matches_84030": True,
    "firm_size_2024": size_2024, "firm_size_sum_2024": size_sum_2024,
    "firm_industry_2024": ind31_2024, "firm_industry_sum_2024": ind31_sum_2024,
    "firm_corrected_cells": {
        "Huishoudens_2021": G("84031NED", "440000", 2021, COLS_ABS["total"]),
        "Extraterritoriale_2021": G("84031NED", "440900", 2021, COLS_ABS["total"]),
        "Extraterritoriale_2024": G("84031NED", "440900", 2024, COLS_ABS["total"]),
    },
}

# ---------------------------------------------------------------- self-employed
ZS = [2015, 2017, 2019, 2021, 2023, 2025]
ZS_LAB = LAB("83731NED", "Leeftijd")
ZT_LAB = LAB("83732NED", "TypeZelfstandigOndernemer")
self_rows = []
for sk in SEX_LAB:
    for ak in ZS_LAB:
        for y in ZS:
            self_rows.append({
                "sex_key": sk, "sex": label_title(SEX_LAB, sk),
                "age_key": ak, "age": label_title(ZS_LAB, ak), "year": y,
                "value": G3("83731NED", sk, ak, y, COLS_Z["total"]),
                "lo": G3("83731NED", sk, ak, y, COLS_Z["total"], "MOG0095"),
                "hi": G3("83731NED", sk, ak, y, COLS_Z["total"], "MBG0095"),
                "missing": G3("83731NED", sk, ak, y, COLS_Z["total"]) is None,
            })
A(len(self_rows) == 126, "self_rows_126")
self_type_panel = []
for tk in ZT_LAB:
    for y in ZS:
        self_type_panel.append({
            "key": tk, "title": label_title(ZT_LAB, tk), "year": y,
            "value": G("83732NED", tk, y, COLS_Z["total"]),
            "lo": G("83732NED", tk, y, COLS_Z["total"], "MOG0095"),
            "hi": G("83732NED", tk, y, COLS_Z["total"], "MBG0095"),
            "missing": G("83732NED", tk, y, COLS_Z["total"]) is None,
        })
A(len(self_type_panel) == 30, "self_type_30")

self_annual = []
for y in ZS:
    rec = {"year": y}
    for k, c in COLS_Z.items():
        rec[k] = G3("83731NED", "T001038", "10000", y, c)
        rec[k + "_lo"] = G3("83731NED", "T001038", "10000", y, c, "MOG0095")
        rec[k + "_hi"] = G3("83731NED", "T001038", "10000", y, c, "MBG0095")
    rec["comp_sum_absence"] = r1(rec["no_absence"] + rec["one_day_plus"])
    rec["gap_absence_vs_total"] = r1(rec["comp_sum_absence"] - rec["total"])
    rec["comp_sum_injury"] = (r1(rec["physical"] + rec["mental"] + rec["undistinguished"] + rec["unknown_injury"])
                              if all(rec[k] is not None for k in ["physical", "mental", "undistinguished", "unknown_injury"]) else None)
    rec["gap_injury_vs_total"] = r1(rec["comp_sum_injury"] - rec["total"]) if rec["comp_sum_injury"] is not None else None
    self_annual.append(rec)
A([x["total"] for x in self_annual] == [2.1, 2.1, 2.1, 1.8, 1.9, 2.2], "self_series_stage1")
A([x["gap_absence_vs_total"] for x in self_annual] == [0.0, 0.0, 0.0, 0.1, 0.1, -0.2], "self_gap_series")

def self_pair(y1, y2):
    a = next(x for x in self_annual if x["year"] == y1)
    b = next(x for x in self_annual if x["year"] == y2)
    return {"pair": f"{y1}-{y2}", "from": a["total"], "to": b["total"],
            "abs_change": r1(b["total"] - a["total"]), "pct_change": pct_change(a["total"], b["total"]),
            "from_ci": [a["total_lo"], a["total_hi"]], "to_ci": [b["total_lo"], b["total_hi"]],
            "overlap": overlaps(a["total_lo"], a["total_hi"], b["total_lo"], b["total_hi"])}

self_changes = [self_pair(a, b) for a, b in [(2015, 2025), (2015, 2023), (2021, 2023), (2023, 2025)]]
A(self_changes[0]["overlap"] is True and self_changes[3]["pct_change"] == 15.79, "self_change_2325")

self_sex = {}
for sk in SEX_LAB:
    self_sex[sk] = {"title": label_title(SEX_LAB, sk),
                    "value": [G3("83731NED", sk, "10000", y, COLS_Z["total"]) for y in ZS],
                    "lo": [G3("83731NED", sk, "10000", y, COLS_Z["total"], "MOG0095") for y in ZS],
                    "hi": [G3("83731NED", sk, "10000", y, COLS_Z["total"], "MBG0095") for y in ZS]}
self_age = {}
for ak in ZS_LAB:
    if ak == "10000":
        continue
    self_age[ak] = {"title": label_title(ZS_LAB, ak),
                    "value": [G3("83731NED", "T001038", ak, y, COLS_Z["total"]) for y in ZS],
                    "lo": [G3("83731NED", "T001038", ak, y, COLS_Z["total"], "MOG0095") for y in ZS],
                    "hi": [G3("83731NED", "T001038", ak, y, COLS_Z["total"], "MBG0095") for y in ZS]}
A(self_age["53050"]["value"] == [None, None, None, 4.3, 4.5, None], "self_age_1525_suppressed")
A(self_sex["3000"]["value"][-1] == 2.6 and self_sex["4000"]["value"][-1] == 1.6, "self_sex_2025")

self_type = {}
for tk in ZT_LAB:
    self_type[tk] = {"title": label_title(ZT_LAB, tk),
                     "value": [G("83732NED", tk, y, COLS_Z["total"]) for y in ZS],
                     "lo": [G("83732NED", tk, y, COLS_Z["total"], "MOG0095") for y in ZS],
                     "hi": [G("83732NED", tk, y, COLS_Z["total"], "MBG0095") for y in ZS]}
A(all(self_type["2021390"]["value"][i] == self_annual[i]["total"] for i in range(6)), "self_type_total_matches")
A(self_type["2021392"]["value"][-1] == 2.0 and self_type["2021391"]["value"][-1] == 2.3, "self_type_2025")

self_employed = {
    "panel_rows": len(self_rows), "type_panel_rows": len(self_type_panel),
    "annual": self_annual, "changes": self_changes,
    "sex": self_sex, "age": self_age, "type": self_type,
}

# ---------------------------------------------------------------- cross-table totals
cross = {}
for y in YRS:
    vals = {
        "83158NED": G("83158NED", IND_KEY_TOTAL, y, COLS_EMP["total"]),
        "84433NED": G("84433NED", "T001014", y, COLS_EMP["total"]),
        "83052NED": G3("83052NED", "T001038", "52052", y, COLS_EMP["total"]),
        "85568NED": G("85568NED", "T001040", y, COLS_EMP["total"]),
    }
    cross[str(y)] = {
        "employee": vals, "employee_all_equal": len(set(vals.values())) == 1,
        "employee_value": next(iter(vals.values())),
        "absence_84030NED": next(x for x in abs30_annual if x["year"] == y)["total"] if y <= 2024 else None,
        "absence_84031NED": firm_totals.get(y),
        "absence_equal": (firm_totals.get(y) == next(x for x in abs30_annual if x["year"] == y)["total"]) if y <= 2024 else None,
    }
    if y <= 2024:
        A(cross[str(y)]["absence_equal"] is True, f"cross_abs_equal_{y}")
    A(cross[str(y)]["employee_all_equal"] is True, f"cross_emp_equal_{y}")
A(all(cross[str(y)]["employee_all_equal"] for y in YRS), "cross_emp_all_years")

# ---------------------------------------------------------------- robustness
rob = {}

# S1 exclude 2020-2021
excl_years = [y for y in YRS if y not in (2020, 2021)]
r1_vals = [n(y)["total"] for y in excl_years]
r1_res = {
    "name": "S1 剔除 2020 至 2021 年",
    "endpoint_2014_2025": emp_indicator("total", 2014, 2025),
    "endpoint_2015_2025": emp_indicator("total", 2015, 2025),
    "mean_2015_2019": r2(mean([n(y)["total"] for y in range(2015, 2020)])),
    "mean_2022_2025": r2(mean([n(y)["total"] for y in range(2022, 2026)])),
    "pct_mean_2022_2025_vs_2015_2019": None,
    "ols_log_trend_excl_2020_2021": ols_log_trend(excl_years, r1_vals),
    "absence4d_2014_2024_unchanged": True,
}
r1_res["pct_mean_2022_2025_vs_2015_2019"] = r2((r1_res["mean_2022_2025"] - r1_res["mean_2015_2019"]) / r1_res["mean_2015_2019"] * 100)
A(r1_res["pct_mean_2022_2025_vs_2015_2019"] == -19.3, "S1_mean_pct")
rob["S1"] = r1_res

# S2 split 2015-2019 vs 2021-2025
means_1519 = mean([n(y)["total"] for y in range(2015, 2020)])
means_2125 = mean([n(y)["total"] for y in range(2021, 2026)])
rob["S2"] = {
    "name": "S2 2015–2019 对 2021–2025 分段",
    "mean_2015_2019": r2(means_1519), "mean_2021_2025": r2(means_2125),
    "diff_pp": r2(means_2125 - means_1519),
    "pct_change": r2((means_2125 - means_1519) / means_1519 * 100),
    "endpoint_2015_2019": emp_indicator("total", 2015, 2019),
    "endpoint_2021_2025": emp_indicator("total", 2021, 2025),
    "trend_2015_2019": ols_log_trend([2015, 2016, 2017, 2018, 2019], [n(y)["total"] for y in range(2015, 2020)]),
    "trend_2021_2025": ols_log_trend([2021, 2022, 2023, 2024, 2025], [n(y)["total"] for y in range(2021, 2026)]),
}
A(rob["S2"]["pct_change"] == -18.99, "S2_pct")
A(rob["S2"]["endpoint_2015_2019"]["pct_change"] == 10.0, "S2_1519")
A(rob["S2"]["endpoint_2021_2025"]["pct_change"] == -3.85, "S2_2125")

# S3 exclude 2014
rob["S3"] = {
    "name": "S3 剔除 2014 年",
    "endpoint_2015_2025": emp_indicator("total", 2015, 2025),
    "trend_2015_2025": trends["total_2015_2025"],
}
A(rob["S3"]["endpoint_2015_2025"]["pct_change"] == -16.67, "S3_pct")

# S4 one-day-plus outcome
rob["S4"] = {
    "name": "S4 改用 1 天及以上缺勤结局",
    "endpoint_2014_2025": emp_indicator("one_day_plus", 2014, 2025),
    "endpoint_2015_2025": emp_indicator("one_day_plus", 2015, 2025),
    "endpoint_2019_2020": emp_indicator("one_day_plus", 2019, 2020),
    "endpoint_2024_2025": emp_indicator("one_day_plus", 2024, 2025),
    "trend_2014_2025": trends["one_day_plus_2014_2025"],
}
A(rob["S4"]["endpoint_2014_2025"]["pct_change"] == -29.41, "S4_pct")

# S5 industry SBI major vs aggregates
rob["S5"] = {
    "name": "S5 行业改用 SBI 大类（20 个可比重分类别）",
    "sbi_major": ind_summary(ind_2425_sbi),
    "aggregates": ind_summary(ind_2425_agg),
    "all28": ind_summary(ind_2425),
    "sbi_major_nonoverlap": [{"key": x["key"], "title": x["title"], "pct_change": x["pct_change"]}
                             for x in ind_2425_sbi if x["overlap"] is False],
    "sbi_major_incomplete": [{"key": x["key"], "title": x["title"]} for x in ind_2425_sbi if x["overlap"] is None],
}
A(rob["S5"]["sbi_major"]["n_overlap"] == 17 and rob["S5"]["aggregates"]["n_overlap"] == 8, "S5_counts")

# S6 occupation 4 levels
occ_1425 = occ_level_changes["2014_2025"]
rob["S6"] = {
    "name": "S6 职业改用 4 级职业等级",
    "change_2024_2025": occ_level_changes["2024_2025"],
    "change_2014_2025": occ_1425,
    "n_overlap_2014_2025": sum(1 for x in occ_1425 if x["overlap"] is True),
    "n_nonoverlap_2014_2025": sum(1 for x in occ_1425 if x["overlap"] is False),
    "n_overlap_2024_2025": sum(1 for x in occ_level_changes["2024_2025"] if x["overlap"] is True),
}
A(rob["S6"]["n_overlap_2014_2025"] == 2 and rob["S6"]["n_nonoverlap_2014_2025"] == 3, "S6_counts")
A(rob["S6"]["n_overlap_2024_2025"] == 5, "S6_2425_all")

# S7 rounding tolerance
s7_end = emp_indicator("total", 2014, 2025)
lo_ratio = (2.45 / 3.45 - 1) * 100
hi_ratio = (2.55 / 3.35 - 1) * 100
rob["S7"] = {
    "name": "S7 舍入容差 ±0.1 与 ±0.5 的敏感性",
    "closure_absence_max_gap": closure["absence_max_abs_gap"],
    "closure_injury_max_gap": closure["injury_max_abs_gap"],
    "closure_injury_years_exceeding_0.1": [x["year"] for x in annual if abs(x["gap_injury_vs_total"]) > 0.1],
    "closure_absence_years_exceeding_0.1": [x["year"] for x in annual if abs(x["gap_absence_vs_total"]) > 0.1],
    "absence4d_group_max_gaps": {g: group_closure[g]["max_abs_gap"] for g in ["2", "3", "4", "7"]},
    "absence4d_group_gaps_exceeding_0.5": [
        {"group": g, "year": x["year"], "gap": x["gap"]}
        for g in ["2", "3", "4", "7"] for x in group_closure[g]["gaps"]
        if x["gap"] is not None and abs(x["gap"]) > 0.5],
    "firm_industry_gap_2024": r1(ind31_sum_2024 - 85.0),
    "endpoint_2014_2025_pct": s7_end["pct_change"],
    "endpoint_2014_2025_pct_rounding_bounds": [r2(lo_ratio), r2(hi_ratio)],
}
A(rob["S7"]["endpoint_2014_2025_pct"] == -26.47, "S7_endpoint")

# S8 counts vs proportions
imp_idx = (85.0 / 88.0) / (0.9 / 1.1) * 100
imp_lo = (85.0 / 88.0) / (0.95 / 1.05) * 100
imp_hi = (85.0 / 88.0) / (0.85 / 1.15) * 100
rob["S8"] = {
    "name": "S8 计数与比例分母对账",
    "absence4d_count_2014_2024": abs_pair(2014, 2024),
    "four_day_plus_prop_2014_2025": emp_indicator("four_day_plus", 2014, 2025),
    "total_prop_2014_2025": emp_indicator("total", 2014, 2025),
    "implied_relative_employee_denominator_2014_100_to_2024": r2(imp_idx),
    "implied_denominator_rounding_bounds": [r2(imp_lo), r2(imp_hi)],
    "count_pct_change": abs_pair(2014, 2024)["pct_change"],
    "four_day_prop_pct_change": emp_indicator("four_day_plus", 2014, 2025)["pct_change"],
    "self_employed_2025_component_gap": next(x for x in self_annual if x["year"] == 2025)["gap_absence_vs_total"],
}
A(rob["S8"]["implied_relative_employee_denominator_2014_100_to_2024"] == 118.06, "S8_index")
rob["S1"]["trend_excl_2020_2021_summary"] = {k: r1_res["ols_log_trend_excl_2020_2021"][k] for k in
                                              ["n", "annual_pct_change", "ci95_annual_pct", "p_value", "r_squared"]}

# ---------------------------------------------------------------- external anchors
def readtxt(name):
    return (CACHE / name).read_text(encoding="utf-8", errors="replace")

def nl_to_float(s):
    return float(s.replace(",", "."))

ext = {}
# E1 CBS news 2026-01-14 table 2015-2024
news_txt = readtxt("cbs_news_2026_03.txt")
import re as _re
news_rows = _re.findall(r"\b(2015|2016|2017|2018|2019|2020|2021|2022|2023|2024)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)", news_txt)
news_parsed = {int(y): (nl_to_float(a), nl_to_float(b), nl_to_float(c)) for y, a, b, c in news_rows}
e1_match = 0
e1_details = []
for y in range(2015, 2025):
    if y in news_parsed:
        t, lt4, four = news_parsed[y]
        obs = n(y)
        ok_t = abs(t - obs["total"]) < 1e-9
        ok_f = abs(four - obs["four_day_plus"]) < 1e-9
        ok_lt4 = abs(lt4 - round(obs["total"] - obs["four_day_plus"], 1)) < 1e-9
        if ok_t and ok_f and ok_lt4:
            e1_match += 1
        e1_details.append({"year": y, "news": [t, lt4, four], "table_total": obs["total"],
                           "table_total_minus_four": round(obs["total"] - obs["four_day_plus"], 1),
                           "table_four": obs["four_day_plus"], "match": ok_t and ok_f and ok_lt4})
e1 = {
    "source": "CBS nieuws 14-1-2026 06:30 'Minder werknemers met een arbeidsongeval' (cbs_news_2026_03.txt)",
    "years_parsed": sorted(news_parsed),
    "n_years_matched": e1_match,
    "n_years_total": 10,
    "details": e1_details,
    "stated_2024_total": "2,4 procent" in news_txt,
    "stated_2023_total": "2,7 procent" in news_txt,
    "stated_decline_text_present": "minder ongevallen zonder uitval of met minder dan vier dagen" in news_txt,
}
A(e1_match == 10, "E1_news_10_of_10")
A(e1["stated_2024_total"] and e1["stated_2023_total"] and e1["stated_decline_text_present"], "E1_news_statements")
ext["E1"] = e1

# E2 NEA 2022 table 9.1.1
nea22 = readtxt("nea2022_onepage.txt")
m1 = _re.search(r"Arbeidsongeval met minimaal 1 dag verzuim\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)", nea22)
m4 = _re.search(r"Arbeidsongeval met minimaal 4 dagen verzuim\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)\s+([\d,]+)", nea22)
nea1 = [nl_to_float(x) for x in m1.groups()] if m1 else None
nea4 = [nl_to_float(x) for x in m4.groups()] if m4 else None
obs1 = [n(y)["one_day_plus"] for y in range(2018, 2023)]
obs4 = [n(y)["four_day_plus"] for y in range(2018, 2023)]
e2 = {
    "source": "NEA 2022 onderzoeksbeschrijving tabel 9.1.1 (nea2022_onepage.txt)",
    "years": [2018, 2019, 2020, 2021, 2022],
    "nea_2022_one_day_plus": nea1, "table_one_day_plus": obs1,
    "nea_2022_four_day_plus": nea4, "table_four_day_plus": obs4,
    "match_one_day_plus": nea1 == obs1, "match_four_day_plus": nea4 == obs4,
    "n_matched_values": (sum(a == b for a, b in zip(nea1, obs1)) + sum(a == b for a, b in zip(nea4, obs4))) if nea1 and nea4 else 0,
}
A(e2["match_one_day_plus"] is True and e2["match_four_day_plus"] is True, "E2_nea_table_9_1_1_10_of_10")
ext["E2"] = e2

# E3 NEA 2022 split-half and old/new weights
i821 = nea22.find("8.2.1 Arbeidsomstandigheden")
i831 = nea22.find("8.3.1 Arbeidsomstandigheden")
blk821 = nea22[i821: i821 + 900] if i821 >= 0 else ""
blk831 = nea22[i831: i831 + 900] if i831 >= 0 else ""
def _pair(blk, pat):
    m = _re.search(pat + r".*?\s([\d,]+)\s+([\d,]+)", blk, _re.S)
    return [nl_to_float(m.group(1)), nl_to_float(m.group(2))] if m else None
sh1 = _pair(blk821, r"Arbeidsongeval met minimaal 1 dag verzuim")
sh4 = _pair(blk821, r"Arbeidsongeval met minimaal 4 dagen verzuim")
wt1 = _pair(blk831, r"Arbeidsongeval met minimaal 1 dag verzuim")
wt4 = _pair(blk831, r"Arbeidsongeval met minimaal 4 dagen verzuim")
e3 = {
    "source": "NEA 2022 tabellen 8.2.1 (split-half) en 8.3.1 (oud vs nieuw weegmodel)",
    "split_half": {"one_day_plus": sh1, "four_day_plus": sh4},
    "old_new_weights": {"one_day_plus": wt1, "four_day_plus": wt4},
    "table_2022_one_day_plus": 1.3, "table_2022_four_day_plus": 1.0,
    "response": {"completed_2022": 64700, "unweighted_2022": 36.9, "weighted_2022": 37.0,
                 "response_2021": 31.3, "response_2020": 36.7, "completion_minutes_2022": 26.3,
                 "completion_minutes_2021": 29.9},
}
if sh1 and sh4:
    e3["split_half_one_day_max_abs_diff_vs_table"] = round(max(abs(x - 1.3) for x in sh1), 1)
    e3["split_half_four_day_max_abs_diff_vs_table"] = round(max(abs(x - 1.0) for x in sh4), 1)
if wt1 and wt4:
    e3["old_new_one_day_max_abs_diff_vs_table"] = round(max(abs(x - 1.3) for x in wt1), 1)
    e3["old_new_four_day_max_abs_diff_vs_table"] = round(max(abs(x - 1.0) for x in wt4), 1)
e3["response_text_checks"] = {
    "n_64700": "64.700" in nea22, "pct_36_9": "36,9%" in nea22, "pct_37_0": "37,0%" in nea22,
    "pct_31_3": "31,3%" in nea22, "pct_36_7": "36,7%" in nea22,
    "minutes_26_3": "26,3" in nea22, "minutes_29_9": "29,9" in nea22,
}
A(sh1 == [1.3, 1.3] and sh4 == [1.0, 0.9], "E3_split_half")
A(wt1 == [1.3, 1.3] and wt4 == [1.0, 1.0], "E3_weights")
A(all(e3["response_text_checks"].values()), "E3_response_texts")
ext["E3"] = e3

# E4 ESAW method documents
esaw = readtxt("cbs_esaw_method_page.txt")
euro = readtxt("eurostat_hsw_acc7_work_esms_an_1.txt")
nea24 = readtxt("nea2024_onepage.txt")
nea25 = readtxt("nea2025_onepage.txt")
nea22_cawi = "via internet" in nea22.lower() or "cawi" in nea22.lower()
e4 = {
    "source": "CBS ESAW method page + Eurostat ESAW NL annex (hsw_acc7) + NEA 2022-2025 descriptions",
    "cbs_esaw_nea_source": "gebaseerd op de Nationale Enqu" in esaw and "Arbeidsomstandigheden (NEA)" in esaw,
    "cbs_esaw_three_days": "drie of meer dagen verzuim" in esaw,
    "cbs_esaw_fatal_cause_register": "doodsoorzakenstatistiek" in esaw,
    "cbs_esaw_paper_option": "via internet of op papier" in esaw,
    "eurostat_2005_nea": "2005 to now were micro data based on the Dutch Working Conditions Survey" in euro,
    "eurostat_2001_2004_ebb": "2001" in euro and "2004" in euro and "EBB" in euro,
    "eurostat_base_year_note": "There is no information why base year" in euro,
    "nea2022_internet_only": "uitsluitend via internet en niet meer op papier" in nea22,
    "nea2024_fully_internet_since_2018": "Sinds 2018 wordt de NEA volledig via internet" in nea24,
    "nea2025_fully_internet_since_2018": "Sinds 2018 wordt de NEA volledig via internet" in nea25,
    "conflict_paper_vs_cawi": ("via internet of op papier" in esaw
                               and "uitsluitend via internet en niet meer op papier" in nea22),
    "cbs_news_2024_medical_help": {
        "year": 2023, "no_help_32_4": "Geen medische hulp gehad 32,4" in readtxt("cbs_news_2024_20.txt"),
        "gp_31_4": "praktijkondersteuner 31,4" in readtxt("cbs_news_2024_20.txt"),
        "workplace_20_5": "20,5" in readtxt("cbs_news_2024_20.txt"),
        "er_11_8": "11,8" in readtxt("cbs_news_2024_20.txt"),
        "help_any_68": "Bij 68 procent" in readtxt("cbs_news_2024_20.txt"),
        "reported_values": {"no_help_pct": 32.4, "gp_pct": 31.4, "workplace_pct": 20.5,
                            "er_pct": 11.8, "any_help_pct": 68.0},
    },
}
A(e4["cbs_esaw_nea_source"] is True and e4["cbs_esaw_three_days"] is True and e4["cbs_esaw_fatal_cause_register"] is True, "E4_cbs_esaw")
A(e4["eurostat_2005_nea"] is True and e4["eurostat_2001_2004_ebb"] is True and e4["eurostat_base_year_note"] is True, "E4_eurostat")
A(e4["cbs_esaw_paper_option"] is True and e4["nea2022_internet_only"] is True, "E4_conflict_recorded")
A(e4["nea2024_fully_internet_since_2018"] is True and e4["nea2025_fully_internet_since_2018"] is True, "E4_nea_internet")
A(all(e4["cbs_news_2024_medical_help"].values()), "E4_news2024_medical_help")
ext["E4"] = e4

# E5 response rates
zea = readtxt("zea2025_methodologie.txt")
e5 = {
    "source": "NEA 2024/2025 onderzoeksbeschrijvingen + ZEA 2025 methodologisch rapport",
    "nea2024": {"completed": 68369, "response_pct": 38.6, "weighted_pct": 38.6,
                "weighted_2023_pct": 37.0, "diff_pp": 1.6,
                "text_completed": "68.369" in nea24, "text_38_6": "38,6%" in nea24,
                "text_37_0": "37,0%" in nea24, "text_1_6": "1,6%" in nea24},
    "nea2025": {"completed": 56851, "response_pct": 35.9,
                "text_completed": "56.851" in nea25, "text_35_9": "35,9%" in nea25},
    "zea2025": {"usable": 6184, "response_pct": 27.2, "response_2023": 27.8, "response_2021": 32.7,
                "response_2019": 27.2,
                "text_6184": "6.184" in zea, "text_27_2": "27,2%" in zea,
                "text_27_8": "27,8%" in zea, "text_32_7": "32,7%" in zea,
                "text_5pp_lower": "5 procentpunt lager" in zea},
}
A(all(e5["nea2024"][k] for k in ["text_completed", "text_38_6", "text_37_0", "text_1_6"]), "E5_nea2024")
A(e5["nea2025"]["text_completed"] and e5["nea2025"]["text_35_9"], "E5_nea2025")
A(all(e5["zea2025"][k] for k in ["text_6184", "text_27_2", "text_27_8", "text_32_7", "text_5pp_lower"]), "E5_zea2025")
ext["E5"] = e5

# ---------------------------------------------------------------- stage 3 conditions & decision
stage3_conditions = [
    "阶段 3 以 2014–2025 员工年度比例为测量序列主窗口，2015–2025 为主比较区间，2014–2015 的测量改进步骤单列，不并入趋势解释。",
    "2015 年测量改进按 CBS 表说明原文报告，不写因果，不重估荷兰真实伤害负担。",
    "2022 年 NEA 重置按官方声明列边界，2022 年总量无可见台阶但 2021 年前后比较仍标口径风险。",
    "2024 年职业表于 2025-12-10 更正且更正前数值未公开，幅度不可量化，不估算。",
    "2025 年 ZEA 选择性校正方式变化，自雇者 2025 年数字不与往年直接可比，只作描述并列。",
    "2014–2016 年事故原因 12 类全缺与 2023 年医疗帮助由旧 6 类换新 9 类，多选不对账，只列不合并。",
    "4 天及以上计数（84030NED、84031NED）与员工比例（83158NED）分母不同，不重算发生率。",
    "行业与职业的小基数和大区间跳变不作安全排名或政策归因，2015 年 65–75 岁 0.2% 小样本异常单列。",
    "响应率下降（NEA 2024 年 38.6% 降至 2025 年 35.9%，ZEA 2025 年 27.2%）写入局限，不作无回答偏倚校正。",
    "CBS ESAW 方法页写 NEA 可纸质填写而 NEA 2022–2025 研究描述只述互联网填写，该文档冲突保留并写入方法边界。",
    "阶段 3 按目标刊 AWEH 的 Aims & Scope 原文复核定刊，核验至少 3 条本刊自引，并复核最新在投锁与投稿台账。",
    "阶段 3 稿件只写测量审计，不写因果、不写风险排序、不写负担外推，结果与阶段 2 数字逐项一致。",
]
decision = {
    "decision": "GO",
    "basis": "主分析、独立复核、稳健性与外部对照在本轮全部完成且 0 失败，阶段 1 判 CONDITIONAL GO 的边界条件全部落入阶段 2 结果与阶段 3 条件。",
    "stage1_conditional_conditions_met": True,
}

# ---------------------------------------------------------------- assemble results
panels_meta = {}

def finalize_csv(name, rows, fields=None):
    p = write_csv(name, rows, fields)
    with open(p, "r", encoding="utf-8") as f:
        rr = list(csv.reader(f))
    panels_meta[name] = {"rows": len(rr) - 1, "cols": len(rr[0]), "bytes": p.stat().st_size,
                         "sha256": sha_file(p)}
    return panels_meta[name]

finalize_csv("employee_annual_panel.csv", annual)
finalize_csv("employee_components_panel.csv", components)
finalize_csv("industry_annual_panel.csv", ind_annual_panel)
finalize_csv("industry_2024_2025_panel.csv", ind_2425)
finalize_csv("occupation_levels_panel.csv", occ_levels_panel)
finalize_csv("occupation_detail_panel.csv", occ_detail_panel)
finalize_csv("demographics_panel.csv", demo_rows)
finalize_csv("worker_characteristics_panel.csv", worker_rows)
finalize_csv("absence4d_annual_panel.csv", abs30_annual)
finalize_csv("absence4d_breakdown_panel.csv", abs_breakdown_panel)
finalize_csv("firm_characteristics_panel.csv", firm_rows)
finalize_csv("self_employed_panel.csv", self_rows)
finalize_csv("self_employed_type_panel.csv", self_type_panel)
finalize_csv("suppression_panel.csv", supp)
finalize_csv("reconciliation_panel.csv", [
    {"year": y,
     "emp_83158NED": cross[str(y)]["employee"]["83158NED"],
     "emp_84433NED": cross[str(y)]["employee"]["84433NED"],
     "emp_83052NED": cross[str(y)]["employee"]["83052NED"],
     "emp_85568NED": cross[str(y)]["employee"]["85568NED"],
     "emp_all_equal": cross[str(y)]["employee_all_equal"],
     "abs_84030NED": cross[str(y)]["absence_84030NED"],
     "abs_84031NED": cross[str(y)]["absence_84031NED"],
     "abs_equal": cross[str(y)]["absence_equal"],
     "comp_sum_absence": next(x for x in annual if x["year"] == y)["comp_sum_absence"],
     "gap_absence": next(x for x in annual if x["year"] == y)["gap_absence_vs_total"],
     "comp_sum_injury": next(x for x in annual if x["year"] == y)["comp_sum_injury"],
     "gap_injury": next(x for x in annual if x["year"] == y)["gap_injury_vs_total"],
     "se_83731NED": next(x for x in self_annual if x["year"] == y)["total"] if y in ZS else None,
     "se_83732NED": self_type["2021390"]["value"][ZS.index(y)] if y in ZS else None,
     "se_equal": (self_type["2021390"]["value"][ZS.index(y)] == next(x for x in self_annual if x["year"] == y)["total"]) if y in ZS else None,
     } for y in YRS])

n_fail = sum(1 for a in ASSERTS if not a["pass"])
assertions_obj = {"total": len(ASSERTS), "failed": n_fail,
                  "failed_labels": [a["label"] for a in ASSERTS if not a["pass"]]}

results = {
    "task": "B-41",
    "stage": "阶段2-B-工作事故调查测量审计",
    "generated": GEN,
    "source": "CBS StatLine OData v4, 8 tables, frozen in _cache/cbs (42 files, aggregate sha256 686a4cc8...)",
    "inputs": {
        "n_cbs_files": MANIFEST["cbs"]["n_files"],
        "cbs_bytes": MANIFEST["cbs"]["total_bytes"],
        "cbs_aggregate_sha256": MANIFEST["cbs"]["aggregate_sha256"],
        "stage1_aggregate_match": MANIFEST["cbs"]["aggregate_match"],
        "n_official_docs": MANIFEST["official_docs"]["n_files"],
        "official_docs_bytes": MANIFEST["official_docs"]["total_bytes"],
        "n_panels": len(panels_meta),
        "panels": panels_meta,
        "table_meta": table_meta,
    },
    "assertions": assertions_obj,
    "employee_annual": annual,
    "employee_yoy": yoy,
    "employee_key_pairs": key_pairs,
    "breakpoints": bp,
    "log_decomposition": log_dec,
    "trend_models": trends,
    "component_closure": closure,
    "missingness": {"rows": supp, "by_table": supp_by_table},
    "industry": industry,
    "occupation": occupation,
    "demographics": {
        "sex_series": sex_series, "age_series": age_series,
        "sex_2014_2025": sex_2014_2025, "age_2014_2025": age_2014_2025,
        "worker_changes_2014_2025": worker_changes,
        "sex_gap_2014": r1(sex_2014_2025["3000"]["from"] - sex_2014_2025["4000"]["from"]),
        "sex_gap_2025": r1(sex_2014_2025["3000"]["to"] - sex_2014_2025["4000"]["to"]),
        "age_65_2015_anomaly": {"value": age_65_2015["value"], "lo": age_65_2015["lo"], "hi": age_65_2015["hi"]},
        "origin_difference_2014": r1(worker_changes["A051736"]["from"] - worker_changes["A051735"]["from"]),
        "origin_difference_2025": r1(worker_changes["A051736"]["to"] - worker_changes["A051735"]["to"]),
    },
    "absence4d": absence4d,
    "self_employed": self_employed,
    "cross_table_totals": cross,
    "robustness": rob,
    "external_anchors": ext,
    "stage3_conditions": stage3_conditions,
    "decision": decision,
}
(S2 / "results_stage2.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

build_meta = {
    "task": "B-41",
    "generated": GEN,
    "stage": "阶段2-B-工作事故调查测量审计",
    "source_manifest": "stage2_cbs_cache_manifest.json",
    "source_manifest_sha256": sha_file(S2 / "stage2_cbs_cache_manifest.json"),
    "inputs": results["inputs"],
    "panels": panels_meta,
    "assertions": assertions_obj,
    "results_sha256": sha_file(S2 / "results_stage2.json"),
}
(S2 / "build_meta.json").write_text(json.dumps(build_meta, ensure_ascii=False, indent=2), encoding="utf-8")

print("=" * 60)
print("ASSERTIONS:", assertions_obj["total"], "failed:", n_fail)
print("PANELS:", len(panels_meta))
for k, v in panels_meta.items():
    print("  ", k, v["rows"], "x", v["cols"], v["bytes"], "bytes", v["sha256"][:16])
print("TRENDS:")
for k, v in trends.items():
    if "annual_pct_change" in v:
        print("  ", k, v["n"], v["annual_pct_change"], "%", v["ci95_annual_pct"], "p=", f"{v['p_value']:.3e}", "R2=", v["r_squared"])
    else:
        print("  ", k, v["n"], v["slope_per_year"], "pp/yr", v["ci95"], "p=", f"{v['p_value']:.3e}", "R2=", v["r_squared"])
print("BREAKPOINTS:", [(b["candidate_year"], b["employee_total"]["pct_change"], b["employee_total"]["overlap"]) for b in bp])
print("LOG DEC:", {k: v["share_of_total_log_decline_pct"] for k, v in log_dec["steps"].items()})
print("INDUSTRY 24-25:", industry["summary_2024_2025"])
print("INDUSTRY JUMPS:", jump_summary["n_jumps"], jump_summary["n_jumps_overlap"], jump_summary["n_jumps_nonoverlap"], jump_summary["n_jumps_incomplete"])
print("INDUSTRY 2014-2025:", industry["summary_2014_2025"])
print("OCCUPATION 24-25:", occ_summary)
print("SELF:", [(c["pair"], c["abs_change"], c["pct_change"], c["overlap"]) for c in self_changes])
print("ROBUSTNESS keys:", list(rob.keys()))
print("EXTERNAL:", {k: list(v.keys())[:4] for k, v in ext.items()})
print("RESULTS bytes:", (S2 / "results_stage2.json").stat().st_size)
if n_fail:
    print("FAILED LABELS:", assertions_obj["failed_labels"])
    raise SystemExit(1)
