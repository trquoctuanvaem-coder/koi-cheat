#!/usr/bin/env python3
"""Inspect MSES databin format."""
import struct
import sys
from pathlib import Path


def show(d, start, end):
    for i in range(start, min(end, len(d)), 4):
        b = d[i:i + 4]
        print(f"{i:06x}: {b.hex(' '):11s} u32={int.from_bytes(b, 'little'):10d}  {b!r}")


if __name__ == "__main__":
    p = Path(sys.argv[1])
    d = p.read_bytes()
    print("len", len(d))
    print("magic", d[:4], "version", struct.unpack_from("<I", d, 4)[0],
          "h8", struct.unpack_from("<I", d, 8)[0], "hC", struct.unpack_from("<I", d, 12)[0])
    print("0x10", d[0x10:0x30])
    print("0x30", d[0x30:0x50].hex())
    print("0x50", d[0x50:0x60])
    print("0x60 md5", d[0x60:0x80])
    start = int(sys.argv[2], 0) if len(sys.argv) > 2 else 0x80
    end = int(sys.argv[3], 0) if len(sys.argv) > 3 else 0x200
    show(d, start, end)
