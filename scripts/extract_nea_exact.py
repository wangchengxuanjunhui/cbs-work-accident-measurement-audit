# -*- coding: utf-8 -*-
import re, json
from pathlib import Path
C = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")

def text(n):
    t = (C / (n + ".txt")).read_text(encoding="utf-8")
    return re.sub(r'[ \t]+', ' ', t)

def slice_between(t, start, end):
    i = t.find(start); j = t.find(end, i + len(start))
    return t[i:j].strip() if i >= 0 else ""

t22 = text("nea2022_onepage")
t24 = text("nea2024_onepage")
out = {}
out["nea2022_2_1"] = slice_between(t22, "2.1 Steekproef", "2.2 Vragenlijst")[:2500]
out["nea2022_2_2"] = slice_between(t22, "2.2 Vragenlijst", "2.3 Weging")[:4500]
out["nea2022_2_3"] = slice_between(t22, "2.3 Weging", "3. Onderwerpen")[:2000]
out["nea2022_4_2"] = slice_between(t22, "4.2 Benaderingsstrategie", "4.3 Vragenlijstontwikkeling")[:1800]
out["nea2022_4_4"] = slice_between(t22, "4.4 Veldwerk", "5. Verwerken")[:1800]
out["nea2022_9_1"] = slice_between(t22, "9.1 Vergelijkbaarheid 2022 met eerdere jaren", "9.2 Volgtijdelijke")[:4200]
out["nea2024_9_1"] = slice_between(t24, "9.1 Vergelijkbaarheid 2024 met eerdere jaren", "9.2 Vergelijkbaarheid 2023")[:1800]
out["nea2024_4_4"] = slice_between(t24, "4.4 Veldwerk", "5. Verwerken")[:1400]
out["nea2024_9_2"] = slice_between(t24, "9.2 Vergelijkbaarheid 2023 met eerdere jaren", "10. Gebruik")[:2600]
out["nea2024_ch3_arbeid"] = slice_between(t24, "Bij de vragen over arbeidsongevallen", "Bij de vragen over onderwijs")[:400]
out["nea2024_itemnonresponse_plaats"] = slice_between(t24, "Bij de vraag naar de plaats waarin het arbeidsongeval", "8.2 Item non-respons")[:700]

# print all
for k, v in out.items():
    print("#" * 30, k)
    print(v[:4000])
    print()

(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache\nea_evidence_snippets.json")).write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
