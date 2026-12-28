#!/usr/bin/env python3
"""Dump payloads of heroSkin rows with aligned hex/ascii."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dump_row


def main():
    keys = [int(x) for x in sys.argv[1:]] or [10500, 10501, 10510]
    info, rmap, order = dump_row.rows('tools/_agentB_/tmp/heroSkin.bytes')
    print('count', info['count'])
    for key in keys:
        idx, pl = rmap[key]
        print(f'=== row {idx} key={key} len={len(pl)}')
        for off in range(0, min(len(pl), 420), 16):
            c = pl[off:off + 16]
            hx = c.hex(' ')
            asc = ''.join(chr(b) if 32 <= b < 127 else '.' for b in c)
            print(f'{off:04x} {hx:<48} {asc}')


if __name__ == '__main__':
    main()
