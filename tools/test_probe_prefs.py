#!/usr/bin/env python3
"""Hook method 0 bang extern CO SAN (khong them extern type/method moi):

    UnityEngine.PlayerPrefs.SetInt("koi_probe", 12345)
    UnityEngine.PlayerPrefs.Save()

Sau khi game khoi dong, kiem tra shared_prefs/com.garena.game.kgvn.v2.playerprefs.xml
xem co koi_probe=12345 -> chung minh bytecode chen da chay.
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


def op(name: str) -> int:
    return ifix_asm.OPINDEX[name]


def main() -> int:
    key = sys.argv[1] if len(sys.argv) > 1 else "koi_probe"
    val = int(sys.argv[2]) if len(sys.argv) > 2 else 12345
    tag = sys.argv[3] if len(sys.argv) > 3 else "prefs1"
    b = ic.parse(PLAIN.read_bytes())
    # tim extern index cua PlayerPrefs.SetInt / Save
    ext_set = ext_save = -1
    for i, m in enumerate(b.extern_methods):
        tn = b.extern_types[m.decl_type]
        if tn.startswith("UnityEngine.PlayerPrefs,"):
            if m.name == "SetInt":
                ext_set = i
            elif m.name == "Save":
                ext_save = i
    print("ext SetInt", ext_set, "Save", ext_save)
    if ext_set < 0 or ext_save < 0:
        print("missing PlayerPrefs externs")
        return 1
    b.intern_strings.append(key)
    s_key = len(b.intern_strings) - 1
    ins = [
        (op("Ldstr"), s_key),
        (op("Ldc_I4"), val),
        (op("CallExtern"), (2 << 16) | ext_set),
        (op("Pop"), 0),
        (op("CallExtern"), ext_save),
        (op("Pop"), 0),
    ]
    m = b.methods[0]
    assert ifix_asm.OPCODES[m.insns[0][0]] == "StackSpace"
    m.insns[1:1] = ins
    plain = ifix_writer.serialize(b)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("plain", len(plain), "wrapped", len(blob), "->", out)
    print("\n".join(ifix_asm.disasm_method(b, 0, 20)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
