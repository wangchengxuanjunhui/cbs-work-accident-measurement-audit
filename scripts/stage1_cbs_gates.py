# -*- coding: utf-8 -*-
import subprocess, json, re, hashlib, datetime
from pathlib import Path

STAGE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")
DOCS = ["目标刊与自引核对_AWEH.md", "创新性评估.md", "2026-12-27-工作事故调查测量审计-阶段1正式查新与可行性简报.md"]
WRITING_CHECK = r"C:\Users\ThinkBook\Desktop\MyAIWork\_ops\scripts\writing_check.py"
GATE_TEXT = r"C:\Users\ThinkBook\.dsh\skills\submission-gate\scripts\gate_text.py"
WRITING_GATE = r"C:\Users\ThinkBook\.dsh\tools\writing-gate\writing-gate.py"

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="ignore")
    return p.returncode, (p.stdout or "") + (p.stderr or "")

log = {"generated_at": datetime.datetime.now().isoformat(timespec="seconds"), "documents": {}, "writing_check": {}, "gate_text": {}, "writing_gate": {}}
for d in DOCS:
    p = STAGE / d
    log["documents"][d] = {"bytes": p.stat().st_size, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    rc, out = run(["python", WRITING_CHECK, str(p)])
    dash = re.search(r"破折号:\s*(\d+)", out); semi = re.search(r"分号:\s*(\d+)", out); ell = re.search(r"省略号:\s*(\d+)", out); ai = re.search(r"AI腔词:\s*(\S+)", out); concl = re.search(r"结论:\s*(\S+)", out)
    log["writing_check"][d] = {"rc": rc, "dash": int(dash.group(1)) if dash else None, "semi": int(semi.group(1)) if semi else None,
                               "ellipsis": int(ell.group(1)) if ell else None, "ai": ai.group(1) if ai else None,
                               "conclusion": concl.group(1) if concl else None, "raw_tail": out.strip().splitlines()[-3:]}
    rc, out = run(["python", GATE_TEXT, str(p)])
    fail = re.search(r"FAIL\s*(\d+)", out); warn = re.search(r"WARN\s*(\d+)", out)
    log["gate_text"][d] = {"rc": rc, "fail": int(fail.group(1)) if fail else None, "warn": int(warn.group(1)) if warn else None,
                           "tail": out.strip().splitlines()[-1] if out.strip() else ""}
    rc, out = run(["python", WRITING_GATE, str(p)])
    air = re.search(r"AI 率:\s*([\d.]+)", out); verdict = re.search(r"判定:\s*\*\*(\w+)\*\*", out)
    block = re.search(r"存在\s*(\d+)\s*处阻断项", out)
    log["writing_gate"][d] = {"rc": rc, "ai_rate": float(air.group(1)) if air else None,
                              "band": "low" if air and "low" in out else None,
                              "verdict": verdict.group(1) if verdict else None,
                              "blocking": int(block.group(1)) if block else 0,
                              "warnings": out.strip().splitlines()[:8]}
log["summary"] = {
    "writing_check_pass": all(v["rc"] == 0 for v in log["writing_check"].values()),
    "gate_text_pass": all(v["fail"] == 0 for v in log["gate_text"].values()),
    "writing_gate_pass": all(v["verdict"] == "PASS" for v in log["writing_gate"].values()),
}
(STAGE / "stage1_gates_log.json").write_text(json.dumps(log, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(log["summary"], ensure_ascii=False))
for d in DOCS:
    print(d, "| wc", log["writing_check"][d]["conclusion"], "| gate", log["gate_text"][d]["tail"], "| wg", log["writing_gate"][d]["verdict"], log["writing_gate"][d]["ai_rate"])
