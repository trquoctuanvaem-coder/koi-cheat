#!/usr/bin/env python3
"""ESP test 1: menu tieng Viet + ESP dich qua ActorManager/Camera.WorldToScreenPoint.

- OnGUI:
    * menu: title Box, status Label, nut toggle (click MouseDown tren rect 40..420 x 136..184).
    * moi Repaint: neu koi_esp == 1 thi:
        - KyriosFramework.get_actorManager() (static) -> GetAllHeros() -> IEnumerable -> IEnumerator
        - moi phan tu: get_handle() -> ActorLinker; IsHostCamp() == 0 -> dich
        - get_position() -> Camera.main.WorldToScreenPoint(pos) -> sp
        - neu sp.z > 0: ve Box + Label "Địch" tai (sp.x, Screen.height - sp.y)
- Lan dau chay (chua co koi_esp_ver) se bat koi_esp = 1 de test ngay.
- Debug (ghi 1 lan): koi_esp_dbg, koi_e_cnt, koi_e0_cfg, koi_e0_sx/sy/z float.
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
VEC2 = "UnityEngine.Vector2, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
VEC3 = "UnityEngine.Vector3, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
CAM = "UnityEngine.Camera, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
STRING = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
SINGLE = "System.Single, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
OBJ = "UnityEngine.Object, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GO = "UnityEngine.GameObject, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
LOG = "com.tencent.pandora.LogConsole, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
KF = f"Kyrios.KyriosFramework, {P}"
AM = f"Kyrios.Actor.ActorManager, {P}"
AL = f"Kyrios.Actor.ActorLinker, {P}"
IENUM = "System.Collections.IEnumerable, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
IENUMERATOR = "System.Collections.IEnumerator, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
TIME = "UnityEngine.Time, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
INT32 = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "esp2"
    b = ic.parse(PLAIN.read_bytes())

    t_str = kh.ensure_type(b, STRING)
    t_single = kh.ensure_type(b, SINGLE)
    t_obj = kh.ensure_type(b, OBJ)
    t_go = kh.ensure_type(b, GO)
    t_log = kh.ensure_type(b, LOG)
    t_rect = kh.ensure_type(b, RECT)
    t_gui = kh.ensure_type(b, GUI)
    t_screen = kh.ensure_type(b, SCREEN)
    t_event = kh.ensure_type(b, EVENT)
    t_vec2 = kh.ensure_type(b, VEC2)
    t_vec3 = kh.ensure_type(b, VEC3)
    t_cam = kh.ensure_type(b, CAM)
    t_kf = kh.ensure_type(b, KF)
    t_am = kh.ensure_type(b, AM)
    t_al = kh.ensure_type(b, AL)
    t_ienum = kh.ensure_type(b, IENUM)
    t_ienumerator = kh.ensure_type(b, IENUMERATOR)
    t_time = kh.ensure_type(b, TIME)
    t_int = kh.ensure_type(b, INT32)

    i_pp = None
    for i, s in enumerate(b.extern_types):
        if s.startswith("UnityEngine.PlayerPrefs,"):
            i_pp = i
            break
    assert i_pp is not None

    m_go_ctor = add_em(b, t_go, ".ctor", [t_str])
    m_dontdestroy = add_em(b, t_obj, "DontDestroyOnLoad", [t_obj])
    m_addcomp = add_em(b, t_go, "AddComponent", [], gen_args=[t_log])
    m_rect_ctor = add_em(b, t_rect, ".ctor", [t_single, t_single, t_single, t_single])
    m_box = add_em(b, t_gui, "Box", [t_rect, t_str])
    m_label = add_em(b, t_gui, "Label", [t_rect, t_str])
    m_button = add_em(b, t_gui, "Button", [t_rect, t_str])
    m_scr_w = add_em(b, t_screen, "get_width", [])
    m_scr_h = add_em(b, t_screen, "get_height", [])
    m_evt_current = add_em(b, t_event, "get_current", [])
    m_evt_type = add_em(b, t_event, "get_type", [])
    m_evt_mousepos = add_em(b, t_event, "get_mousePosition", [])
    m_pp_setfloat = add_em(b, i_pp, "SetFloat", [t_str, t_single])
    m_kf_am = add_em(b, t_kf, "get_actorManager", [])  # static
    m_am_heros = add_em(b, t_am, "GetAllHeros", [])
    m_ienum_getenum = add_em(b, t_ienum, "GetEnumerator", [])
    m_ienum_move = add_em(b, t_ienumerator, "MoveNext", [])
    m_ienum_cur = add_em(b, t_ienumerator, "get_Current", [])
    m_al_cfg = add_em(b, t_al, "get_ConfigId", [])
    m_al_pos = add_em(b, t_al, "get_position", [])
    m_al_ishost = add_em(b, t_al, "IsHostCamp", [])
    m_cam_main = add_em(b, t_cam, "get_main", [])  # static
    m_w2s = add_em(b, t_cam, "WorldToScreenPoint", [t_vec3])
    m_time = add_em(b, t_time, "get_time", [])  # static float
    m_i2s = add_em(b, t_int, "ToString", [])  # instance int -> string
    m_concat = add_em(b, t_str, "Concat", [t_str, t_str])  # static string concat
    handle_ext = next(i for i, m in enumerate(b.extern_methods)
                      if m.decl_type == 217 and m.name == "get_handle")
    print("extern idx:", m_go_ctor, m_dontdestroy, m_addcomp, m_rect_ctor, m_box, m_label, m_button,
          m_scr_w, m_scr_h, m_evt_current, m_evt_type, m_evt_mousepos, m_pp_setfloat,
          m_kf_am, m_am_heros, m_ienum_getenum, m_ienum_move, m_ienum_cur,
          m_al_cfg, m_al_pos, m_al_ishost, m_cam_main, m_w2s, m_time, m_i2s, m_concat,
          "handle", handle_ext)

    # appended fields
    f_v2x = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_vec2, "x"))
    f_v2y = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_vec2, "y"))
    f_v3x = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_vec3, "x"))
    f_v3y = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_vec3, "y"))
    f_v3z = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_vec3, "z"))
    print("fields idx:", f_v2x, f_v2y, f_v3x, f_v3y, f_v3z)

    ex = kh.playerprefs_exts(b)
    get, set_, save = ex["GetInt"], ex["SetInt"], ex["Save"]

    # ---------- 1) tao overlay (LobbyLogic.LateUpdate) ----------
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
    # lan dau: bat ESP san de test
    a.ldstr("koi_esp_ver")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "ver_done")
    a.ldstr("koi_esp")
    a.ldc_i4(1)
    a.call(set_, 2)
    a.ldstr("koi_esp_ver")
    a.ldc_i4(1)
    a.call(set_, 2)
    a.label("ver_done")
    a.call(save, 0)
    a.label("end")
    a.emit("Ret", 0)
    mid_create = a.add_method()
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # ---------- 2) OnGUI ----------
    # locals
    (L_evt, L_etype, L_mpos, L_mx, L_my, L_esp, L_lbl,
     L_am, L_list, L_enum, L_count, L_actor, L_vec3, L_cam, L_sp,
     L_sw, L_sh, L_z, L_sx, L_sy, L_dbg, L_draw, L_t, L_lblname) = range(24)
    g = Asm(b, locals_count=26, max_stack=16)

    # --- event info ---
    g.call(m_evt_current, 0)
    g.stloc(L_evt)
    g.ldloc(L_evt)
    g.call(m_evt_type, 1)
    g.stloc(L_etype)
    g.ldloc(L_evt)
    g.call(m_evt_mousepos, 1)
    g.stloc(L_mpos)
    g.ldloc(L_mpos)
    g.emit("Ldfld", f_v2x)
    g.emit("Conv_I4")
    g.stloc(L_mx)
    g.ldloc(L_mpos)
    g.emit("Ldfld", f_v2y)
    g.emit("Conv_I4")
    g.stloc(L_my)

    # --- esp state ---
    g.ldstr("koi_esp")
    g.ldc_i4(0)
    g.call(get, 2)
    g.stloc(L_esp)

    # --- manual click on MouseDown (etype == 0) ---
    g.ldloc(L_etype)
    g.branch("Brtrue", "no_click")
    # log mouse down coords
    g.ldstr("koi_md")
    g.ldc_i4(1)
    g.call(set_, 2)
    g.ldstr("koi_mx")
    g.ldloc(L_mx)
    g.call(set_, 2)
    g.ldstr("koi_my")
    g.ldloc(L_my)
    g.call(set_, 2)
    g.call(save, 0)
    # rect 430..850 x 62..106 (nut menu tren giua)
    g.ldloc(L_mx)
    g.ldc_i4(430)
    g.emit("Clt")
    g.branch("Brtrue", "no_click")
    g.ldloc(L_mx)
    g.ldc_i4(850)
    g.emit("Cgt")
    g.branch("Brtrue", "no_click")
    g.ldloc(L_my)
    g.ldc_i4(62)
    g.emit("Clt")
    g.branch("Brtrue", "no_click")
    g.ldloc(L_my)
    g.ldc_i4(106)
    g.emit("Cgt")
    g.branch("Brtrue", "no_click")
    # toggle
    g.ldloc(L_esp)
    g.branch("Brfalse", "set_on")
    g.ldstr("koi_esp")
    g.ldc_i4(0)
    g.call(set_, 2)
    g.ldc_i4(0)
    g.stloc(L_esp)
    g.branch("Br", "after_toggle")
    g.label("set_on")
    g.ldstr("koi_esp")
    g.ldc_i4(1)
    g.call(set_, 2)
    g.ldc_i4(1)
    g.stloc(L_esp)
    g.label("after_toggle")
    g.ldstr("koi_clicked")
    g.ldc_i4(1)
    g.call(set_, 2)
    g.call(save, 0)
    g.label("no_click")

    # --- ESP on Repaint (etype == 7) and koi_esp == 1 ---
    g.ldloc(L_etype)
    g.ldc_i4(7)
    g.emit("Ceq")
    g.branch("Brfalse", "esp_done")
    g.ldloc(L_esp)
    g.branch("Brfalse", "esp_done")
    # cam = Camera.main
    g.call(m_cam_main, 0)
    g.stloc(L_cam)
    g.ldloc(L_cam)
    g.branch("Brfalse", "esp_done")
    # am = KyriosFramework.get_actorManager()
    g.call(m_kf_am, 0)
    g.stloc(L_am)
    g.ldloc(L_am)
    g.branch("Brfalse", "esp_done")
    # list = am.GetAllHeros()
    g.ldloc(L_am)
    g.call(m_am_heros, 1)
    g.stloc(L_list)
    g.ldloc(L_list)
    g.branch("Brfalse", "esp_done")
    # en = list.GetEnumerator()
    g.ldloc(L_list)
    g.call(m_ienum_getenum, 1)
    g.stloc(L_enum)
    g.ldloc(L_enum)
    g.branch("Brfalse", "esp_done")
    # sw, sh
    g.call(m_scr_w, 0)
    g.stloc(L_sw)
    g.call(m_scr_h, 0)
    g.stloc(L_sh)
    g.ldc_i4(0)
    g.stloc(L_count)
    g.ldc_i4(0)
    g.stloc(L_draw)
    g.label("loop")
    g.ldloc(L_count)
    g.ldc_i4(32)
    g.emit("Cgt")
    g.branch("Brtrue", "loop_end")
    g.ldloc(L_enum)
    g.call(m_ienum_move, 1)
    g.branch("Brfalse", "loop_end")
    g.ldloc(L_count)
    g.ldc_i4(1)
    g.emit("Add")
    g.stloc(L_count)
    # cur = en.get_Current()
    g.ldloc(L_enum)
    g.call(m_ienum_cur, 1)
    g.stloc(L_actor)
    g.ldloc(L_actor)
    g.branch("Brfalse", "loop")
    # al = cur.get_handle()
    g.ldloc(L_actor)
    g.call(handle_ext, 1)
    g.stloc(L_actor)
    g.ldloc(L_actor)
    g.branch("Brfalse", "loop")
    # if IsHostCamp() != 0 -> next
    g.ldloc(L_actor)
    g.call(m_al_ishost, 1)
    g.branch("Brtrue", "loop")
    # pos = al.get_position()
    g.ldloc(L_actor)
    g.call(m_al_pos, 1)
    g.stloc(L_vec3)
    # sp = cam.WorldToScreenPoint(pos)
    g.ldloc(L_cam)
    g.ldloc(L_vec3)
    g.call(m_w2s, 2)
    g.stloc(L_sp)
    # z = sp.z; if z <= 0 skip
    g.ldloc(L_sp)
    g.emit("Ldfld", f_v3z)
    g.stloc(L_z)
    g.ldloc(L_z)
    g.ldc_r4(0.0)
    g.emit("Cgt")
    g.branch("Brtrue", "z_ok")
    g.branch("Br", "loop")
    g.label("z_ok")
    # sx = sp.x; sy = sh - sp.y
    g.ldloc(L_sp)
    g.emit("Ldfld", f_v3x)
    g.stloc(L_sx)
    g.ldloc(L_sh)
    g.emit("Conv_R4")
    g.ldloc(L_sp)
    g.emit("Ldfld", f_v3y)
    g.emit("Sub")
    g.stloc(L_sy)
    # debug dinh ky moi giay cho hero dich dau tien
    g.ldloc(L_draw)
    g.branch("Brtrue", "skip_dbg")
    g.call(m_time, 0)
    g.emit("Conv_I4")
    g.stloc(L_t)
    g.ldstr("koi_dbg_t")
    g.ldc_i4(-1)
    g.call(get, 2)
    g.ldloc(L_t)
    g.emit("Ceq")
    g.branch("Brtrue", "skip_dbg")
    g.ldstr("koi_dbg_t")
    g.ldloc(L_t)
    g.call(set_, 2)
    g.ldstr("koi_e_cnt")
    g.ldloc(L_count)
    g.call(set_, 2)
    g.ldstr("koi_e0_cfg")
    g.ldloc(L_actor)
    g.call(m_al_cfg, 1)
    g.call(set_, 2)
    g.ldstr("koi_e0_sx")
    g.ldloc(L_sx)
    g.call(m_pp_setfloat, 2)
    g.ldstr("koi_e0_sy")
    g.ldloc(L_sy)
    g.call(m_pp_setfloat, 2)
    g.ldstr("koi_e0_z")
    g.ldloc(L_z)
    g.call(m_pp_setfloat, 2)
    g.call(save, 0)
    g.label("skip_dbg")
    # clamp sx: [40, sw-40]
    g.ldloc(L_sx)
    g.ldc_r4(40.0)
    g.emit("Clt")
    g.branch("Brfalse", "x_min_ok")
    g.ldc_r4(40.0)
    g.stloc(L_sx)
    g.branch("Br", "x_clamped")
    g.label("x_min_ok")
    g.ldloc(L_sx)
    g.ldloc(L_sw)
    g.emit("Conv_R4")
    g.ldc_r4(40.0)
    g.emit("Sub")
    g.emit("Cgt")
    g.branch("Brfalse", "x_clamped")
    g.ldloc(L_sw)
    g.emit("Conv_R4")
    g.ldc_r4(40.0)
    g.emit("Sub")
    g.stloc(L_sx)
    g.label("x_clamped")
    # clamp sy: [150, sh-20]
    g.ldloc(L_sy)
    g.ldc_r4(150.0)
    g.emit("Clt")
    g.branch("Brfalse", "y_min_ok")
    g.ldc_r4(150.0)
    g.stloc(L_sy)
    g.branch("Br", "y_clamped")
    g.label("y_min_ok")
    g.ldloc(L_sy)
    g.ldloc(L_sh)
    g.emit("Conv_R4")
    g.ldc_r4(20.0)
    g.emit("Sub")
    g.emit("Cgt")
    g.branch("Brfalse", "y_clamped")
    g.ldloc(L_sh)
    g.emit("Conv_R4")
    g.ldc_r4(20.0)
    g.emit("Sub")
    g.stloc(L_sy)
    g.label("y_clamped")
    # ve box: Rect(sx-30, sy-120, 60, 120)
    g.ldloc(L_sx)
    g.ldc_r4(30.0)
    g.emit("Sub")
    g.ldloc(L_sy)
    g.ldc_r4(120.0)
    g.emit("Sub")
    g.ldc_r4(60.0)
    g.ldc_r4(120.0)
    g.newobj(m_rect_ctor, 4)
    g.ldstr("")
    g.call(m_box, 2)
    # label "Địch #cfg"
    g.ldstr("Địch #")
    g.ldloc(L_actor)
    g.call(m_al_cfg, 1)
    g.call(m_i2s, 1)
    g.call(m_concat, 2)
    g.stloc(L_lblname)
    g.ldloc(L_sx)
    g.ldc_r4(30.0)
    g.emit("Sub")
    g.ldloc(L_sy)
    g.ldc_r4(146.0)
    g.emit("Sub")
    g.ldc_r4(140.0)
    g.ldc_r4(26.0)
    g.newobj(m_rect_ctor, 4)
    g.ldloc(L_lblname)
    g.call(m_label, 2)
    # draw++
    g.ldloc(L_draw)
    g.ldc_i4(1)
    g.emit("Add")
    g.stloc(L_draw)
    g.branch("Br", "loop")
    g.label("loop_end")
    g.label("esp_done")

    # --- draw menu (tren giua, tranh vung tap chon tuong) ---
    g.rect(m_rect_ctor, 430, 24, 420, 36)
    g.ldstr("KOI CHEAT - BẢNG ĐIỀU KHIỂN")
    g.call(m_box, 2)
    g.ldloc(L_esp)
    g.branch("Brfalse", "lbl_off")
    g.ldstr("ESP: BẬT (chạm để tắt)")
    g.branch("Br", "lbl_set")
    g.label("lbl_off")
    g.ldstr("ESP: TẮT (chạm để bật)")
    g.label("lbl_set")
    g.stloc(L_lbl)
    g.rect(m_rect_ctor, 430, 62, 420, 44)
    g.ldloc(L_lbl)
    g.call(m_button, 2)
    g.emit("Pop")
    g.emit("Ret", 0)
    mid_ongui = g.add_method()
    kh.add_fix(b, LOG, "OnGUI", [], mid_ongui)

    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    assert len(b2.extern_methods) == len(b.extern_methods)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods), "plain", len(plain),
          "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
