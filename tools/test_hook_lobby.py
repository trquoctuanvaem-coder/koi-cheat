#!/usr/bin/env python3
"""Test binding fix_info MOI cho method DA duoc InjectFix instrument (co IDMAP)

Hook: Assets.Scripts.GameLogic.LobbyLogic::UpdateLobbyIdleFrameRate()  (slot 34611)
- Method nay private, khong tham so, duoc goi trong lobby; bo qua body goc khong sao.
- VM body moi: neu PlayerPrefs.GetInt("koi_hook_seen", 0) == 0 thi
    SetInt("koi_hook_seen", 1); SetInt("koi_hook_v", VALUE); Save()
- Sau khi game chay, kiem tra shared_prefs co koi_hook_v=VALUE => fix_info binding OK.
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
LOBBY_TYPE = "Assets.Scripts.GameLogic.LobbyLogic, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"


def op(name: str) -> int:
    return ifix_asm.OPINDEX[name]


def build(method_name: str, value: int, tag: str) -> Path:
    b = ic.parse(PLAIN.read_bytes())
    ext_get, ext_set, ext_save = -1, -1, -1
    for i, m in enumerate(b.extern_methods):
        tn = b.extern_types[m.decl_type]
        if tn.startswith("UnityEngine.PlayerPrefs,"):
            if m.name == "GetInt":
                ext_get = i
            elif m.name == "SetInt":
                ext_set = i
            elif m.name == "Save":
                ext_save = i
    assert ext_get >= 0 and ext_set >= 0 and ext_save >= 0, (ext_get, ext_set, ext_save)
    decl_idx = b.extern_types.index(LOBBY_TYPE)
    print("extern_types LobbyLogic idx", decl_idx, "GetInt", ext_get, "SetInt", ext_set, "Save", ext_save, "methods", len(b.methods))

    for s in ("koi_hook_seen", "koi_hook_v"):
        b.intern_strings.append(s)
    s_seen = len(b.intern_strings) - 2
    s_val = len(b.intern_strings) - 1

    ins: list[tuple[int, int]] = []
    labels: dict[str, int] = {}
    fixups: list[tuple[int, str]] = []

    def emit(name: str, arg: int = 0) -> int:
        ins.append((op(name), arg))
        return len(ins) - 1

    emit("StackSpace", 4)
    emit("Ldstr", s_seen)
    emit("Ldc_I4", 0)
    emit("CallExtern", (2 << 16) | ext_get)
    br = emit("Brtrue", 0)
    fixups.append((br, "ret"))
    emit("Ldstr", s_seen)
    emit("Ldc_I4", 1)
    emit("CallExtern", (2 << 16) | ext_set)
    emit("Pop", 0)
    emit("Ldstr", s_val)
    emit("Ldc_I4", value)
    emit("CallExtern", (2 << 16) | ext_set)
    emit("Pop", 0)
    emit("CallExtern", ext_save)
    emit("Pop", 0)
    labels["ret"] = len(ins)
    emit("Ret", 0)
    for idx, lbl in fixups:
        target = labels[lbl]
        ins[idx] = (ins[idx][0], target - (idx + 1))
    print("\n".join(f"  {i:04d}: {ifix_asm.OPCODES[c]:16s} {o}" for i, (c, o) in enumerate(ins)))

    mid = len(b.methods)
    b.methods.append(ic.MethodDef(ins, []))
    sig = ic.ExternMethodSig(False, decl_idx, method_name, [], [])
    b.fix_infos.append(ic.FixInfo(sig, mid))
    print("new vm method_id", mid, "for", method_name, "fix_infos now", len(b.fix_infos))

    plain = ifix_writer.serialize(b)
    # reparse de chac chan
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos) and len(b2.methods) == len(b.methods)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("plain", len(plain), "wrapped", len(blob), "->", out)
    return out


def main() -> int:
    name = sys.argv[1] if len(sys.argv) > 1 else "UpdateLobbyIdleFrameRate"
    val = int(sys.argv[2]) if len(sys.argv) > 2 else 424242
    tag = sys.argv[3] if len(sys.argv) > 3 else "hook1"
    build(name, val, tag)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
