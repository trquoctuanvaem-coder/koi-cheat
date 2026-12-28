#!/usr/bin/env python3
"""Disassemble một khoảng địa chỉ trong libil2cpp.so (ARM64)."""
from __future__ import annotations

import argparse

import capstone

PX = 0x4000


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", default=r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp.so")
    ap.add_argument("--start", required=True, help="VA hex, e.g. 0x366c800")
    ap.add_argument("--count", type=int, default=120)
    args = ap.parse_args()
    va = int(args.start, 16)
    data = open(args.so, "rb").read()
    off = va - PX
    code = data[off:off + args.count * 4]
    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    for i, ins in enumerate(md.disasm(code, va)):
        mark = ""
        if ins.mnemonic == "bl":
            try:
                mark = "  ; call " + hex(ins.operands[0].imm)
            except Exception:
                pass
        print(f"{ins.address:08x}: {ins.mnemonic:9s} {ins.op_str}{mark}")
        if i + 1 >= args.count:
            break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
