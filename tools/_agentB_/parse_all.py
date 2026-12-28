#!/usr/bin/env python3
"""Parse all heroSkin rows and report structural stats + sample rich rows."""
import collections
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dump_row
import scan_prefix
import parse_heroskin

info, rmap, order = dump_row.rows('tools/_agentB_/tmp/heroSkin.bytes')
ok = fail = 0
fails = []
recs = {}
for key in order:
    idx, pl = rmap[key]
    try:
        r = scan_prefix.parse(pl)
        out, end = parse_heroskin.parse_after(pl, r['after_pat'])
        if end == len(pl):
            ok += 1
            recs[key] = (r, out)
        else:
            fail += 1
            fails.append((key, len(pl), end, out))
    except Exception as e:
        fail += 1
        fails.append((key, len(pl), None, repr(e)))
print('ok', ok, 'fail', fail)
for f in fails[:10]:
    print('FAIL', f[0], f[1], f[2], str(f[3])[:200])

for field in ('dwRatity', 'dwLevel', 'dwSeries', 'iSkinThemeID', 'dwCoinMultiple', 'dwDLCWeight'):
    c = collections.Counter(v[1].get(field) for v in recs.values())
    print(field, c.most_common(15))

print('--- rich sample 10510 / 10500 / 10511')
for key in (10500, 10510, 10511):
    if key in recs:
        r, out = recs[key]
        print('===', key, {k: r[k] for k in ('hero', 'hero_key', 'skin_idx', 'skin_key', 'pic_id', 'strs', 'total_feature', 'feats', 'pat_count')})
        print({k: v for k, v in out.items() if v not in (0, '', 0.0)})
