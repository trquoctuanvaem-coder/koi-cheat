#!/usr/bin/env python3
"""AgentA helper: find BL callers of IL2CPP methods by scanning libil2cpp_runtime.so text.

Usage:
  python tools/_agentA_callers.py --idx 24462 24457 ...
"""
from __future__ import annotations

import argparse
import bisect
import json
import re
import struct
import sys
from pathlib import Path

HERE = Path(__file__).parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import metadata_parser as mp  # noqa: E402

SO = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp_runtime.so"
PX = 0x4000
BASE = 0x400024800000
PTRS = ROOT / "data" / "method_ptrs.bin"


def mangle(s: str) -> str:
    return s.replace(".", "-").replace("+", "-").replace("`", "").replace("<", "-").replace(">", "-")


def load_idmap() -> dict[str, dict[str, list[int]]]:
    raw = json.loads((ROOT / "data" / "idmap.json").read_text(encoding="utf-8"))
    rx = re.compile(r"^(.*)-([A-Za-z_][A-Za-z0-9_]*?)(\d+)$")
    tbl: dict[str, dict[str, list[int]]] = {}
    for e in raw:
        m = rx.match(e["name"])
        if not m:
            continue
        cls, meth, ov = m.groups()
        tbl.setdefault(cls, {}).setdefault(meth, []).append(int(ov))
    return tbl


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--idx", type=int, nargs="+", required=True)
    args = ap.parse_args()

    md = mp.Metadata(mp.DEFAULT_META)
    idtbl = load_idmap()
    raw = PTRS.read_bytes()
    ptrs = struct.unpack(f"<{len(raw) // 8}Q", raw)
    data = open(SO, "rb").read()
    # Build sorted method start RVAs
    starts: list[tuple[int, int]] = []
    for mi, p in enumerate(ptrs):
        if p >= BASE:
            starts.append((p - BASE, mi))
    starts.sort()
    rvas = [s[0] for s in starts]

    def owner(pc: int) -> int:
        i = bisect.bisect_right(rvas, pc) - 1
        if i < 0:
            return -1
        return starts[i][1]

    tgts: dict[int, list[int]] = {}
    for mi in args.idx:
        p = ptrs[mi] if mi < len(ptrs) else 0
        if p >= BASE:
            tgts.setdefault(p - BASE, []).append(mi)
    hits_by_tgt: dict[int, list[int]] = {t: [] for t in tgts}
    n = len(data) // 4
    words = struct.unpack_from(f"<{n}I", data, 0)
    for wi, w in enumerate(words):
        if (w & 0xFC000000) != 0x94000000:
            continue
        pc = wi * 4 + PX
        imm = w & 0x03FFFFFF
        if imm & 0x02000000:
            imm -= 0x04000000
        tgt = pc + (imm << 2)
        if tgt in hits_by_tgt:
            hits_by_tgt[tgt].append(pc)
    for tgt, mis in tgts.items():
        for mi in mis:
            t = md.types[md.methods[mi].declaring_type]
            print(f"\n== CALLERS of m[{mi}] {t.fullname}::{md.methods[mi].name} rva=0x{tgt:x}")
            seen: set[int] = set()
            for pc in hits_by_tgt[tgt]:
                om = owner(pc)
                if om < 0:
                    print(f"  pc=0x{pc:x} <unknown>")
                    continue
                if om in seen:
                    continue
                seen.add(om)
                ot = md.types[md.methods[om].declaring_type]
                om_ = md.methods[om]
                ovs = idtbl.get(mangle(ot.fullname), {}).get(om_.name, [])
                print(f"  pc=0x{pc:x} <- [{ot.index}] {ot.fullname}::m[{om}] {om_.name} idmap={ovs[:4]} n_ov={len(ovs)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
