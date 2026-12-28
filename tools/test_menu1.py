#!/usr/bin/env python3
"""Test tao GameObject + AddComponent(LogConsole) + patch LogConsole.OnGUI lam overlay callback.

- Them extern methods moi (GameObject ctor, DontDestroyOnLoad, AddComponent<T>, Rect/GUI).
- Hook LobbyLogic.LateUpdate: tao "KoiOverlay" + DontDestroyOnLoad + AddComponent<LogConsole>.
- Hook LogConsole.OnGUI: ghi PlayerPrefs <tag>_ongui=1 neu OnGUI duoc Unity goi.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
import ifix_codec as ic  # noqa: E402
import ifix_writer  # noqa: E402
import koi_hooklib as kh  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
RECT = "UnityEngine.Rect, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GUI = "UnityEngine.GUI, UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
STRING = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
SINGLE = "System.Single, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
BOOL = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
OBJ = "UnityEngine.Object, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GO = "UnityEngine.GameObject, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
LOG = "com.tencent.pandora.LogConsole, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"


def add_extern_method(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
                      gen_args: list[int] | None = None) -> int:
    if gen_args:
        sig = ic.ExternMethodSig(True, decl_idx, name, list(gen_args), list(params))
    else:
        sig = ic.ExternMethodSig(False, decl_idx, name, [], list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "menu1b"
    b = ic.parse(PLAIN.read_bytes())

    # ---- new extern types ----
    t_str = kh.ensure_type(b, STRING)
    t_bool = kh.ensure_type(b, BOOL)
    t_single = kh.ensure_type(b, SINGLE)
    t_obj = kh.ensure_type(b, OBJ)
    t_go = kh.ensure_type(b, GO)
    t_log = kh.ensure_type(b, LOG)
    t_rect = kh.ensure_type(b, RECT)
    t_gui = kh.ensure_type(b, GUI)

    # ---- new extern methods (all verified present in IL2CPP metadata) ----
    m_go_ctor = add_extern_method(b, t_go, ".ctor", [t_str])
    m_dontdestroy = add_extern_method(b, t_obj, "DontDestroyOnLoad", [t_obj])
    m_addcomp = add_extern_method(b, t_go, "AddComponent", [], gen_args=[t_log])
    # drawing methods (unused in this test, verify they resolve at load)
    m_rect_ctor = add_extern_method(b, t_rect, ".ctor", [t_single, t_single, t_single, t_single])
    m_box = add_extern_method(b, t_gui, "Box", [t_rect, t_str])
    m_label = add_extern_method(b, t_gui, "Label", [t_rect, t_str])
    m_button = add_extern_method(b, t_gui, "Button", [t_rect, t_str])
    print("ext idx: go_ctor", m_go_ctor, "dontdestroy", m_dontdestroy, "addcomp", m_addcomp,
          "rect_ctor", m_rect_ctor, "box", m_box, "label", m_label, "button", m_button)

    ex = kh.playerprefs_exts(b)
    ext_get, ext_set, ext_save = ex["GetInt"], ex["SetInt"], ex["Save"]
    key_created = f"{tag}_created"
    s_created = kh.ensure_string(b, key_created)
    s_name = kh.ensure_string(b, "KoiOverlay")

    ins: list[tuple[int, int]] = []
    fixups: list[int] = []

    def emit(name: str, arg: int = 0) -> int:
        ins.append((kh.op(name), arg))
        return len(ins) - 1

    # wrapper for LobbyLogic.LateUpdate (instance, 0 args, void)
    emit("StackSpace", (1 << 16) | 4)
    emit("Ldstr", s_created)
    emit("Ldc_I4", 0)
    emit("CallExtern", (2 << 16) | ext_get)
    br = emit("Brtrue", 0)
    fixups.append(br)
    # new GameObject("KoiOverlay")
    emit("Ldstr", s_name)
    emit("Newobj", (1 << 16) | m_go_ctor)
    emit("Stloc", 0)
    # DontDestroyOnLoad(go)
    emit("Ldloc", 0)
    emit("CallExtern", (1 << 16) | m_dontdestroy)
    # go.AddComponent<LogConsole>()
    emit("Ldloc", 0)
    emit("CallExtern", (1 << 16) | m_addcomp)
    emit("Pop")
    # SetInt(created,1), Save()
    emit("Ldstr", s_created)
    emit("Ldc_I4", 1)
    emit("CallExtern", (2 << 16) | ext_set)
    emit("Pop")
    emit("CallExtern", ext_save)
    emit("Pop")
    ret_idx = len(ins)
    emit("Ret", 0)
    for idx in fixups:
        ins[idx] = (ins[idx][0], ret_idx - (idx + 1))
    mid_create = len(b.methods)
    b.methods.append(ic.MethodDef(ins, []))
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # LogConsole.OnGUI -> probe
    kh.add_probe(b, LOG, "OnGUI", f"{tag}_ongui", 1, param_types=[])

    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    assert len(b2.extern_methods) == len(b.extern_methods)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods), "plain", len(plain), "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
