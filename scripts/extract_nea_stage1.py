# -*- coding: utf-8 -*-
import requests, re, json, hashlib
from pathlib import Path

CACHE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36",
     "Accept-Language": "nl-NL,nl;q=0.9,en;q=0.8"}

def html_to_text(b):
    t = b.decode("utf-8", "ignore")
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<(br|/p|/div|/li|/h[1-6]|/tr)[^>]*>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    for a, b2 in [('&nbsp;', ' '), ('&amp;', '&'), ('&quot;', '"'), ('&#39;', "'"), ('&lt;', '<'), ('&gt;', '>')]:
        t = t.replace(a, b2)
    t = re.sub(r'[ \t\r\f\v]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n\n', t)
    return t.strip()

urls = [
    ("nea2022_onepage", "https://www.cbs.nl/nl-nl/longread/rapportages/2023/nationale-enquete-arbeidsomstandigheden--nea---2022-onderzoeksbeschrijving?onepage=true"),
    ("nea2024_onepage", "https://www.cbs.nl/nl-nl/longread/rapportages/2025/nationale-enquete-arbeidsomstandigheden--nea---2024-onderzoeksbeschrijving?onepage=true"),
]
for n, u in urls:
    p = CACHE / (n + ".bin")
    if not p.exists():
        r = requests.get(u, headers=H, timeout=90)
        p.write_bytes(r.content)
        print(n, r.status_code, len(r.content))
    b = p.read_bytes()
    txt = html_to_text(b)
    (CACHE / (n + ".txt")).write_text(txt, encoding="utf-8")
    print(n, "bytes", len(b), "sha256", hashlib.sha256(b).hexdigest()[:16], "text", len(txt))

# print key sections from NEA 2022
t22 = html_to_text((CACHE / "nea2022_onepage.bin").read_bytes())
for kw in ["Arbeidsongevallen", "2.1 Steekproef", "2.2 Vragenlijst", "2.3 Veldwerk", "2.4 Verwerken",
           "9. Vergelijkbaarheid", "Arbeidsomstandigheden", "responspercentage", "CAWI", "online",
           "vragenlijst", "arbeidsongeval"]:
    idxs = [m.start() for m in re.finditer(kw, t22)]
    print("\n### KW", kw, "hits", len(idxs))
    for i in idxs[:2]:
        print(t22[max(0, i - 200): i + 700].replace("\n", " "))
