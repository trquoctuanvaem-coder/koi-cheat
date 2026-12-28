import re
from pathlib import Path
s = Path('tools/test_esp12.py').read_text(encoding='utf-8')
decl = {}
for m in re.finditer(r'(\w+)\s*=\s*add_em\(b,\s*(\w+),\s*"([^"]+)",\s*(\[[^\]]*\])', s):
    decl[m.group(1)] = m.group(3)
seen = set()
for m in re.finditer(r'g\.call\((\w+),\s*(\d+)\)', s):
    n = m.group(1); c = int(m.group(2))
    if n in decl and (n, c) not in seen:
        seen.add((n, c))
        print(n, decl[n], 'nargs=', c)
print('--- D raw calls in koi_ui ---')
u = Path('tools/koi_ui.py').read_text(encoding='utf-8')
print(u[:5200])
