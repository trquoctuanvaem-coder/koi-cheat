#!/usr/bin/env python3
"""Decode Lua package ZIP entries: outer entry wrapper 22 4a 00 <tag>.
tag 0xef = zstd with bytesDict; tag 0x67 = AES wrapper (stem = entry filename).
After unwrap, plaintext may be Lua source or Lua bytecode (luac) or another layer.
"""
import struct
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dec


def unwrap(d: bytes, stem: str) -> bytes:
    if d[:2] == b'"J':
        return dec.decode(d, stem)
    return d


def inspect(path, verbose=True, limit=0):
    z = zipfile.ZipFile(path)
    out = {}
    for n in z.namelist():
        d = z.read(n)
        stem = Path(n).stem
        try:
            plain = unwrap(d, stem)
            status = 'ok'
        except Exception as e:
            plain = b''
            status = 'ERR ' + str(e)
        out[n] = plain
        if verbose:
            print(f'{n:<62} {len(d):7d} -> {len(plain):7d} {plain[:12].hex(" ")} {plain[:30]!r} {status}')
        if limit and len(out) >= limit:
            break
    return out


if __name__ == '__main__':
    p = sys.argv[1]
    inspect(p, limit=int(sys.argv[2]) if len(sys.argv) > 2 else 0)
