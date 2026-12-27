# -*- coding: utf-8 -*-
"""Stage 1 CBS measurement audit: assertion checks against frozen source JSON and official docs."""
import json, hashlib, re, math
from pathlib import Path

STAGE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")
CBS = STAGE / "_cache" / "cbs"
CACHE = STAGE / "_cache"
OUT = STAGE / "stage1_cbs_check.json"
ASSERTS = []

def chk(cid, name, expected, actual, tol=1e-9):
    ok = False
    if isinstance(expected, (int, float)) and isinstance(actual, (int, float)) and not isinstance(expected, bool) and not isinstance(actual, bool):
        ok = abs(float(expected) - float(actual)) <= tol
    else:
        ok = expected == actual
    ASSERTS.append({"id": cid, "check": name, "expected": expected, "actual": actual, "pass": bool(ok)})
    if not ok:
        print("FAIL", cid, name, "expected", expected, "actual", actual)

def load(t):
    return json.loads((CBS / f"{t}_data.json").read_text(encoding="utf-8"))["value"]

def labs(t, dim):
    d = json.loads((CBS / f"{t}_{dim}_labels.json").read_text(encoding="utf-8"))
    return d if isinstance(d, dict) else {x["Key"]: x for x in d}

def fnum(s):
    try:
        return float(str(s).strip())
    except Exception:
        return None

def yr(p): return int(str(p)[:4])

def val(t, dim, key, y, marges="MW00000", col="TotaalWerknemersMetEenOngeval_1"):
    for r in DATA[t]:
        if r.get(dim) == key and r.get("Marges") == marges and yr(r["Perioden"]) == y:
            return fnum(r.get(col))
    return None

def val2(t, d1, k1, d2, k2, y, marges="MW00000", col="TotaalWerknemersMetEenOngeval_1"):
    for r in DATA[t]:
        if r.get(d1) == k1 and r.get(d2) == k2 and r.get("Marges") == marges and yr(r["Perioden"]) == y:
            return fnum(r.get(col))
    return None

TABLES = ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]
DATA = {t: load(t) for t in TABLES}

# ---- cache manifest integrity ----
man = json.loads((STAGE / "stage1_cbs_cache_manifest.json").read_text(encoding="utf-8"))
chk("cache.n_files", "frozen CBS files", 42, man["n_files"])
agg = hashlib.sha256("".join(r["sha256"] for r in man["files"]).encode()).hexdigest()
chk("cache.aggregate", "aggregate sha256 recomputed", man["aggregate_sha256"], agg)
for r in man["files"]:
    p = STAGE / "_cache" / r["file"]
    h = hashlib.sha256(p.read_bytes()).hexdigest()
    chk("cache." + r["file"].split("/")[-1], "sha256 " + r["file"], r["sha256"], h)

# ---- row counts and periods ----
for t, n in [("83158NED", 1080), ("84433NED", 5400), ("83052NED", 756), ("85568NED", 540), ("84030NED", 1749), ("84031NED", 1188), ("83731NED", 378), ("83732NED", 90)]:
    chk("rows." + t, f"{t} rows", n, len(DATA[t]))
for t in ["83158NED", "84433NED", "83052NED", "85568NED"]:
    chk("years." + t, f"{t} years 2014-2025", list(range(2014, 2026)), sorted(set(yr(r["Perioden"]) for r in DATA[t])))
for t in ["84030NED", "84031NED"]:
    chk("years." + t, f"{t} years 2014-2024", list(range(2014, 2025)), sorted(set(yr(r["Perioden"]) for r in DATA[t])))
for t in ["83731NED", "83732NED"]:
    chk("years." + t, f"{t} biennial 2015-2025", [2015, 2017, 2019, 2021, 2023, 2025], sorted(set(yr(r["Perioden"]) for r in DATA[t])))
for t in TABLES:
    chk("marges." + t, f"{t} marges", ["MBG0095", "MOG0095", "MW00000"], sorted(set(r["Marges"] for r in DATA[t])))

# ---- employee annual ----
exp_total = [3.4, 3.0, 3.0, 3.4, 3.1, 3.3, 2.5, 2.6, 2.6, 2.7, 2.4, 2.5]
exp_lo = [3.2, 2.8, 2.8, 3.2, 3.0, 3.1, 2.4, 2.4, 2.5, 2.5, 2.3, 2.4]
exp_hi = [3.7, 3.2, 3.1, 3.5, 3.3, 3.4, 2.7, 2.8, 2.7, 2.8, 2.6, 2.7]
yrs = list(range(2014, 2026))
tv = [val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y) for y in yrs]
tl = [val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y, "MOG0095") for y in yrs]
th = [val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y, "MBG0095") for y in yrs]
chk("emp.total", "employee total 2014-2025", exp_total, tv)
chk("emp.lo", "employee lower CI", exp_lo, tl)
chk("emp.hi", "employee upper CI", exp_hi, th)
def pctc(a, b): return round((b - a) / a * 100, 2)
chk("emp.p1415", "2014->2015 pct", -11.76, pctc(tv[0], tv[1]))
chk("emp.p1425", "2014->2025 pct", -26.47, pctc(tv[0], tv[11]))
chk("emp.p1525", "2015->2025 pct", -16.67, pctc(tv[1], tv[11]))
chk("emp.p1920", "2019->2020 pct", -24.24, pctc(tv[5], tv[6]))
chk("emp.p2122", "2021->2022 pct", 0.0, pctc(tv[7], tv[8]))
chk("emp.p2223", "2022->2023 pct", 3.85, pctc(tv[8], tv[9]))
chk("emp.p2324", "2023->2024 pct", -11.11, pctc(tv[9], tv[10]))
chk("emp.p2425", "2024->2025 pct", 4.17, pctc(tv[10], tv[11]))
def overlap(a, b, c, d): return max(a, c) <= min(b, d)
chk("emp.ci.1415.touch", "2014-2015 CI touch at 3.2", True, overlap(tl[0], th[0], tl[1], th[1]) and min(th[0], th[1]) == 3.2)
chk("emp.ci.1425.nonoverlap", "2014 vs 2025 CI non-overlap", False, overlap(tl[0], th[0], tl[11], th[11]))
chk("emp.ci.1525.nonoverlap", "2015 vs 2025 CI non-overlap", False, overlap(tl[1], th[1], tl[11], th[11]))
chk("emp.ci.1920.nonoverlap", "2019 vs 2020 CI non-overlap", False, overlap(tl[5], th[5], tl[6], th[6]))
chk("emp.ci.2122.overlap", "2021 vs 2022 CI overlap", True, overlap(tl[7], th[7], tl[8], th[8]))
chk("emp.ci.2223.overlap", "2022 vs 2023 CI overlap", True, overlap(tl[8], th[8], tl[9], th[9]))
chk("emp.ci.2324.overlap", "2023 vs 2024 CI overlap", True, overlap(tl[9], th[9], tl[10], th[10]))
chk("emp.ci.2425.overlap", "2024 vs 2025 CI overlap", True, overlap(tl[10], th[10], tl[11], th[11]))
chk("emp.ci.1419.overlap", "2014 vs 2019 CI overlap", True, overlap(tl[0], th[0], tl[5], th[5]))
chk("emp.ci.1525.overlap", "2015 vs 2019 CI overlap", True, overlap(tl[1], th[1], tl[5], th[5]))
chk("emp.ci.2125.overlap", "2021 vs 2025 CI overlap", True, overlap(tl[7], th[7], tl[11], th[11]))
chk("emp.log.share1415", "log-decline share 2014-2015", 40.71, round(math.log(3.0 / 3.4) / math.log(2.5 / 3.4) * 100, 2))
chk("emp.log.share1525", "log-decline share 2015-2025", 59.29, round(math.log(2.5 / 3.0) / math.log(2.5 / 3.4) * 100, 2))
chk("emp.abs.share1415", "absolute decline share 2014-2015", 44.44, round((-0.4) / (-0.9) * 100, 2))
chk("emp.mean.1519", "mean 2015-2019", 3.16, round(sum(exp_total[1:6]) / 5, 2))
chk("emp.mean.2125", "mean 2021-2025", 2.56, round(sum(exp_total[7:12]) / 5, 2))

# components
comp_cols = [("no_absence", "WerknemersOngevalZonderVerzuim_2"), ("one_day_plus", "WerknemersOngeval1DagOfMeerVerzuim_3"),
             ("four_day_plus", "WerknemersOngeval4DgnOfMeerVerzuim_4"), ("physical", "LichamelijkLetsel_5"),
             ("mental", "GeestelijkLetsel_6"), ("undistinguished", "OnderscheidNietTeMaken_7"), ("unknown_injury", "LetselOnbekend_8")]
comp = {k: [val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y, "MW00000", c) for y in yrs] for k, c in comp_cols}
chk("comp.no_absence", "no absence series", [1.8, 1.7, 1.6, 1.8, 1.7, 1.8, 1.3, 1.3, 1.3, 1.4, 1.3, 1.3], comp["no_absence"])
chk("comp.one_day_plus", "1+ day series", [1.7, 1.4, 1.4, 1.6, 1.5, 1.5, 1.2, 1.3, 1.3, 1.3, 1.2, 1.2], comp["one_day_plus"])
chk("comp.four_day_plus", "4+ day series", [1.1, 0.9, 1.0, 1.2, 1.1, 1.1, 0.9, 1.0, 1.0, 0.9, 0.9, 0.9], comp["four_day_plus"])
chk("comp.physical", "physical injury series", [2.2, 2.0, 1.8, 2.3, 2.0, 2.2, 1.7, 1.6, 1.7, 1.7, 1.5, 1.7], comp["physical"])
chk("comp.mental", "mental injury series", [0.5, 0.4, 0.4, 0.5, 0.5, 0.5, 0.4, 0.5, 0.5, 0.5, 0.5, 0.5], comp["mental"])
chk("comp.undistinguished", "undistinguished series", [0.5, 0.4, 0.5, 0.4, 0.4, 0.3, 0.3, 0.4, 0.3, 0.3, 0.2, 0.2], comp["undistinguished"])
chk("comp.unknown_injury", "unknown injury series", [0.3, 0.2, 0.2, 0.2, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1], comp["unknown_injury"])
exp_gap_abs = [0.1, 0.1, 0.0, 0.0, 0.1, 0.0, 0.0, 0.0, 0.0, 0.0, 0.1, 0.0]
exp_gap_inj = [0.1, 0.0, -0.1, 0.0, -0.1, -0.2, 0.0, 0.0, 0.0, -0.1, -0.1, 0.0]
for i, y in enumerate(yrs):
    chk(f"comp.sum_abs.{y}", f"{y} absence components vs total", exp_gap_abs[i], round(comp["no_absence"][i] + comp["one_day_plus"][i] - tv[i], 1))
    chk(f"comp.sum_inj.{y}", f"{y} injury components vs total", exp_gap_inj[i], round(sum(comp[k][i] for k in ["physical", "mental", "undistinguished", "unknown_injury"]) - tv[i], 1))
chk("comp.2025.no_abs", "2025 no absence + 1+ day = 2.5", 2.5, round(comp["no_absence"][11] + comp["one_day_plus"][11], 1))
chk("comp.2025.inj", "2025 injury types = 2.5", 2.5, round(sum(comp[k][11] for k in ["physical", "mental", "undistinguished", "unknown_injury"]), 1))
chk("comp.2014.gap_abs", "2014 absence component gap +0.1", 0.1, round(comp["no_absence"][0] + comp["one_day_plus"][0] - tv[0], 1))
chk("comp.2014.gap_inj", "2014 injury component gap +0.1", 0.1, round(sum(comp[k][0] for k in ["physical", "mental", "undistinguished", "unknown_injury"]) - tv[0], 1))
chk("comp.2019.gap_inj", "2019 injury component gap -0.2", -0.2, round(sum(comp[k][5] for k in ["physical", "mental", "undistinguished", "unknown_injury"]) - tv[5], 1))
chk("comp.4plus.2015_2025", "4+ day share 0.9 to 0.9 (0%)", 0.0, round((comp["four_day_plus"][11] - comp["four_day_plus"][1]) / comp["four_day_plus"][1] * 100, 2))
chk("comp.1to3.2014", "1-3 day derived 2014", 0.6, round(comp["one_day_plus"][0] - comp["four_day_plus"][0], 1))
chk("comp.1to3.2025", "1-3 day derived 2025", 0.3, round(comp["one_day_plus"][11] - comp["four_day_plus"][11], 1))
chk("comp.4plus.share.total.2015", "4+ share of total 2015", 30.0, round(comp["four_day_plus"][1] / tv[1] * 100, 2))
chk("comp.4plus.share.total.2025", "4+ share of total 2025", 36.0, round(comp["four_day_plus"][11] / tv[11] * 100, 2))

# missingness
def miss(t, dim, year_list, col="TotaalWerknemersMetEenOngeval_1"):
    cats = sorted(set(r[dim] for r in DATA[t]))
    out = {}
    for y in year_list:
        out[y] = sum(1 for k in cats if val(t, dim, k, y, "MW00000", col) is None)
    return out
chk("miss.83158", "83158 missing categories per year", {2014: 3, 2015: 2, 2016: 2, 2017: 2, 2018: 2, 2019: 2, 2020: 2, 2021: 1, 2022: 1, 2023: 1, 2024: 1, 2025: 1}, miss("83158NED", "BedrijfstakkenBranchesSBI2008", yrs))
chk("miss.84433", "84433 missing occupations per year", {2014: 10, 2015: 5, 2016: 6, 2017: 8, 2018: 5, 2019: 5, 2020: 5, 2021: 11, 2022: 6, 2023: 5, 2024: 6, 2025: 6}, miss("84433NED", "Beroep", yrs))
chk("miss.83052", "83052 zero missing", {y: 0 for y in yrs}, miss("83052NED", "Gestacht" if False else "Geslacht", yrs))
chk("miss.85568", "85568 zero missing", {y: 0 for y in yrs}, miss("85568NED", "KenmerkenWerknemers", yrs))
chk("miss.84030", "84030 missing categories per year", {2014: 21, 2015: 21, 2016: 21, 2017: 9, 2018: 9, 2019: 9, 2020: 9, 2021: 9, 2022: 9, 2023: 6, 2024: 6}, miss("84030NED", "KenmerkenArbeidsongeval", list(range(2014, 2025)), "Arbeidsongeval4DagenVerzuimOfMeer_1"))
chk("miss.84031", "84031 missing categories per year", {2014: 2, 2015: 2, 2016: 2, 2017: 2, 2018: 2, 2019: 2, 2020: 2, 2021: 1, 2022: 1, 2023: 1, 2024: 1}, miss("84031NED", "Bedrijfskenmerken", list(range(2014, 2025)), "Arbeidsongeval4DagenVerzuimOfMeer_1"))
chk("miss.83731", "83731 missing age cells", {2015: 1, 2017: 1, 2019: 1, 2021: 0, 2023: 0, 2025: 1}, miss("83731NED", "Leeftijd", [2015, 2017, 2019, 2021, 2023, 2025], "TotaalMetArbeidsongeval_1"))
chk("miss.84433.cats", "84433 150 occupation categories", 150, len(set(r["Beroep"] for r in DATA["84433NED"])))
chk("miss.84433.miss2026list", "2025 missing occupation keys count", 6, len([k for k in set(r["Beroep"] for r in DATA["84433NED"]) if val("84433NED", "Beroep", k, 2025) is None]))

# industry
ind_lab = labs("83158NED", "BedrijfstakkenBranchesSBI2008")
def indv(k, y, col="TotaalWerknemersMetEenOngeval_1", mg="MW00000"):
    return val("83158NED", "BedrijfstakkenBranchesSBI2008", k, y, mg, col)
chk("ind.U.missing", "U Extraterritoriale missing 2024 & 2025", [None, None], [indv("440900 ", 2024), indv("440900 ", 2025)])
comp_cats = []
for k, v in ind_lab.items():
    if k == "T001081": continue
    if indv(k, 2024) is not None and indv(k, 2025) is not None:
        comp_cats.append(k)
chk("ind.comparable", "industry comparable point estimates 2024-2025", 28, len(comp_cats))
ov = non = uppermiss = 0
for k in comp_cats:
    a24 = indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MOG0095"); b24 = indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MBG0095")
    a25 = indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MOG0095"); b25 = indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MBG0095")
    if None in (a24, b24, a25, b25):
        uppermiss += 1
    elif overlap(a24, b24, a25, b25):
        ov += 1
    else:
        non += 1
chk("ind.ci.complete", "industry 2024-2025 complete CIs", 27, 28 - uppermiss)
chk("ind.ci.overlap", "industry overlapping CIs", 25, ov)
chk("ind.ci.nonoverlap", "industry non-overlapping CIs", 2, non)
for k, e24, e25 in [("301000 ", 5.2, 2.2), ("383100 ", 3.3, 4.8), ("389100 ", 4.5, 5.4), ("435500 ", 2.9, 0.9), ("419000 ", 1.1, 1.8), ("417400 ", 2.0, 1.1), ("402000 ", 0.3, 0.0)]:
    chk("ind." + k.strip(), f"industry {k.strip()} 2024/2025", [e24, e25], [indv(k, 2024), indv(k, 2025)])
chk("ind.section.overlap", "20 SBI sections 2024-2025: 17 overlap, 2 non, 1 upper missing", [20, 17, 2, 1], [
    sum(1 for k in comp_cats if ind_lab[k].get("CategoryGroupID") == 3),
    sum(1 for k in comp_cats if ind_lab[k].get("CategoryGroupID") == 3 and all(x is not None for x in [indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MBG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MBG0095")]) and overlap(indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MBG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MBG0095"))),
    sum(1 for k in comp_cats if ind_lab[k].get("CategoryGroupID") == 3 and all(x is not None for x in [indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MBG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MBG0095")]) and not overlap(indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MBG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MBG0095"))),
    sum(1 for k in comp_cats if ind_lab[k].get("CategoryGroupID") == 3 and any(x is None for x in [indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2024, "TotaalWerknemersMetEenOngeval_1", "MBG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MOG0095"), indv(k, 2025, "TotaalWerknemersMetEenOngeval_1", "MBG0095")]))
])

# occupation
occ_lab = labs("84433NED", "Beroep")
chk("occ.levels.2014", "occupation levels 1-4 + unknown 2014", [4.0, 4.6, 3.4, 1.8, 3.2], [val("84433NED", "Beroep", k, 2014) for k in ["A000335", "A000336", "A000337", "A000338", "A000339"]])
chk("occ.levels.2025", "occupation levels 1-4 + unknown 2025", [4.0, 3.6, 2.3, 1.2, 3.9], [val("84433NED", "Beroep", k, 2025) for k in ["A000335", "A000336", "A000337", "A000338", "A000339"]])
chk("occ.level1", "occupation level 1 2014 & 2025", [4.0, 4.0], [val("84433NED", "Beroep", "A000335", 2014), val("84433NED", "Beroep", "A000335", 2025)])
chk("occ.level4", "occupation level 4 2014 & 2025", [1.8, 1.2], [val("84433NED", "Beroep", "A000338", 2014), val("84433NED", "Beroep", "A000338", 2025)])
chk("occ.unknown", "unknown occupation level 2021-2025", [2.1, 4.2, 6.8, 3.7, 3.9], [val("84433NED", "Beroep", "A000339", y) for y in range(2021, 2026)])
occ_level = [val("84433NED", "Beroep", "A000336", y) for y in yrs]
chk("occ.level2.max", "occupation level 2 max 2014", 4.6, max(occ_level))
occ_det = [k for k in occ_lab if k not in ("T001014", "A000335", "A000336", "A000337", "A000338", "A000339")]
chk("occ.detailed.count", "detailed occupation categories", 144, len(occ_det))
cmp_occ = [k for k in occ_det if val("84433NED", "Beroep", k, 2024) is not None and val("84433NED", "Beroep", k, 2025) is not None]
chk("occ.detail.comparable", "detailed occupations comparable 2024-2025", 138, len(cmp_occ))
ov = non = 0
for k in cmp_occ:
    vals = [val("84433NED", "Beroep", k, 2024, "MOG0095"), val("84433NED", "Beroep", k, 2024, "MBG0095"), val("84433NED", "Beroep", k, 2025, "MOG0095"), val("84433NED", "Beroep", k, 2025, "MBG0095")]
    if None not in vals:
        if overlap(*vals): ov += 1
        else: non += 1
chk("occ.detail.overlap", "detailed occupation 2024-2025 CI overlap/non-overlap", [133, 1], [ov, non])

# demographics
chk("demo.sex.2025", "2025 men/women", [2.8, 2.2], [val2("83052NED", "Geslacht", "3000   ", "Leeftijd", "52052", 2025), val2("83052NED", "Geslacht", "4000   ", "Leeftijd", "52052", 2025)])
chk("demo.sex.2014", "2014 men/women", [3.9, 2.9], [val2("83052NED", "Geslacht", "3000   ", "Leeftijd", "52052", 2014), val2("83052NED", "Geslacht", "4000   ", "Leeftijd", "52052", 2014)])
chk("demo.age.2025", "2025 age gradient", [3.7, 2.6, 2.3, 2.0, 2.4, 1.9], [val2("83052NED", "Geslacht", "T001038", "Leeftijd", k, 2025) for k in ["53050", "53500", "53700", "53800", "53900", "53925"]])
chk("demo.age.65.2015", "2015 age 65-75 = 0.2 with CI 0.0-1.2", [0.2, 0.0, 1.2], [val2("83052NED", "Geslacht", "T001038", "Leeftijd", "53925", 2015), val2("83052NED", "Geslacht", "T001038", "Leeftijd", "53925", 2015, "MOG0095"), val2("83052NED", "Geslacht", "T001038", "Leeftijd", "53925", 2015, "MBG0095")])
chk("demo.origin.2025", "2025 origin NL/foreign", [2.3, 3.6], [val("85568NED", "KenmerkenWerknemers", "A051735", 2025), val("85568NED", "KenmerkenWerknemers", "A051736", 2025)])
chk("demo.origin.2014", "2014 origin NL/foreign", [3.4, 3.5], [val("85568NED", "KenmerkenWerknemers", "A051735", 2014), val("85568NED", "KenmerkenWerknemers", "A051736", 2014)])
chk("demo.hours.2025", "2025 part-time/full-time", [2.6, 2.4], [val("85568NED", "KenmerkenWerknemers", "2021209", 2025), val("85568NED", "KenmerkenWerknemers", "2021240", 2025)])

# 84030
lab30 = labs("84030NED", "KenmerkenArbeidsongeval")
def v30(k, y, mg="MW00000", col="Arbeidsongeval4DagenVerzuimOfMeer_1"):
    return val("84030NED", "KenmerkenArbeidsongeval", k, y, mg, col)
y30 = list(range(2014, 2025))
s30 = [v30("T001380", y) for y in y30]
chk("a30.total", "84030 total 2014-2024", [88, 73, 81, 93, 91, 93, 77, 82, 85, 85, 85], s30)
chk("a30.p1920", "84030 2019-2020 pct", -17.2, round((77 - 93) / 93 * 100, 2))
chk("a30.p1424", "84030 2014-2024 pct", -3.41, round((85 - 88) / 88 * 100, 2))
chk("a30.p1415", "84030 2014-2015 pct", -17.05, round((73 - 88) / 88 * 100, 2))
chk("a30.ci.2014", "84030 2014 CI", [80.0, 96.0], [v30("T001380", 2014, "MOG0095"), v30("T001380", 2014, "MBG0095")])
chk("a30.ci.2024", "84030 2024 CI", [79.0, 92.0], [v30("T001380", 2024, "MOG0095"), v30("T001380", 2024, "MBG0095")])
chk("a30.ci.1920.nonoverlap", "84030 2019 vs 2020 CI non-overlap", False, overlap(v30("T001380", 2019, "MOG0095"), v30("T001380", 2019, "MBG0095"), v30("T001380", 2020, "MOG0095"), v30("T001380", 2020, "MBG0095")))
chk("a30.ci.1415.overlap", "84030 2014 vs 2015 CI overlap (touch at 80)", True, overlap(80, 96, 66, 80))
chk("a30.ci.1424.overlap", "84030 2014 vs 2024 CI overlap", True, overlap(80, 96, 79, 92))
cause = [k for k, v in lab30.items() if v.get("CategoryGroupID") == 2]
chk("a30.cause.n", "cause categories", 12, len(cause))
for y in [2014, 2015, 2016, 2017, 2022, 2024]:
    chk(f"a30.cause.missing.{y}", f"cause missing {y}", 12 if y <= 2016 else 0, sum(1 for k in cause if v30(k, y) is None))
helpA = [k for k, v in lab30.items() if v.get("CategoryGroupID") == 5]
helpB = [k for k, v in lab30.items() if v.get("CategoryGroupID") == 6]
chk("a30.helpA.n", "old help categories", 6, len(helpA))
chk("a30.helpB.n", "new help categories", 9, len(helpB))
for y in [2014, 2022, 2023, 2024]:
    chk(f"a30.helpA.nonmissing.{y}", f"old help non-missing {y}", 6 if y <= 2022 else 0, sum(1 for k in helpA if v30(k, y) is not None))
    chk(f"a30.helpB.nonmissing.{y}", f"new help non-missing {y}", 0 if y <= 2022 else 9, sum(1 for k in helpB if v30(k, y) is not None))
def gsum(gid, y):
    return round(sum(v30(k, y) for k in lab30 if lab30[k].get("CategoryGroupID") == gid and v30(k, y) is not None), 1)
chk("a30.g3.2014", "body-part group sum 2014", 90.0, gsum(3, 2014))
chk("a30.g3.2024", "body-part group sum 2024", 85.0, gsum(3, 2024))
chk("a30.g4.2024", "injury-type group sum 2024", 86.0, gsum(4, 2024))
chk("a30.g7.2024", "absence-duration group sum 2024", 85.0, gsum(7, 2024))
chk("a30.g2.2019", "cause group sum 2019", 92.0, gsum(2, 2019))
chk("a30.g2.2024", "cause group sum 2024", 85.0, gsum(2, 2024))
chk("a30.g5.2014", "old help multi-select sum 2014 > total", 102.0, gsum(5, 2014))
chk("a30.g5.2022", "old help multi-select sum 2022", 96.0, gsum(5, 2022))
chk("a30.g6.2023", "new help multi-select sum 2023", 131.0, gsum(6, 2023))
chk("a30.g6.2024", "new help multi-select sum 2024", 125.0, gsum(6, 2024))
# 2024 breakdown specific values
b24 = {}
for k in lab30:
    if lab30[k].get("CategoryGroupID") in (2, 3, 4, 6, 7):
        vv = v30(k, 2024)
        if vv is not None:
            b24[k] = vv
chk("a30.b24.n", "2024 breakdown non-missing cells", 46, len(b24))
chk("a30.b24.cause.mental", "2024 cause psychological overload", 22.0, b24.get("A044318"))
chk("a30.b24.cause.slip", "2024 cause slip/trip/fall", 12.0, b24.get("A044314"))
chk("a30.b24.cause.physical", "2024 cause physical overload", 12.0, b24.get("A044317"))
chk("a30.b24.body.unknown", "2024 body part unknown", 23.0, b24.get("A044331"))
chk("a30.b24.injury.sprain", "2024 injury sprain/dislocation", 25.0, b24.get("A044335"))
chk("a30.b24.injury.psych", "2024 injury psychological", 26.0, b24.get("A044338"))
chk("a30.b24.dur.4to6", "2024 duration 4-6 days", 16.0, b24.get("A044349"))
chk("a30.b24.help.none", "2024 help none", 11.0, b24.get("A053006"))
chk("a30.b24.help.gp", "2024 help GP", 37.0, b24.get("A052999"))

# 84031
lab31 = labs("84031NED", "Bedrijfskenmerken")
def v31(k, y, mg="MW00000"):
    return val("84031NED", "Bedrijfskenmerken", k, y, mg, "Arbeidsongeval4DagenVerzuimOfMeer_1")
chk("a31.total.same", "84031 total equals 84030 total all years", True, all(v31("T001380", y) == s30[i] for i, y in enumerate(y30)))
size_keys = [k for k in lab31 if k.startswith("WN190") or k in ("WN99999",)]
size_vals = [v31(k, 2024) for k in ["WN19044", "WN19052", "WN19057", "WN19067", "WN19069", "WN99999"]]
chk("a31.size2024", "84031 size classes 2024 incl unknown", [8.0, 27.0, 21.0, 8.0, 21.0, 0.0], size_vals)
chk("a31.size.sum", "84031 size sum 2024", 85.0, round(sum(size_vals), 1))
ind31 = [k for k, v in lab31.items() if v.get("CategoryGroupID") == 2]
chk("a31.industries.n", "84031 industry sections", 21, len(ind31))
chk("a31.ind.sum2024", "84031 industry sum 2024 (U missing)", 83.0, round(sum(v31(k, 2024) or 0 for k in ind31), 1))
chk("a31.hh.2021", "Huishoudens 2021 corrected to 0.0 (shown)", 0.0, v31("440000 ", 2021))
chk("a31.extr.2022", "Extraterritoriale 2022 blank after correction", None, v31("440900 ", 2022))
chk("a31.extr.2023", "Extraterritoriale 2023 blank after correction", None, v31("440900 ", 2023))

# 83731 / 83732
def v87(k, y, mg="MW00000", col="TotaalMetArbeidsongeval_1"):
    return val2("83731NED", "Geslacht", "T001038", "Leeftijd", k, y, mg, col)
zs = [2015, 2017, 2019, 2021, 2023, 2025]
chk("a87.total", "83731 total series", [2.1, 2.1, 2.1, 1.8, 1.9, 2.2], [v87("10000", y) for y in zs])
chk("a87.ci2025", "83731 2025 CI", [1.8, 2.7], [v87("10000", 2025, "MOG0095"), v87("10000", 2025, "MBG0095")])
chk("a87.comp2025", "83731 2025 components", [0.8, 1.2, 0.8], [v87("10000", 2025, "MW00000", "ArbeidsongevalZonderVerzuim_2"), v87("10000", 2025, "MW00000", "ArbeidsongevalMet1DagOfMeerVerzuim_3"), v87("10000", 2025, "MW00000", "ArbeidsongevalMet4DgnOfMeerVerzuim_4")])
for y, gap in [(2015, 0.0), (2017, 0.0), (2019, 0.0), (2021, 0.1), (2023, 0.1), (2025, -0.2)]:
    s = round(v87("10000", y, "MW00000", "ArbeidsongevalZonderVerzuim_2") + v87("10000", y, "MW00000", "ArbeidsongevalMet1DagOfMeerVerzuim_3") - v87("10000", y), 1)
    chk(f"a87.gap.{y}", f"83731 component gap {y}", gap, s)
chk("a87.2015_2023", "83731 2015->2023 pct", -9.52, round((1.9 - 2.1) / 2.1 * 100, 2))
chk("a87.2023_2025", "83731 2023->2025 pct", 15.79, round((2.2 - 1.9) / 1.9 * 100, 2))
chk("a87.ci.2325.overlap", "83731 2023 vs 2025 CI overlap", True, overlap(1.6, 2.4, 1.8, 2.7))
chk("a87.age15_25.missing", "83731 age 15-25 available only 2021 & 2023", [None, None, None, 4.3, 4.5, None], [v87("53050", y) for y in zs])
lab872 = labs("83732NED", "TypeZelfstandigOndernemer")
def v872(k, y):
    return val("83732NED", "TypeZelfstandigOndernemer", k, y, "MW00000", "TotaalMetArbeidsongeval_1")
chk("a87.type2025", "83732 2025 total/no personnel/with personnel", [2.2, 2.3, 2.0], [v872("2021390", 2025), v872("2021391", 2025), v872("2021392", 2025)])
chk("a87.type2025.ownlabor", "83732 2025 own labour", 2.3, v872("2000001", 2025))

# descriptions and metadata
ti = {t: json.loads((CBS / f"{t}_tableinfos.json").read_text(encoding="utf-8")) for t in TABLES}
d83158 = ti["83158NED"].get("Description", "")
d84433 = ti["84433NED"].get("Description", "")
d83731 = ti["83731NED"].get("Description", "")
d84031 = ti["84031NED"].get("Description", "")
chk("desc.83158.2015", "83158 states 2015 measurement improvement", True, "Sinds 2015 is de meting van arbeidsongevallen verbeterd" in d83158 and "extra controle" in d83158)
chk("desc.83158.2022", "83158 states 2022 collection/processing change", True, "Vanaf het verslagjaar 2022" in d83158 and "niet in alle gevallen vergelijkbaar" in d83158)
chk("desc.83158.min100", "83158 states min 100 observations", True, "ten minste 100 waarnemingen" in d83158)
chk("desc.84433.correction", "84433 2024 occupation correction 10 Dec 2025", True, "10 december 2025" in d84433 and "onvolledig bestand" in d84433)
chk("desc.84030.unit", "84030 unit x1000 in props", True, "x 1 000" in (CBS / "84030NED_props.json").read_text(encoding="utf-8"))
chk("desc.84031.correction", "84031 correction note", True, "Extraterritoriale organisaties" in d84031 and "Huishoudens" in d84031)
chk("desc.83731.selectivity", "83731 2025 selectivity correction change", True, "selectiviteit in de respons" in d83731 and "vanaf 2025" in d83731)
chk("desc.83731.minobs", "83731 min obs 200->100 from 2023", True, "van 200 naar 100" in d83731)
chk("desc.83731.injury2019", "83731 injury item stopped 2019", True, "niet meer bevraagd" in d83731)
chk("meta.83158.period", "83158 period 2014-2025", "2014-2025", ti["83158NED"].get("Period"))
chk("meta.84433.period", "84433 period 2014-2025", "2014-2025", ti["84433NED"].get("Period"))
chk("meta.84030.period", "84030 period 2014-2024", "2014-2024", ti["84030NED"].get("Period"))
chk("meta.84031.period", "84031 period 2014-2024", "2014-2024", ti["84031NED"].get("Period"))
chk("meta.83731.period", "83731 period biennial", "2015,2017, 2019, 2021, 2023, 2025", ti["83731NED"].get("Period"))
chk("meta.83158.modified", "83158 modified 2026-04-15", "2026-04-15T06:30:00", ti["83158NED"].get("Modified"))
chk("meta.84433.modified", "84433 modified 2026-04-15", "2026-04-15T06:30:00", ti["84433NED"].get("Modified"))
chk("meta.84030.modified", "84030 modified 2026-01-14", "2026-01-14T06:30:00", ti["84030NED"].get("Modified"))
chk("meta.83731.modified", "83731 modified 2025-07-03", "2025-07-03T06:30:00", ti["83731NED"].get("Modified"))

# cross-table totals
for y in yrs:
    vals = [val("83158NED", "BedrijfstakkenBranchesSBI2008", "T001081", y), val("84433NED", "Beroep", "T001014", y), val2("83052NED", "Geslacht", "T001038", "Leeftijd", "52052", y), val("85568NED", "KenmerkenWerknemers", "T001040", y)]
    chk(f"cross.{y}", f"{y} totals equal across 4 tables", 1, len(set(vals)))

# official docs evidence checks
def _flat(p):
    return re.sub(r'\s+', ' ', (CACHE / p).read_text(encoding="utf-8"))
t22 = _flat("nea2022_onepage.txt")
t24 = _flat("nea2024_onepage.txt")
t25 = _flat("nea2025_onepage.txt")
z25 = _flat("zea2025_methodologie.txt")
esaw = _flat("cbs_esaw_method_page.txt")
eu = _flat("eurostat_hsw_acc7_work_esms_an_1.txt")
news26 = _flat("cbs_news_2026_03.txt")
news24 = _flat("cbs_news_2024_20.txt")
nea21 = _flat("nea2021_methodologie.txt")
chk("doc.nea22.split", "NEA 2022 split-half design", True, "Split-half ontwerp" in t22)
chk("doc.nea22.oversampling", "NEA 2022 removes oversampling young/non-western", True, "Vanaf 2022 wordt dit niet meer gedaan" in t22 and "niet-westerse herkomst" in t22)
chk("doc.nea22.respondents", "NEA 2022 64,700 responses 36.9%", True, "64.700 responsen" in t22 and "36,9%" in t22)
chk("doc.nea22.weighted", "NEA 2022 weighted response 37.0%", True, "37,0%" in t22)
chk("doc.nea22.table911", "NEA 2022 table 9.1.1 1+ day 1.5 1.5 1.2 1.3 1.3", True, "Arbeidsongeval met minimaal 1 dag verzuim 1,5 1,5 1,2 1,3 1,3" in t22.replace("\n", " "))
chk("doc.nea22.table9114", "NEA 2022 table 9.1.1 4+ day 1.1 1.1 0.9 1.0 1.0", True, "Arbeidsongeval met minimaal 4 dagen verzuim 1,1 1,1 0,9 1,0 1,0" in t22.replace("\n", " "))
chk("doc.nea22.weight.oldnew", "NEA 2022 old vs new weighting 1.3/1.3 & 1.0/1.0", True, "Arbeidsongeval met minimaal 1 dag verzuim 1,3 1,3" in t22.replace("\n", " ") and "Arbeidsongeval met minimaal 4 dagen verzuim 1,0 1,0" in t22.replace("\n", " "))
chk("doc.nea22.cluster", "NEA 2022 split-half clusters 1.3/1.3 & 1.0/0.9", True, "Arbeidsongeval met minimaal 1 dag verzuim 1,3 1,3" in t22.replace("\n", " ") and "1,0 0,9" in t22.replace("\n", " "))
chk("doc.nea22.textdetail", "NEA 2022 more detailed injury type from 2022", True, "Vanaf 2022 wordt het soort letsel gedetailleerder uitgevraagd" in t22)
chk("doc.nea22.internet", "NEA 2022 CAWI internet invitation", True, "via internet (cawi)" in t22)
chk("doc.nea24.nochange", "NEA 2024 no comparability changes", True, "In 2024 zijn er geen wijzigingen geweest met gevolgen voor de vergelijkbaarheid" in t24)
chk("doc.nea24.respondents", "NEA 2024 68,369 responses 38.6%", True, "68.369 responsen" in t24 and "38,6%" in t24)
chk("doc.nea24.helpchange", "NEA 2024/2025 documents 2023 medical help answer expansion", True, "antwoordmogelijkheden uitgebreid" in t24 and "medische hulp" in t24)
chk("doc.nea24.placenonresp", "NEA 2024 item non-response place 19%", True, "19 procent" in t24)
chk("doc.nea25.nochange", "NEA 2025 no comparability changes 2024 and 2025", True, "In 2024 en 2025 zijn er geen wijzigingen geweest met gevolgen voor de vergelijkbaarheid" in t25)
chk("doc.nea25.respondents", "NEA 2025 56,851 responses 35.9%", True, "56.851 responsen" in t25 and "35,9%" in t25)
chk("doc.nea25.nooversamp", "NEA 2025 no oversampling primary/secondary education", True, "geen oversampling" in t25)
chk("doc.zea25.6184", "ZEA 2025 6,184 responses 27.2%", True, "6184" in z25 and "27,2%" in z25)
chk("doc.zea25.oversampling", "ZEA 2025 oversampling removed from design", True, "vanaf 2025 de oversampling" in z25)
chk("doc.zea25.weegmodel", "ZEA 2025 weight model adjusted, not comparable", True, "aangepaste set van weegfactoren" in z25 and "niet zonder meer vergelijkbaar" in z25)
chk("doc.zea25.oldnewtest", "ZEA 2025 new model tested on ZEA 2023", True, "vooraf getoetst op de ZEA 2023 data" in z25)
chk("doc.esaw.nea", "CBS ESAW method page non-fatal 3+ days based on NEA", True, "drie of meer dagen verzuim zijn gebaseerd op de Nationale" in esaw)
chk("doc.esaw.paper", "CBS ESAW method page says internet or paper", True, "via internet of op papier" in esaw)
chk("doc.eurostat.phases", "Eurostat annex three phases NL transmission", True, "Three phases in Dutch data transmission" in eu and "Data 2005 to now were micro data based on the Dutch Working Conditions Survey" in eu)
chk("doc.news26.headline", "CBS news 2026-01-14: 2024 2.4% vs 2023 2.7%", True, "In 2024 had 2,4 procent" in news26 and "In 2023 was dat nog 2,7 procent" in news26)
chk("doc.news26.series", "CBS news 2026 table 2015-2024 matches", True, "2015 3,0 2,1 0,9" in news26 and "2024 2,4 1,5 0,9" in news26)
chk("doc.news24.medical", "CBS news 2024-05-14 medical help categories 2023", True, "Medische hulp bij meest recente arbeidsongeval, 2023" in news24 and "Geen medische hulp gehad 32,4" in news24)
chk("doc.nea21.module", "NEA 2021 module 2.2.10 work accidents", True, "2.2.10" in nea21 and "woon-werkverkeer niet" in nea21)
chk("doc.nea21.reference", "NEA 2021 excludes accidents >12 months and commuting", True, "woon-werkverkeer" in nea21 and "langer dan twaalf maanden" in nea21)

summary = {"n_assertions": len(ASSERTS), "n_pass": sum(1 for a in ASSERTS if a["pass"]), "n_fail": sum(1 for a in ASSERTS if not a["pass"]), "assertions": ASSERTS}
OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print("CHECKS", summary["n_pass"], "/", summary["n_assertions"], "fail", summary["n_fail"])
print("sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
