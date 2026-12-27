# -*- coding: utf-8 -*-
"""Generate Appendix_en_v1_AWEH.md (Tables A1-A7) from results_stage2.json."""
import json, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = ROOT / "论文流水线" / "阶段2-B-工作事故调查测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-工作事故调查测量审计"
j = json.load(open(S2 / "results_stage2.json", encoding="utf-8"))
L = []
A = L.append

A("# Appendix. Supplementary tables for the measurement audit of the Dutch work-accident series, 2014-2025")
A("")
A("These appendix tables reproduce the derived values behind the manuscript from the frozen CBS StatLine tables. All percentages are as published or derived from published values; suppressed cells were not imputed.")
A("")
A("## Table A1. Employee work-accident proportion and components, 2014-2025 (83158NED)")
A("")
A("| Year | Total | 95% CI | No absence | 1 day or more | 4 days or more | 1-3 days | 4+ share (%) | Physical | Mental | Undistinguished | Unknown | Absence sum | Injury sum | Gap absence | Gap injury |")
A("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
for r in j["employee_annual"]:
    A("| %d | %.1f | %.1f-%.1f | %.1f | %.1f | %.1f | %.1f | %.2f | %.1f | %.1f | %.1f | %.1f | %.1f | %.1f | %+.1f | %+.1f |" % (
        r["year"], r["total"], r["total_lo"], r["total_hi"], r["no_absence"], r["one_day_plus"],
        r["four_day_plus"], r["one_to_three_day"], r["four_day_share_of_total_pct"], r["physical"],
        r["mental"], r["undistinguished"], r["unknown_injury"], r["comp_sum_absence"], r["comp_sum_injury"],
        r["gap_absence_vs_total"], r["gap_injury_vs_total"]))
A("")
A("Note: Gaps are component sum minus total (percentage points). Values are rounded to one decimal; component sums may differ from the total by 0.1-0.2 because of rounding.")
A("")

A("## Table A2. Log-linear trend models")
A("")
A("| Series and window | Annual change (%) | 95% CI (%) | p value | R-squared | n |")
A("|---|---:|---|---:|---:|---:|")
names = [("total_2014_2025", "Total proportion, 2014-2025"), ("total_2015_2025", "Total proportion, 2015-2025"),
         ("total_2014_2019", "Total proportion, 2014-2019"), ("total_2021_2025", "Total proportion, 2021-2025"),
         ("four_day_plus_2014_2025", "4+ days, 2014-2025"), ("one_day_plus_2014_2025", "1+ days, 2014-2025"),
         ("no_absence_2014_2025", "No absence, 2014-2025"), ("absence4d_count_2014_2024", "4+ day absence count, 2014-2024")]
for k, lab in names:
    t = j["trend_models"][k]
    A("| %s | %+.3f | %.3f to %.3f | %.3g | %.3f | %d |" % (
        lab, t["annual_pct_change"], t["ci95_annual_pct"][0], t["ci95_annual_pct"][1], t["p_value"], t["r_squared"], t["n"]))
t = j["trend_models"]["four_day_share_linear_2014_2025"]
A("| 4+ share of total (pp/year), 2014-2025 | %+.4f | %.4f to %.4f | %.5f | %.4f | %d |" % (
    t["slope_per_year"], t["ci95"][0], t["ci95"][1], t["p_value"], t["r_squared"], t["n"]))
A("")
A("Note: OLS on log(annual value) against year, HC1 standard errors. The linear model for the 4+ share is in percentage points per year. The 4+ count model covers 2014-2024 (n = 11).")
A("")

A("## Table A3. Endpoint and reference-year pairs, total proportion")
A("")
A("| Pair | From | To | Change (pp) | Change (%) | From 95% CI | To 95% CI | Overlap |")
A("|---|---:|---:|---:|---:|---|---|---|")
for r in j["employee_key_pairs"]:
    A("| %s | %.1f | %.1f | %+.1f | %+.2f | %.1f-%.1f | %.1f-%.1f | %s |" % (
        r["pair"], r["from_value"], r["to_value"], r["abs_change"], r["pct_change"],
        r["from_ci"][0], r["from_ci"][1], r["to_ci"][0], r["to_ci"][1], "Yes" if r["overlap"] else "No"))
A("")
A("Note: Intervals touching at one endpoint value are classified as overlapping.")
A("")

A("## Table A4. Accidents with four or more days of absence: counts, confidence intervals and block sums (thousand)")
A("")
A("| Year | Total | 95% CI | Reasons sum | Reasons gap | Body-site sum | Body-site gap | Injury-type sum | Injury-type gap | Duration sum | Duration gap |")
A("|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|")
def fmt(v):
    return "-" if v is None else "%.0f" % v
def fmtg(v):
    return "-" if v is None else "%+.0f" % v
for r in j["absence4d"]["annual"]:
    A("| %d | %s | %s-%s | %s | %s | %s | %s | %s | %s | %s | %s |" % (
        r["year"], "%.0f" % r["total"], "%.0f" % r["total_lo"], "%.0f" % r["total_hi"],
        fmt(r.get("g2_sum")), fmtg(r.get("g2_gap")),
        fmt(r.get("g3_sum")), fmtg(r.get("g3_gap")), fmt(r.get("g4_sum")), fmtg(r.get("g4_gap")),
        fmt(r.get("g7_sum")), fmtg(r.get("g7_gap"))))
A("")
A("Note: Reason categories (12) were not published for 2014-2016. The medical-help block (multiple response) is reported separately in the note to Table A4b and is not reconciled with the total.")
A("")
A("### Table A4b. Block closure summary by grouping (84030NED)")
A("")
A("| Grouping | Categories | Max absolute gap (thousand) | Exact years | Years with missing block |")
A("|---|---:|---:|---:|---|")
gnames = {"2": "Accident reason", "3": "Body site", "4": "Injury type", "7": "Absence duration"}
for k, g in j["absence4d"]["group_closure"].items():
    if k not in gnames:
        continue
    miss = g.get("missing_years", [])
    A("| %s | %d | %s | %d | %s |" % (
        g.get("group", gnames.get(k, k)), max([x.get("ncat", 0) for x in g["gaps"]] or [0]),
        ("%.1f" % g["max_abs_gap"]) if g.get("max_abs_gap") is not None else "-",
        g.get("n_exact", 0), ", ".join(str(y) for y in miss) if miss else "none"))
A("")
A("Note: Medical-help old categories (6) are available 2014-2022 and new categories (9) 2023-2024; both are multiple-response and cannot be summed to the total. Old sums 2014-2022: 102, 82, 90, 103, 100, 102, 86, 92, 96 thousand; new sums 2023 and 2024: 131 and 125 thousand, against totals of 85 thousand in both years.")
A("")

A("## Table A5. Self-employed work-accident proportion, biennial waves (83731NED, 83732NED)")
A("")
A("| Wave | Total | 95% CI | No absence | 1+ days | 4+ days | Absence sum | Gap |")
A("|---|---|---|---:|---:|---:|---:|---:|")
for r in j["self_employed"]["annual"]:
    A("| %d | %.1f | %.1f-%.1f | %.1f | %.1f | %.1f | %.1f | %+.1f |" % (
        r["year"], r["total"], r["total_lo"], r["total_hi"], r["no_absence"], r["one_day_plus"],
        r["four_day_plus"], r["comp_sum_absence"], r["gap_absence_vs_total"]))
A("")
A("| Pair | From | To | Change (pp) | Change (%) | From 95% CI | To 95% CI | Overlap |")
A("|---|---:|---:|---:|---:|---|---|---|")
for r in j["self_employed"]["changes"]:
    A("| %s | %.1f | %.1f | %+.1f | %+.2f | %.1f-%.1f | %.1f-%.1f | %s |" % (
        r["pair"], r["from"], r["to"], r["abs_change"], r["pct_change"], r["from_ci"][0], r["from_ci"][1],
        r["to_ci"][0], r["to_ci"][1], "Yes" if r["overlap"] else "No"))
A("")
A("Note: The 2025 ZEA round changed the selectivity correction and is reported descriptively; the 2019-2025 waves do not include injury-type categories. Gaps are absence sum minus total.")
A("")
A("### Table A5b. Self-employed 2025 by type (83732NED)")
A("")
A("| Type | 2025 (%) | 95% CI |")
A("|---|---:|---|")
import csv
with open(S2 / "self_employed_type_panel.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
for r in rows:
    if r["year"] == "2025":
        A("| %s | %.1f | %.1f-%.1f |" % (r["title"], float(r["value"]), float(r["lo"]), float(r["hi"])))
A("")

A("## Table A6. Missing and suppressed cells by table and year")
A("")
A("| Table | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |")
A("|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|")
order = ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]
by = j["missingness"]["by_table"]
for tb in order:
    cells = []
    for y in range(2014, 2026):
        v = by[tb].get(str(y), {}).get("n_missing")
        cells.append("-" if v is None else str(int(v)))
    A("| %s | %s |" % (tb, " | ".join(cells)))
A("")
A("Note: Cells for 84030NED and 84031NED are only defined for 2014-2024; 83731NED and 83732NED only for odd waves 2015-2025. Suppression rule: fewer than 100 observations.")
A("")

A("## Table A7. Sensitivity analyses and external checks")
A("")
rob = j["robustness"]
A("| ID | Analysis | Key result |")
A("|---|---|---|")
A7 = {
 "S1": "Endpoint changes unchanged (-26.47% over 2014-2025; -16.67% over 2015-2025); 10-year trend -2.736%/yr (95% CI -3.804 to -1.656; p=4.076e-04; R-squared 0.726); mean 3.16% (2015-2019) vs 2.55% (2022-2025), -19.3%.",
 "S2": "Means 3.16% vs 2.56% (-0.6 pp; -18.99%); 2015-2019 trend +2.259%/yr (0.155 to 4.407; p=0.04185); 2021-2025 trend -1.572%/yr (-3.952 to 0.867; p=0.1314).",
 "S3": "2015-2025 endpoint 3.0 to 2.5 (-0.5 pp; -16.67%; CIs non-overlapping); trend -2.766%/yr (-4.1 to -1.414; p=1.300e-03).",
 "S4": "2014-2025 1.7 to 1.2 (-0.5 pp; -29.41%; CIs non-overlapping); 2015-2025 -14.29% (overlapping); 2019-2020 -20.0% (CIs touching at 1.4); trend -2.564%/yr (-3.722 to -1.392; p=6.806e-04).",
 "S5": "20 comparable SBI major classes: 17 overlap, 2 non-overlapping (O and P), 1 incomplete CI (L); 8 aggregates all overlap; full set 25 overlap, 2 non-overlapping, 1 incomplete.",
 "S6": "2024-2025: all five levels overlap; 2014-2025: two overlap and three non-overlapping (levels 2, 3 and 4).",
 "S7": "Closure absence max gap 0.1 pp; injury max gap 0.2 pp (2019 exceeds 0.1); endpoint change under +/-0.05 pp rounding -28.99% to -23.88%.",
 "S8": "Count 88 to 85 thousand (2014-2024; -3.41%); same-period 4+ proportion 1.1% to 0.9% (-18.18%; overlapping); implied relative employee denominator index 118.06 in 2024 (range 106.76 to 130.68); total proportion 2014-2025 -26.47%.",
}
A("| S1 | Exclude 2020-2021 | %s |" % A7["S1"])
A("| S2 | 2015-2019 vs 2021-2025 subperiods | %s |" % A7["S2"])
A("| S3 | Exclude 2014 | %s |" % A7["S3"])
A("| S4 | Outcome 1+ day absence | %s |" % A7["S4"])
A("| S5 | Industry SBI major only | %s |" % A7["S5"])
A("| S6 | Occupation broad levels | %s |" % A7["S6"])
A("| S7 | Rounding tolerance | %s |" % A7["S7"])
A("| S8 | Count vs proportion denominators | %s |" % A7["S8"])
A("")
A("External anchors: E1 CBS news release 2026-01-14 (10 years x 3 columns matched); E2 NEA 2022 table 9.1.1 (10 values matched); E3 NEA 2022 split-half and weighting tables (within 0.1 pp); E4 survey-mode and ESAW documentation (internet-only NEA since 2018 versus ESAW page stating paper option; retained); E5 response rates (NEA 2024 38.6%, NEA 2025 35.9%, ZEA 2025 27.2%, ZEA 2023 27.8%, ZEA 2021 32.7%, ZEA 2019 27.2%). Full strings are recorded in results_stage2.json.")
A("")

A("## Table A8. Data mapping: StatLine table to manuscript section")
A("")
A("| Table | Content | Used in |")
A("|---|---|---|")
A("| 83158NED | Employee accidents by industry; total, absence and injury-type components, 2014-2025 | Tables 1-2, Figures 1 and 2B, Results |")
A("| 84433NED | Employee accidents by occupation (150 categories, 5 levels), 2014-2025 | Results (occupation), Table 3 |")
A("| 83052NED | Employee accidents by sex and age, 2014-2025 | Results (demographics), Table 3 |")
A("| 85568NED | Employee accidents by origin and working hours, 2014-2025 | Results (demographics), Table 3 |")
A("| 84030NED | Accidents with 4+ days of absence by industry, 2014-2024 | Results (4-day-or-longer), Figure 2A, Table A4 |")
A("| 84031NED | Accidents with 4+ days of absence by firm size and industry, 2014-2024 | Results (4-day-or-longer), Table 3 |")
A("| 83731NED | Self-employed accidents by sex and age, biennial 2015-2025 | Results (self-employed), Table A5 |")
A("| 83732NED | Self-employed accidents by type, biennial 2015-2025 | Results and Table A5b |")
A("")

text = "\n".join(L) + "\n"
(S3 / "Appendix_en_v1_AWEH.md").write_text(text, encoding="utf-8")
print("wrote", len(text), "chars,", len(L), "lines")
