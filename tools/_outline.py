import re, sys
from pathlib import Path
lines = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py").read_text(encoding="utf-8").split("\n")
pat = re.compile(r'label\("([^"]+)"\)|branch\("Br(?:true|false)?",\s*"([^"]+)"\)')
seen = []
for i, l in enumerate(lines, 1):
    s = l.strip()
    if re.match(r"^#\s*(=|----|\d\))", s) or s.startswith("def ") or s.startswith("return ") or "add_koi_menu" in s or "add_fix(" in s:
        print(i, s[:140])
print("=== LABELS ===")
for i, l in enumerate(lines, 1):
    for m in pat.finditer(l):
        lab = m.group(1) or m.group(2)
        if re.search(r"tab|panel|menu|draw|render|skin|btn|page|hero|catalog|parse", lab):
            print(i, lab)
