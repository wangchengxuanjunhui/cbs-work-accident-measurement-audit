# -*- coding: utf-8 -*-
"""Fetch metadata for selected candidate references via Crossref/Europe PMC, save for verification."""
import requests, json, time
from pathlib import Path
OUT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")
H = {"User-Agent": "MyAIWork-research/1.0 (mailto:wcx15905213607@qq.com)"}
dois = [
    "10.5117/2014.030.001.053", "10.5553/tva/016922162014030001006", "10.1007/bf03089552",
    "10.1007/978-3-211-71556-7_4", "10.21916/mlr.2017.23", "10.1080/10803548.2014.11077033",
    "10.1080/17457300.2014.966119", "10.1111/risa.12354", "10.1016/j.ssci.2015.05.005",
    "10.1177/0282423x241235267", "10.1002/ajim.23319", "10.15585/mmwr.mm6611a6",
    "10.1080/1059924x.2024.2317862", "10.1080/24725838.2025.2602712", "10.1093/annweh/wxy009",
    "10.1093/annweh/wxx094", "10.1093/annweh/wxac002", "10.1093/annweh/wxy023",
    "10.1093/annweh/wxaa060", "10.1093/annweh/wxaa015", "10.1093/annweh/wxaa008",
    "10.1093/annweh/wxab070", "10.1093/annweh/wxag089", "10.1093/annweh/wxac008",
]
res = {}
for doi in dois:
    rec = {"doi": doi}
    for att in range(2):
        try:
            r = requests.get("https://api.crossref.org/works/" + doi, headers=H, timeout=45)
            if r.status_code == 200:
                it = r.json()["message"]
                rec["crossref"] = {
                    "title": (it.get("title") or [""])[0],
                    "authors": [(a.get("family") or "") + ", " + (a.get("given") or "") for a in it.get("author", [])],
                    "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
                    "journal": (it.get("container-title") or [""])[0],
                    "volume": it.get("volume"), "issue": it.get("issue"), "page": it.get("page"),
                    "type": it.get("type"),
                }
                break
            else:
                rec["crossref_status"] = r.status_code
        except Exception as e:
            rec["crossref_error"] = repr(e)[:120]
        time.sleep(2)
    try:
        r2 = requests.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search", params={"query": f'DOI:"{doi}"', "format": "json", "resultType": "core"}, headers=H, timeout=45)
        if r2.status_code == 200:
            rr = r2.json().get("resultList", {}).get("result", [])
            if rr:
                x = rr[0]
                rec["europepmc"] = {"title": x.get("title"), "authors": x.get("authorString"), "year": x.get("pubYear"),
                                    "journal": x.get("journalInfo", {}).get("journal", {}).get("title"), "pmid": x.get("pmid"), "pmcid": x.get("pmcid")}
    except Exception as e:
        rec["europepmc_error"] = repr(e)[:120]
    res[doi] = rec
    cr = rec.get("crossref", {})
    print(doi, "|", cr.get("year"), "|", (cr.get("title") or "")[:110], "|", cr.get("journal"), "|", rec.get("europepmc", {}).get("title", "")[:60])
(OUT / "stage1_cbs_ref_metadata.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
