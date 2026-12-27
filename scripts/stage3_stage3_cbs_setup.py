# -*- coding: utf-8 -*-
"""Stage 3 setup for B-42 CBS work accident survey measurement audit (AWEH).
Freezes stage 1/2 inputs into stage 3 dir, records hashes and a fresh read-only
lock/ledger snapshot. Does not modify A-lane files, locks or the ledger."""
import hashlib, json, shutil, sys, time
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S1 = ROOT / "论文流水线" / "阶段1-B-工作事故调查测量审计"
S2 = ROOT / "论文流水线" / "阶段2-B-工作事故调查测量审计"
S3 = ROOT / "论文流水线" / "阶段3-B-工作事故调查测量审计"
SNAP = ROOT / "论文流水线" / "阶段3-B-工作相关索赔测量审计" / "_cache" / "official_snapshots"
SRC = ROOT / "_src" / "round025_cbs" / "stage3"

for d in [S3 / "figures", S3 / "gate_a_pages", S3 / "_cache",
          S3 / "_cache" / "official_snapshots", S3 / "_cache" / "official_snapshots_aweh",
          S3 / "_cache" / "panels"]:
    d.mkdir(parents=True, exist_ok=True)

def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()

def copy(src: Path, dst: Path):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dst)
    return {"name": str(dst.relative_to(S3)).replace("\\", "/"), "bytes": dst.stat().st_size,
            "sha256": sha256(dst), "source": str(src)}

files = []
# Stage 2 cache (69 files: CBS OData JSON, official docs, news)
for p in sorted((S2 / "_cache").rglob("*")):
    if p.is_file():
        rel = p.relative_to(S2 / "_cache")
        files.append(copy(p, S3 / "_cache" / "official_snapshots" / rel))
# Stage 1 evidence files for reference (lit search, ref verify, journal evidence)
for nm in ["aweh_focus_search.json", "stage1_cbs_ref_verify.json", "stage1_cbs_ref_metadata.json",
           "journal_evidence_snapshot.json", "journal_locks_check.json"]:
    p = S1 / nm
    if p.exists():
        files.append(copy(p, S3 / "_cache" / "official_snapshots_aweh" / nm))
# saved AWEH about snapshot from earlier same-day read (stage3 SHAW dir)
for nm in ["aweh_about_snapshot.md"]:
    p = SNAP / nm
    if p.exists():
        files.append(copy(p, S3 / "_cache" / "official_snapshots_aweh" / nm))
# Stage 2 panels
for p in sorted(S2.glob("*panel.csv")):
    files.append(copy(p, S3 / "_cache" / "panels" / p.name))

# Fresh lock + ledger snapshot (read-only)
locks_p = ROOT / "_ops" / "submission-locks.json"
ledger_p = ROOT / "投稿台账.md"
locks = json.loads(locks_p.read_text(encoding="utf-8"))
items = list(locks.get("locks", {}).values())
ledger_lines = ledger_p.read_text(encoding="utf-8").splitlines()
targets = ["Annals of Work Exposures and Health", "Journal of Occupational Medicine and Toxicology",
           "International Journal of Occupational Medicine and Environmental Health",
           "Safety and Health at Work", "BMC Public Health", "Occupational and Environmental Medicine",
           "Occupational Medicine", "Journal of Occupational Health", "American Journal of Industrial Medicine",
           "Industrial Health", "Safety Science", "Journal of Safety Research", "Injury Prevention"]
lock_summary = {}
for t in targets:
    hits = []
    s = t.lower()
    for it in items:
        outlets = []
        tg = it.get("targets") or {}
        if isinstance(tg, dict):
            outlets.extend(tg.keys())
            outlets.extend(str(v.get("outlet", "")) for v in tg.values() if isinstance(v, dict))
        if any(s in str(o).lower() for o in outlets) or s in str(it.get("title", "")).lower():
            hits.append({"title": it.get("title"), "state": it.get("state"),
                         "outlets": sorted({str(o) for o in outlets}),
                         "refs": [v.get("ref") for v in tg.values() if isinstance(v, dict)],
                         "locked_at": it.get("locked_at"), "note": str(it.get("note", ""))[:160]})
    lock_summary[t] = {
        "locks_n": len(hits),
        "locked_n": sum(1 for h in hits if str(h.get("state", "")).lower() == "locked"),
        "released_n": sum(1 for h in hits if str(h.get("state", "")).lower() == "released"),
        "locks": hits,
        "ledger_hits": sum(1 for l in ledger_lines if s in l.lower()),
    }
lock_snapshot = {
    "read_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
    "locks_file": str(locks_p), "ledger_file": str(ledger_p),
    "locks_total": len(items), "locks_updated": locks.get("updated"),
    "sha256_locks": sha256(locks_p),
    "state_counts": {str(st): sum(1 for it in items if str(it.get("state", "")).lower() == st)
                     for st in sorted({str(it.get("state", "")).lower() for it in items})},
    "ledger_lines": len(ledger_lines), "sha256_ledger": sha256(ledger_p),
    "journals": lock_summary,
}
(S3 / "_cache" / "journal_lock_check_stage3.json").write_text(
    json.dumps(lock_snapshot, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

manifest = {"stage": "阶段3-B-工作事故调查测量审计", "task": "B-42",
            "created_at": time.strftime("%Y-%m-%dT%H:%M:%S"),
            "n_files": len(files), "total_bytes": sum(f["bytes"] for f in files),
            "files": files,
            "journal_snapshot": {"read_at": lock_snapshot["read_at"],
                                 "sha256_locks": lock_snapshot["sha256_locks"],
                                 "sha256_ledger": lock_snapshot["sha256_ledger"]}}
(S3 / "_cache" / "stage3_cache_manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
agg = hashlib.sha256("".join(sorted(f["name"] + ":" + f["sha256"] for f in files)).encode()).hexdigest()

print("frozen files", len(files), "bytes", manifest["total_bytes"], "agg", agg)
for t in ["Annals of Work Exposures and Health", "Journal of Occupational Medicine and Toxicology",
          "International Journal of Occupational Medicine and Environmental Health"]:
    v = lock_summary[t]
    print(t, "| locks", v["locks_n"], "locked", v["locked_n"], "released", v["released_n"], "ledger", v["ledger_hits"])
print("locks", len(items), locks.get("updated"), "ledger lines", len(ledger_lines))
