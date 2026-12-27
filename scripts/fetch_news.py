# -*- coding: utf-8 -*-
import requests, re, hashlib, json
from pathlib import Path
CACHE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36", "Accept-Language": "nl-NL,nl;q=0.9"}
urls = {
    "cbs_news_2026_03": "https://www.cbs.nl/nl-nl/nieuws/2026/03/minder-werknemers-met-een-arbeidsongeval",
    "cbs_news_2024_20": "https://www.cbs.nl/nl-nl/nieuws/2024/20/vaakst-arbeidsongeval-met-verzuim-bij-politie-en-brandweer",
}
def html_text(b):
    t = b.decode("utf-8", "ignore")
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<(br|/p|/div|/li|/h[1-6]|/tr)[^>]*>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    for a, b2 in [('&nbsp;', ' '), ('&amp;', '&'), ('&quot;', '"'), ('&#39;', "'"), ('&lt;', '<'), ('&gt;', '>')]:
        t = t.replace(a, b2)
    t = re.sub(r'[ \t]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n', t)
    return t.strip()
man = {}
for n, u in urls.items():
    r = requests.get(u, headers=H, timeout=60)
    (CACHE / (n + ".html")).write_bytes(r.content)
    txt = html_text(r.content)
    (CACHE / (n + ".txt")).write_text(txt, encoding="utf-8")
    man[n] = {"url": u, "status": r.status_code, "bytes": len(r.content), "sha256": hashlib.sha256(r.content).hexdigest(), "text_chars": len(txt)}
    print("=" * 25, n, r.status_code, len(r.content), len(txt))
    i = txt.find("Arbeidsongevallen")
    print(txt[i:i + 3500] if i >= 0 else txt[:2500])
(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_cbs\news_manifest.json")).write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
