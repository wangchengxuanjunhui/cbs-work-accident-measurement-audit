# -*- coding: utf-8 -*-
import requests, re, json, hashlib
from pathlib import Path
CACHE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36"}
urls = {
    "ijomeh_about": "https://ijomeh.eu/About-the-Journal,119.html",
    "ijomeh_instructions": "https://ijomeh.eu/Instructions-for-Authors,120.html",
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
for n, u in urls.items():
    r = requests.get(u, headers=H, timeout=60)
    (CACHE / (n + ".html")).write_bytes(r.content)
    txt = html_text(r.content)
    (CACHE / (n + ".txt")).write_text(txt, encoding="utf-8")
    print("=" * 25, n, r.status_code, len(r.content), len(txt), hashlib.sha256(r.content).hexdigest()[:16])
    for kw in ["Aims", "Scope", "scope", "publishes", "journal", "word", "abstract", "Article", "APC", "fee", "charge", "Original"]:
        i = txt.lower().find(kw.lower())
        if i >= 0:
            print(" [" + kw + "]", txt[max(0, i - 120): i + 450].replace("\n", " "))
