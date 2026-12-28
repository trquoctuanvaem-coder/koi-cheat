#!/usr/bin/env python3
"""ESP v3: giao dien dep (Texture2D + GUI.DrawTexture + GUIStyle), menu 3 tab.

- Menu: panel header cyan, 3 tab (TƯỚNG / QUÁI / CÀI ĐẶT), cac dong toggle co badge BAT/TAT.
- ESP tuong dich: khung 4 canh do + 4 goc L, nen mo, thanh HP, huy hieu giua, ten + khoang cach.
- ESP quai: khung vang + ten + khoang cach (GetAllMonsters).
- Tam ngam (crosshair) giua man hinh.
- Tat ca tuy chon luu PlayerPrefs (koi_esp, koi_tab, koi_o_box, koi_o_name, koi_o_cross, koi_o_mon, koi_o_pos).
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
from koi_ui import Draw  # noqa: E402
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
COLOR = "UnityEngine.Color, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
TEX2D = "UnityEngine.Texture2D, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
TEX = "UnityEngine.Texture, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GUISTYLE = "UnityEngine.GUIStyle, UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GUISKIN = "UnityEngine.GUISkin, UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
FONTSTYLE = "UnityEngine.FontStyle, UnityEngine.TextRenderingModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
TEXTANCHOR = "UnityEngine.TextAnchor, UnityEngine.TextRenderingModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
STRING = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
SINGLE = "System.Single, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
INT32 = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
OBJ = "UnityEngine.Object, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GO = "UnityEngine.GameObject, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
LOG = "com.tencent.pandora.LogConsole, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
KF = f"Kyrios.KyriosFramework, {P}"
AM = f"Kyrios.Actor.ActorManager, {P}"
AL = f"Kyrios.Actor.ActorLinker, {P}"
VLC = f"Kyrios.Actor.ValueLinkerComponent, {P}"
IENUM = "System.Collections.IEnumerable, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
IENUMERATOR = "System.Collections.IEnumerator, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
TIME = "UnityEngine.Time, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
BOOL = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
UINT32 = "System.UInt32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
SPRITE = "UnityEngine.Sprite, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
CUI = "Assets.Scripts.UI.CUIUtility, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "esp3"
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
    t_vec2 = kh.ensure_type(b, VEC2)
    t_vec3 = kh.ensure_type(b, VEC3)
    t_cam = kh.ensure_type(b, CAM)
    t_color = kh.ensure_type(b, COLOR)
    t_tex2d = kh.ensure_type(b, TEX2D)
    t_tex = kh.ensure_type(b, TEX)
    t_style = kh.ensure_type(b, GUISTYLE)
    t_skin = kh.ensure_type(b, GUISKIN)
    t_fstyle = kh.ensure_type(b, FONTSTYLE)
    t_anchor = kh.ensure_type(b, TEXTANCHOR)
    t_kf = kh.ensure_type(b, KF)
    t_am = kh.ensure_type(b, AM)
    t_al = kh.ensure_type(b, AL)
    t_vlc = kh.ensure_type(b, VLC)
    t_ienum = kh.ensure_type(b, IENUM)
    t_ienumerator = kh.ensure_type(b, IENUMERATOR)
    t_time = kh.ensure_type(b, TIME)
    t_bool = kh.ensure_type(b, BOOL)
    t_uint = kh.ensure_type(b, UINT32)
    t_sprite = kh.ensure_type(b, SPRITE)
    t_cui = kh.ensure_type(b, CUI)

    i_pp = next(i for i, s in enumerate(b.extern_types) if s.startswith("UnityEngine.PlayerPrefs,"))

    # --- extern methods cu (giu nguyen vi tri tuong doi: chi append) ---
    m_go_ctor = add_em(b, t_go, ".ctor", [t_str])
    m_dontdestroy = add_em(b, t_obj, "DontDestroyOnLoad", [t_obj])
    m_addcomp = add_em(b, t_go, "AddComponent", [], gen_args=[t_log])
    m_rect_ctor = add_em(b, t_rect, ".ctor", [t_single, t_single, t_single, t_single])
    m_scr_w = add_em(b, t_screen, "get_width", [])
    m_scr_h = add_em(b, t_screen, "get_height", [])
    m_evt_current = add_em(b, t_event, "get_current", [])
    m_evt_type = add_em(b, t_event, "get_type", [])
    m_evt_mousepos = add_em(b, t_event, "get_mousePosition", [])
    m_pp_setfloat = add_em(b, i_pp, "SetFloat", [t_str, t_single])
    m_kf_am = add_em(b, t_kf, "get_actorManager", [])
    m_am_heros = add_em(b, t_am, "GetAllHeros", [])
    m_am_monsters = add_em(b, t_am, "GetAllMonsters", [])
    m_ienum_getenum = add_em(b, t_ienum, "GetEnumerator", [])
    m_ienum_move = add_em(b, t_ienumerator, "MoveNext", [])
    m_ienum_cur = add_em(b, t_ienumerator, "get_Current", [])
    m_al_cfg = add_em(b, t_al, "get_ConfigId", [])
    m_al_pos = add_em(b, t_al, "get_position", [])
    m_al_ishost = add_em(b, t_al, "IsHostCamp", [])
    m_al_hp = add_em(b, t_vlc, "get_actorHp", [])
    m_al_hpt = add_em(b, t_vlc, "get_actorHpTotal", [])
    m_cam_main = add_em(b, t_cam, "get_main", [])
    m_w2s = add_em(b, t_cam, "WorldToScreenPoint", [t_vec3])
    m_time = add_em(b, t_time, "get_time", [])
    m_i2s = add_em(b, t_int, "ToString", [])
    m_concat = add_em(b, t_str, "Concat", [t_str, t_str])
    handle_ext = next(i for i, m in enumerate(b.extern_methods)
                      if m.decl_type == 217 and m.name == "get_handle")
    # --- extern methods UI moi ---
    m_tex_white = add_em(b, t_tex2d, "get_whiteTexture", [])
    m_color_ctor = add_em(b, t_color, ".ctor", [t_single, t_single, t_single, t_single])
    m_gui_setcolor = add_em(b, t_gui, "set_color", [t_color])
    m_gui_drawtex = add_em(b, t_gui, "DrawTexture", [t_rect, t_tex])
    m_gui_skin = add_em(b, t_gui, "get_skin", [])
    m_skin_label = add_em(b, t_skin, "get_label", [])
    m_style_ctor = add_em(b, t_style, ".ctor", [t_style])
    m_style_font = add_em(b, t_style, "set_fontSize", [t_int])
    m_style_fstyle = add_em(b, t_style, "set_fontStyle", [t_fstyle])
    m_style_align = add_em(b, t_style, "set_alignment", [t_anchor])
    m_label_style = add_em(b, t_gui, "Label", [t_rect, t_str, t_style])
    m_pp_setstr = add_em(b, i_pp, "SetString", [t_str, t_str])
    m_tex_w = add_em(b, t_tex, "get_width", [])
    m_tex_h = add_em(b, t_tex, "get_height", [])
    m_cui_sq = add_em(b, t_cui, "GetSquareHeroIconPath", [t_uint])
    m_cui_bust = add_em(b, t_cui, "GetBustHeroIconPath", [t_uint])
    m_cui_prefab = add_em(b, t_cui, "GetSpritePrefeb", [t_str, t_bool, t_bool])
    m_cui_spr = add_em(b, t_cui, "GetSpriteByPrefab", [t_go])
    m_spr_tex = add_em(b, t_sprite, "get_texture", [])
    m_spr_trect = add_em(b, t_sprite, "get_textureRect", [])
    m_gui_drawtc = add_em(b, t_gui, "DrawTextureWithTexCoords", [t_rect, t_tex, t_rect])

    # --- field append (Vector + ValueComponent) ---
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
    f_vc = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "ValueComponent"))
    f_rx = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_rect, "m_XMin"))
    f_ry = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_rect, "m_YMin"))
    f_rw = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_rect, "m_Width"))
    f_rh = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_rect, "m_Height"))

    ex = kh.playerprefs_exts(b)
    get, set_, save = ex["GetInt"], ex["SetInt"], ex["Save"]

    # =====================================================================
    # 1) Tao overlay + khoi tao tuy chon (LobbyLogic.LateUpdate)
    # =====================================================================
    a = Asm(b, locals_count=2, max_stack=8)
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
    # khoi tao tuy chon lan dau
    a.ldstr("koi_cfg_v3")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "cfg_done")
    for k, v in (("koi_esp", 1), ("koi_tab", 0), ("koi_o_box", 1), ("koi_o_name", 1),
                 ("koi_o_cross", 1), ("koi_o_mon", 0), ("koi_o_pos", 0), ("koi_o_line", 1),
                 ("koi_o_m_in", 1), ("koi_cfg_v3", 1)):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.label("cfg_done")
    a.call(save, 0)
    a.label("end")
    a.emit("Ret", 0)
    mid_create = a.add_method()
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # =====================================================================
    # 2) OnGUI
    # =====================================================================
    names = [
        "evt", "etype", "mpos", "mx", "my", "esp", "tab", "obox", "oname", "ocross", "omon", "opos",
        "mmx", "tex", "skin", "base", "st_lbl", "st_bold", "st_small", "st_hdr", "st_center",
        "st_right", "st_micro", "am", "list", "enum", "actor", "vec3", "cam", "sp", "sx", "sy", "z",
        "cfg", "hp", "hpt", "vc", "draw", "count", "t", "sw", "sh", "inside", "line", "lblname",
        "zdist", "tmp", "tmpf", "mlist", "menum", "mdraw", "mcnt", "tabx", "oline", "omin", "li",
        "p_sq", "p_bu", "p_pf", "p_spr", "p_tex", "p_rect", "p_uv", "p_tw", "p_th",
    ]
    L = {n: i for i, n in enumerate(names)}
    g = Asm(b, locals_count=len(names) + 2, max_stack=32)

    # ---- event info ----
    g.call(m_evt_current, 0)
    g.stloc(L["evt"])
    g.ldloc(L["evt"])
    g.call(m_evt_type, 1)
    g.stloc(L["etype"])
    g.ldloc(L["evt"])
    g.call(m_evt_mousepos, 1)
    g.stloc(L["mpos"])
    g.ldloc(L["mpos"])
    g.emit("Ldfld", f_v2x)
    g.emit("Conv_I4")
    g.stloc(L["mx"])
    g.ldloc(L["mpos"])
    g.emit("Ldfld", f_v2y)
    g.emit("Conv_I4")
    g.stloc(L["my"])

    # ---- doc state ----
    for key, loc, dflt in (("koi_esp", "esp", 0), ("koi_tab", "tab", 0), ("koi_o_box", "obox", 0),
                           ("koi_o_name", "oname", 0), ("koi_o_cross", "ocross", 0),
                           ("koi_o_mon", "omon", 0), ("koi_o_pos", "opos", 0),
                           ("koi_o_line", "oline", 1), ("koi_o_m_in", "omin", 1)):
        g.ldstr(key)
        g.ldc_i4(dflt)
        g.call(get, 2)
        g.stloc(L[loc])
    # mmx = 430 + opos * 620
    g.ldc_i4(430)
    g.ldloc(L["opos"])
    g.ldc_i4(620)
    g.emit("Mul")
    g.emit("Add")
    g.stloc(L["mmx"])

    # ---- click handling (MouseDown == 0) ----
    g.ldloc(L["etype"])
    g.branch("Brtrue", "click_done")

    # tabs: my in [56,90]
    g.ldloc(L["my"])
    g.ldc_i4(56)
    g.emit("Clt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["my"])
    g.ldc_i4(90)
    g.emit("Cgt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["mx"])
    g.ldloc(L["mmx"])
    g.emit("Sub")
    g.stloc(L["tmp"])
    g.ldloc(L["tmp"])
    g.ldc_i4(0)
    g.emit("Clt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["tmp"])
    g.ldc_i4(480)
    g.emit("Cgt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["tmp"])
    g.ldc_i4(160)
    g.emit("Div")
    g.stloc(L["tmp"])
    g.ldstr("koi_tab")
    g.ldloc(L["tmp"])
    g.call(set_, 2)
    g.call(save, 0)
    g.ldloc(L["tmp"])
    g.stloc(L["tab"])
    g.label("tabs_done")

    # rows: my in [98,308], mx in [mmx+8, mmx+472]
    g.ldloc(L["my"])
    g.ldc_i4(98)
    g.emit("Clt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"])
    g.ldc_i4(308)
    g.emit("Cgt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["mx"])
    g.ldloc(L["mmx"])
    g.ldc_i4(8)
    g.emit("Add")
    g.emit("Clt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["mx"])
    g.ldloc(L["mmx"])
    g.ldc_i4(472)
    g.emit("Add")
    g.emit("Cgt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"])
    g.ldc_i4(98)
    g.emit("Sub")
    g.ldc_i4(42)
    g.emit("Div")
    g.stloc(L["tmp"])

    def toggle(key: str, loc_name: str) -> None:
        g.ldstr(key)
        g.ldc_i4(0)
        g.call(get, 2)
        g.branch("Brfalse", f"tg_{key}_on")
        g.ldstr(key)
        g.ldc_i4(0)
        g.call(set_, 2)
        g.ldc_i4(0)
        g.stloc(L[loc_name])
        g.branch("Br", f"tg_{key}_done")
        g.label(f"tg_{key}_on")
        g.ldstr(key)
        g.ldc_i4(1)
        g.call(set_, 2)
        g.ldc_i4(1)
        g.stloc(L[loc_name])
        g.label(f"tg_{key}_done")
        g.call(save, 0)

    # tab 0
    g.ldloc(L["tab"])
    g.branch("Brtrue", "not_tab0")
    for row, (key, loc_name) in enumerate((("koi_esp", "esp"), ("koi_o_box", "obox"),
                                           ("koi_o_name", "oname"), ("koi_o_cross", "ocross"),
                                           ("koi_o_line", "oline"))):
        g.ldloc(L["tmp"])
        g.ldc_i4(row)
        g.emit("Ceq")
        g.branch("Brfalse", f"t0r{row}_skip")
        toggle(key, loc_name)
        g.branch("Br", "rows_done")
        g.label(f"t0r{row}_skip")
    g.branch("Br", "rows_done")
    g.label("not_tab0")
    # tab 1
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "not_tab1")
    g.branch("Br", "rows_done")
    g.label("not_tab1")
    # tab 2
    g.ldloc(L["tab"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "rows_done")
    g.ldloc(L["tmp"])
    g.branch("Brtrue", "rows_done")
    g.ldstr("koi_o_pos")
    g.ldc_i4(0)
    g.call(get, 2)
    g.branch("Brfalse", "pos_is0")
    g.ldstr("koi_o_pos")
    g.ldc_i4(0)
    g.call(set_, 2)
    g.ldc_i4(0)
    g.stloc(L["opos"])
    g.branch("Br", "pos_done")
    g.label("pos_is0")
    g.ldstr("koi_o_pos")
    g.ldc_i4(1)
    g.call(set_, 2)
    g.ldc_i4(1)
    g.stloc(L["opos"])
    g.label("pos_done")
    g.call(save, 0)
    g.label("rows_done")
    g.label("click_done")

    # ---- texture trang co san (khong tao moi -> giam lag) ----
    g.call(m_tex_white, 0)
    g.stloc(L["tex"])

    # ---- styles ----
    g.call(m_gui_skin, 0)
    g.stloc(L["skin"])
    g.ldloc(L["skin"])
    g.call(m_skin_label, 1)
    g.stloc(L["base"])

    def make_style(loc_name: str, size: int, fstyle: int = 0, align: int = -1) -> None:
        g.ldloc(L["base"])
        g.newobj(m_style_ctor, 1)
        g.stloc(L[loc_name])
        g.ldloc(L[loc_name])
        g.ldc_i4(size)
        g.call(m_style_font, 2)
        if fstyle:
            g.ldloc(L[loc_name])
            g.ldc_i4(fstyle)
            g.call(m_style_fstyle, 2)
        if align >= 0:
            g.ldloc(L[loc_name])
            g.ldc_i4(align)
            g.call(m_style_align, 2)

    make_style("st_lbl", 14)
    make_style("st_bold", 15, 1)
    make_style("st_small", 11)
    make_style("st_hdr", 20, 1)
    make_style("st_center", 13, 0, 4)
    make_style("st_right", 14, 1, 5)
    make_style("st_micro", 10, 0, 4)

    D = Draw(g, L["tex"], m_rect_ctor, m_color_ctor, m_gui_setcolor, m_gui_drawtex,
             m_label_style, m_i2s, m_concat)

    # =====================================================================
    # 4) ESP
    # =====================================================================
    g.ldloc(L["etype"])
    g.ldc_i4(7)
    g.emit("Ceq")
    g.branch("Brfalse", "esp_done")
    g.ldloc(L["esp"])
    g.branch("Brfalse", "esp_done")
    g.call(m_cam_main, 0)
    g.stloc(L["cam"])
    g.ldloc(L["cam"])
    g.branch("Brfalse", "esp_done")
    g.call(m_kf_am, 0)
    g.stloc(L["am"])
    g.ldloc(L["am"])
    g.branch("Brfalse", "esp_done")
    g.call(m_scr_w, 0)
    g.stloc(L["sw"])
    g.call(m_scr_h, 0)
    g.stloc(L["sh"])

    # crosshair giua man hinh
    g.ldloc(L["ocross"])
    g.branch("Brfalse", "cross_done")
    cx = ("mul", ("i", L["sw"]), 0.5)
    cy = ("mul", ("i", L["sh"]), 0.5)
    cc = (0.25, 1.0, 0.85, 0.9)
    D.fill(("sub", cx, 12), ("sub", cy, 0.75), 8, 1.5, cc)
    D.fill(("add", cx, 4), ("sub", cy, 0.75), 8, 1.5, cc)
    D.fill(("sub", cx, 0.75), ("sub", cy, 12), 1.5, 8, cc)
    D.fill(("sub", cx, 0.75), ("add", cy, 4), 1.5, 8, cc)
    D.fill(("sub", cx, 1.25), ("sub", cy, 1.25), 2.5, 2.5, (1, 1, 1, 0.95))
    g.label("cross_done")

    # ---- helper: mot vong actors ----
    def esp_loop(list_ext: int, is_hero: bool, tag_name: str) -> None:
        """Sinh code: lay list -> enumerate -> ve tung actor.

        Hero: day du (khung, goc L, thanh mau, huy hieu, ten, khoang cach, duong noi).
        Quai: sieu nhe (khung mong + ten ngan), toi da 10 con gan nhat (< 50m).
        """
        sx = ("l", L["sx"])
        sy = ("l", L["sy"])
        if is_hero:
            bw, bh, side = 72.0, 130.0, 36.0
            bubble = 12.0
            bub_y = 52.0
            top_min = 232.0
            c_edge = (1.0, 0.28, 0.28, 0.95)
            c_corner = (1.0, 0.86, 0.62, 1.0)
            c_glow = (1.0, 0.20, 0.20, 0.08)
            c_prefix = "Địch #"
            c_name = (1.0, 0.86, 0.86, 1.0)
            c_icon = (1.0, 0.35, 0.35, 0.95)
            c_icon_bg = (0.10, 0.05, 0.06, 0.85)
            c_line = (1.0, 0.32, 0.32, 0.42)
            icon_txt = "E"
        else:
            bw, bh, side = 54.0, 90.0, 27.0
            bubble = 10.0
            bub_y = 42.0
            top_min = 150.0
            c_edge = (1.0, 0.86, 0.30, 0.90)
            c_corner = (1.0, 0.95, 0.70, 1.0)
            c_glow = (1.0, 0.80, 0.15, 0.06)
            c_prefix = "Quái #"
            c_name = (1.0, 0.93, 0.72, 1.0)
            c_icon = (1.0, 0.85, 0.30, 0.95)
            c_icon_bg = (0.09, 0.075, 0.03, 0.85)
            c_line = (1.0, 0.85, 0.30, 0.35)
            icon_txt = "M"

        g.ldloc(L["am"])
        g.call(list_ext, 1)
        g.stloc(L["list"])
        g.ldloc(L["list"])
        g.branch("Brfalse", f"{tag_name}_end")
        g.ldloc(L["list"])
        g.call(m_ienum_getenum, 1)
        g.stloc(L["enum"])
        g.ldloc(L["enum"])
        g.branch("Brfalse", f"{tag_name}_end")
        g.ldc_i4(0)
        g.stloc(L["count"])
        g.ldc_i4(0)
        g.stloc(L["draw"])
        g.label(f"{tag_name}_loop")
        g.ldloc(L["count"])
        g.ldc_i4(32 if is_hero else 64)
        g.emit("Cgt")
        g.branch("Brtrue", f"{tag_name}_end")
        g.ldloc(L["enum"])
        g.call(m_ienum_move, 1)
        g.branch("Brfalse", f"{tag_name}_end")
        g.ldloc(L["count"])
        g.ldc_i4(1)
        g.emit("Add")
        g.stloc(L["count"])
        g.ldloc(L["enum"])
        g.call(m_ienum_cur, 1)
        g.stloc(L["actor"])
        g.ldloc(L["actor"])
        g.branch("Brfalse", f"{tag_name}_loop")
        g.ldloc(L["actor"])
        g.call(handle_ext, 1)
        g.stloc(L["actor"])
        g.ldloc(L["actor"])
        g.branch("Brfalse", f"{tag_name}_loop")
        if is_hero:
            g.ldloc(L["actor"])
            g.call(m_al_ishost, 1)
            g.branch("Brtrue", f"{tag_name}_loop")
        # pos + W2S
        g.ldloc(L["actor"])
        g.call(m_al_pos, 1)
        g.stloc(L["vec3"])
        g.ldloc(L["cam"])
        g.ldloc(L["vec3"])
        g.call(m_w2s, 2)
        g.stloc(L["sp"])
        g.ldloc(L["sp"])
        g.emit("Ldfld", f_v3z)
        g.stloc(L["z"])
        g.ldloc(L["z"])
        g.ldc_r4(0.0)
        g.emit("Cgt")
        g.branch("Brfalse", f"{tag_name}_loop")
        # loc xa cho quai (chi quai gan < 50m)
        if not is_hero:
            g.ldloc(L["z"])
            g.ldc_r4(50.0)
            g.emit("Cgt")
            g.branch("Brtrue", f"{tag_name}_loop")
        # sx, sy
        g.ldloc(L["sp"])
        g.emit("Ldfld", f_v3x)
        g.stloc(L["sx"])
        g.ldloc(L["sh"])
        g.emit("Conv_R4")
        g.ldloc(L["sp"])
        g.emit("Ldfld", f_v3y)
        g.emit("Sub")
        g.stloc(L["sy"])
        # inside?
        g.ldc_i4(1)
        g.stloc(L["inside"])
        g.ldloc(L["sx"]); g.ldc_r4(-10.0); g.emit("Clt"); g.branch("Brfalse", f"{tag_name}_in1")
        g.ldc_i4(0); g.stloc(L["inside"]); g.branch("Br", f"{tag_name}_in_done")
        g.label(f"{tag_name}_in1")
        g.ldloc(L["sx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(10.0); g.emit("Add"); g.emit("Cgt")
        g.branch("Brfalse", f"{tag_name}_in2")
        g.ldc_i4(0); g.stloc(L["inside"]); g.branch("Br", f"{tag_name}_in_done")
        g.label(f"{tag_name}_in2")
        g.ldloc(L["sy"]); g.ldc_r4(10.0); g.emit("Clt"); g.branch("Brfalse", f"{tag_name}_in3")
        g.ldc_i4(0); g.stloc(L["inside"]); g.branch("Br", f"{tag_name}_in_done")
        g.label(f"{tag_name}_in3")
        g.ldloc(L["sy"]); g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(10.0); g.emit("Add"); g.emit("Cgt")
        g.branch("Brfalse", f"{tag_name}_in_done")
        g.ldc_i4(0); g.stloc(L["inside"])
        g.label(f"{tag_name}_in_done")

        # hero: cfg + hp + debug (quai khong doc HP de giam tai)
        if is_hero:
            g.ldloc(L["actor"])
            g.call(m_al_cfg, 1)
            g.stloc(L["cfg"])
            g.ldc_r4(0.0); g.stloc(L["hp"])
            g.ldc_r4(0.0); g.stloc(L["hpt"])
            g.ldloc(L["actor"])
            g.emit("Ldfld", f_vc)
            g.stloc(L["vc"])
            g.ldloc(L["vc"])
            g.branch("Brfalse", f"{tag_name}_hp_done")
            g.ldloc(L["vc"])
            g.call(m_al_hp, 1)
            g.emit("Conv_R4")
            g.stloc(L["hp"])
            g.ldloc(L["vc"])
            g.call(m_al_hpt, 1)
            g.emit("Conv_R4")
            g.stloc(L["hpt"])
            g.label(f"{tag_name}_hp_done")
            g.ldloc(L["draw"])
            g.branch("Brtrue", "skip_dbg")
            g.call(m_time, 0)
            g.emit("Conv_I4")
            g.stloc(L["t"])
            g.ldstr("koi_dbg_t")
            g.ldc_i4(-1)
            g.call(get, 2)
            g.ldloc(L["t"])
            g.emit("Ceq")
            g.branch("Brtrue", "skip_dbg")
            g.ldstr("koi_dbg_t")
            g.ldloc(L["t"])
            g.call(set_, 2)
            g.ldstr("koi_e_cnt")
            g.ldloc(L["count"])
            g.call(set_, 2)
            g.ldstr("koi_e0_cfg")
            g.ldloc(L["cfg"])
            g.call(set_, 2)
            g.ldstr("koi_e0_sx")
            g.ldloc(L["sx"])
            g.call(m_pp_setfloat, 2)
            g.ldstr("koi_e0_sy")
            g.ldloc(L["sy"])
            g.call(m_pp_setfloat, 2)
            g.ldstr("koi_e0_z")
            g.ldloc(L["z"])
            g.call(m_pp_setfloat, 2)
            g.call(save, 0)
            # ---- probe icon (1 lan duy nhat) ----
            g.ldstr("koi_p_done")
            g.ldc_i4(0)
            g.call(get, 2)
            g.branch("Brtrue", "probe_end")
            g.ldstr("koi_p_done")
            g.ldc_i4(1)
            g.call(set_, 2)
            g.call(save, 0)
            # square path
            g.ldloc(L["cfg"])
            g.emit("Conv_U4")
            g.call(m_cui_sq, 1)
            g.stloc(L["p_sq"])
            g.ldloc(L["p_sq"])
            g.branch("Brtrue", "probe_sq_ok")
            g.ldstr("")
            g.stloc(L["p_sq"])
            g.label("probe_sq_ok")
            g.ldstr("koi_p_sq")
            g.ldloc(L["p_sq"])
            g.call(m_pp_setstr, 2)
            # bust path
            g.ldloc(L["cfg"])
            g.emit("Conv_U4")
            g.call(m_cui_bust, 1)
            g.stloc(L["p_bu"])
            g.ldloc(L["p_bu"])
            g.branch("Brtrue", "probe_bu_ok")
            g.ldstr("")
            g.stloc(L["p_bu"])
            g.label("probe_bu_ok")
            g.ldstr("koi_p_bu")
            g.ldloc(L["p_bu"])
            g.call(m_pp_setstr, 2)
            # prefab
            g.ldloc(L["p_sq"])
            g.ldc_i4(1)
            g.ldc_i4(0)
            g.call(m_cui_prefab, 3)
            g.stloc(L["p_pf"])
            g.ldstr("koi_p_pf")
            g.ldloc(L["p_pf"])
            g.branch("Brfalse", "probe_pf0")
            g.ldc_i4(1)
            g.branch("Br", "probe_pfset")
            g.label("probe_pf0")
            g.ldc_i4(0)
            g.label("probe_pfset")
            g.call(set_, 2)
            g.ldloc(L["p_pf"])
            g.branch("Brfalse", "probe_end")
            # sprite
            g.ldloc(L["p_pf"])
            g.call(m_cui_spr, 1)
            g.stloc(L["p_spr"])
            g.ldstr("koi_p_sp")
            g.ldloc(L["p_spr"])
            g.branch("Brfalse", "probe_sp0")
            g.ldc_i4(1)
            g.branch("Br", "probe_spset")
            g.label("probe_sp0")
            g.ldc_i4(0)
            g.label("probe_spset")
            g.call(set_, 2)
            g.ldloc(L["p_spr"])
            g.branch("Brfalse", "probe_end")
            # texture
            g.ldloc(L["p_spr"])
            g.call(m_spr_tex, 1)
            g.stloc(L["p_tex"])
            g.ldstr("koi_p_tx")
            g.ldloc(L["p_tex"])
            g.branch("Brfalse", "probe_tx0")
            g.ldc_i4(1)
            g.branch("Br", "probe_txset")
            g.label("probe_tx0")
            g.ldc_i4(0)
            g.label("probe_txset")
            g.call(set_, 2)
            g.ldloc(L["p_tex"])
            g.branch("Brfalse", "probe_end")
            g.ldloc(L["p_tex"])
            g.call(m_tex_w, 1)
            g.stloc(L["p_tw"])
            g.ldstr("koi_p_tw")
            g.ldloc(L["p_tw"])
            g.call(set_, 2)
            g.ldloc(L["p_tex"])
            g.call(m_tex_h, 1)
            g.stloc(L["p_th"])
            g.ldstr("koi_p_th")
            g.ldloc(L["p_th"])
            g.call(set_, 2)
            g.ldloc(L["p_spr"])
            g.call(m_spr_trect, 1)
            g.stloc(L["p_rect"])
            g.ldstr("koi_p_rx")
            g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rx)
            g.call(m_pp_setfloat, 2)
            g.ldstr("koi_p_ry")
            g.ldloc(L["p_rect"]); g.emit("Ldfld", f_ry)
            g.call(m_pp_setfloat, 2)
            g.ldstr("koi_p_rw")
            g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rw)
            g.call(m_pp_setfloat, 2)
            g.ldstr("koi_p_rh")
            g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rh)
            g.call(m_pp_setfloat, 2)
            g.call(save, 0)
            g.label("probe_end")
            g.label("skip_dbg")

        # ---- nhanh: trong man hinh hay ngoai ----
        g.ldloc(L["inside"])
        g.branch("Brtrue", f"{tag_name}_inview")
        if is_hero:
            # ngoai man hinh: chi ve chi huong nho neu bat ocross
            g.ldloc(L["ocross"])
            g.branch("Brfalse", f"{tag_name}_loop")
            g.ldloc(L["sx"]); g.ldc_r4(30.0); g.emit("Clt"); g.branch("Brfalse", f"{tag_name}_ix1")
            g.ldc_r4(30.0); g.stloc(L["sx"]); g.branch("Br", f"{tag_name}_ix2")
            g.label(f"{tag_name}_ix1")
            g.ldloc(L["sx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(30.0); g.emit("Sub"); g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_ix2")
            g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(30.0); g.emit("Sub"); g.stloc(L["sx"])
            g.label(f"{tag_name}_ix2")
            g.ldloc(L["sy"]); g.ldc_r4(150.0); g.emit("Clt"); g.branch("Brfalse", f"{tag_name}_iy1")
            g.ldc_r4(150.0); g.stloc(L["sy"]); g.branch("Br", f"{tag_name}_iy2")
            g.label(f"{tag_name}_iy1")
            g.ldloc(L["sy"]); g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(40.0); g.emit("Sub"); g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_iy2")
            g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(40.0); g.emit("Sub"); g.stloc(L["sy"])
            g.label(f"{tag_name}_iy2")
            # badge chi huong
            D.fill(("sub", sx, 18.0), ("sub", sy, 18.0), 36, 36, c_glow)
            D.fill(("sub", sx, 15.0), ("sub", sy, 15.0), 30, 30, c_icon_bg)
            D.frame(("sub", sx, 15.0), ("sub", sy, 15.0), 30, 30, 2.0, c_icon)
            D.label(("sub", sx, 15.0), ("sub", sy, 11.0), 30, 20, icon_txt, L["st_center"], c_icon)
            g.ldloc(L["z"]); g.emit("Conv_I4"); g.stloc(L["zdist"])
            D.cat([c_prefix, ("int", L["cfg"]), " · ", ("int", L["zdist"]), "m"])
            g.stloc(L["lblname"])
            g.ldloc(L["sx"]); g.ldc_r4(90.0); g.emit("Sub"); g.stloc(L["tmpf"])
            g.ldloc(L["tmpf"]); g.ldc_r4(6.0); g.emit("Clt"); g.branch("Brfalse", f"{tag_name}_lx1")
            g.ldc_r4(6.0); g.stloc(L["tmpf"]); g.branch("Br", f"{tag_name}_lx2")
            g.label(f"{tag_name}_lx1")
            g.ldloc(L["tmpf"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(186.0); g.emit("Sub"); g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_lx2")
            g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(186.0); g.emit("Sub"); g.stloc(L["tmpf"])
            g.label(f"{tag_name}_lx2")
            D.label_var(("l", L["tmpf"]), ("add", sy, 20.0), 180, 20, L["lblname"], L["st_center"], c_name)
            g.branch("Br", f"{tag_name}_loop")
        else:
            # quai ngoai man hinh: neu omin=1 -> an, nguoc lai ve khung
            g.ldloc(L["omin"])
            g.branch("Brtrue", f"{tag_name}_loop")
        g.label(f"{tag_name}_inview")

        # gioi han so quai ve (toi da 10) - check truoc khi clamp/ve
        if not is_hero:
            g.ldloc(L["draw"]); g.ldc_i4(10); g.emit("Clt"); g.branch("Brfalse", f"{tag_name}_loop")

        # clamp khung trong man hinh
        g.ldloc(L["sx"]); g.ldc_r4(40.0); g.emit("Clt"); g.branch("Brfalse", f"{tag_name}_x1")
        g.ldc_r4(40.0); g.stloc(L["sx"]); g.branch("Br", f"{tag_name}_x2")
        g.label(f"{tag_name}_x1")
        g.ldloc(L["sx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(40.0); g.emit("Sub"); g.emit("Cgt")
        g.branch("Brfalse", f"{tag_name}_x2")
        g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(40.0); g.emit("Sub"); g.stloc(L["sx"])
        g.label(f"{tag_name}_x2")
        g.ldloc(L["sy"]); g.ldc_r4(top_min); g.emit("Clt"); g.branch("Brfalse", f"{tag_name}_y1")
        g.ldc_r4(top_min); g.stloc(L["sy"]); g.branch("Br", f"{tag_name}_y2")
        g.label(f"{tag_name}_y1")
        g.ldloc(L["sy"]); g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(16.0); g.emit("Sub"); g.emit("Cgt")
        g.branch("Brfalse", f"{tag_name}_y2")
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(16.0); g.emit("Sub"); g.stloc(L["sy"])
        g.label(f"{tag_name}_y2")

        # duong noi dots (hero + oline, 8 cham)
        if is_hero:
            g.ldloc(L["oline"]); g.branch("Brfalse", f"{tag_name}_line_done")
            g.ldc_i4(1); g.stloc(L["li"])
            g.label(f"{tag_name}_line_loop")
            g.ldloc(L["li"]); g.ldc_i4(8); g.emit("Cgt"); g.branch("Brtrue", f"{tag_name}_line_done")
            g.ldloc(L["li"]); g.emit("Conv_R4"); g.ldc_r4(1.0 / 9.0); g.emit("Mul"); g.stloc(L["tmpf"])
            cx_e = ("mul", ("i", L["sw"]), 0.5)
            cy_e = ("mul", ("i", L["sh"]), 0.5)
            px_e = ("add", cx_e, ("mul", ("sub", sx, cx_e), ("l", L["tmpf"])))
            py_e = ("add", cy_e, ("mul", ("sub", sy, cy_e), ("l", L["tmpf"])))
            D.fill(("sub", px_e, 1.5), ("sub", py_e, 1.5), 3.0, 3.0, c_line)
            g.ldloc(L["li"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["li"])
            g.branch("Br", f"{tag_name}_line_loop")
            g.label(f"{tag_name}_line_done")
        else:
            # quai: lay cfg muon (chi con duoc ve)
            g.ldloc(L["actor"])
            g.call(m_al_cfg, 1)
            g.stloc(L["cfg"])

        # ---- VE ----
        x0 = ("sub", sx, side)
        y0 = ("sub", sy, bh)
        x1 = ("add", sx, side)
        y1 = sy

        if is_hero:
            # nen mo + khung + goc L
            g.ldloc(L["obox"])
            g.branch("Brfalse", f"{tag_name}_nobox")
            D.fill(x0, y0, bw, bh, c_glow)
            D.frame(x0, y0, bw, bh, 2.0, c_edge)
            # vien trong mong de khung noi khoi nen
            D.frame(("add", x0, 3.0), ("add", y0, 3.0), bw - 6.0, bh - 6.0, 0.9, (0.0, 0.0, 0.0, 0.38))
            # dau tam nho trong khung (only oline? luon)
            D.fill(("sub", sx, 7.0), ("sub", ("sub", sy, 65.0), 0.75), 14, 1.5, (1.0, 0.9, 0.9, 0.55))
            D.fill(("sub", sx, 0.75), ("sub", ("sub", sy, 65.0), 7.0), 1.5, 14, (1.0, 0.9, 0.9, 0.55))
            # goc L 4 goc
            D.fill(("sub", x0, 3.0), ("sub", y0, 3.0), 16, 3, c_corner)
            D.fill(("sub", x0, 3.0), ("sub", y0, 3.0), 3, 16, c_corner)
            D.fill(("sub", x1, 13.0), ("sub", y0, 3.0), 16, 3, c_corner)
            D.fill(x1, ("sub", y0, 3.0), 3, 16, c_corner)
            D.fill(("sub", x0, 3.0), y1, 16, 3, c_corner)
            D.fill(("sub", x0, 3.0), ("sub", y1, 13.0), 3, 16, c_corner)
            D.fill(("sub", x1, 13.0), y1, 16, 3, c_corner)
            D.fill(x1, ("sub", y1, 13.0), 3, 16, c_corner)
            # thanh HP
            D.fill(x0, ("sub", y0, 14.0), bw, 7, (0.0, 0.0, 0.0, 0.78))
            g.ldloc(L["hpt"])
            g.branch("Brfalse", f"{tag_name}_nohp")
            g.ldloc(L["hp"])
            g.emit("Conv_R4")
            g.ldloc(L["hpt"])
            g.emit("Conv_R4")
            g.emit("Div")
            g.ldc_r4(1.0)
            g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_ratio_ok")
            g.ldc_r4(1.0)
            g.branch("Br", f"{tag_name}_ratio_set")
            g.label(f"{tag_name}_ratio_ok")
            g.ldloc(L["hp"])
            g.emit("Conv_R4")
            g.ldloc(L["hpt"])
            g.emit("Conv_R4")
            g.emit("Div")
            g.label(f"{tag_name}_ratio_set")
            g.stloc(L["tmpf"])
            w_hp = ("mul", ("l", L["tmpf"]), bw - 4.0)
            g.ldloc(L["tmpf"]); g.ldc_r4(0.5); g.emit("Cgt"); g.branch("Brfalse", f"{tag_name}_hp_mid")
            D.fill(("add", x0, 2.0), ("sub", y0, 13.0), w_hp, 5, (0.22, 0.95, 0.40, 1.0))
            g.branch("Br", f"{tag_name}_hp_col_done")
            g.label(f"{tag_name}_hp_mid")
            g.ldloc(L["tmpf"]); g.ldc_r4(0.25); g.emit("Cgt"); g.branch("Brfalse", f"{tag_name}_hp_low")
            D.fill(("add", x0, 2.0), ("sub", y0, 13.0), w_hp, 5, (1.0, 0.82, 0.25, 1.0))
            g.branch("Br", f"{tag_name}_hp_col_done")
            g.label(f"{tag_name}_hp_low")
            D.fill(("add", x0, 2.0), ("sub", y0, 13.0), w_hp, 5, (1.0, 0.28, 0.28, 1.0))
            g.label(f"{tag_name}_hp_col_done")
            g.label(f"{tag_name}_nohp")
            # icon huy hieu tren dinh khung
            ix = ("sub", sx, bubble)
            iy = ("sub", y0, bub_y)
            iw = int(bubble * 2)
            D.fill(ix, iy, iw, iw, c_icon_bg)
            D.frame(ix, iy, iw, iw, 1.5, c_icon)
            D.label(ix, ("add", iy, 3.0), iw, 18, icon_txt, L["st_center"], c_icon)
            g.label(f"{tag_name}_nobox")
            # ---- icon anh that cua tuong (thu nghiem) ----
            g.ldloc(L["cfg"])
            g.emit("Conv_U4")
            g.call(m_cui_sq, 1)
            g.stloc(L["p_sq"])
            g.ldloc(L["p_sq"])
            g.branch("Brfalse", f"{tag_name}_icon_done")
            g.ldloc(L["p_sq"])
            g.ldc_i4(1)
            g.ldc_i4(0)
            g.call(m_cui_prefab, 3)
            g.stloc(L["p_pf"])
            g.ldloc(L["p_pf"])
            g.branch("Brfalse", f"{tag_name}_icon_done")
            g.ldloc(L["p_pf"])
            g.call(m_cui_spr, 1)
            g.stloc(L["p_spr"])
            g.ldloc(L["p_spr"])
            g.branch("Brfalse", f"{tag_name}_icon_done")
            g.ldloc(L["p_spr"])
            g.call(m_spr_tex, 1)
            g.stloc(L["p_tex"])
            g.ldloc(L["p_tex"])
            g.branch("Brfalse", f"{tag_name}_icon_done")
            g.ldloc(L["p_tex"])
            g.call(m_tex_w, 1)
            g.stloc(L["p_tw"])
            g.ldloc(L["p_tex"])
            g.call(m_tex_h, 1)
            g.stloc(L["p_th"])
            g.ldloc(L["p_spr"])
            g.call(m_spr_trect, 1)
            g.stloc(L["p_rect"])
            # uv = rect / texture size
            g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rx)
            g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div")
            g.ldloc(L["p_rect"]); g.emit("Ldfld", f_ry)
            g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div")
            g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rw)
            g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div")
            g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rh)
            g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div")
            g.newobj(m_rect_ctor, 4)
            g.stloc(L["p_uv"])
            # pos = (sx-24, sy-bh-48, 48, 48)
            g.ldloc(L["sx"]); g.ldc_r4(24.0); g.emit("Sub")
            g.ldloc(L["sy"]); g.ldc_r4(bh); g.emit("Sub"); g.ldc_r4(48.0); g.emit("Sub")
            g.ldc_r4(48.0)
            g.ldc_r4(48.0)
            g.newobj(m_rect_ctor, 4)
            g.stloc(L["tmpf"])
            g.ldloc(L["tmpf"])
            g.ldloc(L["p_tex"])
            g.ldloc(L["p_uv"])
            g.call(m_gui_drawtc, 3)
            g.label(f"{tag_name}_icon_done")
            # ten + khoang cach + HP text
            g.ldloc(L["oname"])
            g.branch("Brfalse", f"{tag_name}_noname")
            g.ldloc(L["z"])
            g.emit("Conv_I4")
            g.stloc(L["zdist"])
            D.cat([c_prefix, ("int", L["cfg"]), " · ", ("int", L["zdist"]), "m"])
            g.stloc(L["lblname"])
            D.label_var(("sub", sx, 90.0), ("sub", y0, 92.0), 180, 20, L["lblname"], L["st_center"], c_name)
            g.ldloc(L["hpt"])
            g.branch("Brfalse", f"{tag_name}_nohptxt")
            D.cat([("f2i", L["hp"]), "/", ("f2i", L["hpt"])])
            g.stloc(L["lblname"])
            D.label_var(x0, ("sub", y0, 70.0), bw, 14, L["lblname"], L["st_micro"], (1, 1, 1, 0.92))
            g.label(f"{tag_name}_nohptxt")
            g.label(f"{tag_name}_noname")
        else:
            # quai: khung mong + ten ngan
            g.ldloc(L["obox"])
            g.branch("Brfalse", f"{tag_name}_nobox")
            D.frame(x0, y0, bw, bh, 1.5, c_edge)
            g.label(f"{tag_name}_nobox")
            g.ldloc(L["oname"])
            g.branch("Brfalse", f"{tag_name}_noname")
            D.cat([c_prefix, ("int", L["cfg"])])
            g.stloc(L["lblname"])
            D.label_var(("sub", sx, 70.0), ("sub", y0, 20.0), 140, 18, L["lblname"], L["st_center"], c_name)
            g.label(f"{tag_name}_noname")

        g.ldloc(L["draw"])
        g.ldc_i4(1)
        g.emit("Add")
        g.stloc(L["draw"])
        g.branch("Br", f"{tag_name}_loop")
        g.label(f"{tag_name}_end")

    esp_loop(m_am_heros, True, "hero")

    g.label("esp_done")
    # =====================================================================
    # 3) VE MENU
    # =====================================================================
    mx_e = ("i", L["mmx"])
    # panel
    D.fill(mx_e, 16, 480, 308, (0.04, 0.055, 0.085, 0.90))
    D.frame(mx_e, 16, 480, 308, 1.5, (0.0, 0.68, 0.98, 0.55))
    # header
    D.fill(("add", mx_e, 2), 18, 476, 34, (0.0, 0.40, 0.70, 0.94))
    D.fill(("add", mx_e, 2), 50, 476, 2, (0.45, 0.92, 1.0, 0.95))
    D.label(("add", mx_e, 16), 22, 220, 26, "KOI CHEAT", L["st_hdr"], (1, 1, 1, 1))
    D.label(("add", mx_e, 300), 27, 150, 20, "v3.5 · IFIX", L["st_right"], (0.78, 0.92, 1.0, 0.95))
    # status dot
    g.ldloc(L["esp"])
    g.branch("Brfalse", "dot_off")
    D.fill(("add", mx_e, 456), 30, 10, 10, (0.25, 1.0, 0.55, 1.0))
    g.branch("Br", "dot_done")
    g.label("dot_off")
    D.fill(("add", mx_e, 456), 30, 10, 10, (1.0, 0.35, 0.35, 1.0))
    g.label("dot_done")
    # tabs
    tab_names = ["TƯỚNG", "QUÁI", "CÀI ĐẶT"]
    for i, tn in enumerate(tab_names):
        tx = ("add", mx_e, i * 160)
        g.ldloc(L["tab"])
        g.ldc_i4(i)
        g.emit("Ceq")
        g.branch("Brfalse", f"tab{i}_off")
        D.fill(tx, 56, 160, 34, (0.0, 0.62, 0.95, 0.96))
        D.fill(tx, 88, 160, 2, (0.65, 0.96, 1.0, 1.0))
        D.label(tx, 61, 160, 24, tn, L["st_bold"], (1, 1, 1, 1))
        g.branch("Br", f"tab{i}_done")
        g.label(f"tab{i}_off")
        D.fill(tx, 56, 160, 34, (0.10, 0.13, 0.18, 0.92))
        D.label(tx, 61, 160, 24, tn, L["st_bold"], (0.60, 0.68, 0.76, 0.95))
        g.label(f"tab{i}_done")

    row_uid = [0]

    def draw_row(idx: int, title: str, on_loc: str) -> None:
        y = 98 + idx * 42
        uid = row_uid[0]
        row_uid[0] += 1
        g.ldloc(L[on_loc])
        g.branch("Brfalse", f"row{uid}_off")
        D.fill(("add", mx_e, 8), y, 464, 36, (0.10, 0.14, 0.20, 0.95))
        D.fill(("add", mx_e, 8), y, 4, 36, (0.0, 0.85, 1.0, 0.95))
        D.label(("add", mx_e, 24), y + 7, 300, 24, title, L["st_lbl"], (0.95, 0.98, 1.0, 1.0))
        D.label(("add", mx_e, 330), y + 7, 132, 24, "BẬT", L["st_right"], (0.35, 1.0, 0.55, 1.0))
        g.branch("Br", f"row{uid}_done")
        g.label(f"row{uid}_off")
        D.fill(("add", mx_e, 8), y, 464, 36, (0.075, 0.095, 0.13, 0.92))
        D.fill(("add", mx_e, 8), y, 4, 36, (0.30, 0.35, 0.42, 0.9))
        D.label(("add", mx_e, 24), y + 7, 300, 24, title, L["st_lbl"], (0.62, 0.68, 0.75, 0.95))
        D.label(("add", mx_e, 330), y + 7, 132, 24, "TẮT", L["st_right"], (1.0, 0.45, 0.45, 0.95))
        g.label(f"row{uid}_done")

    # tab 0: 5 rows
    g.ldloc(L["tab"])
    g.branch("Brtrue", "content_not0")
    draw_row(0, "ESP TƯỚNG", "esp")
    draw_row(1, "KHUNG + MÁU", "obox")
    draw_row(2, "TÊN + KHOẢNG CÁCH", "oname")
    draw_row(3, "TÂM NGẮM + CHỈ HƯỚNG", "ocross")
    draw_row(4, "ĐƯỜNG NỐI TỚI ĐỊCH", "oline")
    g.branch("Br", "content_done")
    g.label("content_not0")
    # tab 1: 2 rows
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not1")
    D.label(("add", mx_e, 16), 120, 448, 34, "ESP QUÁI / LÍNH", L["st_hdr"], (0.72, 0.78, 0.86, 0.95))
    D.fill(("add", mx_e, 16), 162, 448, 1.5, (0.25, 0.32, 0.4, 0.7))
    D.label(("add", mx_e, 16), 176, 448, 24, "Đang phát triển · sẽ ra mắt sau", L["st_lbl"], (0.55, 0.64, 0.74, 0.95))
    D.label(("add", mx_e, 16), 206, 448, 20, "Bản này ưu tiên hoàn thiện ESP tướng địch.", L["st_small"], (0.45, 0.52, 0.62, 0.95))
    g.branch("Br", "content_done")
    g.label("content_not1")
    # tab 2: vi tri menu + phien ban
    y0 = 98
    D.fill(("add", mx_e, 8), y0, 464, 36, (0.10, 0.14, 0.20, 0.95))
    D.fill(("add", mx_e, 8), y0, 4, 36, (0.0, 0.85, 1.0, 0.95))
    D.label(("add", mx_e, 24), y0 + 7, 300, 24, "VỊ TRÍ MENU", L["st_lbl"], (0.95, 0.98, 1.0, 1.0))
    g.ldloc(L["opos"])
    g.branch("Brfalse", "pos_center")
    D.label(("add", mx_e, 330), y0 + 7, 132, 24, "PHẢI", L["st_right"], (0.35, 1.0, 0.55, 1.0))
    g.branch("Br", "pos_txt_done")
    g.label("pos_center")
    D.label(("add", mx_e, 330), y0 + 7, 132, 24, "GIỮA", L["st_right"], (0.35, 1.0, 0.55, 1.0))
    g.label("pos_txt_done")
    D.fill(("add", mx_e, 8), y0 + 42, 464, 36, (0.075, 0.095, 0.13, 0.92))
    D.fill(("add", mx_e, 8), y0 + 42, 4, 36, (0.30, 0.35, 0.42, 0.9))
    D.label(("add", mx_e, 24), y0 + 42 + 7, 300, 24, "PHIÊN BẢN", L["st_lbl"], (0.62, 0.68, 0.75, 0.95))
    D.label(("add", mx_e, 330), y0 + 42 + 7, 132, 24, "3.5", L["st_right"], (0.62, 0.68, 0.75, 0.95))
    g.label("content_done")

    # footer
    D.label(("add", mx_e, 16), 304, 448, 14, "Hotfix IFix · bảng điều khiển trong trận", L["st_small"], (0.5, 0.58, 0.66, 0.9))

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
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods),
          "plain", len(plain), "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
