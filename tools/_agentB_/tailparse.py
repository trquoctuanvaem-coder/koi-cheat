#!/usr/bin/env python3
"""Try parsing ResHeroSkin payload tail backwards using metadata field order."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dump_row

# fields 54..58 ints, 53..42 mixed, ...
TAIL = [
    ('iPlayFromEndSec', 'i'), ('iCamZoomInType', 'i'), ('iDeskAllPicOffSet', 'i'),
    ('iHighLightPicOffSet', 'i'), ('iLiteSoundPlayPos', 'i'),
]


def parse_tail(pl):
    pos = len(pl)
    out = {}
    def rd(fmt):
        nonlocal pos
        sz = struct.calcsize(fmt)
        pos -= sz
        val = struct.unpack_from(fmt, pl, pos)[0]
        return val
    def rstr():
        nonlocal pos
        # cannot parse backwards easily: find by trying? skip
        return None
    for name, _ in reversed(TAIL):
        out[name] = rd('<i')
    return out, pos


if __name__ == '__main__':
    info, rmap, order = dump_row.rows('tools/_agentB_/tmp/heroSkin.bytes')
    for key in [int(x) for x in sys.argv[1:]] or [10500, 10510]:
        idx, pl = rmap[key]
        out, pos = parse_tail(pl)
        print(key, len(pl), out, 'pos', pos, pl[pos:pos + 32])
