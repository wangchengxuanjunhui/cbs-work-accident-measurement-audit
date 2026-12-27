# -*- coding: utf-8 -*-
"""Create Manuscript_en_v2_AWEH.md from v1 after Gate B v1 reviews
(DeepSeek v4-pro adversarial, Zhipu glm-4-flash verification; Kimi third vendor).
Every change responds to a specific documented review point."""
from pathlib import Path

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-工作事故调查测量审计")
s = (ROOT / "Manuscript_en_v1_AWEH.md").read_text(encoding="utf-8")


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, f"expected {count} got {n}: {old[:80]}"
    s = s.replace(old, new)


# --- P0-1 (DeepSeek): abstract attribution wording
rep("CBS attributes the 2014-2015 step (-11.76%) to improved measurement; it accounted for 40.71% of the log decline.",
    "The 2014-2015 step (-11.76%) coincides with a CBS-documented measurement improvement and accounted for 40.71% of the log decline.")

# --- Conclusions: same overstatement
rep("A documented 2015 measurement improvement accounts for 0.4 of the 0.9 percentage-point decline; a comparable window starts in 2015, where the 2015-2025 decline is 16.67%.",
    "A documented 2015 measurement improvement coincides with 0.4 of the 0.9 percentage-point decline; a comparable window starts in 2015, where the 2015-2025 decline is 16.67%.")

# --- P1-6 (DeepSeek): transferable audit criteria in Introduction
rep("The paper is a measurement audit; it does not estimate the true burden of work accidents in the Netherlands and does not identify causes.",
    "The paper is a measurement audit; it does not estimate the true burden of work accidents in the Netherlands and does not identify causes. We organise the audit around five criteria that transfer to other survey-based injury series: name the published edition; identify documented break years; map suppression and missingness rules; compare count and proportion series rather than treating them interchangeably; and record conflicts between official documents.")

# --- P2-9 (DeepSeek): rounding of the 4+ share
rep("The count series (84030NED and 84031NED) covers accidents with four or more days of absence among employees and is expressed in thousands.",
    "The count series (84030NED and 84031NED) covers accidents with four or more days of absence among employees and is expressed in thousands. Shares such as the four-or-more-day share of the total were computed from published one-decimal percentages and inherit their rounding error.")

# --- P1-5 (DeepSeek): implied denominator index bounds with count rounding
rep("The implied relative employee denominator index, from count share divided by proportion share with 2014 set to 100, was 118.06 in 2024 (rounding-based range 106.76 to 130.68); this index is descriptive only because the two series have different denominators.",
    "The implied relative employee denominator index, from count share divided by proportion share with 2014 set to 100, was 118.06 in 2024; including rounding of both the count and the proportion gives 105.5 to 132.2 (count rounding alone 116.7 to 119.4, proportion rounding alone 106.76 to 130.68). This index is an internal consistency check only, because the two series have different denominators.")
rep("(implied relative employee denominator index 118.06 in 2024, with 2014 = 100)",
    "(implied relative employee denominator index 118.06 in 2024, range 105.5 to 132.2 under rounding, with 2014 = 100)")

# --- P2-7 (DeepSeek): tie the six AWEH self-citations individually
rep("These findings connect to methodological work in this journal [12-17] and to earlier Dutch comparisons [5,6]: a self-reported series carries measurement rules that must be named.",
    "These findings connect to methodological work in this journal on accident-report comparisons [12], multiple data sources [13], self-reported task durations and exposure recall [14,15], survey participation [16] and self-report validity [17], and to earlier Dutch comparisons [5,6]: a self-reported series carries measurement rules that must be named.")

# --- P2-8 (DeepSeek): AI use disclosure in Acknowledgements (journal asks Methods or Acknowledgements)
rep("**Acknowledgments:** None.",
    "**Acknowledgments:** None. During the preparation of this work the author used an AI assistant to draft analysis scripts, check number traceability, and edit language. The author reviewed and verified the content and takes full responsibility for the article.")

# --- Table 1 note: rounding of 4+ share
rep('Note: Source 83158NED total key. "4+ share of total" is the proportion with four or more days of absence divided by the total. Component sums may differ from the total by 0.1-0.2 percentage points because of rounding.',
    'Note: Source 83158NED total key. "4+ share of total" is the proportion with four or more days of absence divided by the total and is computed from the published one-decimal percentages, so it inherits their rounding error. Component sums may differ from the total by 0.1-0.2 percentage points because of rounding.')

# --- P0-2 (DeepSeek): Table 2 conflates employee and self-employed series
old_t2 = """### Table 2. Candidate discontinuities in the employee work-accident series and their documentation

| Year | Step (pp; %) | CI overlap | CBS documentation | Analytic boundary |
|---|---|---:|---|---|
| 2015 | -0.4; -11.76% | CIs touch at 3.2 | Measurement improved; extra check that the accident occurred in the previous 12 months | Report as a measurement step; do not use 2014 as a baseline for trend claims |
| 2020 | -0.8; -24.24% | No | Not listed as a measurement change; 2020 described as first pandemic year | Record the step; do not attribute to a single cause |
| 2022 | 0.0; 0.0% | Yes | NEA collection and processing changed from reporting year 2022; not all figures comparable with 2021 and earlier | No visible step at the total; mark comparisons spanning 2021-2022 |
| 2024 | -0.3; -11.11% | Yes | 84433NED occupational figures for 2024 corrected on 2025-12-10; pre-correction values not published | Do not quantify correction; occupation results for 2024 are conditional on corrected table |
| 2025 | +0.1; +4.17% | Yes | ZEA selectivity correction changed from 2025; figures not directly comparable | Self-employed 2025 reported descriptively only |

Note: Source 83158NED (employee total) and 83731NED (self-employed 2023-2025); official table notes as quoted in Materials and Methods."""
new_t2 = """### Table 2. Candidate discontinuities in the published work-accident series and their documentation

| Series | Year | Step (pp; %) | CI overlap | CBS documentation | Analytic boundary |
|---|---|---|---:|---|---|
| Employee | 2015 | -0.4; -11.76% | CIs touch at 3.2 | Measurement improved; extra check that the accident occurred in the previous 12 months | Report as a measurement step; do not use 2014 as a baseline for trend claims |
| Employee | 2020 | -0.8; -24.24% | No | Not listed as a measurement change; 2020 described as first pandemic year | Record the step; do not attribute to a single cause |
| Employee | 2022 | 0.0; 0.0% | Yes | NEA collection and processing changed from reporting year 2022; not all figures comparable with 2021 and earlier | No visible step at the total; mark comparisons spanning 2021-2022 |
| Employee | 2024 | -0.3; -11.11% | Yes | 84433NED occupational figures for 2024 corrected on 2025-12-10; pre-correction values not published | Do not quantify correction; occupation results for 2024 are conditional on corrected table |
| Self-employed | 2025 | +0.3; +15.79% (2023-2025) | Yes | ZEA selectivity correction changed from 2025; figures not directly comparable | Self-employed 2025 reported descriptively only; employee 2024-2025 change +0.1 pp (+4.17%, overlapping) |

Note: Employee rows use the 83158NED total proportion and adjacent-year steps; the 2025 self-employed row uses 83731NED (2023 to 2025) and its adjacent 2024-2025 employee change is shown in the boundary column. Official table notes as quoted in Materials and Methods."""
rep(old_t2, new_t2)

(ROOT / "Manuscript_en_v2_AWEH.md").write_text(s, encoding="utf-8")
print("v2 written", len(s), "chars")
