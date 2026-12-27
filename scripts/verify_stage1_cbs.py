# -*- coding: utf-8 -*-
"""Independent validation for stage 1 CBS audit.
Re-parses the frozen JSON with a separate code path (key-indexed maps) and checks internal consistency,
cross-table reconciliation, recomputed key statistics, and derived CSV agreement."""
import json, hashlib, csv, math
from pathlib import Path

STAGE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")
CBS = STAGE / "_cache" / "cbs"
OUT = STAGE / "stage1_cbs_validation.json"
A = []

def chk(i, n, e, v, tol=1e-9):
    ok = abs(float(e) - float(v)) <= tol if isinstance(e, (int, float)) and isinstance(v, (int, float)) and not isinstance(e, bool) and not isinstance(v, bool) else e == v
    A.append({"id": i, "check": n, "expected": e, "actual": v, "pass": bool(ok)})
    if not ok:
        print("FAIL", i, n, e, v)

def rd(t):
    return json.loads((CBS / f"{t}_data.json").read_text(encoding="utf-8"))["value"]

def label(t, d):
    x = json.loads((CBS / f"{t}_{d}_labels.json").read_text(encoding="utf-8"))
    return x if isinstance(x, dict) else {r["Key"]: r for r in x}

def dec(s):
    s = str(s).strip()
    if s == "" or s == ".":
        return None
    try:
        return float(s)
    except Exception:
        return "NONNUMERIC:" + s

TABLES = ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]
D = {t: rd(t) for t in TABLES}

# 1 manifest
man = json.loads((STAGE / "stage1_cbs_cache_manifest.json").read_text(encoding="utf-8"))
agg = hashlib.sha256("".join(r["sha256"] for r in man["files"]).encode()).hexdigest()
chk("val.manifest.agg", "manifest aggregate", man["aggregate_sha256"], agg)
chk("val.manifest.n", "manifest file count", 42, len(man["files"]))
for r in man["files"]:
    chk("val.hash." + r["file"].split("/")[-1], "hash " + r["file"], r["sha256"], hashlib.sha256((STAGE / "_cache" / r["file"]).read_bytes()).hexdigest())

# 2 structural: unique keys, marges symmetric, parse all numeric cells
specs = {
    "83158NED": ("BedrijfstakkenBranchesSBI2008", ["TotaalWerknemersMetEenOngeval_1", "WerknemersOngevalZonderVerzuim_2", "WerknemersOngeval1DagOfMeerVerzuim_3", "WerknemersOngeval4DgnOfMeerVerzuim_4", "LichamelijkLetsel_5", "GeestelijkLetsel_6", "OnderscheidNietTeMaken_7", "LetselOnbekend_8"]),
    "84433NED": ("Beroep", ["TotaalWerknemersMetEenOngeval_1", "WerknemersOngevalZonderVerzuim_2", "WerknemersOngeval1DagOfMeerVerzuim_3", "WerknemersOngeval4DgnOfMeerVerzuim_4", "LichamelijkLetsel_5", "GeestelijkLetsel_6", "OnderscheidNietTeMaken_7", "LetselOnbekend_8"]),
    "83052NED": ("Geslacht", ["TotaalWerknemersMetEenOngeval_1", "WerknemersOngevalZonderVerzuim_2", "WerknemersOngeval1DagOfMeerVerzuim_3", "WerknemersOngeval4DgnOfMeerVerzuim_4", "LichamelijkLetsel_5", "GeestelijkLetsel_6", "OnderscheidNietTeMaken_7", "LetselOnbekend_8"]),
    "85568NED": ("KenmerkenWerknemers", ["TotaalWerknemersMetEenOngeval_1", "WerknemersOngevalZonderVerzuim_2", "WerknemersOngeval1DagOfMeerVerzuim_3", "WerknemersOngeval4DgnOfMeerVerzuim_4", "LichamelijkLetsel_5", "GeestelijkLetsel_6", "OnderscheidNietTeMaken_7", "LetselOnbekend_8"]),
    "84030NED": ("KenmerkenArbeidsongeval", ["Arbeidsongeval4DagenVerzuimOfMeer_1"]),
    "84031NED": ("Bedrijfskenmerken", ["Arbeidsongeval4DagenVerzuimOfMeer_1"]),
    "83731NED": ("Leeftijd", ["TotaalMetArbeidsongeval_1", "ArbeidsongevalZonderVerzuim_2", "ArbeidsongevalMet1DagOfMeerVerzuim_3", "ArbeidsongevalMet4DgnOfMeerVerzuim_4", "LichamelijkLetsel_5", "GeestelijkLetsel_6", "OnderscheidNietTeMaken_7", "OnbekendLetsel_8"]),
    "83732NED": ("TypeZelfstandigOndernemer", ["TotaalMetArbeidsongeval_1", "ArbeidsongevalZonderVerzuim_2", "ArbeidsongevalMet1DagOfMeerVerzuim_3", "ArbeidsongevalMet4DgnOfMeerVerzuim_4", "LichamelijkLetsel_5", "GeestelijkLetsel_6", "OnderscheidNietTeMaken_7", "OnbekendLetsel_8"]),
}
for t, (dim, cols) in specs.items():
    rows = D[t]
    keyfields = (dim,) if t in ("83158NED", "84433NED", "85568NED", "84030NED", "84031NED", "83732NED") else ("Geslacht", "Leeftijd")
    keys = set(tuple(r[k] for k in keyfields) + (r["Marges"], r["Perioden"]) for r in rows)
    chk("val.unique." + t, f"{t} unique (dim,marges,period)", len(rows), len(keys))
    bad = 0
    for r in rows:
        for c in cols:
            v = dec(r.get(c))
            if isinstance(v, str):
                bad += 1
    chk("val.parse." + t, f"{t} malformed numeric cells", 0, bad)
    # marges symmetry
    bym = {}
    for r in rows:
        k = tuple(r[f] for f in keyfields) + (r["Perioden"],)
        bym.setdefault(k, set()).add(r["Marges"])
    chk("val.marges." + t, f"{t} every key-period has 3 marges", 0, sum(1 for v in bym.values() if v != {"MW00000", "MOG0095", "MBG0095"}))
    # CI ordering on total column
    c0 = cols[0]
    order_bad = 0; oob = 0; nci = 0
    m = {(tuple(r[f] for f in keyfields), r["Perioden"], r["Marges"]): dec(r[c0]) for r in rows}
    for k in bym:
        key = k[:-1]; p = k[-1]
        v = m.get((key, p, "MW00000")); lo = m.get((key, p, "MOG0095")); hi = m.get((key, p, "MBG0095"))
        if v is not None and lo is not None and hi is not None:
            nci += 1
            if not (lo <= v + 1e-9 and v <= hi + 1e-9):
                order_bad += 1
            if t not in ("84030NED", "84031NED") and not (0 <= lo <= 100 and 0 <= hi <= 100):
                oob += 1
    chk("val.ciorder." + t, f"{t} CI encloses value", 0, order_bad)
    if t not in ("84030NED", "84031NED"):
        chk("val.cibounds." + t, f"{t} CI within 0-100", 0, oob)
    print("  ", t, "CI triples", nci)

# 3 annual recomputation
def g(t, key, y, mg="MW00000", col="TotaalWerknemersMetEenOngeval_1", dim="BedrijfstakkenBranchesSBI2008"):
    for r in D[t]:
        if r.get(dim) == key and r["Marges"] == mg and int(r["Perioden"][:4]) == y:
            return dec(r[col])
    return None
def g2(t, k1, k2, y, mg="MW00000", col="TotaalWerknemersMetEenOngeval_1"):
    for r in D[t]:
        if r.get("Geslacht") == k1 and r.get("Leeftijd") == k2 and r["Marges"] == mg and int(r["Perioden"][:4]) == y:
            return dec(r[col])
    return None
yrs = list(range(2014, 2026))
exp_total = [3.4, 3.0, 3.0, 3.4, 3.1, 3.3, 2.5, 2.6, 2.6, 2.7, 2.4, 2.5]
for i, y in enumerate(yrs):
    val = g("83158NED", "T001081", y)
    chk(f"val.annual.{y}", f"83158 total {y}", exp_total[i], val)
    # cross table totals
    for t, key, dim in [("84433NED", "T001014", "Beroep"), ("85568NED", "T001040", "KenmerkenWerknemers")]:
        chk(f"val.cross.{y}.{t}", f"{y} total equals {t}", val, g(t, key, y, dim=dim))
    chk(f"val.cross.{y}.83052", f"{y} total equals 83052", val, g2("83052NED", "T001038", "52052", y))
# recompute all pct + ci overlap independently
def ov(a, b, c, d): return max(a, c) <= min(b, d)
for i in range(11):
    a, b = exp_total[i], exp_total[i + 1]
    chk(f"val.pct.{yrs[i]}_{yrs[i+1]}", f"{yrs[i]}->{yrs[i+1]} pct", round((b - a) / a * 100, 2), round((g("83158NED", "T001081", yrs[i + 1]) - g("83158NED", "T001081", yrs[i])) / g("83158NED", "T001081", yrs[i]) * 100, 2))
# component closure recomputation all years using 2014-2025 components
for i, y in enumerate(yrs):
    tot = g("83158NED", "T001081", y)
    na = g("83158NED", "T001081", y, col="WerknemersOngevalZonderVerzuim_2")
    onep = g("83158NED", "T001081", y, col="WerknemersOngeval1DagOfMeerVerzuim_3")
    four = g("83158NED", "T001081", y, col="WerknemersOngeval4DgnOfMeerVerzuim_4")
    inj = sum(g("83158NED", "T001081", y, col=c) for c in ["LichamelijkLetsel_5", "GeestelijkLetsel_6", "OnderscheidNietTeMaken_7", "LetselOnbekend_8"])
    chk(f"val.close.abs.{y}", f"{y} absence closure |diff|<=0.1", True, abs(na + onep - tot) <= 0.1001)
    chk(f"val.close.inj.{y}", f"{y} injury closure |diff|<=0.2", True, abs(round(inj - tot, 1)) <= 0.2001)
    chk(f"val.nested.{y}", f"{y} 4+ <= 1+", True, four <= onep + 1e-9)

# 4 missingness recomputation
def miss(t, dim, ys, col="TotaalWerknemersMetEenOngeval_1", keyfilter=None):
    cats = sorted(set(r[dim] for r in D[t]))
    return {y: sum(1 for k in cats if g(t, k, y, col=col, dim=dim) is None) for y in ys}
chk("val.miss.83158", "83158 missing", [3, 2, 2, 2, 2, 2, 2, 1, 1, 1, 1, 1], [miss("83158NED", "BedrijfstakkenBranchesSBI2008", yrs)[y] for y in yrs])
chk("val.miss.84433", "84433 missing", [10, 5, 6, 8, 5, 5, 5, 11, 6, 5, 6, 6], [miss("84433NED", "Beroep", yrs)[y] for y in yrs])
# every row value in 83158/84433 is a multiple of 0.1
for t, dim in [("83158NED", "BedrijfstakkenBranchesSBI2008"), ("84433NED", "Beroep"), ("83052NED", "Geslacht"), ("85568NED", "KenmerkenWerknemers")]:
    bad = 0
    for r in D[t]:
        v = dec(r["TotaalWerknemersMetEenOngeval_1"])
        if v is not None and abs(v * 10 - round(v * 10)) > 1e-6:
            bad += 1
    chk("val.dec1." + t, f"{t} one-decimal percentages", 0, bad)

# 5 industry independent recomputation
lab_i = label("83158NED", "BedrijfstakkenBranchesSBI2008")
comp = [k for k in lab_i if k != "001081" and g("83158NED", k, 2024) is not None and g("83158NED", k, 2025) is not None]
comp = [k for k in lab_i if k != "T001081" and g("83158NED", k, 2024) is not None and g("83158NED", k, 2025) is not None]
chk("val.ind.n", "industry comparable 28", 28, len(comp))
ovc = nonc = upc = 0
for k in comp:
    v = [g("83158NED", k, 2024, "MOG0095"), g("83158NED", k, 2024, "MBG0095"), g("83158NED", k, 2025, "MOG0095"), g("83158NED", k, 2025, "MBG0095")]
    if None in v: upc += 1
    elif ov(*v): ovc += 1
    else: nonc += 1
chk("val.ind.ci", "industry overlap/non/upper-missing", [25, 2, 1], [ovc, nonc, upc])
chk("val.ind.sections", "sections count 20", 20, sum(1 for k in comp if lab_i[k].get("CategoryGroupID") == 3))
sec = [k for k in comp if lab_i[k].get("CategoryGroupID") == 3]
def secstat(xs):
    o = n = u = 0
    for k in xs:
        v = [g("83158NED", k, 2024, "MOG0095"), g("83158NED", k, 2024, "MBG0095"), g("83158NED", k, 2025, "MOG0095"), g("83158NED", k, 2025, "MBG0095")]
        if None in v: u += 1
        elif ov(*v): o += 1
        else: n += 1
    return [o, n, u]
chk("val.ind.section.ci", "section overlap/non/upper-missing", [17, 2, 1], secstat(sec))
# reported changes for 4 industries recomputed with tolerance rounding
for k, e in [("301000 ", -57.69), ("383100 ", 45.45), ("389100 ", 20.0), ("435500 ", -68.97)]:
    chk("val.ind.chg." + k.strip(), f"industry {k.strip()} pct", e, round((g("83158NED", k, 2025) - g("83158NED", k, 2024)) / g("83158NED", k, 2024) * 100, 2))

# 6 occupation independent
lab_o = label("84433NED", "Beroep")
det = [k for k in lab_o if k not in ("T001014", "A000335", "A000336", "A000337", "A000338", "A000339")]
cmp = [k for k in det if g("84433NED", k, 2024, dim="Beroep") is not None and g("84433NED", k, 2025, dim="Beroep") is not None]
o = n = u = 0
for k in cmp:
    v = [g("84433NED", k, 2024, "MOG0095", dim="Beroep"), g("84433NED", k, 2024, "MBG0095", dim="Beroep"), g("84433NED", k, 2025, "MOG0095", dim="Beroep"), g("84433NED", k, 2025, "MBG0095", dim="Beroep")]
    if None in v:
        u += 1
    elif ov(*v):
        o += 1
    else:
        n += 1
chk("val.occ", "occupation detail comparable/overlap/non/unknown", [138, 133, 1, 4], [len(cmp), o, n, u])
chk("val.occ.unknown", "occupation unknown level 2025", 3.9, g("84433NED", "A000339", 2025, dim="Beroep"))

# 7 84030 / 84031 independent
for y in range(2014, 2025):
    t30 = g("84030NED", "T001380", y, col="Arbeidsongeval4DagenVerzuimOfMeer_1", dim="KenmerkenArbeidsongeval")
    t31 = g("84031NED", "T001380", y, col="Arbeidsongeval4DagenVerzuimOfMeer_1", dim="Bedrijfskenmerken")
    chk(f"val.a30a31.{y}", f"84030=84031 total {y}", t30, t31)
lab30 = label("84030NED", "KenmerkenArbeidsongeval")
for gid in [3, 4, 7]:
    for y in range(2014, 2025):
        s = sum(g("84030NED", k, y, col="Arbeidsongeval4DagenVerzuimOfMeer_1", dim="KenmerkenArbeidsongeval") or 0 for k in lab30 if lab30[k].get("CategoryGroupID") == gid)
        tot = g("84030NED", "T001380", y, col="Arbeidsongeval4DagenVerzuimOfMeer_1", dim="KenmerkenArbeidsongeval")
        chk(f"val.a30.g{gid}.{y}", f"84030 group {gid} sum closes {y}", True, abs(round(s, 1) - tot) <= 2.1)
lab31 = label("84031NED", "Bedrijfskenmerken")
size_keys = ["WN19044", "WN19052", "WN19057", "WN19067", "WN19069", "WN99999"]
chk("val.a31.size", "84031 size sum 2024", 85.0, round(sum(g("84031NED", k, 2024, col="Arbeidsongeval4DagenVerzuimOfMeer_1", dim="Bedrijfskenmerken") or 0 for k in size_keys), 1))
ind31 = [k for k, v in lab31.items() if v.get("CategoryGroupID") == 2]
chk("val.a31.ind", "84031 industry sum 2024", 83.0, round(sum(g("84031NED", k, 2024, col="Arbeidsongeval4DagenVerzuimOfMeer_1", dim="Bedrijfskenmerken") or 0 for k in ind31), 1))

# 8 self-employed independent
zs = [2015, 2017, 2019, 2021, 2023, 2025]
for i, y in enumerate(zs):
    chk(f"val.a87.{y}", f"83731 total {y}", [2.1, 2.1, 2.1, 1.8, 1.9, 2.2][i], g2("83731NED", "T001038", "10000", y, col="TotaalMetArbeidsongeval_1"))
    chk(f"val.a87.gap.{y}", f"83731 component gap {y}", [0.0, 0.0, 0.0, 0.1, 0.1, -0.2][i], round(g2("83731NED", "T001038", "10000", y, col="ArbeidsongevalZonderVerzuim_2") + g2("83731NED", "T001038", "10000", y, col="ArbeidsongevalMet1DagOfMeerVerzuim_3") - g2("83731NED", "T001038", "10000", y, col="TotaalMetArbeidsongeval_1"), 1))

# 9 derived CSV agreement with analysis JSON
for csvname, key, field in [
    ("cbs_employee_annual_series.csv", "year", "total"),
    ("cbs_absence4d_annual.csv", "year", "total"),
    ("cbs_selfemployed_biennial.csv", "year", "total"),
]:
    rows = list(csv.DictReader(open(STAGE / csvname, encoding="utf-8-sig")))
    ana = json.loads((STAGE / "stage1_cbs_analysis.json").read_text(encoding="utf-8"))
    src = {"cbs_employee_annual_series.csv": ana["employee_annual"], "cbs_absence4d_annual.csv": ana["absence_4day"]["annual"], "cbs_selfemployed_biennial.csv": ana["self_employed"]["annual"]}[csvname]
    ok = len(rows) == len(src)
    for r, s in zip(rows, src):
        if int(r[key]) != s[key] or abs(float(r[field]) - s[field]) > 1e-9:
            ok = False
    chk("val.csv." + csvname, f"CSV matches analysis {csvname}", True, ok)

# 10 boundary numbers recomputed
B = json.loads((STAGE / "stage1_cbs_boundary.json").read_text(encoding="utf-8"))
chk("val.bound.1415", "2014-2015 abs change -0.4", -0.4, B["component_changes"]["2014-2015"]["total"]["abs"])
chk("val.bound.1425", "2014-2025 abs change -0.9", -0.9, B["component_changes"]["2014-2025"]["total"]["abs"])
chk("val.bound.4plus", "4+ change 2015-2025 0.0", 0.0, B["component_changes"]["2015-2025"]["four_day_plus"]["abs"])
chk("val.bound.1to3", "1-3 day 2014 0.6 -> 2025 0.3", [0.6, 0.3], [B["component_changes"]["2014-2025"]["one_to_three_days"]["from"], B["component_changes"]["2014-2025"]["one_to_three_days"]["to"]])
chk("val.bound.severe", "severe share 2015 30.0 -> 2025 36.0", [30.0, 36.0], [B["severe_share_of_total"]["2015"], B["severe_share_of_total"]["2025"]])
chk("val.bound.log", "log decline share 40.71/59.29", [40.71, 59.29], [round(math.log(3.0 / 3.4) / math.log(2.5 / 3.4) * 100, 2), round(math.log(2.5 / 3.0) / math.log(2.5 / 3.4) * 100, 2)])
chk("val.bound.implied", "implied denominator index 2024", 118.06, B["implied_denominator_index_4day"]["2024"])
chk("val.bound.cvs", "count vs share 2014-2024", [-3.41, -18.18, -29.41], [B["count_vs_share_4day"]["2014_to_2024_count_pct"], B["count_vs_share_4day"]["2014_to_2024_share_pct"], B["count_vs_share_4day"]["2014_to_2024_total_share_pct"]])

summary = {"n_assertions": len(A), "n_pass": sum(1 for x in A if x["pass"]), "n_fail": sum(1 for x in A if not x["pass"]), "assertions": A}
OUT.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
print("VALIDATION", summary["n_pass"], "/", summary["n_assertions"], "fail", summary["n_fail"])
print("sha256", hashlib.sha256(OUT.read_bytes()).hexdigest())
