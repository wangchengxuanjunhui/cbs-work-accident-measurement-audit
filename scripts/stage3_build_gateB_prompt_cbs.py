# -*- coding: utf-8 -*-
"""Build Gate B independent review prompts for B-42 (AWEH)."""
import hashlib
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-工作事故调查测量审计")
OUT = Path(__file__).resolve().parent
MS = S3 / "Manuscript_en_v1_AWEH.md"
APPX = S3 / "Appendix_en_v1_AWEH.md"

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
rule: the word count excluding abstract, references, tables and figures must be stated at submission and the \
Submission categories section gives word limits; the archived 2021 text of the same section says Original research \
papers must be under 5,000 words and have up to six tables or figures; Vancouver square-bracket numbered references in \
first-appearance order; abstract structured. The manuscript is a retrospective measurement audit of the Dutch CBS \
StatLine survey-based work-accident series 2014-2025 (eight tables; employee annual series 2014-2025, count series \
2014-2024, self-employed biennial 2015-2025), using official table notes, NEA 2022/2024/2025 and ZEA 2025 research \
descriptions, the CBS ESAW methodology page, the Eurostat ESAW description, and two CBS news releases. It is descriptive \
and makes no causal claims, does not estimate the true burden of work accidents, and does not correct or replace the \
source tables. Main text is 4,792 words (Introduction to Conclusions, excluding abstract, references, tables and figure \
legends); abstract 249 words; 3 tables; 3 figures (6 items); 31 references including 6 AWEH self-citations (refs 12-17). \
Be concrete, terse and evidence-grounded. Do not invent literature, numbers, DOIs or reviewer opinions. Respond in \
English.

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

ROLE_ADV = """ROLE: ADVERSARIAL REVIEWER. Your job is to try to refute the manuscript's main claims and find any internal \
contradiction, arithmetic error, overstatement, hidden causal language, or scope/reporting weakness. Check especially: \
(a) whether the log decomposition (2014-2015 -0.125163 = 40.71% of -0.307485; 2015-2019 +0.09531 = -31.0%; 2019-2020 \
-0.277632 = 90.29%; 2015-2025 -0.182322 = 59.29%) is arithmetically right and correctly interpreted; (b) whether the \
2015 measurement-step claim overstates what the CBS table note says (the note says measurement improved through an \
extra check; the count and the 4+ proportion also fell in 2015); (c) whether the 2019-2020 step is correctly left \
unattributed and whether the claim that 2021-2022 showed no visible step is supported; (d) whether '4+ share of total \
rose from 30.0% to 36.0%' is consistent with the component rounding and with 2014 = 32.35%; (e) whether the count \
series (2014-2024, -3.41%, no trend) and proportion series (-18.18%) are correctly described as having different \
denominators and whether the implied denominator index (118.06, range 106.76-130.68) is over-interpreted; (f) whether \
the 2024 occupational correction is correctly described as unquantifiable; (g) whether the 2025 ZEA change is \
correctly bounded; (h) whether the industry/occupation comparisons and the 25 of 27 overlap count are correct; (i) \
whether the abstract and conclusions overclaim relative to a descriptive audit; (j) whether 6 AWEH self-citations out \
of 31 references is defensible; (k) whether the manuscript fits AWEH scope.
"""

ROLE_VERIFY = """ROLE: VERIFICATION REVIEWER. Verify factual, arithmetic and reporting integrity. Check that the \
abstract, main text, Tables 1-3, Figures 1-3, Appendix Tables A1-A8 and STROBE checklist are mutually consistent. Check \
key values: 2014 3.4% (3.2-3.7) to 2025 2.5% (2.4-2.7), -0.9 pp, -26.47%, CIs non-overlapping; 2015 3.0% (2.8-3.2) to \
2025 -0.5 pp, -16.67%; 2014-2015 step -0.4 pp (-11.76%, CIs touch at 3.2), 40.71% of the log decline; 2019-2020 step \
-0.8 pp (-24.24%, non-overlapping); adjacent pairs 9 of 11 overlap, only 2016-2017 (+0.4 pp; +13.33%) and 2019-2020 do \
not; 2021-2022 flat 2.6, 2022-2023 +0.1 (+3.85%), 2023-2024 -0.3 (-11.11%), 2024-2025 +0.1 (+4.17%); trends: total \
2014-2025 -2.852%/yr (95% CI -3.815 to -1.879; p=7.147e-05; R2 0.666; n=12), 2015-2025 -2.766% (-4.1 to -1.414; \
p=1.300e-03; R2 0.592; n=11), 2014-2019 +0.212% (p=0.8937), 2021-2025 -1.572% (-3.952 to 0.867; p=0.1314), 4+ -1.507% \
(-3.037 to 0.047; p=0.05599; R2 0.285), 1+ -2.564% (-3.722 to -1.392; p=6.806e-04; R2 0.6482), no absence -3.33% \
(-4.161 to -2.491; p=5.398e-06; R2 0.6781), count 2014-2024 +0.147% (-1.364 to 1.68; p=0.8322; R2 0.004; n=11), 4+ \
share +0.4724 pp/yr (0.1139 to 0.831; p=0.01490; R2 0.4379; n=12); components 2014-2025: no absence 1.8 to 1.3 \
(-27.78%), 1+ 1.7 to 1.2 (-29.41%), 4+ 1.1 to 0.9 (-18.18%), 4+ share 30.0% (2015) and 36.0% (2025), 32.35% (2014); \
injury types physical 2.2 to 1.7 (-22.73%), mental 0.5 to 0.5, undistinguished 0.5 to 0.2 (-60.0%), unknown 0.3 to 0.1 \
(-66.67%); counts 88 (80-96), 73 (66-80), 81 (74-89), 93 (86-102), 91 (85-98), 93 (86-100), 77 (71-83), 82 (76-90), \
85 (78-92), 85 (78-92), 85 (79-92) for 2014-2024; closure absence exact 8 years and +0.1 in 2014, 2015, 2018, 2024, \
injury exact 6 years, -0.1 in 2016, 2018, 2023, 2024, -0.2 in 2019, +0.1 in 2014; suppression: 83158 3 (2014), 2 \
(2015-2020), 1 (2021-2025), 84433 10,5,6,8,5,5,5,11,6,5,6,6, 84030 21 (2014-2016), 9 (2017-2022), 6 (2023-2024), \
84031 2 (2014-2020), 1 (2021-2024), 83731 4,3,3,1,1,3 for 2015-2025, 83732 all 0; 2024-2025 industry: 28 categories \
with point estimates, 27 complete intervals, 25 overlapped, non-overlap O 2.0 to 1.1 (-45.0%) and P 1.1 to 1.8 \
(+63.64%), L 0.3 to 0.0 missing upper bound, 14 rose, 11 fell, 3 unchanged, 12 jumps >=25% (9 overlap, 2 not, 1 \
missing bound), K 0.3 to 0.6 (+100%), T 1.4 to 2.5 (+78.57%), S 2.9 to 0.9 (-68.97%); 2014-2025 industry: 26 \
comparable, 25 complete, 16 overlap, 9 not, 21 fell, 4 rose, 1 unchanged, A 6.6 to 2.2 (-66.67%), O 2.9 to 1.1 \
(-62.07%), B-E 4.0 to 2.7 (-32.5%), rises E +63.64%, D +57.14%, N +17.24%, H +4.35%; occupation unknown level 3.2, \
4.4, 4.2, 2.1, 6.5, 3.1, 2.6, 2.1, 4.2, 6.8, 3.7, 3.9 for 2014-2025; level 1 4.0 both endpoints; level 2 4.6 to 3.6 \
(-21.74%), level 3 3.4 to 2.3 (-32.35%), level 4 1.8 to 1.2 (-33.33%), unknown 3.2 to 3.9 (+21.87%); 144 detailed, 138 \
comparable, 134 complete, 133 overlap, one non-overlap 0114 1.3 (1.0-1.7) to 2.8 (1.9-4.2); men 3.9 to 2.8 (-28.21%), \
women 2.9 to 2.2 (-24.14%), gap 1.0 to 0.6; age declines 15.91%, 25.71%, 28.13%, 41.18%, 20.0%, 17.39%; 2015 65-75 0.2% \
(0.0-1.2); Netherlands-born 3.4 to 2.3 (-32.35%), foreign-born 3.5 to 3.6 (+2.86%), difference 0.1 to 1.3; part-time \
3.3 to 2.6 (-21.21%), full-time 3.6 to 2.4 (-33.33%); 2024 reasons sum 85 (mental overload 22, slips 12, physical \
overload 12, other 9, cuts 6, struck 6, fall 5, caught 4, road 4, threats 3, electricity 1, unknown 1); body site sum \
85 (unknown 23, upper limb 19, lower limb 17, head 8, back 8); injury types sum 86 (mental 26, sprain 25, \
undistinguished 10); duration sum 85 (1-3 months 17, 4-6 days 16), medical help new 9 categories sum 125 (GP 37, ED \
16, physio 15, psychologist/GGZ 15, workplace 13, no help 11, hospital no overnight 10, hospital overnight 4, other \
4); old help 6 categories sums 102, 82, 90, 103, 100, 102, 86, 92, 96 for 2014-2022; 84031 2024 firm size 8, 27, 21, \
8, 21, 0 sum 85, firm industry 20 categories sum 83, correction 14 January 2026; self-employed 2.1 (1.7-2.6), 2.1, 2.1, \
1.8 (1.5-2.2), 1.9 (1.6-2.4), 2.2 (1.8-2.7); changes +4.76%, -9.52%, +5.56%, +15.79%; 2025 components 0.8, 1.2, 0.8, \
sum 2.0 vs 2.2 (-0.2); gaps 0.0, 0.0, 0.0, +0.1, +0.1, -0.2; 2025 men 2.6, women 1.6; types 2.3, 2.3, 2.2, 2.0; S1 \
excluding 2020-2021 -2.736%/yr (-3.804 to -1.656; p=4.076e-04; R2 0.726), means 3.16 vs 2.55 (-19.3%); S2 means 3.16 vs \
2.56 (-18.99%), 2015-2019 +2.259%/yr (0.155 to 4.407; p=0.04185), 2021-2025 -1.572%/yr; S3 -16.67%, trend -2.766%; S4 \
-29.41% (-2.564%/yr); S5 17 overlap, 2 non-overlap (O, P), 1 incomplete (L); S6 five levels overlap 2024-2025, 2014-2025 \
2 overlap and 3 non-overlap; S7 endpoint range -28.99% to -23.88%; S8 implied denominator 118.06 (106.76-130.68); E1 30 \
news values matched; E2 10 NEA 2022 values matched; E3 within 0.1 pp, 64,700 completed, 36.9%; E4 paper vs internet \
conflict retained; E5 38.6% (68,369), 35.9% (56,851), 27.2% (6,184), 27.8%, 32.7%, 27.2%; references 1-31 in first \
appearance order with corrected volume/issue/pages; 6 AWEH self-citations; abstract 249 words; main text 4,792 words; \
3 tables; 3 figures; STROBE 33 Reported + 1 N/A (6b). Flag any inconsistency you can substantiate. Then answer the \
four questions and list P0/P1/P2 issues. State explicitly whether any P0 remains.
"""

ROLE_KIMI = """ROLE: INDEPENDENT THIRD-VENDOR REVIEWER. You have not seen other reviews. Provide a fresh independent \
assessment: judge whether the audit asks a question of occupational health methodology importance, whether the tables \
and figures support each claim, whether the conclusions are calibrated to the descriptive design and the \
no-correction boundary, whether the references and STROBE mapping are adequate, and whether the manuscript fits \
Annals of Work Exposures and Health. Identify the strongest and weakest points and list only issues you can \
substantiate from the manuscript and appendix.
"""


def main():
    ms = MS.read_text(encoding="utf-8")
    app = APPX.read_text(encoding="utf-8")
    for key, role in [("deepseek", ROLE_ADV), ("zhipu", ROLE_VERIFY), ("kimi", ROLE_KIMI)]:
        prompt = (COMMON + "\n" + role + "\n" + FOUR_QUESTIONS + "\n\n=== MANUSCRIPT v1 ===\n" + ms
                  + "\n\n=== APPENDIX v1 ===\n" + app + "\n")
        p = OUT / f"gateB_en_v1_prompt_{key}.txt"
        p.write_text(prompt, encoding="utf-8")
        print(key, len(prompt), "chars", hashlib.sha256(prompt.encode("utf-8")).hexdigest()[:16])


if __name__ == "__main__":
    main()
