#!/usr/bin/env python3
"""Dump one MSES row strings/ints for exploration."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mses


def load(path):
    p = Path(path)
    d = mses.decrypt_databin(p.read_bytes(), p.stem)
    return d


def rows(path):
    d = load(path)
    info = mses.parse_mses(d)
    off = struct.unpack_from('<I', d, 0x84)[0]
    out = {}
    order = []
    for i in range(info['count']):
        size, key = struct.unpack_from('<II', d, off)
        end = off + 4 + size
        payload = d[off + 8:end]
        out[key] = (i, payload)
        order.append(key)
        off = end
    return info, out, order


if __name__ == '__main__':
    info, rmap, order = rows(sys.argv[1])
    keys = [int(x) for x in sys.argv[2:]]
    for key in keys:
        idx, pl = rmap[key]
        print(f'=== row {idx} key={key} hex={key:x} payload_len={len(pl)}')
        print(pl[:400].hex(' '))
        # extract length-prefixed strings heuristically
        pos = 0
        strs = []
        while pos + 4 <= len(pl):
            n = struct.unpack_from('<I', pl, pos)[0]
            if 1 <= n <= 200 and pos + 4 + n <= len(pl):
                chunk = pl[pos + 4:pos + 4 + n]
                if all(32 <= b < 127 or b == 0 for b in chunk) and chunk.endswith(b'\0'):
                    strs.append((pos, chunk[:-1].decode('ascii', 'replace')))
                    pos += 4 + n
                    continue
            pos += 1
        print('strings:', strs)
