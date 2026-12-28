#!/usr/bin/env python3
"""Phân tích header global-metadata.dat (v29) bị obfuscate của Liên Quân.

Tìm quy luật giữa 64 u32 đầu: thử chuỗi offset+size, đảo trật tự, XOR, v.v.
"""
from __future__ import annotations

import struct
import sys

DEFAULT = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\android_global_metadata.dat"


def main(path: str = DEFAULT) -> int:
    d = open(path, "rb").read()
    vals = list(struct.unpack_from("<64I", d, 0))
    print("file size:", len(d), hex(len(d)))
    print("magic: 0x%08x version: %d" % (vals[0], vals[1]))

    idx: dict[int, list[int]] = {}
    for i in range(2, 64):
        idx.setdefault(vals[i], []).append(i)

    print("\n--- chains A+B=C among header values (non-tail) ---")
    cnt = 0
    for i in range(2, 50):
        for j in range(2, 64):
            s = vals[i] + vals[j]
            if s in idx:
                for k in idx[s]:
                    print(f"{i}({vals[i]:#x}) + {j}({vals[j]:#x}) = {k}({vals[k]:#x})")
                    cnt += 1
                    if cnt > 80:
                        break
            if cnt > 80:
                break
        if cnt > 80:
            break

    print("\n--- header fields as (offset,size) standard mapping v29 ---")
    names = (
        "stringLiteral", "stringLiteralData", "string", "events", "properties",
        "methods", "parameterDefaultValues", "fieldDefaultValues",
        "fieldAndParameterDefaultValueData", "fieldMarshaledSizes", "parameters",
        "fields", "genericParameters", "genericParameterConstraints",
        "genericContainers", "nestedTypes", "interfaces", "vtableMethods",
        "interfaceOffsets", "typeDefinitions", "images", "assemblies",
        "fieldRefs", "referencedAssemblies", "attributeData", "attributeDataRange",
        "unresolvedVirtualCallParameterTypes", "unresolvedVirtualCallParameterRanges",
        "windowsRuntimeTypeNames", "windowsRuntimeStrings", "exportedTypeDefinitions",
    )
    for n, name in enumerate(names):
        o = vals[2 + 2 * n]
        s = vals[3 + 2 * n]
        ok = "OK" if (o + s <= len(d) and s >= 0) else "BAD"
        print(f"{name:38s} off={o:10d} 0x{o:08x} size={s:10d} 0x{s:08x} end={o+s:10d} {ok}")

    print("\n--- values > filesize ---")
    for i in range(2, 64):
        if vals[i] > len(d):
            print(f"idx {i}: 0x{vals[i]:08x} {vals[i]}")

    # thử XOR toàn bộ 48 giá trị đầu bằng 1 key giả định và kiểm tra điều kiện hợp lệ
    print("\n--- quick checks ---")
    head = vals[2:50]
    print("divisible by 4 count (idx 2..49):", sum(1 for v in head if v % 4 == 0))
    print("divisible by 4 count (idx 50..63):", sum(1 for v in vals[50:] if v % 4 == 0))
    # 4 low bits distribution
    print("low nibble idx2..49:", " ".join(f"{v & 0xf:x}" for v in head))
    print("low nibble idx50..63:", " ".join(f"{v & 0xf:x}" for v in vals[50:]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1] if len(sys.argv) > 1 else DEFAULT))
