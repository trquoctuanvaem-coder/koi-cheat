#!/usr/bin/env python3
"""Debug fieldDefaultValues / IDMAP constant cua metadata v29."""
from __future__ import annotations

import struct
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import metadata_parser as mp

md = mp.Metadata(mp.DEFAULT_META)
f = md.fields
print("fieldDefaultValuesOffset", f["fieldDefaultValuesOffset"], "size", f["fieldDefaultValuesSize"],
      "count", f["fieldDefaultValuesSize"] // 12)
print("fieldAndParameterDefaultValueDataOffset", f["fieldAndParameterDefaultValueDataOffset"],
      "size", f["fieldAndParameterDefaultValueDataSize"])
off, size = f["fieldDefaultValuesOffset"], f["fieldDefaultValuesSize"]
n = size // 12
targets = {74413, 74414, 74415, 113603}
hits = 0
for i in range(n):
    fi, ti, di = struct.unpack_from("<iii", md.data, off + i * 12)
    if fi in targets:
        print(f"entry[{i}] field={fi} type={ti} dataIdx={di}")
        hits += 1
print("hits", hits, "of", len(targets))
for i in range(min(10, n)):
    fi, ti, di = struct.unpack_from("<iii", md.data, off + i * 12)
    print(f"first entry[{i}] field={fi} type={ti} dataIdx={di}")
# where does field 74414 appear in first int column at all?
col1 = [struct.unpack_from("<i", md.data, off + i * 12)[0] for i in range(min(n, 200000))]
print("col1 min/max", min(col1), max(col1), "distinct", len(set(col1)))
base = f["fieldAndParameterDefaultValueDataOffset"]
print("data blob first 64:", md.data[base:base + 64].hex())
# print 3 entries around the entry whose col1==74413
for i, v in enumerate(col1):
    if v == 74413:
        print("around", i, [struct.unpack_from("<iii", md.data, off + j * 12) for j in range(i, i + 3)])
        break
