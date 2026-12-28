#!/usr/bin/env python3
"""Menu test 3: chan doan input IMGUI + doc touch qua UnityEngine.Input.

- Ghi mask cac EventType ma OnGUI nhan duoc vao pref koi_evt_mask.
- Khi co touch: ghi koi_tph (phase), koi_tx, koi_ty (toa do touch) va Save khi phase==Began(0).
- Van ve menu tieng Viet (Box + Button) de kiem tra hien thi.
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
EVENT = "UnityEngine.Event, UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
INPUT = "UnityEngine.Input, UnityEngine.InputLegacyModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
TOUCH = "UnityEngine.Touch, UnityEngine.InputLegacyModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
VEC2 = "UnityEngine.Vector2, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
STRING = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
SINGLE = "System.Single, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
INT32 = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
OBJ = "UnityEngine.Object, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GO = "UnityEngine.GameObject, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
LOG = "com.tencent.pandora.LogConsole, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "menu3"
    b = ic.parse(PLAIN.read_bytes())

    t_str = kh.ensure_type(b, STRING)
    t_single = kh.ensure_type(b, SINGLE)
    t_int = kh.ensure_type(b, INT32)
    t_obj = kh.ensure_type(b, OBJ)
    t_go = kh.ensure_type(b, GO)
    t_log = kh.ensure_type(b, LOG)
    t_rect = kh.ensure_type(b, RECT)
    t_gui = kh.ensure_type(b, GUI)
    t_screen = kh.ensure_type(b, SCREEN)
    t_event = kh.ensure_type(b, EVENT)
    t_input = kh.ensure_type(b, INPUT)
    t_touch = kh.ensure_type(b, TOUCH)
    t_vec2 = kh.ensure_type(b, VEC2)

    m_go_ctor = add_em(b, t_go, ".ctor", [t_str])
    m_dontdestroy = add_em(b, t_obj, "DontDestroyOnLoad", [t_obj])
    m_addcomp = add_em(b, t_go, "AddComponent", [], gen_args=[t_log])
    m_rect_ctor = add_em(b, t_rect, ".ctor", [t_single, t_single, t_single, t_single])
    m_box = add_em(b, t_gui, "Box", [t_rect, t_str])
    m_label = add_em(b, t_gui, "Label", [t_rect, t_str])
    m_button = add_em(b, t_gui, "Button", [t_rect, t_str])
    m_scr_w = add_em(b, t_screen, "get_width", [])
    m_evt_current = add_em(b, t_event, "get_current", [])
    m_evt_type = add_em(b, t_event, "get_type", [])
    m_touch_count = add_em(b, t_input, "get_touchCount", [])
    m_get_touch = add_em(b, t_input, "GetTouch", [t_int])
    m_touch_pos = add_em(b, t_touch, "get_position", [])
    m_touch_phase = add_em(b, t_touch, "get_phase", [])

    # append fields Vector2.x / Vector2.y
    f_x = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_vec2, "x"))
    f_y = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_vec2, "y"))
    print("fields x/y:", f_x, f_y, "externs:", m_go_ctor, m_dontdestroy, m_addcomp, m_rect_ctor,
          m_box, m_label, m_button, m_scr_w, m_evt_current, m_evt_type, m_touch_count, m_get_touch,
          m_touch_pos, m_touch_phase)

    ex = kh.playerprefs_exts(b)
    get, set_, save = ex["GetInt"], ex["SetInt"], ex["Save"]

    # ---------- 1) tao overlay ----------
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
    a.call(save, 0)
    a.emit("Pop")
    a.label("end")
    a.emit("Ret", 0)
    mid_create = a.add_method()
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # ---------- 2) OnGUI ----------
    s_evtmask = kh.ensure_string(b, "koi_evt_mask")
    s_espkey = kh.ensure_string(b, "koi_esp")
    s_tph = kh.ensure_string(b, "koi_tph")
    s_tx = kh.ensure_string(b, "koi_tx")
    s_ty = kh.ensure_string(b, "koi_ty")

    # locals: 0 esp(int) 1 x(float) 2 label(str) 3 mask(int) 4 bit(int) 5 touchCount(int)
    #         6 touch(Touch) 7 pos(Vector2) 8 tx(int) 9 ty(int) 10 phase(int) 11 evtType(int)
    g = Asm(b, locals_count=12, max_stack=12)

    # --- event mask ---
    g.call(m_evt_current, 0)
    g.call(m_evt_type, 1)
    g.stloc(11)
    g.ldc_i4(1)
    g.ldloc(11)
    g.emit("Shl")
    g.stloc(4)
    g.ldstr("koi_evt_mask")
    g.ldc_i4(0)
    g.call(get, 2)
    g.stloc(3)
    g.ldloc(3)
    g.ldloc(4)
    g.emit("And")
    g.branch("Brtrue", "evt_seen")
    g.ldstr("koi_evt_mask")
    g.ldloc(3)
    g.ldloc(4)
    g.emit("Or")
    g.call(set_, 2)
    g.emit("Pop")
    g.call(save, 0)
    g.emit("Pop")
    g.label("evt_seen")

    # --- touch probe ---
    g.call(m_touch_count, 0)
    g.stloc(5)
    g.ldloc(5)
    g.branch("Brfalse", "touch_done")
    g.ldc_i4(0)
    g.call(m_get_touch, 1)
    g.stloc(6)
    g.ldloc(6)
    g.call(m_touch_pos, 1)
    g.stloc(7)
    g.ldloc(6)
    g.call(m_touch_phase, 1)
    g.stloc(10)
    g.ldloc(7)
    g.emit("Ldfld", f_x)
    g.emit("Conv_I4")
    g.stloc(8)
    g.ldloc(7)
    g.emit("Ldfld", f_y)
    g.emit("Conv_I4")
    g.stloc(9)
    # update memory (no Save)
    g.ldstr("koi_tph")
    g.ldloc(10)
    g.call(set_, 2)
    g.emit("Pop")
    g.ldstr("koi_tx")
    g.ldloc(8)
    g.call(set_, 2)
    g.emit("Pop")
    g.ldstr("koi_ty")
    g.ldloc(9)
    g.call(set_, 2)
    g.emit("Pop")
    g.ldloc(10)
    g.branch("Brtrue", "touch_done")
    g.call(save, 0)
    g.emit("Pop")
    g.label("touch_done")

    # --- draw menu ---
    g.ldstr("koi_esp")
    g.ldc_i4(0)
    g.call(get, 2)
    g.stloc(0)
    g.call(m_scr_w, 0)
    g.ldc_i4(400)
    g.emit("Sub")
    g.emit("Conv_R4")
    g.stloc(1)
    g.rect(m_rect_ctor, ("ldloc", 1), 100, 360, 44)
    g.ldstr("KOI CHEAT - BẢNG ĐIỀU KHIỂN")
    g.call(m_box, 2)
    g.ldloc(0)
    g.branch("Brfalse", "esp_off")
    g.ldstr("ESP: BẬT  (chạm để tắt)")
    g.branch("Br", "label_done")
    g.label("esp_off")
    g.ldstr("ESP: TẮT  (chạm để bật)")
    g.label("label_done")
    g.stloc(2)
    g.rect(m_rect_ctor, ("ldloc", 1), 152, 360, 48)
    g.ldloc(2)
    g.call(m_button, 2)
    g.emit("Pop")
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
