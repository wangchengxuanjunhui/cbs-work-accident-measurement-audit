# -*- coding: utf-8 -*-
import re
from pathlib import Path
C = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\论文流水线\阶段1-B-工作事故调查测量审计\_cache")

def load(n):
    t = (C / (n + ".txt")).read_text(encoding="utf-8")
    t = re.sub(r'[ \t]+', ' ', t)
    return t

for n in ["nea2022_onepage", "nea2024_onepage"]:
    t = load(n)
    print("#" * 40, n, len(t))
    # find section heading positions
    for h in ["2. Wijzigingen", "2.1 ", "2.2 ", "2.3 ", "2.4 ", "2.5 ", "3. Onderwerpen", "4. Dataverzameling",
              "4.1 ", "4.2 ", "4.3 ", "4.4 ", "5. Verwerken", "6. Responsrapportage", "7. Weging",
              "8. Kwaliteit", "9. Vergelijkbaarheid", "9.1 ", "9.2 "]:
        i = t.find(h)
        if i >= 0:
            print(f"  pos {i}: {h} -> {t[i:i+80].replace(chr(10),' ')}")
    print("--- occurrences of arbeidsongeval / Arbeidsongeval")
    for m in re.finditer(r"[Aa]rbeidsongeval\w*", t):
        i = m.start()
        s = t[max(0, i - 260): i + 380].replace("\n", " ")
        print("  *", s)
    print()
