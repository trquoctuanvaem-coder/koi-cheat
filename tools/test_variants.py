#!/usr/bin/env python3
"""Build variant test cho HeroSkin_1.

variants:
  c1  : them extern type Debug + extern method Log (KHONG goi), doi string log method 0
  c2  : nhu c1 + chen Debug.Log("KOI_DBG_OK") vao method 0 (khong Pop? co Pop)
"""
from __future__ import annotations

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


def build(variant: str) -> bytes:
    b = ic.parse(PLAIN.read_bytes())
    # change log string of method 0
    b.intern_strings.append(f"KOI_STR_OK:{variant}")
    new_str = len(b.intern_strings) - 1
    m = b.methods[0]
    for i, (code, operand) in enumerate(m.insns):
        if ifix_asm.OPCODES[code] == "Ldstr" and operand == 0:
            m.insns[i] = (code, new_str)
            break
    if variant in ("c1", "c2"):
        t_dbg = len(b.extern_types)
        b.extern_types.append(DEBUG_AQN)
        t_obj = len(b.extern_types)
        b.extern_types.append(OBJ_AQN)
        ext_log = len(b.extern_methods)
        b.extern_methods.append(ic.ExternMethodSig(False, t_dbg, "Log", [], [t_obj]))
        if variant == "c2":
            b.intern_strings.append("KOI_DBG_OK")
            s_dbg = len(b.intern_strings) - 1
            ins = [(op("Ldstr"), s_dbg), (op("CallExtern"), (1 << 16) | ext_log), (op("Pop"), 0)]
            m.insns[1:1] = ins
    return ifix_writer.serialize(b)


if __name__ == "__main__":
    variant = sys.argv[1]
    plain = build(variant)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{variant}.bytes")
    out.write_bytes(blob)
    b = ic.parse(plain)
    print("variant", variant, "plain", len(plain), "wrapped", len(blob), "->", out)
    print("\n".join(ifix_asm.disasm_method(b, 0, 12)))
    print("extern types tail:", b.extern_types[-2:])
    print("extern method tail:", b.extern_methods[-1])
