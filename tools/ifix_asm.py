#!/usr/bin/env python3
"""Doc/disasm IFix bytecode (InjectFix VM) cho HeroSkin_*.bin.

Opcode order trong file la enum `IFix.Core.Code` da bi shuffle luc build game.
Thu tu field cua enum trong global-metadata (v29) chinh la thu tu shuffle:
    file_code c  ->  field index c+1 (bo qua 'value__')  ->  ten opcode goc.

Lay bang opcode tu metadata decoded (uu tien) hoac Instruction.cs (khong shuffle).
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import ifix_codec as ic  # noqa: E402

INSTRUCTION_CS = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\InjectFix\Source\VSProj\Src\Core\Instruction.cs"
META = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\global_metadata_decoded.dat"
OPCODE_CACHE = Path(__file__).parent / "opcodes_game.json"


def load_opcodes_source(path: str = INSTRUCTION_CS) -> list[str]:
    txt = Path(path).read_text(encoding="utf-8", errors="replace")
    m = re.search(r"public\s+enum\s+Code\s*\{(.*?)\n\s*\}", txt, re.S)
    if not m:
        raise RuntimeError("enum Code not found")
    body = re.sub(r"/\*.*?\*/", "", m.group(1), flags=re.S)
    body = re.sub(r"//[^\n]*", "", body)
    names = []
    for item in body.split(","):
        item = item.strip()
        if not item:
            continue
        name = item.split("=")[0].strip()
        if re.fullmatch(r"[A-Za-z_]\w*", name):
            names.append(name)
    return names


def load_opcodes_game(meta: str = META) -> list[str]:
    """Doc enum IFix.Core.Code tu metadata: tra ve list ten theo index = file_code."""
    import json
    meta_path = Path(meta)
    if OPCODE_CACHE.exists() and (
        not meta_path.exists()
        or OPCODE_CACHE.stat().st_mtime >= Path(__file__).stat().st_mtime
    ):
        return json.loads(OPCODE_CACHE.read_text(encoding="utf-8"))
    import metadata_parser as mp
    md = mp.Metadata(meta)
    t = next(x for x in md.types if x.fullname == "IFix.Core.Code")
    names = [f[1] for f in md.fields_of(t) if f[1] != "value__"]
    OPCODE_CACHE.write_text(json.dumps(names), encoding="utf-8")
    return names


def get_opcodes() -> list[str]:
    try:
        return load_opcodes_game()
    except Exception as exc:  # pragma: no cover
        print(f"[warn] metadata opcode table failed ({exc}); dung Instruction.cs goc", file=sys.stderr)
        return load_opcodes_source()


OPCODES = get_opcodes()
OPINDEX = {n: i for i, n in enumerate(OPCODES)}


def disasm_method(b: ic.IFixBinary, method_idx: int, max_insns: int = 200) -> list[str]:
    m = b.methods[method_idx]
    lines = [f"; method #{method_idx}: {len(m.insns)} insns, {len(m.ehs)} ehs"]
    for i, (code, operand) in enumerate(m.insns[:max_insns]):
        name = OPCODES[code] if 0 <= code < len(OPCODES) else f"<bad:{code}>"
        extra = ""
        if name == "Ldstr":
            extra = f"  ; [{operand}]"
            if 0 <= operand < len(b.intern_strings):
                extra += f" {b.intern_strings[operand]!r}"
        elif name == "Ldc_I4":
            extra = f"  ; {operand} (0x{operand & 0xffffffff:x})"
        elif name in ("Call", "Newobj"):
            narg = (operand >> 16) & 0xffff
            idx = operand & 0xffff
            extra = f"  ; narg={narg} method#{idx}"
        elif name in ("CallExtern", "Callvirt"):
            narg = (operand >> 16) & 0xffff
            idx = operand & 0xffff
            extra = f"  ; narg={narg} ext#{idx}"
            if 0 <= idx < len(b.extern_methods):
                sig = b.extern_methods[idx]
                extra += f" {b.type_name(sig.decl_type)}::{sig.name}"
        elif name in ("Ldsfld", "Ldsflda", "Stsfld"):
            extra = f"  ; field#{operand}"
            if 0 <= operand < len(b.fields):
                f = b.fields[operand]
                extra += f" {b.type_name(f.decl_type)}::{f.name}"
        elif name in ("Ldfld", "Ldflda", "Stfld"):
            extra = f"  ; field#{operand}"
        elif name == "Switch":
            extra = f"  ; n={operand}"
        lines.append(f"  {i:04d}: {name:18s} {operand}{extra}")
    if len(m.insns) > max_insns:
        lines.append(f"  ... ({len(m.insns) - max_insns} more)")
    return lines


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("path")
    ap.add_argument("--method", type=int, default=0)
    ap.add_argument("--max", type=int, default=200)
    ap.add_argument("--fixes", action="store_true", help="list fix_infos + method idx")
    ap.add_argument("--externs", action="store_true", help="list extern_methods")
    ap.add_argument("--opcodes", action="store_true")
    args = ap.parse_args()
    if args.opcodes:
        for i, n in enumerate(OPCODES):
            print(i, n)
        return 0
    b = ic.parse(Path(args.path).read_bytes())
    if args.fixes:
        for i, f in enumerate(b.fix_infos):
            print(f"fix[{i}] vm_method={f.method_id} decl={b.type_name(f.sig.decl_type)} name={f.sig.name} params={f.sig.params}")
    if args.externs:
        for i, s in enumerate(b.extern_methods):
            print(f"ext[{i}] {b.type_name(s.decl_type)}::{s.name} params={s.params} generic={s.is_generic} gen_args={s.gen_args}")
    if not args.fixes and not args.externs:
        print("\n".join(disasm_method(b, args.method, args.max)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
