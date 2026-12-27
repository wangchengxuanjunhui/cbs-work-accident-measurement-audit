# -*- coding: utf-8 -*-
"""Read submission locks and ledger for candidate journals; fetch journal scope pages."""
import json, re, requests, hashlib
from pathlib import Path

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
STAGE = BASE / "论文流水线" / "阶段1-B-工作事故调查测量审计"
CACHE = STAGE / "_cache"
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/122.0 Safari/537.36",
     "Accept-Language": "en-US,en;q=0.9"}

locks_p = BASE / "_ops" / "submission-locks.json"
ledger_p = BASE / "投稿台账.md"
locks = json.loads(locks_p.read_text(encoding="utf-8"))
print("locks type", type(locks).__name__)
if isinstance(locks, dict):
    print("keys", list(locks.keys())[:10])
    raw = locks.get("locks") or locks.get("items") or []
    items = list(raw.values()) if isinstance(raw, dict) else raw
else:
    items = locks
print("n locks", len(items))
ledger = ledger_p.read_text(encoding="utf-8")
print("ledger lines", len(ledger.splitlines()))
jterms = ["Annals of Work Exposures and Health", "AWEH", "Journal of Occupational Medicine and Toxicology", "JOMT",
          "International Journal of Occupational Medicine and Environmental Health", "IJOMEH", "Occupational and Environmental Medicine",
          "Safety and Health at Work", "BMC Public Health"]
lock_summary = {}
for term in jterms:
    hits = []
    for it in items:
        s = json.dumps(it, ensure_ascii=False)
        if term.lower() in s.lower():
            hits.append(it)
    ledger_hits = sum(1 for ln in ledger.splitlines() if term.lower() in ln.lower())
    lock_summary[term] = {"lock_items": len(hits), "locked": sum(1 for x in hits if str(x.get("state", x.get("status", ""))).lower() == "locked"), "ledger_line_hits": ledger_hits}
    if hits:
        print(term, "->", [(x.get("title", "")[:80], x.get("state"), list((x.get("targets") or {}).keys()), x.get("ref", "")[:40]) for x in hits][:6])
print(json.dumps(lock_summary, ensure_ascii=False, indent=2))
(STAGE / "journal_locks_check.json").write_text(json.dumps({
    "locks_path": str(locks_p), "locks_mtime": locks_p.stat().st_mtime, "n_locks": len(items),
    "lock_summary": lock_summary, "ledger_lines": len(ledger.splitlines())
}, ensure_ascii=False, indent=2), encoding="utf-8")

# derive lock snapshot counts
from collections import Counter
c = Counter(str(x.get("state", x.get("status", ""))).lower() for x in items)
print("status counts", c)
print("updated field", locks.get("updated") if isinstance(locks, dict) else None)

# fetch journal pages
urls = {
    "aweh_home": "https://academic.oup.com/annweh",
    "aweh_about": "https://academic.oup.com/annweh/pages/About",
    "aweh_instructions": "https://academic.oup.com/annweh/pages/General_Instructions",
    "aweh_aims_scope": "https://academic.oup.com/annweh/pages/About",
    "ijomeh_home": "https://ijomeh.eu/",
    "ijomeh_about": "https://ijomeh.eu/about/",
    "jomt_home": "https://occupational-medicine-and-toxicology.biomedcentral.com/",
    "jomt_about": "https://occupational-medicine-and-toxicology.biomedcentral.com/about",
}
res = {}
for n, u in urls.items():
    try:
        r = requests.get(u, headers=H, timeout=45, allow_redirects=True)
        (CACHE / (n + ".html")).write_bytes(r.content)
        t = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', r.content.decode("utf-8", "ignore"), flags=re.S | re.I)
        t = re.sub(r'<[^>]+>', ' ', t)
        t = re.sub(r'\s+', ' ', t)
        res[n] = {"url": u, "status": r.status_code, "final_url": r.url, "bytes": len(r.content), "text_chars": len(t), "text_head": t[:600]}
        print(n, r.status_code, len(r.content), r.url[:100])
    except Exception as e:
        res[n] = {"url": u, "error": repr(e)[:200]}
        print(n, "ERR", repr(e)[:120])
(Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_cbs\journal_pages_probe.json")).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
