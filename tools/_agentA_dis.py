#!/usr/bin/env python3
"""AgentA helper: disassemble IL2CPP method(s) with call-target annotation (ARM64).

Usage:
  python tools/_agentA_dis.py --cls "Assets.Scripts.GameLogic.CActorInfo" --m "GetArtPrefabName"
  python tools/_agentA_dis.py --idx 78810 --max 120
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
from pathlib import Path

import capstone

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import metadata_parser as mp  # noqa: E402

SO = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp_runtime.so"
PX = 0x4000
BASE = 0x400024800000
PTRS = ROOT / "data" / "method_ptrs.bin"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cls")
    ap.add_argument("--m")
    ap.add_argument("--idx", type=int)
    ap.add_argument("--max", type=int, default=200)
    ap.add_argument("--so", default=SO)
    args = ap.parse_args()

    md = mp.Metadata(mp.DEFAULT_META)
    raw = PTRS.read_bytes()
    ptrs = struct.unpack(f"<{len(raw) // 8}Q", raw)
    rev: dict[int, str] = {}
    for t in md.types:
        for m in md.methods_of(t):
            p = ptrs[m.index] if m.index < len(ptrs) else 0
            if p:
                rev.setdefault(p, f"{t.fullname}::{m.name}[{m.index}]")
    data = open(args.so, "rb").read()
    cs = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)

    targets: list[int] = []
    if args.idx is not None:
        targets = [args.idx]
    else:
        cpat = re.compile(args.cls, re.I)
        mpat = re.compile(args.m, re.I)
        n = 0
        for t in md.types:
            if not cpat.search(t.fullname):
                continue
            for m in md.methods_of(t):
                if mpat.search(m.name):
                    targets.append(m.index)
                    n += 1
                    if n >= 8:
                        break
            if n >= 8:
                break
    for mi in targets:
        m = md.methods[mi]
        t = next((x for x in md.types if x.index == m.declaring_type), None)
        ptr = ptrs[mi] if mi < len(ptrs) else 0
        rva = ptr - BASE if ptr >= BASE else 0
        print(f"\n===== m[{mi}] {md.types[m.declaring_type].fullname}::{m.name} params={m.parameter_count} ptr=0x{ptr:x} rva=0x{rva:x} idmap? =====")
        if rva == 0:
            print("  <no ptr>")
            continue
        off = rva - PX
        code = data[off:off + args.max * 4]
        count = 0
        for ins in cs.disasm(code, rva):
            mark = ""
            if ins.mnemonic in ("bl", "b") and ins.op_str.startswith("#0x"):
                tgt = int(ins.op_str[1:], 16)
                mark = "  ; -> " + rev.get(tgt, rev.get(BASE + tgt, hex(tgt)))
            print(f"  {ins.address:08x}: {ins.mnemonic:8s} {ins.op_str}{mark}")
            count += 1
            if count >= args.max:
                break
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
