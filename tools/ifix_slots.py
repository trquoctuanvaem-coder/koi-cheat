#!/usr/bin/env python3
"""Tim wrapper slot (IDMAP value) cua method da duoc InjectFix instrument.

Pattern trong prologue ARM64 (libil2cpp):
    mov w0, #<slot>        ; hoac movz w0, #<slot>
    ...
    bl  IsPatched (0x8f75418)  /  GetPatch (0x8f754e0)

Slot nay la index trong wrapper array ma WrappersManagerImpl.GetPatch(slot) dung,
dong thoi la gia tri field IFix.IDMAPx::<TenMethod> luc runtime.

Usage:
  python tools/ifix_slots.py verify 24684
  python tools/ifix_slots.py find "Update" "OnGUI|OnPostRender" [--type-regex ...]
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
from pathlib import Path

import capstone

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import metadata_parser as mp  # noqa: E402

ROOT = HERE.parent
SO = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp_runtime.so")
PX = 0x4000
BASE = 0x400024800000
IS_PATCHED = 0x8F75418
GET_PATCH = 0x8F754E0
MD = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_ARM)
MD.detail = True
_SO_CACHE: bytes | None = None
_PTRS: list[int] | None = None


def so_data() -> bytes:
    global _SO_CACHE
    if _SO_CACHE is None:
        _SO_CACHE = SO.read_bytes()
    return _SO_CACHE


def ptrs() -> list[int]:
    global _PTRS
    if _PTRS is None:
        raw = (ROOT / "data" / "method_ptrs.bin").read_bytes()
        _PTRS = list(struct.unpack(f"<{len(raw) // 8}Q", raw))
    return _PTRS


def find_slot(rva: int, max_insns: int = 120) -> tuple[int, int] | None:
    """Tra ve (slot, insn_index) hoac None neu method khong co prologue IFix."""
    if not rva:
        return None
    off = rva - PX
    data = so_data()
    if off < 0 or off >= len(data):
        return None
    code = data[off:off + max_insns * 4]
    w0_val: int | None = None
    for i, ins in enumerate(MD.disasm(code, rva)):
        if i >= max_insns:
            break
        mn = ins.mnemonic
        op = ins.op_str
        if mn in ("mov", "movz") and op.startswith("w0, #"):
            try:
                w0_val = int(op.split("#", 1)[1], 0)
            except ValueError:
                pass
        elif mn == "mov" and op.startswith("w0, w"):
            w0_val = None
        elif mn == "mov" and op.startswith("w0, "):
            w0_val = None
        elif mn == "bl":
            try:
                target = ins.operands[0].imm
            except Exception:
                continue
            if target in (IS_PATCHED, GET_PATCH) and w0_val is not None:
                return w0_val, i
            if target in (IS_PATCHED, GET_PATCH):
                return None
        # nếu gặp ret trước khi thấy bl -> dừng
        if mn in ("ret", "br"):
            break
    return None


def type_rva(m) -> int:
    ps = ptrs()
    if m.index >= len(ps):
        return 0
    p = ps[m.index]
    return p - BASE if p >= BASE else 0


def cmd_verify(method_idx: int) -> int:
    md = mp.Metadata(mp.DEFAULT_META)
    # tìm method theo index toàn cục
    for t in md.types:
        for m in md.methods_of(t):
            if m.index == method_idx:
                rva = type_rva(m)
                res = find_slot(rva)
                print(f"[{t.fullname}]::{mp.parse_method_sig(md, m)} rva=0x{rva:x} -> {res}")
                return 0
    print("method not found", method_idx)
    return 1


def cmd_find(names_regex: str, type_regex: str | None, limit: int) -> int:
    md = mp.Metadata(mp.DEFAULT_META)
    rx = re.compile(names_regex)
    trx = re.compile(type_regex) if type_regex else None
    n = 0
    for t in md.types:
        if trx and not trx.search(t.fullname):
            continue
        for m in md.methods_of(t):
            if not rx.fullmatch(m.name):
                continue
            rva = type_rva(m)
            if not rva:
                continue
            res = find_slot(rva)
            if res is None:
                continue
            sig = mp.parse_method_sig(md, m)
            print(f"slot={res[0]:6d} (0x{res[0]:x}) m[{m.index}] {t.fullname}::{sig}  rva=0x{rva:x}")
            n += 1
            if n >= limit:
                return 0
    print("-- total", n)
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("verify")
    p.add_argument("method_idx", type=int)
    p = sub.add_parser("find")
    p.add_argument("names_regex")
    p.add_argument("--type-regex")
    p.add_argument("--limit", type=int, default=60)
    args = ap.parse_args()
    if args.cmd == "verify":
        return cmd_verify(args.method_idx)
    return cmd_find(args.names_regex, args.type_regex, args.limit)


if __name__ == "__main__":
    raise SystemExit(main())
