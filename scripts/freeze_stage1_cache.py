# -*- coding: utf-8 -*-
"""Freeze and hash all stage 1 source files into stage1/_cache/cbs."""
import json, hashlib, shutil
from pathlib import Path

BASE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
SRC_CBS = BASE / "_src" / "round025_radar" / "_cache_r25" / "cbs"
STAGE = BASE / "论文流水线" / "阶段1-B-工作事故调查测量审计"
CACHE = STAGE / "_cache"
DEST = CACHE / "cbs"
DEST.mkdir(parents=True, exist_ok=True)

def sha(p):
    h = hashlib.sha256()
    h.update(p.read_bytes())
    return h.hexdigest()

files = sorted(SRC_CBS.glob("*"))
rows = []
total = 0
for f in files:
    dst = DEST / f.name
    shutil.copy2(f, dst)
    b = f.read_bytes()
    assert dst.read_bytes() == b
    rows.append({"file": "cbs/" + f.name, "bytes": len(b), "sha256": sha(f), "source": str(f)})
    total += len(b)

manifest = {"source_dir": str(SRC_CBS), "n_files": len(rows), "total_bytes": total,
            "files": rows, "aggregate_sha256": hashlib.sha256("".join(r["sha256"] for r in rows).encode()).hexdigest()}
(STAGE / "stage1_cbs_cache_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print("frozen", len(rows), "files", total, "bytes")
print("aggregate", manifest["aggregate_sha256"])
for r in rows:
    print(r["sha256"][:16], r["bytes"], r["file"])
