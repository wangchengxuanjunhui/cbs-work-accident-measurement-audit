# -*- coding: utf-8 -*-
"""Formal literature search for stage 1 CBS work accident measurement audit.
Queries Europe PMC and Crossref REST APIs; records every query and hit."""
import requests, json, time, re
from pathlib import Path

OUT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")
H = {"User-Agent": "MyAIWork-research/1.0 (mailto:wcx15905213607@qq.com)"}
records = {"note": "Stage 1 formal search 2026-12-27. OpenAlex and Semantic Scholar returned rate-limit errors in paper_search tool calls; recorded separately. No full text read except official PDFs/HTML.",
           "europepmc": [], "crossref": [], "aweh_selfcite_candidates": []}

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"

def epmc(q, label, n=15):
    try:
        r = requests.get(EPMC, params={"query": q, "format": "json", "pageSize": n, "resultType": "core"}, headers=H, timeout=60)
        d = r.json()
        hits = []
        for x in d.get("resultList", {}).get("result", []):
            hits.append({
                "title": x.get("title"), "authors": x.get("authorString"), "year": x.get("pubYear"),
                "journal": x.get("journalInfo", {}).get("journal", {}).get("title") or x.get("bookOrReportDetails", {}).get("publisher"),
                "doi": (x.get("doi") or "").lower() or None, "pmid": x.get("pmid"), "pmcid": x.get("pmcid"),
                "cited_by": x.get("citedByCount"), "abstract": (x.get("abstractText") or "")[:400],
            })
        records["europepmc"].append({"label": label, "query": q, "hitCount": d.get("hitCount"), "hits": hits})
        print("EPMC", label, d.get("hitCount"))
        for h in hits[:10]:
            print("  ", h["year"], "|", h["doi"], "|", (h["title"] or "")[:110], "|", (h["journal"] or "")[:40])
    except Exception as e:
        records["europepmc"].append({"label": label, "query": q, "error": repr(e)[:200]})
        print("EPMC ERR", label, repr(e)[:120])
    time.sleep(0.4)

epmc_queries = [
    ("EPMC1_NL_occupational_accident", '(TITLE:"occupational accident" OR TITLE:"occupational accidents" OR TITLE:"work accident" OR TITLE:"work accidents" OR TITLE:"occupational injury" OR TITLE:"work-related injury" OR TITLE:"work injury") AND (ABSTRACT:Netherlands OR TITLE:Netherlands OR AFF:Netherlands)'),
    ("EPMC2_underreporting", '(TITLE:underreporting OR TITLE:under-reporting OR TITLE:reporting) AND (TITLE:occupational OR TITLE:work OR TITLE:workplace) AND (TITLE:injury OR TITLE:injuries OR TITLE:accident OR TITLE:accidents)'),
    ("EPMC3_NEA", '("Nationale Enquête Arbeidsomstandigheden" OR "Netherlands Working Conditions Survey" OR "Nationale Enquete Arbeidsomstandigheden")'),
    ("EPMC4_surveillance", '(TITLE:surveillance AND (TITLE:occupational OR TITLE:work OR TITLE:workplace) AND (TITLE:injury OR TITLE:injuries OR TITLE:accident OR TITLE:accidents))'),
    ("EPMC5_self_employed", '("self-employed" OR "self employed" OR "self-employment") AND ("occupational accident" OR "occupational accidents" OR "work accident" OR "work accidents" OR "occupational injury" OR "work-related injury")'),
    ("EPMC6_measurement", '("data quality" OR comparability OR "measurement audit" OR "survey redesign") AND ("occupational accident" OR "occupational accidents" OR "work accident" OR "work accidents" OR "occupational injury")'),
    ("EPMC7_dutch_arbeidsongevallen", '(arbeidsongevallen OR "arbeidsongevallen")'),
    ("EPMC8_survey_injury_general", '(TITLE:survey OR TITLE:self-reported) AND (TITLE:"work-related injury" OR TITLE:"occupational injury" OR TITLE:"work injury" OR TITLE:"occupational accident")'),
    ("EPMC9_ESS_survey", '("European Survey on Working Conditions" OR "Labour Force Survey") AND ("accident" OR "injury") AND (occupational OR work-related)'),
    ("EPMC10_recall", '(recall bias OR retrospective) AND ("occupational accident" OR "work accident" OR "occupational injury") AND survey'),
]
for lab, q in epmc_queries:
    epmc(q, lab, 15)

# Crossref
def crossref(q, label, rows=12, filt=None, sort=None):
    params = {"query.bibliographic": q, "rows": rows, "select": "DOI,title,author,issued,container-title,abstract,is-referenced-by-count"}
    if filt:
        params["filter"] = filt
    if sort:
        params["sort"] = sort
    for attempt in range(3):
        try:
            r = requests.get("https://api.crossref.org/works", params=params, headers=H, timeout=60)
            if r.status_code == 200:
                items = r.json()["message"]["items"]
                hits = []
                for it in items:
                    hits.append({
                        "title": (it.get("title") or [""])[0],
                        "authors": ", ".join([(a.get("family") or "") + " " + (a.get("given") or "") for a in it.get("author", [])[:6]]),
                        "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
                        "journal": (it.get("container-title") or [""])[0],
                        "doi": (it.get("DOI") or "").lower(),
                        "cited_by": it.get("is-referenced-by-count"),
                        "abstract": re.sub(r'<[^>]+>', ' ', it.get("abstract", "") or "")[:400],
                    })
                records["crossref"].append({"label": label, "query": q, "filter": filt, "hits": hits})
                print("CROSSREF", label, len(hits))
                for h in hits[:10]:
                    print("  ", h["year"], "|", h["doi"], "|", (h["title"] or "")[:110], "|", (h["journal"] or "")[:40])
                return
            else:
                print("CROSSREF status", label, r.status_code)
        except Exception as e:
            print("CROSSREF err", label, repr(e)[:100])
        time.sleep(3)
    records["crossref"].append({"label": label, "query": q, "error": "failed after retries"})

cr_queries = [
    ("CR1_NL_accidents_survey", "occupational accidents Netherlands self-reported survey NEA", None),
    ("CR2_underreporting", "underreporting occupational injury self-report survey", None),
    ("CR3_surveillance_quality", "occupational injury surveillance data quality comparability", None),
    ("CR4_selfemployed", "self-employed occupational accidents survey injury", None),
    ("CR5_NEA", "Netherlands Working Conditions Survey occupational accidents", None),
    ("CR6_series_break", "work accident statistics trend break survey redesign comparability", None),
    ("CR7_measurement_audit", "measurement audit surveillance statistics official data", None),
    ("CR8_ESAW", "European Statistics on Accidents at Work ESAW comparability", None),
]
for lab, q, f in cr_queries:
    crossref(q, lab, 12, f)
    time.sleep(1.5)

# AWEH self-citations: ISSN 2398-7308 (print) / 2398-7316 (online)
aweh_qs = [
    ("AWEH1_accidents_survey", "occupational accident survey self-reported"),
    ("AWEH2_work_injury", "work-related injury occupational accident"),
    ("AWEH3_surveillance", "surveillance reporting occupational injury statistics"),
    ("AWEH4_measurement", "measurement exposure assessment methodology survey"),
    ("AWEH5_Netherlands", "Netherlands working population survey"),
]
for lab, q in aweh_qs:
    params = {"query.bibliographic": q, "rows": 15, "filter": "issn:2398-7308,from-pub-date:2018-01-01",
              "select": "DOI,title,author,issued,container-title,is-referenced-by-count"}
    for attempt in range(3):
        try:
            r = requests.get("https://api.crossref.org/works", params=params, headers=H, timeout=60)
            if r.status_code == 200:
                items = r.json()["message"]["items"]
                hits = []
                for it in items:
                    hits.append({"title": (it.get("title") or [""])[0],
                                 "authors": ", ".join([(a.get("family") or "") + " " + (a.get("given") or "") for a in it.get("author", [])[:6]]),
                                 "year": (it.get("issued", {}).get("date-parts") or [[None]])[0][0],
                                 "journal": (it.get("container-title") or [""])[0], "doi": (it.get("DOI") or "").lower(),
                                 "cited_by": it.get("is-referenced-by-count")})
                records["aweh_selfcite_candidates"].append({"label": lab, "query": q, "hits": hits})
                print("AWEH", lab, len(hits))
                for h in hits[:10]:
                    print("  ", h["year"], "|", h["doi"], "|", (h["title"] or "")[:110])
                break
            else:
                print("AWEH status", r.status_code)
        except Exception as e:
            print("AWEH err", repr(e)[:100])
        time.sleep(3)
    time.sleep(1.2)

(OUT / "stage1_cbs_lit_search.json").write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
print("WROTE", OUT / "stage1_cbs_lit_search.json")
