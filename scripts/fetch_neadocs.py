# -*- coding: utf-8 -*-
"""Probe and fetch NEA 2022/2024 research descriptions and CBS news pages."""
import requests, re, json, time, hashlib
from pathlib import Path

CACHE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")
CACHE.mkdir(parents=True, exist_ok=True)
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36",
     "Accept-Language": "nl-NL,nl;q=0.9,en;q=0.8"}

def get(name, url, timeout=60):
    try:
        r = requests.get(url, headers=H, timeout=timeout, allow_redirects=True)
        (CACHE / (name + ".bin")).write_bytes(r.content)
        txt = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r.content.decode("utf-8", "ignore"), flags=re.S | re.I)
        txt = re.sub(r'<[^>]+>', ' ', txt)
        txt = re.sub(r'\s+', ' ', txt)
        print(name, r.status_code, len(r.content), "final", r.url[:120], "text", len(txt))
        return r, txt
    except Exception as e:
        print(name, "ERR", repr(e)[:160])
        return None, ""

base22 = "https://www.cbs.nl/nl-nl/longread/rapportages/2023/nationale-enquete-arbeidsomstandigheden--nea---2022-onderzoeksbeschrijving"
r, t = get("nea2022_onepage", base22 + "?onepage=true")
if t:
    for kw in ["Wijzigingen in 2022", "arbeidsongevallen", "Arbeidsongevallen", "2022 zijn", "steekproef", "respons"]:
        i = t.find(kw)
        if i >= 0:
            print("  [", kw, "]", t[max(0, i - 200): i + 500])

# Probe NEA 2024 description URL variants
cands = [
    ("nea2024_root", "https://www.cbs.nl/nl-nl/longread/rapportages/2025/nationale-enquete-arbeidsomstandigheden--nea---2024-onderzoeksbeschrijving"),
    ("nea2024_root_onepage", "https://www.cbs.nl/nl-nl/longread/rapportages/2025/nationale-enquete-arbeidsomstandigheden--nea---2024-onderzoeksbeschrijving?onepage=true"),
    ("nea2024_root2", "https://www.cbs.nl/nl-nl/longread/rapportages/2025/nationale-enquete-arbeidsomstandigheden--nea---2024-onderzoeksbeschrijving/1-inleiding"),
    ("nea2024_root3", "https://www.cbs.nl/nl-nl/longread/rapportages/2025/nationale-enquete-arbeidsomstandigheden--nea---2024"),
]
for n, u in cands:
    r, t = get(n, u)
    if r is not None and r.status_code == 200 and len(t) > 2000:
        for kw in ["arbeidsongeval", "Arbeidsongeval", "verzuim", "2024", "selectiviteit"]:
            i = t.find(kw)
            if i >= 0:
                print("  [", n, kw, "]", t[max(0, i - 150): i + 400])
        break
