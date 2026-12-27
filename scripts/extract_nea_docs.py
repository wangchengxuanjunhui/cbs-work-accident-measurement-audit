# -*- coding: utf-8 -*-
"""Extract readable text from cached Dutch CBS/NEA HTML snapshots."""
import re, json, hashlib
from pathlib import Path

SRC = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_radar\_cache_r25")
OUT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_cbs")

def html_to_text(b):
    t = b.decode("utf-8", "ignore")
    t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', t, flags=re.S | re.I)
    t = re.sub(r'<(br|/p|/div|/li|/h[1-6]|/tr)[^>]*>', '\n', t, flags=re.I)
    t = re.sub(r'<[^>]+>', ' ', t)
    t = t.replace('&nbsp;', ' ').replace('&amp;', '&').replace('&quot;', '"')
    t = t.replace('&#39;', "'").replace('&lt;', '<').replace('&gt;', '>')
    t = re.sub(r'[ \t\r\f\v]+', ' ', t)
    t = re.sub(r'\n\s*\n+', '\n\n', t)
    return t.strip()

files = ["cbs_nea2022_onderzoek.bin", "cbs_nea2024_onderzoek.bin", "cbs_nea2022.bin",
         "cbs_84030_page.bin", "cbs_83158_page.bin"]
manifest = {}
for name in files:
    p = SRC / name
    if not p.exists():
        print("MISSING", name)
        continue
    b = p.read_bytes()
    txt = html_to_text(b)
    out = OUT / (name.replace(".bin", ".txt"))
    out.write_text(txt, encoding="utf-8")
    manifest[name] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(),
                      "text_chars": len(txt)}
    print("=" * 25, name, len(b), "text", len(txt))
    # print keyword contexts
    for kw in ["arbeidsongeval", "Arbeidsongeval", "verzuim", "2015", "2022", "respons",
               "steekproef", "selectiviteit", "ZEA", "zelfstandig"]:
        for m in list(re.finditer(kw, txt))[:3]:
            i = m.start()
            print(f"  [{kw}] ...{txt[max(0,i-120):i+260]}...")
            break
print(json.dumps(manifest, ensure_ascii=False, indent=2))
(OUT / "nea_docs_extract_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
