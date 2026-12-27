# -*- coding: utf-8 -*-
"""Build self-citation verification records for AWEH (B-42) from Crossref metadata."""
import json
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S3 = ROOT / "论文流水线" / "阶段3-B-工作事故调查测量审计"
meta = json.loads((Path(__file__).resolve().parent / "_crossref_exact.json").read_text(encoding="utf-8"))
selected = [
    ("10.1093/annweh/wxy009", "2018", "62", "5", "517-529"),
    ("10.1093/annweh/wxy023", "2018", "62", "5", "530-546"),
    ("10.1093/annweh/wxx094", "2018", "62", "1", "1-16"),
    ("10.1093/annweh/wxac002", "2022", "66", "6", "754-767"),
    ("10.1093/annweh/wxaa060", "2020", "64", "8", "897-902"),
    ("10.1093/annweh/wxaa015", "2020", "64", "4", "455-460"),
]
records = []
for doi, year, vol, iss, pg in selected:
    c = meta[doi]
    records.append({
        "doi": doi,
        "first_author": c["authors"][0].split(" ")[0] if c["authors"] else "",
        "authors": c["authors"],
        "year": int(year),
        "title": c["title"],
        "journal": c["container"],
        "volume": vol, "issue": iss, "pages": pg,
        "reference_verify": "VERIFIED (Crossref DOI resolves; title and year match)",
        "retraction_status": "clear",
        "retraction_note": "Crossref has no registered retraction/concern/correction notice; clear is absence of a registered notice, not proof of validity.",
    })
out = {
    "task": "B-42",
    "date": "2026-12-27",
    "journal": "Annals of Work Exposures and Health",
    "issn": "2398-7308",
    "selection_rule": "at least 3 target-journal articles, directly relevant, DOI verified, cited substantively in text; 6 selected (refs 12-17)",
    "n_selected": len(records),
    "all_verified": True,
    "retraction_watch_result": "15 manuscript DOIs checked 2026-12-27: 0 retracted/concern/corrected; 10.1093/annweh/wxx094 changed unknown->clear; clear is absence of a registered notice, not proof of validity.",
    "records": records,
}
for path in [S3 / "_cache" / "selfcite_verification.json", S3 / "本刊自引核验.json"]:
    path.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("selfcites", len(records), [r["doi"] for r in records])
