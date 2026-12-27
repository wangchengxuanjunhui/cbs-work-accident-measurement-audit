import re, sys
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
P = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段3-B-工作事故调查测量审计\Manuscript_en_v1_AWEH.md")
t = P.read_text(encoding="utf-8")
def nw(s):
    s = re.sub(r"[*_`#|]", " ", s)
    toks = re.findall(r"[A-Za-z0-9µ≥≤±%().,:;/'\"~+<>=?\[\]-]+", s)
    return len([x for x in toks if re.search(r"[A-Za-z0-9]", x)])
heads = [(m.start(), m.group(0)) for m in re.finditer(r"^#{2,3} .*$", t, flags=re.M)]
heads.append((len(t), "END"))
for i in range(len(heads)-1):
    seg = t[heads[i][0]:heads[i+1][0]]
    print(nw(seg), heads[i][1])
