import re
from pathlib import Path
p = Path(r"C:\Users\ThinkBook\Desktop\MyAIWork\_src\round025_radar\_cache_r25\cbs_nea2022_onderzoek.bin")
t = p.read_bytes().decode("utf-8", "ignore")
links = sorted(set(re.findall(r'href="([^"]*nea[^"]*)"', t, flags=re.I)))
for l in links:
    print(l)
