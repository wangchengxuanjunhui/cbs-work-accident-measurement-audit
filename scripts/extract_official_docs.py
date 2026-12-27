# -*- coding: utf-8 -*-
import re, json, hashlib
from pathlib import Path
CACHE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")

def html_text(b):
    t = b.decode("utf-8", "ignore")
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<(br|/p|/div|/li|/h[1-6]|/tr)[^>]*>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    for a, b2 in [('&nbsp;', ' '), ('&amp;', '&'), ('&quot;', '"'), ('&#39;', "'"), ('&lt;', '<'), ('&gt;', '>'), ('&#xEA;', 'ê')]:
        t = t.replace(a, b2)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t)
    return t.strip()

import fitz
for name in ["cbs_esaw_method_page", "nea2025_onepage", "nea2025_onderzoek_root", "cbs_arbeidsongevallen_news_search"]:
    p = CACHE / name
    if p.exists():
        txt = html_text(p.read_bytes())
        (CACHE / (name + ".txt")).write_text(txt, encoding="utf-8")
        print("HTML", name, len(txt))

for name in ["zea2025_methodologie.pdf", "zea2021.pdf", "eurostat_hsw_acc7_work_esms_an_1.pdf", "nea2021_methodologie.pdf"]:
    p = CACHE / name
    if p.exists():
        doc = fitz.open(p)
        pages = []
        for i, pg in enumerate(doc):
            pages.append(f"\n[page {i+1}]\n" + pg.get_text())
        txt = "".join(pages)
        (CACHE / (name.replace(".pdf", ".txt"))).write_text(txt, encoding="utf-8")
        print("PDF", name, "pages", len(doc), "chars", len(txt))

# print key contexts
def show(name, kws, before=200, after=600, maxhits=3):
    p = CACHE / (name + ".txt")
    t = p.read_text(encoding="utf-8")
    print("\n" + "#" * 30, name)
    for kw in kws:
        hits = [m.start() for m in re.finditer(kw, t, flags=re.I)]
        print(f"--- {kw}: {len(hits)} hits")
        for i in hits[:maxhits]:
            print(t[max(0, i - before): i + after].replace("\n", " "))

show("cbs_esaw_method_page", ["Doel", "Soort onderzoek", "Waarnemingsmethode", "gegevensverzameling", "NEA", "dodelijke", "3 dagen", "vier dagen"], 100, 700, 2)
show("zea2025_methodologie", ["selectiviteit", "correctie", "2025", "arbeidsongeval", "respons", "weging"], 200, 900, 2)
show("eurostat_hsw_acc7_work_esms_an_1", ["Netherlands", "NEA", "source", "reference"], 200, 900, 3)
show("nea2025_onepage", ["Wijzigingen in 2025", "9.1 Vergelijkbaarheid 2025", "arbeidsongeval", "responspercentage"], 150, 800, 2)
show("nea2021_methodologie", ["arbeidsongeval", "2015", "controle", "twaalf maanden"], 150, 700, 2)
# extract links from search page
t = (CACHE / "cbs_arbeidsongevallen_news_search.txt").read_text(encoding="utf-8")
print("\nSEARCH PAGE first 1500:", t[:1500])
