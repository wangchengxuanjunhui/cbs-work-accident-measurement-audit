# -*- coding: utf-8 -*-
"""B-41 Stage 2 cache freeze for CBS Netherlands work-accident audit.

Copies the 42 frozen CBS StatLine files and the official documents from the
Stage 1 cache into Stage 2/_cache, re-hashes every file, and asserts that the
CBS aggregate manifest hash equals the Stage 1 value.
"""
import json, hashlib, shutil
from pathlib import Path

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S1 = BASE / "论文流水线" / "阶段1-B-工作事故调查测量审计"
S2 = BASE / "论文流水线" / "阶段2-B-工作事故调查测量审计"
C1 = S1 / "_cache"
C2 = S2 / "_cache"
(C2 / "cbs").mkdir(parents=True, exist_ok=True)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()


# ---- CBS 42 files ----
STAGE1_MANIFEST = json.loads((S1 / "stage1_cbs_cache_manifest.json").read_text(encoding="utf-8"))
stage1_by_name = {Path(r["file"]).name: r for r in STAGE1_MANIFEST["files"]}
assert len(stage1_by_name) == 42, len(stage1_by_name)

cbs_rows = []
total = 0
for f in sorted((C1 / "cbs").glob("*")):
    dst = C2 / "cbs" / f.name
    shutil.copy2(f, dst)
    b = dst.read_bytes()
    assert b == f.read_bytes(), f.name
    h = sha(dst)
    assert h == stage1_by_name[f.name]["sha256"], f.name
    assert len(b) == stage1_by_name[f.name]["bytes"], f.name
    cbs_rows.append({"file": "cbs/" + f.name, "bytes": len(b), "sha256": h,
                     "stage1_sha256_match": True})
    total += len(b)

agg = hashlib.sha256("".join(r["sha256"] for r in cbs_rows).encode()).hexdigest()
assert agg == STAGE1_MANIFEST["aggregate_sha256"], (agg, STAGE1_MANIFEST["aggregate_sha256"])
assert len(cbs_rows) == 42
assert total == STAGE1_MANIFEST["total_bytes"]

# ---- official documents (exclude journal snapshots) ----
EXCLUDE_PREFIX = ("aweh_", "ijomeh_", "jomt_")
official_rows = []
for f in sorted(C1.iterdir()):
    if not f.is_file():
        continue
    if f.name.startswith(EXCLUDE_PREFIX):
        continue
    dst = C2 / f.name
    shutil.copy2(f, dst)
    b = dst.read_bytes()
    assert b == f.read_bytes(), f.name
    official_rows.append({"file": f.name, "bytes": len(b), "sha256": sha(dst)})

official_agg = hashlib.sha256("".join(r["sha256"] for r in official_rows).encode()).hexdigest()
manifest = {
    "generated": "2026-12-27",
    "task": "B-41",
    "source": "Stage 1 论文流水线/阶段1-B-工作事故调查测量审计/_cache",
    "cbs": {
        "n_files": len(cbs_rows),
        "total_bytes": total,
        "aggregate_sha256": agg,
        "stage1_aggregate_sha256": STAGE1_MANIFEST["aggregate_sha256"],
        "aggregate_match": agg == STAGE1_MANIFEST["aggregate_sha256"],
        "files": cbs_rows,
    },
    "official_docs": {
        "n_files": len(official_rows),
        "total_bytes": sum(r["bytes"] for r in official_rows),
        "aggregate_sha256": official_agg,
        "files": official_rows,
    },
    "all_files_sha256": hashlib.sha256(
        "".join(r["sha256"] for r in cbs_rows + official_rows).encode()
    ).hexdigest(),
}
(S2 / "stage2_cbs_cache_manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

print("cbs files:", len(cbs_rows), "bytes:", total)
print("aggregate:", agg, "match:", agg == STAGE1_MANIFEST["aggregate_sha256"])
print("official docs:", len(official_rows), "bytes:", manifest["official_docs"]["total_bytes"])
print("all_files_sha256:", manifest["all_files_sha256"])
for r in official_rows:
    print("  ", r["sha256"][:16], r["bytes"], r["file"])
