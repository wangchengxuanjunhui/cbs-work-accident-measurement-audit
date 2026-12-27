# -*- coding: utf-8 -*-
"""Build Gate B v2 re-review prompts for B-42 (AWEH)."""
import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-工作事故调查测量审计")
OUT = Path(__file__).resolve().parent
MS = S3 / "Manuscript_en_v2_AWEH.md"
APPX = S3 / "Appendix_en_v2_AWEH.md"

COMMON = """You are a peer reviewer conducting a Gate B independent review for Annals of Work Exposures and Health \
(AWEH / Annals; Oxford University Press for the British Occupational Hygiene Society; ISSN 2398-7308; SCIE; JCR Public, \
Environmental & Occupational Health 231/443 = Q2; 2025 JIF 2.1; subscription route pays no APC; single-anonymized peer \
review; authors recommend at least 2 potential reviewers; AI use must be disclosed in the cover letter and in the \
Methods or Acknowledgements; COI form required). Aims & Scope: presenting advances in exposure science supporting the \
recognition, quantification, and control of exposures at work, and epidemiological studies on their effects on human \
health and well-being; interests include "methodologies and mechanisms that underlie the quantification and/or control \
of exposure and risk" and "policies and management approaches to reduce risk and improve health and well-being among \
workers"; the journal states it does not usually publish papers that simply report local conditions without \
generalizable results. Author guidelines (read 2026-12-27): original research must help reduce risk of ill-health \
resulting from work with a strong focus on assessment or control of exposures or exposure-health associations; Brevity \
rule: the word count excluding abstract, references, tables and figures must be stated at submission; the archived 2021 \
text of the same section says Original research papers must be under 5,000 words and have up to six tables or figures; \
Vancouver square-bracket numbered references in first-appearance order; structured abstract. The manuscript is a \
retrospective measurement audit of the Dutch CBS StatLine survey-based work-accident series 2014-2025 (eight tables; \
employee annual series 2014-2025, count series 2014-2024, self-employed biennial 2015-2025), using official table \
notes, NEA 2022/2024/2025 and ZEA 2025 research descriptions, the CBS ESAW methodology page, the Eurostat ESAW \
description, and two CBS news releases. It is descriptive and makes no causal claims, does not estimate the true \
burden of work accidents, and does not correct or replace the source tables. Main text is 4,919 words (Introduction to \
Conclusions, excluding abstract, references, tables and figure legends); abstract 244 words; 3 tables; 3 figures (6 \
items); 31 references including 6 AWEH self-citations (refs 12-17); Appendix Tables A1-A11. Be concrete, terse and \
evidence-grounded. Do not invent literature, numbers, DOIs or reviewer opinions. Respond in English.

"""

VERSION_SUMMARY = """VERSION NOTE: this is v2, revised after three independent Gate B v1 reviews (DeepSeek v4-pro \
adversarial, Zhipu glm-4-flash verification, Kimi K2.6 third vendor). DeepSeek raised two P0: (1) abstract and \
conclusions overstated the 2015 attribution; v2 now says the 2014-2015 step coincides with a CBS-documented measurement \
improvement and accounted for 40.71% of the log decline, and that the improvement coincides with 0.4 of the 0.9 \
percentage-point decline (the Discussion already stated that the share reflecting a real fall is not estimated); (2) \
Table 2 conflated employee and self-employed series; v2 adds a Series column, employee rows use 83158NED adjacent-year \
steps, and the 2025 row is the self-employed 2023-2025 step +0.3 pp (+15.79%, CIs overlapping) with the employee \
2024-2025 change +0.1 pp (+4.17%, overlapping) in the boundary column. DeepSeek P1-3 (explicit naive-versus-audited \
comparison): added Appendix Table A9. DeepSeek P1-4 (category-level intervals not supplied): added Appendix Table A10 \
(28 industry categories, 2024-2025, estimates, 95% CIs and overlap), Table A11 (occupation levels) and Supplementary \
Tables S1-S3 with all category-level rows; full 144-occupation detail is in the public repository panel. DeepSeek P1-5 \
(implied denominator index bounds): recomputed including count rounding (105.5 to 132.2; count-only 116.7 to 119.4; \
proportion-only 106.76 to 130.68) and labelled an internal consistency check. DeepSeek P1-6 and Kimi P1-2 \
(scope/generalizability): Introduction and Conclusions now state five transferable audit criteria. DeepSeek P2-7: six \
AWEH self-citations are each tied to a specific methodological point in the Discussion. DeepSeek P2-8 and Kimi P1-1: \
AI use disclosure is now repeated in Acknowledgements (journal asks Methods or Acknowledgements) as well as \
Declarations. DeepSeek P2-9: Table 1 note and Methods state that the 4+ share is computed from published one-decimal \
percentages and inherits rounding error. Kimi P2 items: STROBE adaptation paragraph added to Introduction and STROBE \
checklist; English glosses added to Dutch dataset/document references; Appendix Table A6 replaced by a percentage \
suppression table (no duplicate count table); date format standardised to 10 December 2025; word count stated on the \
title page. Zhipu v1 returned P0_REMAINS yes with three generic items (title too long; abstract too long; tables and \
figures could be clearer) without a substantiated factual defect; adjudication: the abstract is 244 words (<=250) \
with the required structured headings, the title is retained, and all tables and figures were verified at 600 dpi and \
inspected page by page. Please review v2 independently and state whether any P0 remains.
"""

FOUR_QUESTIONS = """Answer ALL FOUR questions explicitly, each under its own heading:
Q1. In one sentence, what is the paper's contribution?
Q2. How much better is the paper than the dumbest reasonable benchmark (quoting the CBS news release of 14 January 2026: \
2024 value 2.4% against 2.7% in 2023, "mainly fewer accidents without absence or with fewer than four days of absence"; \
2025 value 2.5%; 4+ day absence count 85 thousand in 2024; read as one continuous 2014-2025 decline from 3.4% to 2.5% \
without checking the 2015 measurement improvement, the 2019-2020 step, the 2022 NEA redesign, the corrected 2024 \
occupational table, the changed 2025 ZEA selectivity correction, missing accident reasons in 2014-2016, the 2023 \
medical-help category change, or suppression under 100 observations)? Does Table 1, Table 2, Table 3, Figures 1-3 or \
the Appendix give the comparison? Is the stated contribution substantive or only a data-quality checklist?
Q3. Does the strength of the conclusions exceed the evidence? Point to specific sentences if yes. Check that no causal \
or risk-ranking claim is made, that the 2015 step is not attributed wholly to measurement, that the 2024 correction \
magnitude is not estimated, that the 2025 ZEA values are descriptive only, that count and proportion series are not \
converted into incidence rates, and that no source table is corrected or replaced.
Q4. Would Annals of Work Exposures and Health accept this kind of paper (scope fit, study type, data type, method, \
geography)? Give a judgement: clear fit / borderline / not fit, with reasons.

Then provide:
- A severity-classified list of issues: P0 (must fix before submission), P1 (major revision), P2 (minor). For each issue \
give a short title, the location, the problem, and a concrete suggested fix. If you find no P0, say "P0: none" explicitly.
- Your overall recommendation: Accept / Minor revision / Major revision / Reject.
- A final line exactly in this format: "P0_REMAINS: yes" or "P0_REMAINS: no".
"""

ROLE_ADV = """ROLE: ADVERSARIAL RE-REVIEWER. You reviewed v1 and raised two P0 (2015 attribution overstatement in the \
abstract and conclusions; Table 2 conflating employee and self-employed series) and P1/P2 issues. Verify whether v2 \
truly addresses each of your v1 points and whether the revisions introduced new errors. Focus on: the abstract and \
conclusions wording on 2015; the Series column and 2025 self-employed row in Table 2; Appendix Table A9 (naive vs \
audited), Table A10 and A11 and Supplementary Tables S1-S3; the revised implied denominator bounds 105.5 to 132.2 and \
the internal-consistency label; the five transferable criteria; the individualised self-citation binding; the AI \
disclosure in Acknowledgements; the rounding note on the 4+ share; and the overall word count (4,919). State whether \
all your P0 are fixed and whether any new P0 has appeared.
"""

ROLE_VERIFY = """ROLE: VERIFICATION REVIEWER. Verify v2 factual, arithmetic and reporting integrity: check abstract, \
main text, Tables 1-3, Figures 1-3, Appendix Tables A1-A11 (including A4b, A5b) and the STROBE checklist for mutual \
consistency. Check key values: 2014 3.4% (3.2-3.7) to 2025 2.5% (2.4-2.7), -0.9 pp, -26.47%, CIs non-overlapping; 2015 \
3.0% (2.8-3.2) to 2025 -0.5 pp, -16.67%; 2014-2015 step -0.4 pp (-11.76%, CIs touch at 3.2), 40.71% of the log \
decline; 2019-2020 step -0.8 pp (-24.24%, non-overlapping); 2016-2017 +0.4 pp (+13.33%); 2021-2022 flat 2.6, 2022-2023 \
+0.1 (+3.85%), 2023-2024 -0.3 (-11.11%), 2024-2025 +0.1 (+4.17%); employee log-linear trend 2014-2025 -2.852%/yr \
(-3.815 to -1.879; p=7.147e-05; R2 0.666; n=12), 2015-2025 -2.766% (p=1.300e-03), 2014-2019 +0.212% (p=0.8937), \
2021-2025 -1.572% (p=0.1314), 4+ -1.507% (p=0.05599), 1+ -2.564% (p=6.806e-04), no absence -3.33% (p=5.398e-06), count \
2014-2024 +0.147% (p=0.8322), 4+ share +0.4724 pp/yr (0.1139 to 0.831; p=0.01490); components 2014-2025 no absence \
1.8 to 1.3 (-27.78%), 1+ 1.7 to 1.2 (-29.41%), 4+ 1.1 to 0.9 (-18.18%), share 30.0% (2015) and 36.0% (2025), 32.35% \
(2014); injury types 2.2 to 1.7 (-22.73%), mental 0.5 to 0.5, undistinguished 0.5 to 0.2 (-60.0%), unknown 0.3 to 0.1 \
(-66.67%); counts 88 (80-96), 73 (66-80), 81 (74-89), 93 (86-102), 91 (85-98), 93 (86-100), 77 (71-83), 82 (76-90), \
85 (78-92), 85 (78-92), 85 (79-92); self-employed 2.1 (1.7-2.6), 2.1, 2.1, 1.8 (1.5-2.2), 1.9 (1.6-2.4), 2.2 (1.8-2.7); \
2023-2025 +0.3 pp (+15.79%, overlapping); 2025 industry 28 categories with point estimates, 27 complete, 25 overlap, O \
2.0 (1.6-2.6) to 1.1 (0.8-1.5), P 1.1 (0.9-1.3) to 1.8 (1.4-2.3), L 0.3 (0.1-1.4) to 0.0 (0.0-n.a.); 2014-2025 industry \
26 comparable, 16 overlap, 9 non-overlap; occupation levels 1 4.0 both endpoints, 2 4.6 to 3.6 (-21.74%), 3 3.4 to 2.3 \
(-32.35%), 4 1.8 to 1.2 (-33.33%), unknown 3.2 to 3.9 (+21.87%), 144 detailed: 138 comparable, 134 complete, 133 \
overlap, 0114 1.3 (1.0-1.7) to 2.8 (1.9-4.2); implied denominator 118.06 (combined rounding 105.5 to 132.2; count-only \
116.7 to 119.4; proportion-only 106.76 to 130.68); S1-S8 and E1-E5 as in Appendix A7; 31 references in first-appearance \
order with corrected volume/issue/pages; 6 AWEH self-citations; abstract 244 words; main text 4,919 words; 3 tables; 3 \
figures; STROBE 33 Reported + 1 N/A (6b). Check v2 fixes (Table 2 Series column and 2025 row; Table A9; Tables A10, \
A11; rounding note) and list any remaining P0/P1/P2 substantiated issues. State explicitly whether any P0 remains.
"""

ROLE_SEED = """ROLE: INDEPENDENT NEW-VENDOR REVIEWER. You have not seen the v1 reviews or author responses except the \
version note above. Provide a fresh independent assessment of v2: judge whether the audit asks a question of \
occupational health and safety methodological importance, whether the tables and figures support each claim, whether \
the conclusions are calibrated to the descriptive design and the no-correction boundary, whether references and \
STROBE mapping are adequate, and whether the manuscript fits Annals of Work Exposures and Health. Identify the \
strongest and weakest points and list only issues you can substantiate from the manuscript and appendix. Be concrete \
and terse; do not invent literature, numbers or reviewer opinions.
"""


def main():
    ms = MS.read_text(encoding="utf-8")
    app = APPX.read_text(encoding="utf-8")
    for key, role in [("deepseek", ROLE_ADV), ("zhipu", ROLE_VERIFY), ("seed", ROLE_SEED)]:
        prompt = (COMMON + "\n" + VERSION_SUMMARY + "\n" + role + "\n" + FOUR_QUESTIONS
                  + "\n\n=== MANUSCRIPT v2 ===\n" + ms + "\n\n=== APPENDIX v2 ===\n" + app + "\n")
        p = OUT / f"gateB_en_v2_prompt_{key}.txt"
        p.write_text(prompt, encoding="utf-8")
        print(key, len(prompt), "chars", hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16])


if __name__ == "__main__":
    main()
