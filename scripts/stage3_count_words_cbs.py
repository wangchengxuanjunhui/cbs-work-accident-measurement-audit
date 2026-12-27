# -*- coding: utf-8 -*-
import re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
S3 = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-工作事故调查测量审计")
P = S3 / "Manuscript_en_v1_AWEH.md"
text = P.read_text(encoding="utf-8")
def clean(s):
    s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"[*_`#]", " ", s)
    s = s.replace("|", " ")
    s = s.replace("\u2013", "-").replace("\u2014", " ").replace("\u2212", "-")
    return s
lines = [l for l in text.splitlines() if not re.match(r"^\s*#+\s", l)]
def section(start, end=None):
    a = text.split(start)[1]
    if end:
        a = a.split(end)[0]
    return clean(a)
def nwords(s):
    toks = re.findall(r"[A-Za-z0-9µ≥≤±%().,:;/'\"~+<>=?\[\]-]+", s)
    return len([t for t in toks if re.search(r"[A-Za-z0-9]", t)])
abstract = section("## Abstract", "## Introduction")
body = section("## Introduction", "## Declarations")
maintext = section("## Introduction", "## References")
refs = section("## References", "## Tables")
tables = section("## Tables", "## Figure captions")
captions = section("## Figure captions", "## Figure files")
out = {"abstract": nwords(abstract), "maintext_intro_to_conclusions": nwords(body),
       "all_text": nwords(clean("\n".join(lines))), "references": nwords(refs),
       "tables": nwords(tables), "captions": nwords(captions)}
print(out)
# citation order and refs
body_pre = text.split("## References")[0]
order = []
for m in re.finditer(r"\[([0-9,\-\s]+)\]", body_pre):
    for part in m.group(1).split(","):
        part = part.strip()
        if not part: continue
        if "-" in part:
            a, b = part.split("-")
            nums = list(range(int(a), int(b) + 1))
        elif part.isdigit():
            nums = [int(part)]
        else:
            nums = []
        for n in nums:
            if n not in order: order.append(n)
print("citation_order:", order)
print("refs_defined:", re.findall(r"^(\d+)\.\s", refs, flags=re.M))
# count tables in appendix
ap = (S3 / "Appendix_en_v1_AWEH.md").read_text(encoding="utf-8")
print("appendix_tables:", re.findall(r"^##+ Table (A\w+)", ap, flags=re.M))
