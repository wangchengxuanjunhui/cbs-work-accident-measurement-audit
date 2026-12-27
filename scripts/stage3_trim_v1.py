# -*- coding: utf-8 -*-
from pathlib import Path
P = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-工作事故调查测量审计\Manuscript_en_v1_AWEH.md")
s = P.read_text(encoding="utf-8")

# 1) Discussion replacement
i = s.index("## Discussion"); j = s.index("## Conclusions")
disc = """## Discussion

This audit shows that the Dutch survey-based work-accident series combines three different things: a documented measurement improvement in 2015, a large step in 2019-2020, and a redesign, a correction, and a revision of weighting that bound what can be compared after 2021. The 2014-2025 decline of 0.9 percentage points is therefore not a single stable trend. The 2014-2015 step (0.4 points; 40.71% of the log decline) coincides with the table note that measurement improved through an extra check on whether the accident occurred in the previous 12 months; we do not estimate how much of it reflects a real fall in accidents. Beginning in 2015 gives a decline of 16.67% rather than 26.47%.

After 2015 the decline was concentrated in accidents without absence and with one to three days of absence, while the proportion with four or more days of absence stayed at 0.9% and its share of all accidents rose from 30.0% to 36.0%. Two explanations are compatible with this pattern: fewer minor accidents, or changes in reporting and in the recall window for accidents without absence. The count of accidents with four or more days of absence fell only 3.41% over 2014-2024 and had no trend, whereas the corresponding employee proportion fell 18.18%; the difference follows from different denominators (implied relative employee denominator index 118.06 in 2024, with 2014 = 100). The two indicators should not be used interchangeably.

The 2019-2020 step was the largest non-overlapping adjacent-year fall (-24.24%), and the count series also fell (93 to 77 thousand). The tables do not list 2020 as a measurement-change year, so a real change in accidents and a change in reporting behaviour remain competing explanations that aggregate tables cannot separate. The 2022 NEA redesign produced no visible step in the total, yet the documentation states that figures from 2022 may not be comparable with earlier years; comparisons spanning 2021-2022 therefore carry an unquantifiable measurement risk. The 2023 medical-help change shows why sub-components need separate treatment: the six old and nine new categories cannot be compared, and the multiple-response block cannot be reconciled with the total.

The 2024 occupational table was corrected because its previous version was based on an incomplete classification file; the pre-correction values are not published, so the size of the correction is unknown and was not estimated. Any occupational comparison involving 2024, including the non-overlapping change for primary school teachers, is conditional on the corrected table. The unknown-level proportion ranged from 2.1% to 6.8% and peaked in 2023, one year before the correction; whether this is related to coding completeness is not stated. In industry, 25 of 27 comparable categories overlapped in 2024-2025, and large relative jumps occurred in small categories with wide intervals, so such jumps do not support rankings. For the self-employed, the changed 2025 selectivity correction limits comparisons; the 1.9% to 2.2% change over 2023-2025 has overlapping intervals and is reported descriptively.

Declining response rates (NEA 38.6% in 2024 and 35.9% in 2025; ZEA 27.2% in 2025) are recorded as a limitation; no non-response correction was applied because the published tables do not allow one. These findings connect to methodological work in this journal [12-17] and to earlier Dutch comparisons of retrospective and prospective reports [5] and of NEA and register absence [6]: a self-reported series carries measurement rules that must be named. International reviews of counting methods [4], ESAW coding [9], risk-rate uncertainty [10] and survey-redesign breaks [11] provide the frame.

For users, four citation boundaries follow: state the table edition and year; start comparative statements in 2015; flag comparisons spanning 2022, 2024 occupational data, or the 2025 self-employed round; and do not sum multiple-response or suppressed blocks. For producers, we recommend marking the 2015 and 2022 breaks in the trend table, stating the date and direction of the 2024 correction, and labelling the 2025 self-employed values.

Limitations: this is an audit of published aggregate tables and documentation, not microdata, so it cannot separate real change from reporting, survey-mode and weighting effects or estimate the 2024 correction. The 2015, 2022 and 2025 changes are documented only qualitatively and were not imputed. Suppressed cells were not reconstructed. Search coverage for framing literature was limited; the comparison rests on the cited studies, not an exhaustive review. Findings apply to the inspected editions. The documentation conflict on paper versus internet completion was retained.

"""
s = s[:i] + disc + s[j:]

# 2) Four-day section trim: replace last three paragraphs
i = s.index("In 2024, the accident reasons summed to 85 thousand:")
j = s.index("### Self-employed series")
new_four = """In 2024, the accident reasons summed to 85 thousand (mental overload 22, slips, trips or falls 12, physical overload 12, other 9, cuts or collisions 6, struck by an object 6, fall from height 5, caught 4, road traffic 4, threats, biting or kicking 3, electricity, heat, cold or noise 1, unknown 1). The body-site block summed to 85 thousand (unknown 23, upper limb 19, lower limb 17, head 8, back and spine 8, and the remaining four categories 3 or fewer each). Injury types summed to 86 thousand, one more than the total (mental injury 26, sprain or dislocation 25, undistinguished 10, and five smaller categories). Absence duration summed to 85 thousand (17 for 1-3 months, 16 for 4-6 days, 12 for 1-2 weeks, 12 for 2-3 weeks, and four smaller categories). The nine new medical-help categories summed to 125 thousand (general practitioner 37, emergency department 16, physiotherapy 15, psychologist or GGZ 15, at the workplace 13, no help 11, hospital or clinic without overnight stay 10, hospital with at least one overnight stay 4, other 4).

In 84031NED for 2024, firm size summed to 85 thousand (1-10 employees 8, 10-50 27, 50-250 21, 250-500 8, 500 or more 21, size unknown 0). Firm industry had 21 categories with no value for extraterritorial organisations, and the other 20 summed to 83 thousand, 2 thousand below the total. The table notes record a correction on 14 January 2026 for 2022 and 2023 (extraterritorial organisations wrongly displayed) and 2021 (households wrongly suppressed); in the current table extraterritorial organisations has no value in 2021-2024, households is shown as 0.0 in 2021, and households was suppressed in 2014-2020.

"""
s = s[:i] + new_four + s[j:]

# 3) Sensitivity and external checks trim: replace the long external-anchor paragraph
i = s.index("All 30 news-release table values for 2015-2024")
j = s.index("## Discussion")
new_sens = """All 30 news-release table values for 2015-2024 (10 years times three columns) matched the re-derived series, including 2015 (3.0, 2.1, 0.9), 2023 (2.7, 1.8, 0.9) and 2024 (2.4, 1.5, 0.9); the news text quoted 2.4% for 2024 against 2.7% for 2023 [3]. All 10 values in the NEA 2022 table 9.1.1 series for 2018-2022 matched. The NEA 2022 split-half and weight-model comparisons differed from the 2022 re-derived values by at most 0.1 pp; the description reports 64,700 completed questionnaires and an unweighted response of 36.9%. Response rates were 38.6% in 2024 (68,369 completed) against 37.0% in 2023, and 35.9% in 2025 (56,851 completed); the ZEA 2025 response was 27.2% (6,184 valid responses), against 27.8% in 2023, 32.7% in 2021 and 27.2% in 2019. The CBS ESAW methodological page states that non-fatal accidents with three or more days of absence are based on the NEA and fatal accidents on the cause-of-death register, and that the NEA questionnaire can be completed on paper or via the internet; the NEA 2022, 2024 and 2025 research descriptions state that since 2018 the questionnaire has been internet-only. This documentation conflict is retained and the main analysis follows the research descriptions. The Eurostat ESAW description for the Netherlands states that from 2005 the source is NEA microdata and that 2001-2004 used the workforce survey (EBB); no explanation is given for the choice of 2002 as the index base year. A CBS news release of 14 May 2024 reported the 2023 medical-help distribution as context only, because its denominator differs from the 84030NED 2023 count [31].

"""
s = s[:i] + new_sens + s[j:]
P.write_text(s, encoding="utf-8")
print("ok")
