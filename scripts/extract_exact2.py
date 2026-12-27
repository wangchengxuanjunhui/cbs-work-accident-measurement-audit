# -*- coding: utf-8 -*-
import re
from pathlib import Path
CACHE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")

def find_all(name, kws, before=250, after=900, maxhits=3):
    t = (CACHE / (name + ".txt")).read_text(encoding="utf-8")
    print("\n" + "=" * 30, name)
    for kw in kws:
        hits = [m.start() for m in re.finditer(kw, t, flags=re.I)]
        print(f"--- {kw}: {len(hits)} hits")
        for i in hits[:maxhits]:
            print(t[max(0, i - before): i + after].replace("\n", " "))

find_all("zea2025_methodologie", ["oversampling", "eerdere jaren", "2023", "steekproefontwerp", "selectiviteit in de respons", "responskansen"], 250, 900, 2)
find_all("nea2021_methodologie", ["2.2.10", "Arbeidsongevallen", "extra controle", "afgelopen 12 maanden", "2015"], 200, 1400, 2)
find_all("nea2025_onepage", ["In 2025 zijn", "geen wijzigingen", "9.1 Vergelijkbaarheid", "arbeidsongevallen is een", "2024 zijn er"], 250, 900, 2)
# find NEA 2021 arbeidsongevallen section full
t = (CACHE / "nea2021_methodologie.txt").read_text(encoding="utf-8")
i = t.find("2.2.10")
j = t.find("2.2.11", i)
print("\n=== NEA2021 2.2.10 FULL ===")
print(re.sub(r'\s+', ' ', t[i:j])[:3500])
# news links
raw = (CACHE / "cbs_arbeidsongevallen_news_search").read_bytes().decode("utf-8", "ignore")
links = sorted(set(re.findall(r'href="([^"]*(?:nieuws|artikel)[^"]*)"', raw, flags=re.I)))
print("\nNEWS LINKS:", len(links))
for l in links[:30]:
    print(l)
