# -*- coding: utf-8 -*-
"""Apply Kimi Gate B v1 P1/P2 fixes to Manuscript_en_v2_AWEH.md and
produce Appendix_en_v2_AWEH.md (replacing duplicate Table A6 with a
percentage-suppression table) and STROBE_checklist_en_v2.md."""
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
    assert n == count, f"expected {count} got {n}: {old[:100]}"
    s = s.replace(old, new)


# Kimi P1 generalizability principle in Conclusions
rep("The series remains informative when publications name the edition, the break years, and the suppression rules.",
    "The series remains informative when publications name the edition, the break years, and the suppression rules. The five audit criteria transfer to other survey-based injury series: name the edition, identify documented break years, map suppression and missingness rules, compare count and proportion series, and record documentary conflicts.")

# Kimi P2 STROBE adaptation explanation
rep("Following the STROBE statement [18], the appendix maps every checklist item to this aggregate-table audit.",
    "Following the STROBE statement [18], the appendix maps every checklist item to this aggregate-table audit. STROBE was designed for individual-participant observational studies; items designed for individual participants were recast for table cells or marked not applicable (item 6b), and a cell-level suppression inventory complements the checklist.")

# Kimi P2 date formatting consistency
s = s.replace("corrected on 2025-12-10;", "corrected on 10 December 2025;")

# Kimi P2 English glosses for Dutch dataset/document titles
gloss = {
    "Arbeidsongevallen; werknemers [dataset 83158NED]":
        "Arbeidsongevallen; werknemers [Work accidents: employees] [dataset 83158NED]",
    "Arbeidsongevallen; zelfstandig ondernemers [dataset 83731NED]":
        "Arbeidsongevallen; zelfstandig ondernemers [Work accidents: self-employed persons] [dataset 83731NED]",
    "Arbeidsongevallen; beroep [dataset 84433NED]":
        "Arbeidsongevallen; beroep [Work accidents: occupation] [dataset 84433NED]",
    "Arbeidsongevallen; geslacht en leeftijd [dataset 83052NED]":
        "Arbeidsongevallen; geslacht en leeftijd [Work accidents: sex and age] [dataset 83052NED]",
    "Arbeidsongevallen; herkomst en arbeidsduur [dataset 85568NED]":
        "Arbeidsongevallen; herkomst en arbeidsduur [Work accidents: origin and working hours] [dataset 85568NED]",
    "Arbeidsongevallen met 4 dagen of meer verzuim; bedrijfstak [dataset 84030NED]":
        "Arbeidsongevallen met 4 dagen of meer verzuim; bedrijfstak [Work accidents with 4 or more days of absence: industry] [dataset 84030NED]",
    "Arbeidsongevallen met 4 dagen of meer verzuim; bedrijfsgrootte en bedrijfstak [dataset 84031NED]":
        "Arbeidsongevallen met 4 dagen of meer verzuim; bedrijfsgrootte en bedrijfstak [Work accidents with 4 or more days of absence: firm size and industry] [dataset 84031NED]",
    "Arbeidsongevallen; zelfstandig ondernemers, type [dataset 83732NED]":
        "Arbeidsongevallen; zelfstandig ondernemers, type [Work accidents: self-employed persons, type] [dataset 83732NED]",
    "Nationale Enquete Arbeidsomstandigheden 2022: onderzoeksbeschrijving.":
        "Nationale Enquete Arbeidsomstandigheden 2022: onderzoeksbeschrijving [Netherlands Working Conditions Survey 2022: research description].",
    "Nationale Enquete Arbeidsomstandigheden 2024: onderzoeksbeschrijving.":
        "Nationale Enquete Arbeidsomstandigheden 2024: onderzoeksbeschrijving [Netherlands Working Conditions Survey 2024: research description].",
    "Nationale Enquete Arbeidsomstandigheden 2025: onderzoeksbeschrijving.":
        "Nationale Enquete Arbeidsomstandigheden 2025: onderzoeksbeschrijving [Netherlands Working Conditions Survey 2025: research description].",
    "Zelfstandig ondernemers en arbeidsongevallen 2025: methodologie.":
        "Zelfstandig ondernemers en arbeidsongevallen 2025: methodologie [Self-employed persons and work accidents 2025: methodology].",
}
for a, b in gloss.items():
    assert a in s, a
    s = s.replace(a, b)
p.write_text(s, encoding="utf-8")

# ---- Appendix v2: replace Table A6 with suppression percentages
ap = S3 / "Appendix_en_v2_AWEH.md"
t = ap.read_text(encoding="utf-8")
start = t.index("## Table A6.")
end = t.index("## Table A7.")
supp = list(csv.DictReader(open(S2 / "suppression_panel.csv", encoding="utf-8-sig")))
by = {}
for r in supp:
    by.setdefault(r["table"], {})[int(r["year"])] = r
lines = ["## Table A6. Suppressed cells as a percentage of cells, by table and year", "",
         "| Table | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 |",
         "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
order = ["83158NED", "84433NED", "83052NED", "85568NED", "84030NED", "84031NED", "83731NED", "83732NED"]
for tb in order:
    cells = []
    for y in range(2014, 2026):
        r = by.get(tb, {}).get(y)
        if r is None:
            cells.append("-")
        else:
            cells.append("%.1f" % float(r["pct_missing"]))
    lines.append("| %s | %s |" % (tb, " | ".join(cells)))
lines += ["",
          "Note: Each cell is the number of suppressed cells divided by the number of cells in that table-year, expressed as a percentage and computed from the same counts as Table 3. Cells for 84030NED and 84031NED are only defined for 2014-2024; 83731NED and 83732NED only for odd waves 2015-2025. Suppression rule: fewer than 100 observations. A cell-level count inventory is Table 3 in the main text, so this appendix table gives the complementary denominator-adjusted view (it replaces the earlier duplicate count table).",
          ""]
t = t[:start] + "\n".join(lines) + "\n" + t[end:]
ap.write_text(t, encoding="utf-8")

# ---- STROBE v2: add adaptation paragraph
sp = S3 / "STROBE_checklist_en_v1.md"
st = sp.read_text(encoding="utf-8")
old = "Study type: retrospective measurement audit of publicly available aggregate official statistics (no individual-level data). Items designed for individual-participant studies are recast for table cells and documented as noted. Counts: 34 sub-items, 33 Reported, 1 Not applicable (6b), 0 Partial. Reported among applicable: 33/33 (100%); Reported among all sub-items: 33/34 (97.1%)."
new = "Study type: retrospective measurement audit of publicly available aggregate official statistics (no individual-level data). STROBE was designed for individual-participant observational studies; in this aggregate-table audit, items designed for individual participants were recast for table cells and are marked as reported with the cell-level analogue (for example, the suppression inventory and the data-mapping table), or marked not applicable (item 6b, with its cell-level analogue documented in the note). A cell-level suppression inventory (Table 3, Figure 3, Table A6) complements the checklist. Counts: 34 sub-items, 33 Reported, 1 Not applicable (6b), 0 Partial. Reported among applicable: 33/33 (100%); Reported among all sub-items: 33/34 (97.1%)."
assert old in st
st = st.replace(old, new)
sp.write_text(st, encoding="utf-8")
(S3 / "STROBE_checklist_en_v2.md").write_text(st, encoding="utf-8")
print("part2 edits applied")
