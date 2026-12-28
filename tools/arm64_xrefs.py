#!/usr/bin/env python3
"""Tìm xref ADRP+ADD/LDR tới địa chỉ trong libil2cpp.so (ARM64). Dùng capstone để disasm cửa sổ nhỏ."""
from __future__ import annotations

import argparse
import struct
import sys

import capstone

try:
    import numpy as np
except Exception:  # pragma: no cover
    np = None


PX = 0x4000  # delta VA - fileoff cho vùng code (VA >= 0x3232340)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--so", default=r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp.so")
    ap.add_argument("--targets", required=True, help="comma-separated hex VAs (e.g. 0x1673aac,0x16930e2)")
    ap.add_argument("--max", type=int, default=20)
    ap.add_argument("--ctx", type=int, default=6, help="number of insns to show per hit")
    args = ap.parse_args()

    targets = [int(x, 16) for x in args.targets.split(",") if x.strip()]
    data = open(args.so, "rb").read()
    # executable segments (hard-coded from section table): .text..il2cpp is one RX LOAD segment
    # fileoff 0x322e340, VA 0x3232340, filesz 0x6e6c7d0
    code_off = 0x322E340
    code_va = 0x3232340
    code_sz = 0x6E6C7D0
    code = data[code_off:code_off + code_sz]

    if np is not None and len(code) % 4 == 0:
        words = np.frombuffer(code, dtype="<u4")
        idxs = np.nonzero((words & np.uint32(0x9F000000)) == np.uint32(0x90000000))[0]
        pcs = code_va + idxs.astype(np.int64) * 4
        w = words[idxs].astype(np.int64)
        immlo = (w >> 29) & 3
        immhi = (w >> 5) & 0x7FFFF
        imm = (immhi << 2) | immlo
        imm = np.where(imm >= (1 << 20), imm - (1 << 21), imm)
        pages = (pcs & ~0xFFF) + (imm << 12)
        page_map: dict[int, list[int]] = {}
        for t in targets:
            tp = t & ~0xFFF
            sel = np.nonzero(pages == tp)[0]
            page_map[t] = [int(code_va + int(i) * 4 - 0) for i in idxs[sel]]  # pc of adrp
    else:
        raise SystemExit("numpy missing")

    md = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
    md.detail = True

    for t in targets:
        pcs = page_map.get(t, [])
        print(f"=== target 0x{t:08x}: {len(pcs)} ADRP to page 0x{t & ~0xfff:08x} ===")
        shown = 0
        for pc in pcs:
            foff = pc - PX
            base_idx = foff - code_off
            ctx_len = args.ctx * 4
            buf = data[foff:foff + ctx_len]
            insns = list(md.disasm(buf, pc))
            hit = False
            for n, ins in enumerate(insns):
                if ins.mnemonic in ("add", "ldr") and len(ins.operands) >= 2:
                    # add xD, xN, #imm  or ldr xD, [xN, #imm]
                    try:
                        if ins.mnemonic == "add" and ins.operands[2].type == capstone.arm64.ARM64_OP_IMM:
                            val = ins.operands[2].imm + (ins.operands[1].reg and 0)
                        elif ins.mnemonic == "ldr" and ins.operands[1].type == capstone.arm64.ARM64_OP_MEM:
                            mem = ins.operands[1].mem
                            if mem.base == 0:
                                continue
                            val = mem.disp
                        else:
                            continue
                    except Exception:
                        continue
                    # compare low 12 bits with target
                    if (val & 0xFFF) == (t & 0xFFF) and n <= 4:
                        hit = True
            if hit:
                shown += 1
                print(f"-- xref at 0x{pc:08x} (file 0x{foff:x})")
                for ins in insns[:args.ctx]:
                    extra = ""
                    if ins.mnemonic == "adrp" and ins.operands and ins.operands[1].type == capstone.arm64.ARM64_OP_IMM:
                        extra = f"  ; -> page 0x{ins.operands[1].imm:x}"
                    print(f"   0x{ins.address:08x}: {ins.mnemonic:8s} {ins.op_str}{extra}")
                if shown >= args.max:
                    break
        print()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
