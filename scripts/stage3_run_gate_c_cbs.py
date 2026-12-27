# -*- coding: utf-8 -*-
"""Run gate_text.py on all final stage 3 texts for B-42 and write gate C JSON."""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S3 = ROOT / "论文流水线" / "阶段3-B-工作事故调查测量审计"
GT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
VER = sys.argv[1] if len(sys.argv) > 1 else "v2"
suffix = {"v1": ("v1", "en_v1_AWEH", "en_v1"), "v2": ("v2", "en_v2_AWEH", "en_v2")}[VER]
FILES = [
    f"Manuscript_{suffix[1]}.md", f"Appendix_{suffix[1]}.md", f"STROBE_checklist_{suffix[2]}.md",
    "Title_Page_AWEH.md", "Cover_Letter_AWEH.md", "目标刊推荐.md", "本刊自引检索与核验_AWEH.md",
    "Numbers_traceability.md", "创新性评估.md", f"门A_逐页目检记录_{suffix[2]}.md",
    f"对抗自审_en_v1_AWEH.md", f"对抗自审_{suffix[2]}_AWEH.md", f"投稿前检查记录_AWEH.md", "移交A车道投稿清单.md",
    f"writing_gate_记录_{suffix[2]}.md",
]
results = []
for fn in FILES:
    p = S3 / fn
    if not p.exists():
        results.append({"file": fn, "exit": None, "missing": True})
        print("MISSING", fn)
        continue
    cp = subprocess.run([sys.executable, GT, str(p)], capture_output=True, text=True,
                        encoding="utf-8", errors="replace")
    out = cp.stdout.strip()
    j = None
    start = out.find("{")
    if start >= 0:
        try:
            j = json.loads(out[start:])
        except Exception:
            j = None
    if j is None:
        m = re.search(r"FAIL\s+(\d+)\s*/\s*WARN\s+(\d+)", out)
        j = {"raw_summary": m.group(0) if m else out[-400:], "stdout": out[-2000:]}
    results.append({"file": fn, "exit": cp.returncode, "summary": j})
    print(fn, "exit", cp.returncode, json.dumps(j, ensure_ascii=False)[:200])
out = {"task": "B-42", "stage": 3, "version": VER, "files": len(results), "results": results}
(S3 / "_cache" / f"gate_c_results_{VER}.json").write_text(
    json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print("saved", len(results))
