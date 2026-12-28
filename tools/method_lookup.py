#!/usr/bin/env python3
"""Tra cứu địa chỉ runtime của method IL2CPP (từ data/method_ptrs.bin).

Ví dụ:
    python tools/method_lookup.py class "ImGuiNET.Unity.DearImGui"
    python tools/method_lookup.py method "ActorManager::Update"
    python tools/method_lookup.py class "ImGuiNET.ImGui" --grep "Begin|End|Text|Button"
"""
from __future__ import annotations

import argparse
import re
import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
from metadata_parser import Metadata, parse_method_sig, DEFAULT_META  # noqa: E402

PTRS = ROOT / "data" / "method_ptrs.bin"
BASE = 0x400024800000


def load_ptrs() -> list[int]:
    raw = PTRS.read_bytes()
    return list(struct.unpack(f"<{len(raw) // 8}Q", raw))


def find_type_exact(md: Metadata, name: str):
    for t in md.types:
        if t.fullname == name or t.name == name:
            return t
    return None


def class_cmd(md: Metadata, ptrs: list[int], base: int, name: str, grep: str | None, params: bool) -> int:
    t = find_type_exact(md, name)
    if t is None:
        cands = [x for x in md.types if name.lower() in x.fullname.lower()][:20]
        print(f"type {name!r} not found. candidates:")
        for c in cands:
            print("  ", c.index, c.fullname)
        return 1
    print(f"[{t.index}] {t.fullname} image={md.type_image(t)} parent={t.parent} "
          f"methods={t.method_count} fields={t.field_count}")
    rx = re.compile(grep, re.I) if grep else None
    for m in md.methods_of(t):
        if rx and not rx.search(m.name):
            continue
        p = ptrs[m.index] if m.index < len(ptrs) else 0
        rva = p - base if p >= base else 0
        sig = parse_method_sig(md, m) if params else f"{m.name}({m.parameter_count})"
        print(f"  m[{m.index:6d}] {sig:70s} ptr=0x{p:012x} rva=0x{rva:08x} flags=0x{m.flags:x} slot={m.slot}")
    return 0


def method_cmd(md: Metadata, ptrs: list[int], base: int, spec: str, params: bool) -> int:
    if "::" in spec:
        cls, pat = spec.split("::", 1)
    else:
        cls, pat = None, spec
    rx = re.compile(pat, re.I)
    n = 0
    for t in md.types:
        if cls and not (t.fullname.endswith(cls) or t.name == cls or t.fullname == cls):
            continue
        for m in md.methods_of(t):
            if rx.search(m.name):
                p = ptrs[m.index]
                rva = p - base if p >= base else 0
                sig = parse_method_sig(md, m) if params else f"{m.name}({m.parameter_count})"
                print(f"[{t.index:5d}] {t.fullname}::m[{m.index}] {sig} ptr=0x{p:x} rva=0x{rva:x}")
                n += 1
                if n >= 300:
                    print("... limit 300")
                    return 0
    print(f"-- {n} matches")
    return 0


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", default=DEFAULT_META)
    ap.add_argument("--base", type=lambda x: int(x, 0), default=BASE)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("class")
    p.add_argument("name")
    p.add_argument("--grep")
    p.add_argument("--no-params", action="store_true")
    p = sub.add_parser("method")
    p.add_argument("spec", help="Class::Regex hoặc Regex")
    p.add_argument("--no-params", action="store_true")
    args = ap.parse_args()
    md = Metadata(args.meta)
    ptrs = load_ptrs()
    if args.cmd == "class":
        return class_cmd(md, ptrs, args.base, args.name, args.grep, not args.no_params)
    return method_cmd(md, ptrs, args.base, args.spec, not args.no_params)


if __name__ == "__main__":
    raise SystemExit(main())
