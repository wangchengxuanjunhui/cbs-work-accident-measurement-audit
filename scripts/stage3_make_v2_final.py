# -*- coding: utf-8 -*-
"""Final v2 fixes after Gate B v2 (DeepSeek/Zhipu/Seed): remove response
artifacts from appendix, add component-CI table A12, standardise dates,
add log-decomposition transparency, soften wording, add rationale/limitation."""
import csv
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = ROOT / "论文流水线" / "阶段2-B-工作事故调查测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-工作事故调查测量审计"
p = S3 / "Manuscript_en_v2_AWEH.md"
s = p.read_text(encoding="utf-8")


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, f"expected {count} got {n}: {old[:90]}"
    s = s.replace(old, new)


# DeepSeek P2-6: soften "accounted for" arithmetic share wording in abstract
rep("coincides with a CBS-documented measurement improvement and accounted for 40.71% of the log decline.",
    "coincides with a CBS-documented measurement improvement and represented 40.71% of the log decline.")

# DeepSeek P2-4 and Seed P2-2: date format + unquantifiable correction in Conclusions
rep("The 2022 NEA redesign, the 2025-12-10 occupational-table correction with unpublished pre-correction values, and the changed 2025 ZEA selectivity correction define the limits of comparisons.",
    "The 2022 NEA redesign, the 10 December 2025 occupational-table correction whose magnitude could not be quantified from unpublished pre-correction values, and the changed 2025 ZEA selectivity correction define the limits of comparisons.")

# Seed P1-2: log decomposition transparency
rep("In absolute terms, the 2014-2015 step was -0.4 pp and the 2019-2020 step -0.8 pp.",
    "In absolute terms, the 2014-2015 step was -0.4 pp and the 2019-2020 step -0.8 pp. In log terms the 2015-2019 increase (+0.09531) partially reversed the 2014-2015 decline, leaving the 2015-2025 window at 59.29% of the total 2014-2025 log change.")

# Seed P2-1: Figure 1 caption component clarification
rep("(B) Components: accidents with four or more days of absence, at least one day of absence, and no absence.",
    "(B) Components: accidents with four or more days of absence, at least one day of absence, and no absence; one day or more equals 1-3 days plus 4 days or more, and 1-3 days is not shown separately.")

# Zhipu P2-1: limitation of log-linear trends in Methods
rep("The annual percent change was 100 x (exp(beta) - 1), with a 95% confidence interval derived from the HC1 standard error.",
    "The annual percent change was 100 x (exp(beta) - 1), with a 95% confidence interval derived from the HC1 standard error. These trends summarise the whole window descriptively and can be affected by documented break years.")

# Zhipu P2-2: rationale for the five audit criteria
rep("We organise the audit around five criteria that transfer to other survey-based injury series:",
    "We organise the audit around five criteria drawn from the documented breaks and reporting rules of these tables and from general reporting principles, and they transfer to other survey-based injury series:")

p.write_text(s, encoding="utf-8")

# ---------------- Appendix v2 final edits
ap = S3 / "Appendix_en_v2_AWEH.md"
t = ap.read_text(encoding="utf-8")
t = t.replace(" This table responds to Gate B v1 P1 (explicit naive-versus-audited comparison).", "")
t = t.replace(" This table responds to Gate B v1 P1 (reproducibility of overlap counts).", "")
t = t.replace(" This table responds to Gate B v1 P1.", "")
assert "Gate B" not in t, "response artifact remains"
old_intro = "These appendix tables reproduce the derived values behind the manuscript from the frozen CBS StatLine tables. All percentages are as published or derived from published values; suppressed cells were not imputed."
new_intro = "These appendix tables reproduce the derived values behind the manuscript from the frozen CBS StatLine tables. All percentages are as published or derived from published values; suppressed cells were not imputed. The STROBE checklist is supplied as a separate supplementary file (STROBE_checklist_en_v2.md), and Supplementary Tables S1-S3 are supplied as separate CSV files."
assert old_intro in t
t = t.replace(old_intro, new_intro)

# append Table A12 from employee_components_panel.csv
rows = list(csv.DictReader(open(S2 / "employee_components_panel.csv", encoding="utf-8-sig")))
by = {}
for r in rows:
    by.setdefault(int(r["year"]), {})[r["component_key"]] = r
A = []
A.append("")
A.append("## Table A12. Component estimates and 95% confidence intervals, 2014-2025 (83158NED)")
A.append("")
A.append("| Year | No absence (95% CI) | 1+ days (95% CI) | 4+ days (95% CI) | Physical (95% CI) | Mental (95% CI) | Undistinguished (95% CI) | Unknown (95% CI) |")
A.append("|---|---|---|---|---|---|---|---|")
order = ["no_absence", "one_day_plus", "four_day_plus", "physical", "mental", "undistinguished", "unknown_injury"]
for y in sorted(by):
    d = by[y]
    cells = [f"{d[k]['value']} ({d[k]['lo']}-{d[k]['hi']})" for k in order]
    A.append(f"| {y} | " + " | ".join(cells) + " |")
A.append("")
A.append("Note: Published percentages and 95% confidence intervals from 83158NED (employee total 15-75 years). Component estimates are for the same total key; components do not sum exactly to the total because of rounding and because the absence and injury tracks are alternative classifications. These intervals support the non-overlap statements for component series in the Results.")
A.append("")
t = t.rstrip() + "\n" + "\n".join(A) + "\n"
ap.write_text(t, encoding="utf-8")
print("final v2 edits applied")
