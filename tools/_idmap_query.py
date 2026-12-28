#!/usr/bin/env python3
import json, re, sys, collections
from pathlib import Path
ID = json.loads((Path(__file__).parent.parent / 'data' / 'idmap.json').read_text(encoding='utf-8'))
rx = re.compile(r'^(.*)-([A-Za-z_][A-Za-z0-9_]*?)(\d+)$')
pat = re.compile(sys.argv[1], re.I)
which = sys.argv[2] if len(sys.argv) > 2 else 'both'
seen = {}
for e in ID:
    m = rx.match(e['name'])
    if not m:
        continue
    cls, meth, ov = m.groups()
    hit = pat.search(cls) if which == 'class' else (pat.search(meth) if which == 'method' else (pat.search(cls) or pat.search(meth)))
    if not hit:
        continue
    key = (cls, meth)
    seen.setdefault(key, []).append(ov)
for (cls, meth), ovs in sorted(seen.items()):
    print(f"{cls.replace('-', '.')}::{meth}  idmap_ov={','.join(ovs)}")
print('pairs', len(seen))
