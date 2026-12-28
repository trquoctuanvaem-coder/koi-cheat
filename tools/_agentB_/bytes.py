#!/usr/bin/env python3
import sys
from pathlib import Path

p = Path(sys.argv[1]); d = p.read_bytes()
s = int(sys.argv[2], 0); e = int(sys.argv[3], 0)
for i in range(s, min(e, len(d)), 16):
    c = d[i:i + 16]
    print(f"{i:06x}  {c.hex(' '):47s}  " + ''.join(chr(b) if 32 <= b < 127 else '.' for b in c))
