#!/usr/bin/env python3
"""Test hook: chèn UnityEngine.Debug.Log("KOI_HOOK_OK:<tag>") vào đầu method 0 của HeroSkin_1.

Quy trinh:
  plain HeroSkin_1.bin -> parse -> them extern type/method + intern string
  -> chen bytecode [Ldstr idx, CallExtern (1<<16)|ext, Pop] sau StackSpace
  -> serialize -> encrypt wrapper -> dist/HeroSkin_1.test.bytes

Dung de xac minh game (MuMu) nạp lai HeroSkin_1.bytes tu data container va
chay bytecode IFix cua minh (xem logcat tag Unity).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
import ifix_asm  # noqa: E402
import ifix_codec as ic  # noqa: E402
import ifix_writer  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
DEBUG_AQN = "UnityEngine.Debug, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
OBJ_AQN = "System.Object, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"


def op(name: str) -> int:
    return ifix_asm.OPINDEX[name]


def ensure_type(b: ic.IFixBinary, aqn: str) -> int:
    if aqn in b.extern_types:
        return b.extern_types.index(aqn)
    b.extern_types.append(aqn)
    return len(b.extern_types) - 1


def ensure_extern(b: ic.IFixBinary, decl_type: int, name: str, params: list[int]) -> int:
    for i, s in enumerate(b.extern_methods):
        if (not s.is_generic and s.decl_type == decl_type and s.name == name
                and [int(p) for p in s.params] == params):
            return i
    b.extern_methods.append(ic.ExternMethodSig(False, decl_type, name, [], list(params)))
    return len(b.extern_methods) - 1


def add_string(b: ic.IFixBinary, s: str) -> int:
    if s in b.intern_strings:
        return b.intern_strings.index(s)
    b.intern_strings.append(s)
    return len(b.intern_strings) - 1


def build(tag: str) -> bytes:
    b = ic.parse(PLAIN.read_bytes())
    t_dbg = ensure_type(b, DEBUG_AQN)
    t_obj = ensure_type(b, OBJ_AQN)
    ext_log = ensure_extern(b, t_dbg, "Log", [t_obj])
    s_idx = add_string(b, f"KOI_HOOK_OK:{tag}")

    m = b.methods[0]
    assert m.insns and ifix_asm.OPCODES[m.insns[0][0]] == "StackSpace"
    insert = [(op("Ldstr"), s_idx), (op("CallExtern"), (1 << 16) | ext_log), (op("Pop"), 0)]
    m.insns[1:1] = insert
    return ifix_writer.serialize(b)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="t1")
    ap.add_argument("--out", default=r"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.test.bytes")
    args = ap.parse_args()
    plain = build(args.tag)
    blob = hc.encrypt(plain, "HeroSkin_1")
    Path(args.out).write_bytes(blob)
    print("plain", len(plain), "wrapped", len(blob), "->", args.out)
    # verify around inserted code
    b = ic.parse(plain)
    print("\n".join(ifix_asm.disasm_method(b, 0, 20)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
