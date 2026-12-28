#!/usr/bin/env python3
"""Analyze payload structure: find runs of '00000000 01' etc."""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dump_row

info, rmap, order = dump_row.rows('tools/_agentB_/tmp/heroSkin.bytes')


def annotate(key):
    idx, pl = rmap[key]
    print(f'=== row {idx} key={key} len={len(pl)}')
    # print string tokens by scanning from known start? just find ascii runs
    for m in re.finditer(rb'[ -~]{3,}', pl):
        s = m.group().decode('ascii')
        print(f'  {m.start():4d} (0x{m.start():03x}) {s[:80]}')
    # runs of pattern 5
    pat = b'\x00\x00\x00\x00\x01'
    runs = []
    i = 0
    while True:
        j = pl.find(pat, i)
        if j < 0:
            break
        # extend
        k = j
        n = 0
        while pl[k:k + 5] == pat:
            k += 5
            n += 1
        runs.append((j, n, k))
        i = j + 5
    print('pat runs:', [(a, n, b) for a, n, b in runs if n >= 2])


for k in [int(x) for x in sys.argv[1:]] or [10500, 10510]:
    annotate(k)
