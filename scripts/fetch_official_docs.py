# -*- coding: utf-8 -*-
"""Fetch official Dutch CBS / Eurostat documents relevant to stage 1."""
import requests, re, json, hashlib
from pathlib import Path

CACHE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36",
     "Accept-Language": "nl-NL,nl;q=0.9,en;q=0.8"}

items = [
    ("cbs_esaw_method_page", "https://www.cbs.nl/nl-nl/onze-diensten/methoden/onderzoeksomschrijvingen/korte-onderzoeksomschrijvingen/european-statistics-on-accidents-at-work--esaw--", "html"),
    ("zea2025_methodologie.pdf", "https://www.cbs.nl/-/media/_pdf/2025/27/methodologischrapport_zea2025.pdf", "pdf"),
    ("zea2021.pdf", "https://www.cbs.nl/-/media/_pdf/2021/27/zea2021.pdf", "pdf"),
    ("eurostat_hsw_acc7_work_esms_an_1.pdf", "https://ec.europa.eu/eurostat/cache/metadata/Annexes/hsw_acc7_work_esms_an_1.pdf", "pdf"),
    ("nea2021_methodologie.pdf", "https://monitorarbeid.tno.nl/wp-content/uploads/sites/16/2023/10/NEA-2021-Methodologie-Digitoegankelijk.pdf", "pdf"),
    ("nea2025_onepage", "https://www.cbs.nl/nl-nl/longread/rapportages/2026/nationale-enquete-arbeidsomstandigheden--nea---2025-onderzoeksbeschrijving?onepage=true", "html"),
    ("nea2025_onderzoek_root", "https://www.cbs.nl/nl-nl/longread/rapportages/2026/nationale-enquete-arbeidsomstandigheden--nea---2025-onderzoeksbeschrijving", "html"),
    ("cbs_arbeidsongevallen_news_search", "https://www.cbs.nl/nl-nl/zoeken?q=arbeidsongevallen", "html"),
]
man = {}
for name, url, kind in items:
    try:
        r = requests.get(url, headers=H, timeout=90, allow_redirects=True)
        p = CACHE / name
        p.write_bytes(r.content)
        man[name] = {"url": url, "status": r.status_code, "final_url": r.url, "bytes": len(r.content),
                     "sha256": hashlib.sha256(r.content).hexdigest(),
                     "content_type": r.headers.get("Content-Type", "")}
        print(name, r.status_code, len(r.content), r.headers.get("Content-Type", ""), r.url[:100])
    except Exception as e:
        man[name] = {"url": url, "error": repr(e)[:200]}
        print(name, "ERR", repr(e)[:120])
(CACHE / "official_docs_manifest.json").write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
