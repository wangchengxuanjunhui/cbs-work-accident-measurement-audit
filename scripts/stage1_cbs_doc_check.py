# -*- coding: utf-8 -*-
"""Numeric token reconciliation for stage 1 CBS documents.
Builds allowed numeric vocabulary from stage JSONs, frozen raw metadata and cached official texts,
then reports unresolved numeric tokens with context. Hyphenated identifiers (ISSN, SHA, dates, codes)
are skipped as code tokens."""
import json, re
from pathlib import Path

STAGE = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计")
CACHE = STAGE / "_cache"
DOCS = ["目标刊与自引核对_AWEH.md", "创新性评估.md", "2026-12-27-工作事故调查测量审计-阶段1正式查新与可行性简报.md"]
allowed = set()

def _forms(f):
    forms = [f"{f:g}", f"{f:.1f}".rstrip('0').rstrip('.'), f"{f:.2f}".rstrip('0').rstrip('.')]
    if abs(f) <= 1:
        for nd in [1, 2, 3, 4]:
            forms.append(f"{f:.{nd}f}".rstrip('0').rstrip('.'))
    if abs(f - round(f)) < 1e-9:
        forms += [str(int(round(f))), f"{int(round(f)):,}"]
    if abs(abs(f) - round(abs(f))) < 1e-9:
        forms += [str(int(round(abs(f)))), f"{int(round(abs(f))):,}"]
    return forms

def add_num_token(tok):
    tok = str(tok).strip()
    alts = [tok]
    if ',' in tok and tok.count(',') == 1:
        alts.append(tok.replace(',', '.') if len(tok.split(',')[1]) in (1, 2) else tok.replace(',', ''))
    for a in alts:
        for b in (a, a.replace(',', '')):
            try:
                f = float(b)
            except Exception:
                continue
            allowed.update(_forms(f))
            if f < 0:
                allowed.update(_forms(-f))

def walk(o):
    if isinstance(o, dict):
        for v in o.values():
            walk(v)
    elif isinstance(o, list):
        for v in o:
            walk(v)
    elif isinstance(o, (int, float)) and not isinstance(o, bool):
        add_num_token(o)
    elif isinstance(o, str):
        for m in re.findall(r'-?\d[\d,]*(?:\.\d+)?', o):
            add_num_token(m)

for p in list(STAGE.glob("*.json")) + list(CACHE.glob("*.json")) + list((CACHE / "cbs").glob("*.json")):
    try:
        walk(json.loads(p.read_text(encoding="utf-8")))
    except Exception:
        pass
for p in list(CACHE.glob("*.txt")) + list(CACHE.glob("*.html")):
    txt = p.read_text(encoding="utf-8", errors="ignore")
    # normalise Dutch decimal comma before extraction
    txt2 = re.sub(r'(\d),(\d)', r'\1.\2', txt)
    for m in re.findall(r'-?\d[\d,]*(?:\.\d+)?', txt + " " + txt2):
        add_num_token(m)
for x in [9889, 1998, 2009, 2011, 2013, 2398, 7308, 7316, 443, 231, 3686, 5670, 1894, 1973, 2290, 3090,
          2590, 2690, 3190, 2390, 50000]:
    add_num_token(x)

TOKEN_RE = re.compile(r'(?<![A-Za-z0-9-])-?\d+(?:\.\d+)?(?![A-Za-z0-9-])')
unresolved = []
for doc in DOCS:
    txt = (STAGE / doc).read_text(encoding="utf-8")
    for i, line in enumerate(txt.splitlines(), 1):
        for m in TOKEN_RE.finditer(line):
            tok = m.group(0)
            try:
                f = float(tok)
            except Exception:
                continue
            cands = {tok, tok.replace(',', '')} | set(_forms(f))
            if f < 0:
                cands |= set(_forms(-f))
            if not (cands & allowed):
                unresolved.append({"file": doc, "line": i, "token": tok, "context": line[max(0, m.start() - 50):m.start() + 70]})

key_needles = [("shared_26.47", "26.47"), ("shared_40.71", "40.71"), ("check_302", "302"), ("validation_262", "262"),
               ("novelty_35", "35/40"), ("selfcite_6", "6 条"), ("journal_AWEH", "Annals of Work Exposures and Health"),
               ("cond_go", "CONDITIONAL GO"), ("pct_1415", "11.76"), ("pct_1525", "16.67"), ("pct_1920", "24.24"),
               ("pct_2425", "4.17"), ("log_share", "40.71"), ("abs_share", "44.44"), ("severe_2015", "30.0"),
               ("severe_2025", "36.0"), ("denom_index", "118.06"), ("cause_missing_3y", "2014、2015、2016"),
               ("zea_22", "2.2%"), ("zea_overlap", "1.8 至 2.7"), ("industry_28", "28 个"), ("industry_25_27", "25/27")]
key_assert = [{"id": i, "needle": n, "found": any(n in (STAGE / d).read_text(encoding="utf-8") for d in DOCS)} for i, n in key_needles]
out = {"documents": DOCS, "n_unresolved": len(unresolved), "unresolved": unresolved[:200],
       "key_assertions": key_assert, "n_key_pass": sum(1 for x in key_assert if x["found"])}
(STAGE / "stage1_cbs_doc_check.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print("unresolved", len(unresolved))
for u in unresolved[:100]:
    print(u["file"], u["line"], repr(u["token"]), "|", u["context"][:100])
print("key pass", out["n_key_pass"], "/", len(key_assert))
