# -*- coding: utf-8 -*-
import requests, time, json, re
from pathlib import Path
H = {"User-Agent": "MyAIWork-research/1.0 (mailto:wcx15905213607@qq.com)"}
OUT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\aweh_focus_search.json")
queries = ["occupational accident", "work-related injury", "injury surveillance", "accident reporting",
           "self-reported exposure", "survey methodology", "statistics", "underreporting", "recall bias",
           "data quality", "Netherlands survey", "questionnaire comparability", "trend comparability",
           "occupational injury", "workplace injury", "reporting system"]
res = []
for q in queries:
    for att in range(3):
        try:
            r = requests.get("https://api.crossref.org/works", params={
                "query.title": q, "rows": 20, "filter": "issn:2398-7308", "select": "DOI,title,issued,author,is-referenced-by-count,container-title"
            }, headers=H, timeout=60)
            if r.status_code == 200:
                hits = []
                for it in r.json()["message"]["items"]:
                    hits.append({"title": (it.get("title") or [""])[0],
                                 "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
                                 "doi": (it.get("DOI") or "").lower(), "cited": it.get("is-referenced-by-count"),
                                 "authors": ", ".join([(a.get("family") or "") for a in it.get("author", [])[:4]])})
                res.append({"query": q, "hits": hits})
                print("==", q, len(hits))
                for h in hits[:12]:
                    print("  ", h["year"], h["doi"], "|", h["title"][:120])
                break
            else:
                print("status", r.status_code)
        except Exception as e:
            print("err", repr(e)[:80])
        time.sleep(3)
    time.sleep(1.0)
OUT.write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
