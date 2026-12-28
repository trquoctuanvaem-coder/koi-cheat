#!/usr/bin/env python3
"""Giải mã 0x100 byte header của global-metadata.dat (Liên Quân) bằng Unicorn.

Hàm giải mã trong libil2cpp.so: VA 0x36c0e20 (gọi từ MetadataInit 0x36c1024).
Input:  con trỏ tới header mã hoá (magic 0xEAB11BAF)
Output: 0x100 byte header đã giải mã (magic 0xFAB11BAF + các offset/size chuẩn).
"""
from __future__ import annotations

import argparse
import struct
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_CODE
from unicorn.arm64_const import UC_ARM64_REG_X0, UC_ARM64_REG_X1, UC_ARM64_REG_SP, UC_ARM64_REG_X30

SO = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp.so"
META = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\android_global_metadata.dat"

FUNC = 0x36C0E20
STOP = 0x36C1020  # ret
PX = 0x4000

# vùng rodata chứa hằng số giải mã
RO_BASE = 0x1600000
RO_SIZE = 0x100000  # 0x1600000..0x1700000
CODE_BASE = 0x36C0000
CODE_SIZE = 0x2000

IN_ADDR = 0x10000000
OUT_ADDR = 0x10010000
STACK = 0x70000000
STACK_SIZE = 0x10000


def decode_header(meta_header: bytes) -> bytes:
    assert len(meta_header) >= 0x100
    so = open(SO, "rb").read()
    uc = Uc(UC_ARCH_ARM64, UC_MODE_ARM)

    # rodata (VA == file offset)
    uc.mem_map(RO_BASE, RO_SIZE)
    uc.mem_write(RO_BASE, so[RO_BASE:RO_BASE + RO_SIZE])

    # code page (VA = file offset + 0x4000)
    uc.mem_map(CODE_BASE, CODE_SIZE)
    uc.mem_write(CODE_BASE, so[CODE_BASE - PX:CODE_BASE - PX + CODE_SIZE])

    # input/output/stack
    uc.mem_map(IN_ADDR, 0x1000)
    uc.mem_write(IN_ADDR, meta_header[:0x100])
    uc.mem_map(OUT_ADDR, 0x1000)
    uc.mem_map(STACK, STACK_SIZE)

    uc.reg_write(UC_ARM64_REG_X0, IN_ADDR)
    uc.reg_write(UC_ARM64_REG_X1, OUT_ADDR)
    uc.reg_write(UC_ARM64_REG_SP, STACK + STACK_SIZE - 0x100)
    uc.reg_write(UC_ARM64_REG_X30, 0x0)

    trace: list[int] = []

    def hook(uc, address, size, user_data):
        trace.append(address)

    uc.hook_add(UC_HOOK_CODE, hook)
    uc.emu_start(FUNC, STOP)

    out = bytes(uc.mem_read(OUT_ADDR, 0x100))
    # in thử vài thanh ghi
    return out, len(trace), trace[-1] if trace else None


NAMES = (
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", default=META)
    ap.add_argument("--out", default="")
    args = ap.parse_args()

    d = open(args.meta, "rb").read()
    out, steps, last_pc = decode_header(d[:0x100])
    print(f"emulated {steps} instructions, last pc=0x{last_pc:x}")
    if args.out:
        full = out + d[0x100:]
        open(args.out, "wb").write(full)
        print("wrote", args.out, len(full))
    vals = struct.unpack_from("<64I", out, 0)
    print("magic 0x%08x version=%d file_size=%d" % (vals[0], vals[1], len(d)))
    for n, name in enumerate(NAMES):
        o = vals[2 + 2 * n]
        s = vals[3 + 2 * n]
        end = o + s
        ok = "OK" if (end <= len(d) and o <= len(d)) else "BAD"
        print(f"{n:2d} {name:38s} off={o:10d} 0x{o:08x} size={s:10d} 0x{s:08x} end={end:10d} {ok}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
