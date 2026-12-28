#!/usr/bin/env python3
"""Byte-indexed hex dump of a payload region."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dump_row

info, rmap, order = dump_row.rows('tools/_agentB_/tmp/heroSkin.bytes')
key = int(sys.argv[1])
start = int(sys.argv[2], 0)
end = int(sys.argv[3], 0)
idx, pl = rmap[key]
print(f'row {idx} key={key} len={len(pl)}')
for off in range(start, min(end, len(pl)), 16):
    c = pl[off:off + 16]
    hx = ' '.join(f'{b:02x}' for b in c)
    asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in c)
    print(f'{off:04x} {hx:<48} {asc}')
