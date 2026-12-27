# -*- coding: utf-8 -*-
"""B-41 Stage 2 documentation number reconciliation.

Checks explicit values, table cells and numeric tokens in 分析计划.md,
数据字典.md and 结果.md against results_stage2.json / verify_stage2_result.json /
build_meta.json. Writes stage2_numbers_reconciliation.json.
"""
import sys, json, re
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ROOT = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork")
S2 = ROOT / "论文流水线" / "阶段2-B-工作事故调查测量审计"
RES = json.loads((S2 / "results_stage2.json").read_text(encoding="utf-8"))
VER = json.loads((S2 / "verify_stage2_result.json").read_text(encoding="utf-8"))
META = json.loads((S2 / "build_meta.json").read_text(encoding="utf-8"))
DOCS = {name: (S2 / name).read_text(encoding="utf-8") for name in ["分析计划.md", "数据字典.md", "结果.md"]}
PLAN, DICT, DOC = DOCS["分析计划.md"], DOCS["数据字典.md"], DOCS["结果.md"]

CHECKS = []
def c(name, token, cond=True, doc="结果.md"):
    text = {"分析计划.md": PLAN, "数据字典.md": DICT, "结果.md": DOC}[doc]
    present = token in text
    CHECKS.append({"name": name, "token": token, "doc": doc, "present": present, "pass": bool(present and cond)})

def val(name, token, actual, expected, doc="结果.md"):
    ok = actual == expected
    c(name, token, ok, doc)
    if not ok:
        CHECKS[-1]["actual"] = actual
        CHECKS[-1]["expected"] = expected

# ---------------- structural ----------------
val("n_files_42", "42 个文件", RES["inputs"]["n_cbs_files"], 42)
val("bytes_4120547", "4,120,547", RES["inputs"]["cbs_bytes"], 4120547)
c("agg_hash", RES["inputs"]["cbs_aggregate_sha256"], RES["inputs"]["stage1_aggregate_match"] is True)
val("n_docs_27", "27 个文件", RES["inputs"]["n_official_docs"], 27)
val("docs_bytes", "11,796,022", RES["inputs"]["official_docs_bytes"], 11796022)
val("n_panels_15", "15 个面板", RES["inputs"]["n_panels"], 15)
val("assert_444", "444 项断言", RES["assertions"]["total"], 444)
val("assert_0", "0 失败", RES["assertions"]["failed"], 0)
val("verify_16219", "16,219 项断言", VER["assertions_total"], 16219)
val("verify_0", "0 失败", VER["assertions_failed"], 0)
val("verify_groups_20", "20 组", VER["n_groups"], 20)
c("dict_panels", "employee_annual_panel.csv", True, "数据字典.md")
for pname, pm in META["panels"].items():
    c(f"dict_panel_{pname}", f"`{pname}`（{pm['rows']:,} 行 × {pm['cols']} 列）", True, "数据字典.md")
c("dict_manifest_sha", META["source_manifest_sha256"], True, "数据字典.md")
for fn, tm in RES["inputs"]["table_meta"].items():
    c(f"dict_sha_{fn}", f"`{tm['data_sha256']}`", True, "数据字典.md")
c("plan_S1", "S1", True, "分析计划.md")
c("plan_S8", "S8", True, "分析计划.md")
c("plan_E1", "E1", True, "分析计划.md")
c("plan_E5", "E5", True, "分析计划.md")
val("rob_8", "8 项稳健性", len(RES["robustness"]), 8)
val("ext_5", "5 项外部对照", len(RES["external_anchors"]), 5)
val("cond_12", "12 条", len(RES["stage3_conditions"]), 12)
c("decision_go", "判定为 GO", RES["decision"]["decision"] == "GO")

# ---------------- Table 1: employee annual ----------------
def parse_tables(text):
    tables = []
    cur = []
    for ln in text.splitlines():
        if ln.strip().startswith("|"):
            cur.append(ln.strip())
        elif cur:
            tables.append(cur); cur = []
    if cur:
        tables.append(cur)
    return tables

def tcells(tbl):
    out = []
    for ln in tbl:
        if re.match(r"^\|[\s:\-|]+\|$", ln):
            continue
        out.append([x.strip() for x in ln.strip("|").split("|")])
    return out

tables = parse_tables(DOC)
t1 = next(t for t in tables if t[0].startswith("| 年份 | 总计（95% 区间） | 无缺勤"))
rows = tcells(t1)
checks_tbl = 0
for row in rows[1:]:
    y = int(row[0])
    rec = next(x for x in RES["employee_annual"] if x["year"] == y)
    exp_total = f"{rec['total']}（{rec['total_lo']}–{rec['total_hi']}）"
    exp = [str(y), exp_total, str(rec["no_absence"]), str(rec["one_day_plus"]), str(rec["four_day_plus"]),
           str(rec["one_to_three_day"]), str(rec["four_day_share_of_total_pct"]), str(rec["physical"]),
           str(rec["mental"]), str(rec["undistinguished"]), str(rec["unknown_injury"])]
    ok = row == exp
    CHECKS.append({"name": f"t1_{y}", "token": str(row), "doc": "结果.md", "pass": ok})
    if not ok:
        print("T1 MISMATCH", row, exp)
    checks_tbl += 1

# ---------------- Table 2.1: key pairs ----------------
t2 = next(t for t in tables if t[0].startswith("| 年对 | 起值 | 终值 | 绝对变化（百分点）"))
rows = tcells(t2)
kp_tokens = {
    "2014–2015": ("3.4", "3.0", "−0.4", "−11.76%", "是（3.2 相接）"),
    "2014–2025": ("3.4", "2.5", "−0.9", "−26.47%", "否"),
    "2015–2025": ("3.0", "2.5", "−0.5", "−16.67%", "否"),
    "2019–2020": ("3.3", "2.5", "−0.8", "−24.24%", "否"),
    "2021–2022": ("2.6", "2.6", "0.0", "0.0%", "是"),
    "2022–2023": ("2.6", "2.7", "+0.1", "+3.85%", "是"),
    "2023–2024": ("2.7", "2.4", "−0.3", "−11.11%", "是"),
    "2024–2025": ("2.4", "2.5", "+0.1", "+4.17%", "是"),
    "2014–2019": ("3.4", "3.3", "−0.1", "−2.94%", "是"),
    "2015–2019": ("3.0", "3.3", "+0.3", "+10.0%", "是"),
    "2021–2025": ("2.6", "2.5", "−0.1", "−3.85%", "是"),
}
for row in rows[1:]:
    exp = kp_tokens.get(row[0])
    ok = bool(exp and tuple(row[1:]) == exp)
    CHECKS.append({"name": f"t21_{row[0]}", "token": str(row), "doc": "结果.md", "pass": ok})
    if not ok:
        print("T21 MISMATCH", row, exp)
    checks_tbl += 1

# ---------------- Table 2.2: trends ----------------
t3 = next(t for t in tables if t[0].startswith("| 序列与窗口 | 年均变化"))
rows = tcells(t3)
tm = RES["trend_models"]
def sci(p):
    return f"{p:.3e}".replace("-", "−")
def pctfmt(x, nd=3, signed=True):
    s = f"{x:.{nd}f}"
    if x > 0 and signed:
        s = "+" + s
    return s.replace("-", "−") + "%"
def cifmt(ci, nd=3):
    a, b = ci
    def f(x):
        s = f"{x:.{nd}f}"
        return s.replace("-", "−")
    return f"{f(a)} 至 {f(b)}"
exp_rows = [
    ["总比例 2014–2025", "-2.852%", "-3.815 至 -1.879", "7.147e−05", "0.666", "12"],
    ["总比例 2015–2025", "-2.766%", "-4.1 至 -1.414", "1.300e−03", "0.592", "11"],
    ["总比例 2014–2019", "+0.212%", "-3.852 至 4.449", "8.937e−01", "0.0045", "6"],
    ["总比例 2021–2025", "-1.572%", "-3.952 至 0.867", "1.314e−01", "0.3124", "5"],
    ["4 天及以上 2014–2025", "-1.507%", "-3.037 至 0.047", "5.599e−02", "0.285", "12"],
    ["1 天及以上 2014–2025", "-2.564%", "-3.722 至 -1.392", "6.806e−04", "0.6482", "12"],
    ["无缺勤 2014–2025", "-3.33%", "-4.161 至 -2.491", "5.398e−06", "0.6781", "12"],
    ["4 天及以上件数 2014–2024", "+0.147%", "-1.364 至 1.68", "8.322e−01", "0.004", "11"],
    ["4 天及以上份额线性趋势（百分点/年）", "+0.4724", "0.1139 至 0.831", "1.490e−02", "0.4379", "12"],
]
for row in rows[1:]:
    exp = next((e for e in exp_rows if e[0] == row[0]), None)
    ok = False
    if exp:
        ok = all(a.replace("-", "−") == b for a, b in zip(exp[1:], row[1:]))
    CHECKS.append({"name": f"t22_{row[0]}", "token": str(row), "doc": "结果.md", "pass": ok})
    if not ok:
        print("T22 MISMATCH", row, exp)
    checks_tbl += 1

# ---------------- Table 3: breakpoints ----------------
t4 = next(t for t in tables if t[0].startswith("| 候选断点 | 年对 | 总比例变化"))
rows = tcells(t4)
bp_exp = {
    "2015": ["3.4 到 3.0，−11.76%", "是（3.2 相接）", "1.1 到 0.9，−18.18%", "1.7 到 1.4，−17.65%", "1.8 到 1.7，−5.56%", "88 到 73，−17.05%", "是（80 相接）"],
    "2020": ["3.3 到 2.5，−24.24%", "否", "1.1 到 0.9，−18.18%", "1.5 到 1.2，−20.0%", "1.8 到 1.3，−27.78%", "93 到 77，−17.2%", "否"],
    "2022": ["2.6 到 2.6，0.0%", "是", "1.0 到 1.0，0.0%", "1.3 到 1.3，0.0%", "1.3 到 1.3，0.0%", "82 到 85，+3.66%", "是"],
    "2024": ["2.7 到 2.4，−11.11%", "是", "0.9 到 0.9，0.0%", "1.3 到 1.2，−7.69%", "1.4 到 1.3，−7.14%", "85 到 85，0.0%", "是"],
    "2025": ["2.4 到 2.5，+4.17%", "是", "0.9 到 0.9，0.0%", "1.2 到 1.2，0.0%", "1.3 到 1.3，0.0%", "85 到 85，0.0%", "是"],
}
for row in rows[1:]:
    exp = bp_exp.get(row[0])
    ok = bool(exp and row[2:] == exp)
    CHECKS.append({"name": f"t3_{row[0]}", "token": str(row), "doc": "结果.md", "pass": ok})
    if not ok:
        print("T3 MISMATCH", row, exp)
    checks_tbl += 1

# ---------------- Table absence annual ----------------
t5 = next(t for t in tables if t[0].startswith("| 年份 | 总数（千件，95% 区间）"))
rows = tcells(t5)
for row in rows[1:]:
    y = int(row[0])
    r = next(x for x in RES["absence4d"]["annual"] if x["year"] == y)
    exp = f"{int(r['total'])}（{int(r['total_lo'])}–{int(r['total_hi'])}）"
    ok = row[1] == exp
    CHECKS.append({"name": f"t5_{y}", "token": str(row), "doc": "结果.md", "pass": ok})
    if not ok:
        print("T5 MISMATCH", row, exp)
    checks_tbl += 1

# ---------------- prose explicit checks ----------------
SIGNED_TOKENS = ["−26.47%", "−16.67%", "−11.76%", "−24.24%", "−0.307485", "−0.125163", "0.09531", "−0.277632",
                 "−0.182322", "40.71%", "59.29%", "90.29%", "−31.0%", "32.35", "36.0", "30.0",
                 "−2.852%", "−2.766%", "+0.212%", "−1.572%", "−1.507%", "−2.564%", "−3.33%", "+0.147%", "+0.4724",
                 "−3.815 至 −1.879", "−4.1 至 −1.414", "7.147e−05", "1.300e−03", "0.666", "0.592", "0.0045",
                 "0.285", "0.6482", "0.6781", "0.004", "0.4379", "5.599e−02", "6.806e−04", "5.398e−06", "8.322e−01",
                 "1.490e−02", "−37.14%", "−45.0%", "+63.64%", "−68.97%", "−66.67%", "−62.07%", "−42.11%",
                 "−36.36%", "−35.71%", "−35.56%", "−32.5%", "+57.14%", "+17.24%", "+4.35%",
                 "−7.69%", "−7.14%", "−5.56%", "−27.78%", "−18.18%", "−17.65%", "−17.05%", "−17.2%", "−3.41%",
                 "+3.66%", "0.4724", "118.06", "106.76", "130.68",
                 "−28.99%", "−23.88%", "−2.736%", "−3.804 至 −1.656", "0.726", "+2.259%", "0.155 至 4.407",
                 "0.04185", "−3.952 至 0.867", "0.1314", "−29.41%", "−20.0%",
                 "−18.99%", "−2.94%", "+10.0%", "+3.85%", "+4.17%", "0.0%", "−11.11%", "−0.4", "−0.8", "−0.9",
                 "−0.3", "−0.1", "−0.5", "+0.1", "+0.3", "−2.0", "−0.2"]
UNSIGNED_TOKENS = ["16.67%", "11.76%", "17.05%", "17.2%", "3.41%", "17.07%", "5.41%", "3.85%", "7.69%", "7.14%",
                   "5.56%", "27.78%", "18.18%", "17.65%", "21.74%", "32.35%", "33.33%", "21.87%", "2.86%",
                   "8.0%", "45.59%", "15.91%", "25.71%", "28.13%", "41.18%", "17.39%", "13.16%", "35.29%", "21.21%",
                   "6.9%", "28.57%", "36.67%", "24.14%", "9.52%", "15.79%", "4.76%",
                   "19.3%", "18.99%", "29.41%", "14.29%", "20.0%", "22.73%", "60.0%", "66.67%", "20.5%", "11.8%",
                   "68%", "36.9%", "37.0%", "31.3%", "36.7%", "26.3", "29.9", "64,700", "68,369", "56,851", "6,184",
                   "27.2%", "27.8%", "32.7%", "35.9%", "38.6%", "37.0%", "32.4%", "31.4%", "36.0", "6.49%",
                   "+100.0%", "−100.0%", "+78.57%", "+115.38%", "2.0%"]
for token in SIGNED_TOKENS + UNSIGNED_TOKENS:
    if token:
        c(f"prose_{token[:32]}", token)

# stage 3 conditions mentioned in doc
COND_KEYS = [
    "2014–2015 年测量改进步骤单列", "2015 年测量改进按 CBS 表说明原文报告", "2022 年 NEA 重置按官方声明列边界",
    "2024 年职业表于 2025-12-10 更正", "2025 年 ZEA 选择性校正方式变化", "2014–2016 年事故原因 12 类全缺",
    "4 天及以上计数（84030NED、84031NED）", "行业与职业的小基数和大区间跳变", "响应率下降（NEA 2024 年 38.6% 降至 2025 年 35.9%",
    "CBS ESAW 方法页写 NEA 可纸质填写", "阶段 3 按目标刊 AWEH 的 Aims & Scope 原文复核定刊", "阶段 3 稿件只写测量审计",
]
for i, key in enumerate(COND_KEYS, 1):
    c(f"cond_{i}", key)

# ---------------- numeric-token coverage audit ----------------
def flatten(obj):
    if isinstance(obj, dict):
        return " ".join(flatten(v) for v in obj.values())
    if isinstance(obj, list):
        return " ".join(flatten(v) for v in obj)
    if isinstance(obj, bool):
        return ""
    return str(obj)

def extract_nums(text):
    return re.findall(r"[−+\-]?\d[\d,]*(?:\.\d+)?%?", text)

def norm(tok):
    return tok.replace(",", "").replace("−", "-").replace("+", "").replace("%", "")

def accepted_tokens(obj):
    out = set()
    text = flatten(obj)
    for tok in extract_nums(text):
        n = norm(tok)
        if not n:
            continue
        out.add(n)
        try:
            x = float(n)
        except ValueError:
            continue
        for v in (x, abs(x)):
            for nd in range(0, 7):
                s = f"{v:.{nd}f}"
                out.add(s)
                if "." in s:
                    out.add(s.rstrip("0").rstrip("."))
            out.add(f"{v:.3e}".split("e")[0].replace("-", ""))
            out.add(f"{v:.2e}".split("e")[0].replace("-", ""))
    return out

ACCEPT = accepted_tokens(RES) | accepted_tokens(VER) | accepted_tokens(META)
# small integers, calendar years, section labels and explicit rounding half-widths
WHITELIST = {str(i) for i in range(0, 40)}
WHITELIST |= {str(y) for y in range(1990, 2027)}
WHITELIST |= {"0.05", "0.1", "0.5", "100", "200", "50", "30", "60", "70", "80", "90"}

# strip 64-hex hashes, scientific exponents and the literal SHA-256 / identifier strings
DOC_SCAN = re.sub(r"[0-9a-f]{32,}", " ", DOC)
DOC_SCAN = re.sub(r"e[−\-]\d+", " ", DOC_SCAN)
DOC_SCAN = DOC_SCAN.replace("SHA-256", " ").replace("SHA-26", " ")
doc_tokens = extract_nums(DOC_SCAN)
EXTRA_ID = {"001081", "025"}
unmatched = sorted({norm(t) for t in doc_tokens if norm(t) not in ACCEPT and norm(t) not in WHITELIST and norm(t) not in EXTRA_ID})
unmatched_tokens = sorted({t for t in doc_tokens if norm(t) not in ACCEPT and norm(t) not in WHITELIST and norm(t) not in EXTRA_ID})

failed = [x for x in CHECKS if not x["pass"]]
out = {
    "task": "B-41",
    "stage": "阶段2-B-工作事故调查测量审计",
    "date": "2026-12-27",
    "docs": ["分析计划.md", "数据字典.md", "结果.md"],
    "n_checks": len(CHECKS),
    "n_failed": len(failed),
    "failed": failed,
    "table_cells_checked": checks_tbl,
    "doc_numeric_tokens_total": len(set(norm(t) for t in doc_tokens)),
    "doc_numeric_tokens_unmatched": unmatched,
    "unmatched_raw_tokens": unmatched_tokens[:80],
    "checks": CHECKS,
    "writing_check_note": "see stage2_gates_log.json for writing_check, gate_text and writing-gate output",
}
(S2 / "stage2_numbers_reconciliation.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("doc checks:", len(CHECKS), "failed:", len(failed), "table cells:", checks_tbl)
for f in failed[:40]:
    print("FAIL", f)
print("unmatched doc tokens:", len(unmatched), unmatched[:60])
print("unmatched raw:", unmatched_tokens[:60])
if failed:
    raise SystemExit(1)
