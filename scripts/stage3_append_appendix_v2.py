# -*- coding: utf-8 -*-
"""Create Appendix_en_v2_AWEH.md from v1 by appending response tables:
A9 naive vs audited reading, A10 industry 2024-2025 category-level estimates,
A11 occupation levels, plus supplementary CSVs S1-S3."""
import csv
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S1 = ROOT / "论文流水线" / "阶段1-B-工作事故调查测量审计"
S2 = ROOT / "论文流水线" / "阶段2-B-工作事故调查测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-工作事故调查测量审计"

base = (S3 / "Appendix_en_v1_AWEH.md").read_text(encoding="utf-8").rstrip() + "\n"
L = [base]


def A(x):
    L.append(x)


A("")
A("## Table A9. Naive news-release reading versus audited reading")
A("")
A("| Item | Naive news-release reading | Audited reading | Evidence |")
A("|---|---|---|---|")
rows_a9 = [
    ("2014-2025 change", "3.4% to 2.5%, one continuous decline (-26.47%)",
     "2014-2015 step -0.4 pp (-11.76%) coincides with a documented measurement improvement and accounts for 40.71% of the log decline; 2015-2025 change -16.67%",
     "Table 1; Table 2; Results"),
    ("2019-2020 change", "Part of the decline", "-0.8 pp (-24.24%), CIs non-overlapping; not listed as a measurement change; count 93 to 77 thousand (-17.2%); cause not separable",
     "Table 2; Results"),
    ("Four-day-or-longer series", "Count 85 thousand in 2024, almost unchanged from 88 thousand in 2014",
     "Count -3.41% (CIs overlapping); proportion 1.1% to 0.9% (-18.18%); implied relative employee denominator index 118.06 in 2024 (range 105.5 to 132.2 under rounding); the two series are not interchangeable",
     "Figure 2; Results; S8"),
    ("2022 NEA redesign", "Not mentioned",
     "No visible step at the total (2.6% in both 2021 and 2022); documentation states figures from 2022 may not in all cases be comparable with 2021 and earlier",
     "Table 2; Methods"),
    ("2024 occupational correction", "Not mentioned",
     "84433NED 2024 occupational figures corrected on 10 December 2025; pre-correction values unpublished; magnitude not quantified",
     "Table 2; Results"),
    ("2025 self-employed series", "2.2%, above 1.9% in 2023",
     "+0.3 pp (+15.79%, CIs overlapping); selectivity correction changed in 2025; reported descriptively only",
     "Table 2; Results"),
    ("Industry changes", "Small-category jumps read as safety differences",
     "2024-2025: 28 categories with point estimates, 27 with complete intervals, 25 overlapping; jumps occur in small categories with wide intervals; no ranking",
     "Results; Table A10"),
    ("Missing and suppressed data", "Not mentioned",
     "Suppression below 100 observations; 2014-2016 accident reasons absent; medical-help categories changed from six to nine in 2023 and the multiple-response block cannot be reconciled with the total",
     "Table 3; Table A4b; Table A6"),
]
for row in rows_a9:
    A("| " + " | ".join(row) + " |")
A("")
A('Note: "Naive news-release reading" paraphrases the CBS news release of 14 January 2026 [3] as a comparison benchmark; the audited reading is computed from the frozen StatLine tables. This table responds to Gate B v1 P1 (explicit naive-versus-audited comparison).')
A("")

# Table A10: industry 2024-2025 category-level estimates and intervals
ind = list(csv.DictReader(open(S2 / "industry_2024_2025_panel.csv", encoding="utf-8-sig")))
A("## Table A10. Industry categories with point estimates in 2024 and 2025: estimates, 95% intervals and overlap (83158NED)")
A("")
A("| Key | Category | 2024 % (95% CI) | 2025 % (95% CI) | Change (pp) | Change (%) | Overlap |")
A("|---|---|---|---:|---:|---:|---|")
for r in ind:
    ci24 = f"{r['lo_from']}-{r['hi_from']}"
    if r["hi_to"]:
        ci25 = f"{r['lo_to']}-{r['hi_to']}"
    else:
        ci25 = f"{r['lo_to']}-n.a."
    ov = "Yes" if r["overlap"] == "True" else ("No" if r["overlap"] == "False" else "n.a. (missing bound)")
    A(f"| {r['key']} | {r['title']} | {r['v_from']} ({ci24}) | {r['v_to']} ({ci25}) | {r['abs_change']} | {r['pct_change']} | {ov} |")
A("")
A("Note: 28 categories had point estimates in both years (20 SBI major classes and 8 aggregates); 27 had complete intervals, of which 25 overlapped; two did not overlap (O and P) and one had a missing 2025 upper bound (L). Category-level estimates for 2014-2025 are provided in Supplementary Table S2. This table responds to Gate B v1 P1 (reproducibility of overlap counts).")
A("")

# Table A11: occupation levels
lvl = list(csv.DictReader(open(S2 / "occupation_levels_panel.csv", encoding="utf-8-sig")))
data = {}
for r in lvl:
    data.setdefault(r["level_title"], {})[int(r["year"])] = r


def overlap(a, b):
    lo1, hi1 = float(a["lo"]), float(a["hi"])
    lo2, hi2 = float(b["lo"]), float(b["hi"])
    return not (hi1 < lo2 or hi2 < lo1)


A("## Table A11. Occupational level categories: estimates, 95% intervals and overlap (84433NED)")
A("")
A("| Level | 2014 % (95% CI) | 2024 % (95% CI) | 2025 % (95% CI) | Change 2014-2025 (%) | Overlap 2014-2025 | Overlap 2024-2025 |")
A("|---|---|---|---|---:|---|---|")
order = ["Totaal", "Beroepsniveau 1 (ISCO 2008)", "Beroepsniveau 2 (ISCO 2008)", "Beroepsniveau 3 (ISCO 2008)",
         "Beroepsniveau 4 (ISCO 2008)", "Beroepsniveau onbekend (ISCO 2008)"]
for lab in order:
    d = data[lab]
    v14, v24, v25 = float(d[2014]["value"]), float(d[2024]["value"]), float(d[2025]["value"])
    pct = (v25 - v14) / v14 * 100
    A(f"| {lab} | {d[2014]['value']} ({d[2014]['lo']}-{d[2014]['hi']}) | {d[2024]['value']} ({d[2024]['lo']}-{d[2024]['hi']}) | {d[2025]['value']} ({d[2025]['lo']}-{d[2025]['hi']}) | {pct:+.2f} | {'Yes' if overlap(d[2014], d[2025]) else 'No'} | {'Yes' if overlap(d[2024], d[2025]) else 'No'} |")
A("")
A("Note: Percentages are the work-accident proportion within each occupational level, not shares of the total. Levels 1-4 and the unknown level: over 2014-2025 the unknown level rose from 3.2% to 3.9% (+21.87%) and levels 2, 3 and 4 declined (-21.74%, -32.35% and -33.33%) with non-overlapping intervals; between 2024 and 2025 all five levels overlapped. Detailed occupation table: of 144 categories, 138 were comparable in 2024-2025, 134 had complete intervals, 133 overlapped and one did not (primary school teachers, code 0114, 1.3% [1.0-1.7] to 2.8% [1.9-4.2]); all 1,728 category-year rows are provided in the public repository panel `occupation_detail_panel.csv` and Supplementary Table S3. This table responds to Gate B v1 P1.")
A("")

(S3 / "Appendix_en_v2_AWEH.md").write_text("\n".join(L) + "\n", encoding="utf-8")

# Supplementary CSVs S1-S3
out = S3 / "Supplementary_Tables"
out.mkdir(exist_ok=True)
# S1: industry 2024-2025 panel (renamed columns for clarity)
with open(out / "Supplementary_Table_S1_industry_2024_2025.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["key", "category", "group", "value_2024", "ci_lo_2024", "ci_hi_2024",
                "value_2025", "ci_lo_2025", "ci_hi_2025", "abs_change_pp", "pct_change", "overlap", "incomplete_ci"])
    for r in ind:
        w.writerow([r["key"], r["title"], r["gid"], r["v_from"], r["lo_from"], r["hi_from"],
                    r["v_to"], r["lo_to"], r["hi_to"], r["abs_change"], r["pct_change"],
                    "Yes" if r["overlap"] == "True" else ("No" if r["overlap"] == "False" else "n.a."),
                    "Yes" if not r["hi_to"] else "No"])
# S2: industry 2014-2025 category-level estimates from annual panel
ann = list(csv.DictReader(open(S2 / "industry_annual_panel.csv", encoding="utf-8-sig")))
by = {}
for r in ann:
    by.setdefault(r["key"], {"title": r["title"], "gid": r["gid"]})[int(r["year"])] = r
with open(out / "Supplementary_Table_S2_industry_2014_2025.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["key", "category", "group", "value_2014", "ci_lo_2014", "ci_hi_2014",
                "value_2025", "ci_lo_2025", "ci_hi_2025", "complete_ci", "overlap_2014_2025"])
    for k, d in by.items():
        r14, r25 = d.get(2014), d.get(2025)
        if r14 and r25 and not r14["missing"] and not r25["missing"]:
            complete = all([r14["lo"], r14["hi"], r25["lo"], r25["hi"]])
            if complete:
                l1, h1, l2, h2 = float(r14["lo"]), float(r14["hi"]), float(r25["lo"]), float(r25["hi"])
                ov = "Yes" if not (h1 < l2 or h2 < l1) else "No"
                w.writerow([k, d["title"], d["gid"], r14["value"], r14["lo"], r14["hi"], r25["value"],
                            r25["lo"], r25["hi"], "Yes", ov])
            else:
                w.writerow([k, d["title"], d["gid"], r14["value"], r14["lo"], r14["hi"], r25["value"],
                            r25["lo"], r25["hi"], "No", "n.a."])
# S3: occupation detail 2024-2025 (from occupation_detail_panel)
det = list(csv.DictReader(open(S2 / "occupation_detail_panel.csv", encoding="utf-8-sig")))
d24 = {r["key"]: r for r in det if r["year"] == "2024"}
d25 = {r["key"]: r for r in det if r["year"] == "2025"}
with open(out / "Supplementary_Table_S3_occupation_detail_2024_2025.csv", "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["key", "occupation", "value_2024", "ci_lo_2024", "ci_hi_2024", "value_2025", "ci_lo_2025", "ci_hi_2025",
                "comparable", "complete_ci", "overlap_2024_2025"])
    for k in sorted(set(d24) | set(d25)):
        r24, r25 = d24.get(k), d25.get(k)
        name = (r25 or r24)["title"]
        comparable = bool(r24 and r25 and not r24["missing"] and not r25["missing"])
        if comparable:
            complete = all([r24["lo"], r24["hi"], r25["lo"], r25["hi"]])
            ov = "n.a."
            if complete:
                l1, h1, l2, h2 = float(r24["lo"]), float(r24["hi"]), float(r25["lo"]), float(r25["hi"])
                ov = "Yes" if not (h1 < l2 or h2 < l1) else "No"
            w.writerow([k, name, r24["value"], r24["lo"], r24["hi"], r25["value"], r25["lo"], r25["hi"],
                        "Yes", "Yes" if complete else "No", ov])
        else:
            w.writerow([k, name, (r24 or {}).get("value", ""), (r24 or {}).get("lo", ""), (r24 or {}).get("hi", ""),
                        (r25 or {}).get("value", ""), (r25 or {}).get("lo", ""), (r25 or {}).get("hi", ""),
                        "No", "No", "n.a."])
print("appendix v2 lines", len(L), "chars", sum(len(x) + 1 for x in L))
print("supp csvs", sorted(p.name for p in out.iterdir()))
