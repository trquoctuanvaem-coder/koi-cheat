#!/usr/bin/env python3
"""Menu test 2: ve menu tieng Viet bang UnityEngine.GUI trong OnGUI da patch.

- Game object + AddComponent<LogConsole> tao tu LobbyLogic.LateUpdate (1 lan).
- LogConsole.OnGUI duoc thay bang VM method ve:
    * Box tieu de "KOI CHEAT"
    * Button "ESP: BAT / TAT" -> doi PlayerPrefs koi_esp 0/1 va Save.
- Ghi them koi_scr_w / koi_scr_h de kiem tra Screen.width/height extern.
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
from koi_vm import Asm  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
RECT = "UnityEngine.Rect, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GUI = "UnityEngine.GUI, UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
SCREEN = "UnityEngine.Screen, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
STRING = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
SINGLE = "System.Single, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
OBJ = "UnityEngine.Object, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GO = "UnityEngine.GameObject, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
LOG = "com.tencent.pandora.LogConsole, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "menu2"
    b = ic.parse(PLAIN.read_bytes())

    t_str = kh.ensure_type(b, STRING)
    t_single = kh.ensure_type(b, SINGLE)
    t_obj = kh.ensure_type(b, OBJ)
    t_go = kh.ensure_type(b, GO)
    t_log = kh.ensure_type(b, LOG)
    t_rect = kh.ensure_type(b, RECT)
    t_gui = kh.ensure_type(b, GUI)
    t_screen = kh.ensure_type(b, SCREEN)

    m_go_ctor = add_em(b, t_go, ".ctor", [t_str])
    m_dontdestroy = add_em(b, t_obj, "DontDestroyOnLoad", [t_obj])
    m_addcomp = add_em(b, t_go, "AddComponent", [], gen_args=[t_log])
    m_rect_ctor = add_em(b, t_rect, ".ctor", [t_single, t_single, t_single, t_single])
    m_box = add_em(b, t_gui, "Box", [t_rect, t_str])
    m_label = add_em(b, t_gui, "Label", [t_rect, t_str])
    m_button = add_em(b, t_gui, "Button", [t_rect, t_str])
    m_scr_w = add_em(b, t_screen, "get_width", [])
    m_scr_h = add_em(b, t_screen, "get_height", [])
    print("externs:", m_go_ctor, m_dontdestroy, m_addcomp, m_rect_ctor, m_box, m_label, m_button, m_scr_w, m_scr_h)

    ex = kh.playerprefs_exts(b)
    get, set_, save = ex["GetInt"], ex["SetInt"], ex["Save"]

    # ---------- 1) tao overlay (LobbyLogic.LateUpdate, 1 lan) ----------
    s_created = kh.ensure_string(b, f"{tag}_created")
    s_name = kh.ensure_string(b, "KoiOverlay")
    s_scrw = kh.ensure_string(b, f"{tag}_scr_w")
    s_scrh = kh.ensure_string(b, f"{tag}_scr_h")
    a = Asm(b, locals_count=1, max_stack=6)
    a.ldstr(f"{tag}_created")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "end")
    a.ldstr("KoiOverlay")
    a.newobj(m_go_ctor, 1)
    a.stloc(0)
    a.ldloc(0)
    a.call(m_dontdestroy, 1)
    a.ldloc(0)
    a.call(m_addcomp, 1)
    a.emit("Pop")
    a.ldstr(f"{tag}_created")
    a.ldc_i4(1)
    a.call(set_, 2)
    a.emit("Pop")
    a.ldstr(f"{tag}_scr_w")
    a.call(m_scr_w, 0)
    a.call(set_, 2)
    a.emit("Pop")
    a.ldstr(f"{tag}_scr_h")
    a.call(m_scr_h, 0)
    a.call(set_, 2)
    a.emit("Pop")
    a.call(save, 0)
    a.emit("Pop")
    a.label("end")
    a.emit("Ret", 0)
    mid_create = a.add_method()
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # ---------- 2) OnGUI menu ----------
    s_espkey = kh.ensure_string(b, "koi_esp")
    s_title = kh.ensure_string(b, "KOI CHEAT - BẢNG ĐIỀU KHIỂN")
    s_esp_on = kh.ensure_string(b, "ESP: BẬT  (chạm để tắt)")
    s_esp_off = kh.ensure_string(b, "ESP: TẮT  (chạm để bật)")
    g = Asm(b, locals_count=3, max_stack=10)
    # local0 = esp state
    g.ldstr("koi_esp")
    g.ldc_i4(0)
    g.call(get, 2)
    g.stloc(0)
    # local1 = x float = Screen.width - 400
    g.call(m_scr_w, 0)
    g.ldc_i4(400)
    g.emit("Sub")
    g.emit("Conv_R4")
    g.stloc(1)
    # title box
    g.rect(m_rect_ctor, ("ldloc", 1), 100, 360, 44)
    g.ldstr("KOI CHEAT - BẢNG ĐIỀU KHIỂN")
    g.call(m_box, 2)
    # label string -> local2
    g.ldloc(0)
    g.branch("Brfalse", "esp_off")
    g.ldstr("ESP: BẬT  (chạm để tắt)")
    g.branch("Br", "label_done")
    g.label("esp_off")
    g.ldstr("ESP: TẮT  (chạm để bật)")
    g.label("label_done")
    g.stloc(2)
    # toggle button
    g.rect(m_rect_ctor, ("ldloc", 1), 152, 360, 48)
    g.ldloc(2)
    g.call(m_button, 2)
    g.branch("Brfalse", "after_click")
    # clicked -> flip
    g.ldloc(0)
    g.branch("Brfalse", "set_on")
    g.ldstr("koi_esp")
    g.ldc_i4(0)
    g.call(set_, 2)
    g.emit("Pop")
    g.call(save, 0)
    g.emit("Pop")
    g.branch("Br", "after_click")
    g.label("set_on")
    g.ldstr("koi_esp")
    g.ldc_i4(1)
    g.call(set_, 2)
    g.emit("Pop")
    g.call(save, 0)
    g.emit("Pop")
    g.label("after_click")
    g.emit("Ret", 0)
    mid_ongui = g.add_method()
    kh.add_fix(b, LOG, "OnGUI", [], mid_ongui)

    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods), "plain", len(plain), "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
