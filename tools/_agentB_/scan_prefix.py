#!/usr/bin/env python3
"""Scan ResHeroSkin payloads: fixed header, prefix, strings, features, tail."""
import re
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dump_row


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def parse(pl):
    o = 0
    hero = u32(pl, o); o += 4
    n = u32(pl, o); o += 4
    hero_key = pl[o:o + n].rstrip(b'\0').decode('ascii', 'replace'); o += n
    skin_idx = u32(pl, o); o += 4
    n = u32(pl, o); o += 4
    skin_key = pl[o:o + n].rstrip(b'\0').decode('ascii', 'replace'); o += n
    n = u32(pl, o); o += 4
    pic_id = pl[o:o + n].rstrip(b'\0').decode('ascii', 'replace'); o += n
    prefix_start = o
    prefix = pl[o:o + 125]; o += 125
    # 4 bytearray strings
    strs = []
    for _ in range(4):
        n = u32(pl, o); o += 4
        strs.append(pl[o:o + n].rstrip(b'\0').decode('ascii', 'replace')); o += n
    total_feature = u32(pl, o); o += 4
    feats = []
    for _ in range(total_feature):
        n = u32(pl, o); o += 4
        nm = pl[o:o + n].rstrip(b'\0').decode('ascii', 'replace'); o += n
        n = u32(pl, o); o += 4
        val = pl[o:o + n].rstrip(b'\0').decode('ascii', 'replace'); o += n
        feats.append((nm, val))
    pat = b'\x01\x00\x00\x00\x00'
    pat_count = 0
    while pl[o:o + 5] == pat:
        pat_count += 1
        o += 5
    return dict(hero=hero, hero_key=hero_key, skin_idx=skin_idx, skin_key=skin_key,
                pic_id=pic_id, prefix=prefix, strs=strs, total_feature=total_feature,
                feats=feats, pat_count=pat_count, after_pat=o)


if __name__ == '__main__':
    info, rmap, order = dump_row.rows('tools/_agentB_/tmp/heroSkin.bytes')
    keys = [int(x) for x in sys.argv[1:]] or order[:25]
    for key in keys:
        idx, pl = rmap[key]
        try:
            r = parse(pl)
            nz = [(i, r['prefix'][i]) for i in range(125) if r['prefix'][i]]
            print(f"{key} hero={r['hero']} idx={r['skin_idx']} pic={r['pic_id']} feats={r['total_feature']} pat={r['pat_count']} after={r['after_pat']} nz={nz[:20]} strs={r['strs']} feats0={r['feats'][:2]}")
        except Exception as e:
            print(key, 'ERR', type(e).__name__, e)
