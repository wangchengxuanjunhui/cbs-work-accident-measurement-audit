# -*- coding: utf-8 -*-
from pathlib import Path
P = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-工作事故调查测量审计\Manuscript_en_v1_AWEH.md")
s = P.read_text(encoding="utf-8")
a0 = s.index("## Abstract"); a1 = s.index("## Introduction")
new_abs = """## Abstract

**Objectives:** The Dutch National Working Conditions Survey (NEA) and the Self-Employed Survey (ZEA) provide the official self-reported work-accident series. We audited whether the 2014-2025 annual series can be read as a continuous trend.

**Methods:** Retrospective measurement audit of eight CBS StatLine tables (employees 2014-2025; self-employed 2015-2025), official table notes, survey documentation, and news releases. We quantified changes with 95% confidence interval (CI) overlap, log-linear trends with heteroskedasticity-consistent standard errors, a log decomposition, block-sum reconciliations, and a suppression inventory.

**Results:** The employee work-accident proportion fell from 3.4% (95% CI 3.2-3.7) in 2014 to 2.5% (2.4-2.7) in 2025 (-0.9 percentage points; -26.47%; CIs non-overlapping). The 2014-2015 step (-0.4 points; -11.76%) is attributed by CBS to improved measurement and accounted for 40.71% of the log decline; over 2015-2025 the fall was 0.5 points (-16.67%). The proportion with four or more days of absence was 0.9% in both 2015 and 2025 while its share of all accidents rose from 30.0% to 36.0%; the count fell from 88 to 85 thousand (2014-2024; -3.41%). The 2019-2020 step was -24.24% (CIs non-overlapping). Documentation records a 2022 NEA redesign, a correction of the 2024 occupational table (pre-correction values not published), a changed 2025 ZEA selectivity correction, missing accident reasons in 2014-2016, medical-help categories expanded from six to nine in 2023, and suppression under 100 observations. In 2025, 25 of 27 comparable industry categories with full intervals overlapped. The self-employed proportion was 2.1% in 2015 and 2.2% in 2025 (overlapping).

**Conclusions:** The employee series is not a single 2014-2025 trend; a comparable window starts in 2015, and citations should name the edition, break years, and suppression rules.

**Keywords:** data quality; measurement audit; occupational injuries; self-report; survey; the Netherlands

"""
s = s[:a0] + new_abs + s[a1:]
P.write_text(s, encoding="utf-8")
print("ok")
