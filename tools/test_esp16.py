#!/usr/bin/env python3
"""ESP v3: giao dien dep (Texture2D + GUI.DrawTexture + GUIStyle), menu 3 tab.

- Menu: panel header cyan, 3 tab (TƯỚNG / QUÁI / CÀI ĐẶT), cac dong toggle co badge BAT/TAT.
- ESP tuong dich: khung 4 canh do + 4 goc L, nen mo, thanh HP, huy hieu giua, ten + khoang cach.
- ESP quai: khung vang + ten + khoang cach (GetAllMonsters).
- Tam ngam (crosshair) giua man hinh.
- Tat ca tuy chon luu PlayerPrefs (koi_esp, koi_tab, koi_o_box, koi_o_name, koi_o_cross, koi_o_mon, koi_o_pos).
"""
from __future__ import annotations

import re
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
TRANSFORM = "UnityEngine.Transform, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
CUI = "Assets.Scripts.UI.CUIUtility, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
HUB = "Assets.Scripts.GameSystem.BattleFormHub, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
MMSYS = "Assets.Scripts.GameSystem.MinimapSys, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"

_SRC_TEXT = Path(__file__).read_text(encoding="utf-8")
_COLORS: list[tuple[float, float, float, float]] = []
for _m in re.finditer(r"\(([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)\)", _SRC_TEXT):
    _c = tuple(float(x) for x in _m.groups())
    if _c not in _COLORS:
        _COLORS.append(_c)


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
    t_tr = kh.ensure_type(b, TRANSFORM)
    t_cui = kh.ensure_type(b, CUI)
    t_hub = kh.ensure_type(b, HUB)
    t_mm = kh.ensure_type(b, MMSYS)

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
    m_time_frame = add_em(b, t_time, "get_frameCount", [])
    m_tr_pos = add_em(b, t_tr, "get_position", [])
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
    m_cui_prefab = add_em(b, t_cui, "GetSpritePrefeb", [t_str, t_bool, t_bool])
    m_cui_spr = add_em(b, t_cui, "GetSpriteByPrefab", [t_go])
    m_spr_tex = add_em(b, t_sprite, "get_texture", [])
    m_spr_trect = add_em(b, t_sprite, "get_textureRect", [])
    m_gui_drawtc = add_em(b, t_gui, "DrawTextureWithTexCoords", [t_rect, t_tex, t_rect])
    m_hub_mm = add_em(b, t_hub, "get_TheMinimapSys", [])
    m_mm_screenpos = add_em(b, t_mm, "GetMMFianlScreenPos", [])
    m_mm_screensize = add_em(b, t_mm, "get_mmFinalScreenSize", [])
    m_mm_texsize = add_em(b, t_mm, "get_mmTextureSize", [])
    m_mm_worldpos = add_em(b, t_mm, "Get3DUIObj_WorldPos", [t_single, t_single])
    m_mm_scale = add_em(b, t_mm, "get_MinimapScale", [])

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
    ic_slots = []
    for i in range(4):
        fci = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_c{i}", t_int, -1))
        fti = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_t{i}", t_tex, -1))
        fri = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_r{i}", t_rect, -1))
        ic_slots.append((fci, fti, fri))
    mm_slots = []
    for i in range(6):
        fci = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_mm_c{i}", t_int, -1))
        fti = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_mm_t{i}", t_tex, -1))
        fri = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_mm_r{i}", t_rect, -1))
        mm_slots.append((fci, fti, fri))

    # --- field append (Transform / cache tinh) ---
    f_mytr = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "myTransform"))

    def add_static(name: str, ftype: int) -> int:
        fid = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_log, name, ftype, -1))
        return fid

    f_cfg: dict[str, int] = {}
    for loc in ("esp", "tab", "obox", "oicon", "oname", "omon", "opos", "omenu", "omm"):
        f_cfg[loc] = add_static(f"koi_s_cfg_{loc}", t_int)
    f_init = add_static("koi_s_init", t_int)
    f_cfgfr = add_static("koi_s_cfgfr", t_int)
    f_stinit = add_static("koi_s_stinit", t_int)
    f_colinit = add_static("koi_s_colinit", t_int)
    f_white = add_static("koi_s_white", t_tex)
    f_cam = add_static("koi_s_cam", t_cam)
    f_camfr = add_static("koi_s_camfr", t_int)
    f_sw = add_static("koi_s_sw", t_int)
    f_sh = add_static("koi_s_sh", t_int)

    STYLE_SPECS = (
        ("st_lbl", 14, 0, -1),
        ("st_bold", 15, 1, -1),
        ("st_small", 11, 0, -1),
        ("st_small_r", 11, 0, 5),
        ("st_hdr", 20, 1, -1),
        ("st_title", 21, 1, -1),
        ("st_tab", 14, 1, 4),
        ("st_val", 13, 1, 5),
        ("st_center", 13, 0, 4),
        ("st_right", 14, 1, 5),
        ("st_micro", 10, 0, 4),
    )
    f_st: dict[str, int] = {}
    for nm, _, _, _ in STYLE_SPECS:
        f_st[nm] = add_static(f"koi_s_{nm}", t_style)

    f_col: dict[tuple[float, float, float, float], int] = {}
    for ci, col in enumerate(_COLORS):
        f_col[col] = add_static(f"koi_s_col{ci}", t_color)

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
                 ("koi_o_cross", 1), ("koi_o_mon", 0), ("koi_o_pos", 0), ("koi_o_icon", 1),
                 ("koi_menu", 1), ("koi_o_m_in", 1), ("koi_cfg_v3", 1)):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.label("cfg_done")
    a.ldstr("koi_cfg_v4")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "cfg4_done")
    for k, v in (("koi_menu", 1), ("koi_o_icon", 1), ("koi_cfg_v4", 1)):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.label("cfg4_done")
    a.ldstr("koi_cfg_v5")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "cfg5_done")
    for k, v in (("koi_o_mm", 1), ("koi_cfg_v5", 1)):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.label("cfg5_done")
    a.call(save, 0)
    a.label("end")
    a.emit("Ret", 0)
    mid_create = a.add_method()
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # =====================================================================
    # 2) OnGUI
    # =====================================================================
    names = [
        "evt", "etype", "mpos", "mx", "my", "esp", "tab", "obox", "oname", "omon", "opos",
        "mmx", "tex", "skin", "base", "st_lbl", "st_bold", "st_small", "st_hdr", "st_center",
        "st_right", "st_micro", "st_small_r", "st_title", "st_tab", "st_val",
        "am", "list", "enum", "actor", "vec3", "cam", "sp", "sx", "sy", "z",
        "cfg", "hp", "hpt", "vc", "draw", "count", "t", "sw", "sh", "inside", "lblname",
        "zdist", "tmp", "tmpf", "mlist", "menum", "mdraw", "mcnt", "tabx", "oline", "omin", "li",
        "p_sq", "p_pf", "p_spr", "p_tex", "p_rect", "p_uv", "p_tw", "p_th", "p_pos",
        "omenu", "oicon", "fx", "fy", "frame", "tr",
        "omm", "gx1", "gy1",
    ]
    L = {n: i for i, n in enumerate(names)}
    g = Asm(b, locals_count=len(names) + 2, max_stack=32)

    CFG_KEYS = (("koi_esp", "esp"), ("koi_tab", "tab"), ("koi_o_box", "obox"),
                ("koi_o_icon", "oicon"), ("koi_o_name", "oname"), ("koi_o_mon", "omon"),
                ("koi_o_pos", "opos"), ("koi_menu", "omenu"), ("koi_o_mm", "omm"))

    def getint(key: str, dflt: int) -> None:
        g.ldstr(key)
        g.ldc_i4(dflt)
        g.call(get, 2)

    # ---- event info (chi doc mouse khi thuc su click) ----
    g.call(m_evt_current, 0)
    g.stloc(L["evt"])
    g.ldloc(L["evt"])
    g.call(m_evt_type, 1)
    g.stloc(L["etype"])

    # ---- config cache: lan dau doc PlayerPrefs, sau do dung static field ----
    g.emit("Ldsfld", f_init)
    g.branch("Brtrue", "cfg_load")
    for key, loc in CFG_KEYS:
        getint(key, 0)
        g.emit("Stsfld", f_cfg[loc])
    g.call(m_scr_w, 0)
    g.emit("Stsfld", f_sw)
    g.call(m_scr_h, 0)
    g.emit("Stsfld", f_sh)
    g.call(m_time_frame, 0)
    g.emit("Stsfld", f_cfgfr)
    g.ldc_i4(1)
    g.emit("Stsfld", f_init)
    g.branch("Br", "cfg_loaded")
    g.label("cfg_load")
    for key, loc in CFG_KEYS:
        g.emit("Ldsfld", f_cfg[loc])
        g.stloc(L[loc])
    g.emit("Ldsfld", f_sw)
    g.stloc(L["sw"])
    g.emit("Ldsfld", f_sh)
    g.stloc(L["sh"])
    g.label("cfg_loaded")

    def calc_mmx() -> None:
        # mmx = 430 + opos * 620
        g.ldc_i4(430)
        g.ldloc(L["opos"])
        g.ldc_i4(620)
        g.emit("Mul")
        g.emit("Add")
        g.stloc(L["mmx"])

    calc_mmx()

    # ---- click handling (MouseDown == 0) ----
    g.ldloc(L["etype"])
    g.branch("Brtrue", "click_done")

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

    # FAB: x in [sw-56, sw-4], y in [sh/2-146, sh/2-90] (tranh nut game ben phai)
    g.ldloc(L["mx"]); g.ldloc(L["sw"]); g.ldc_i4(56); g.emit("Sub"); g.emit("Clt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["sw"]); g.ldc_i4(4); g.emit("Sub"); g.emit("Cgt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["sh"]); g.ldc_i4(2); g.emit("Div"); g.ldc_i4(146); g.emit("Sub"); g.stloc(L["tmp"])
    g.ldloc(L["my"]); g.ldloc(L["tmp"]); g.emit("Clt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["tmp"]); g.ldc_i4(56); g.emit("Add"); g.stloc(L["tmp"])
    g.ldloc(L["my"]); g.ldloc(L["tmp"]); g.emit("Cgt")
    g.branch("Brtrue", "fab_hit_end")
    g.ldloc(L["omenu"])
    g.branch("Brtrue", "fab_off")
    g.ldstr("koi_menu"); g.ldc_i4(1); g.call(set_, 2)
    g.ldc_i4(1); g.stloc(L["omenu"])
    g.ldc_i4(1); g.emit("Stsfld", f_cfg["omenu"])
    g.branch("Br", "fab_save")
    g.label("fab_off")
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.label("fab_save")
    g.call(save, 0)
    g.branch("Br", "click_done")
    g.label("fab_hit_end")

    # menu dang an -> bo qua click menu
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "click_done")

    # nut thu gon header (lon hon): mx in [mmx+428, mmx+476], my in [16,50]
    g.ldloc(L["my"]); g.ldc_i4(16); g.emit("Clt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["my"]); g.ldc_i4(50); g.emit("Cgt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(428); g.emit("Add"); g.emit("Clt")
    g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(476); g.emit("Add"); g.emit("Cgt")
    g.branch("Brtrue", "min_hit_end")
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.call(save, 0)
    g.branch("Br", "click_done")
    g.label("min_hit_end")

    # tabs: my in [54,88]
    g.ldloc(L["my"])
    g.ldc_i4(54)
    g.emit("Clt")
    g.branch("Brtrue", "tabs_done")
    g.ldloc(L["my"])
    g.ldc_i4(88)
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
    g.ldloc(L["tmp"])
    g.emit("Stsfld", f_cfg["tab"])
    g.label("tabs_done")

    # rows: my in [96,312], mx in [mmx+8, mmx+472], row = (my-96)/44
    g.ldloc(L["my"])
    g.ldc_i4(96)
    g.emit("Clt")
    g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"])
    g.ldc_i4(312)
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
    g.ldc_i4(96)
    g.emit("Sub")
    g.ldc_i4(44)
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
        g.ldc_i4(0)
        g.emit("Stsfld", f_cfg[loc_name])
        g.branch("Br", f"tg_{key}_done")
        g.label(f"tg_{key}_on")
        g.ldstr(key)
        g.ldc_i4(1)
        g.call(set_, 2)
        g.ldc_i4(1)
        g.stloc(L[loc_name])
        g.ldc_i4(1)
        g.emit("Stsfld", f_cfg[loc_name])
        g.label(f"tg_{key}_done")
        g.call(save, 0)

    # tab 0: 4 rows
    g.ldloc(L["tab"])
    g.branch("Brtrue", "not_tab0")
    for row, (key, loc_name) in enumerate((("koi_esp", "esp"), ("koi_o_box", "obox"),
                                           ("koi_o_icon", "oicon"), ("koi_o_name", "oname"),
                                           ("koi_o_mm", "omm"))):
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
    g.branch("Brtrue", "t2_not0")
    g.ldstr("koi_o_pos")
    g.ldc_i4(0)
    g.call(get, 2)
    g.branch("Brfalse", "pos_is0")
    g.ldstr("koi_o_pos")
    g.ldc_i4(0)
    g.call(set_, 2)
    g.ldc_i4(0)
    g.stloc(L["opos"])
    g.ldc_i4(0)
    g.emit("Stsfld", f_cfg["opos"])
    g.branch("Br", "pos_done")
    g.label("pos_is0")
    g.ldstr("koi_o_pos")
    g.ldc_i4(1)
    g.call(set_, 2)
    g.ldc_i4(1)
    g.stloc(L["opos"])
    g.ldc_i4(1)
    g.emit("Stsfld", f_cfg["opos"])
    g.label("pos_done")
    g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("t2_not0")
    g.ldloc(L["tmp"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "rows_done")
    # row 2: an menu
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("rows_done")
    g.label("click_done")

    # ---- chi ve o Repaint; cac event khac thoat ngay ----
    g.ldloc(L["etype"])
    g.ldc_i4(7)
    g.emit("Ceq")
    g.branch("Brfalse", "ongui_ret")

    # frame hien tai (dung cho refresh dinh ky)
    g.call(m_time_frame, 0)
    g.stloc(L["frame"])

    # refresh prefs moi 120 frame (~2s) de dong bo thay doi tu ngoai
    g.ldloc(L["frame"])
    g.emit("Ldsfld", f_cfgfr)
    g.emit("Sub")
    g.ldc_i4(120)
    g.emit("Clt")
    g.branch("Brtrue", "cfg_upd_done")
    for key, loc in CFG_KEYS:
        getint(key, 0)
        g.stloc(L[loc])
        g.ldloc(L[loc])
        g.emit("Stsfld", f_cfg[loc])
    g.ldloc(L["frame"])
    g.emit("Stsfld", f_cfgfr)
    calc_mmx()
    g.label("cfg_upd_done")

    # ---- texture trang co san (cache tinh) ----
    g.emit("Ldsfld", f_white)
    g.branch("Brtrue", "tex_ok")
    g.call(m_tex_white, 0)
    g.emit("Stsfld", f_white)
    g.label("tex_ok")
    g.emit("Ldsfld", f_white)
    g.stloc(L["tex"])

    # ---- styles: tao 1 lan duy nhat, cache static (khong new GUIStyle moi frame) ----
    g.emit("Ldsfld", f_stinit)
    g.branch("Brtrue", "st_ok")
    g.call(m_gui_skin, 0)
    g.stloc(L["skin"])
    g.ldloc(L["skin"])
    g.call(m_skin_label, 1)
    g.stloc(L["base"])

    for nm, size, fstyle, align in STYLE_SPECS:
        g.ldloc(L["base"])
        g.newobj(m_style_ctor, 1)
        g.stloc(L[nm])
        g.ldloc(L[nm])
        g.ldc_i4(size)
        g.call(m_style_font, 2)
        if fstyle:
            g.ldloc(L[nm])
            g.ldc_i4(fstyle)
            g.call(m_style_fstyle, 2)
        if align >= 0:
            g.ldloc(L[nm])
            g.ldc_i4(align)
            g.call(m_style_align, 2)
        g.ldloc(L[nm])
        g.emit("Stsfld", f_st[nm])
    g.ldc_i4(1)
    g.emit("Stsfld", f_stinit)
    g.label("st_ok")
    for nm, _, _, _ in STYLE_SPECS:
        g.emit("Ldsfld", f_st[nm])
        g.stloc(L[nm])

    # ---- colors: tao 1 lan, cache static (khong new Color moi lan ve) ----
    g.emit("Ldsfld", f_colinit)
    g.branch("Brtrue", "col_ok")
    for col in _COLORS:
        for x in col:
            g.ldc_r4(float(x))
        g.newobj(m_color_ctor, 4)
        g.emit("Stsfld", f_col[col])
    g.ldc_i4(1)
    g.emit("Stsfld", f_colinit)
    g.label("col_ok")

    D = Draw(g, L["tex"], m_rect_ctor, m_color_ctor, m_gui_setcolor, m_gui_drawtex,
             m_label_style, m_i2s, m_concat, color_map=f_col)

    # =====================================================================
    # 4) ESP
    # =====================================================================
    g.ldloc(L["esp"])
    g.branch("Brfalse", "esp_done")

    # camera cache: Camera.main rat dat, chi refresh moi 120 frame
    g.emit("Ldsfld", f_cam)
    g.branch("Brfalse", "cam_reload")
    g.ldloc(L["frame"])
    g.emit("Ldsfld", f_camfr)
    g.emit("Sub")
    g.ldc_i4(120)
    g.emit("Clt")
    g.branch("Brtrue", "cam_ready")
    g.label("cam_reload")
    g.call(m_cam_main, 0)
    g.stloc(L["cam"])
    g.ldloc(L["cam"])
    g.branch("Brfalse", "cam_store_done")
    g.ldloc(L["cam"])
    g.emit("Stsfld", f_cam)
    g.ldloc(L["frame"])
    g.emit("Stsfld", f_camfr)
    g.label("cam_store_done")
    g.label("cam_ready")
    g.emit("Ldsfld", f_cam)
    g.stloc(L["cam"])
    g.ldloc(L["cam"])
    g.branch("Brfalse", "esp_done")

    g.call(m_kf_am, 0)
    g.stloc(L["am"])
    g.ldloc(L["am"])
    g.branch("Brfalse", "esp_done")
    # (da bo tam ngam giua man hinh)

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
        # pos + W2S: uu tien Transform cua model (khop voi nhan vat dang render),
        # fallback ve vi tri logic neu transform chua co.
        g.ldloc(L["actor"])
        g.emit("Ldfld", f_mytr)
        g.stloc(L["tr"])
        g.ldloc(L["tr"])
        g.branch("Brfalse", f"{tag_name}_pos_fb")
        g.ldloc(L["tr"])
        g.call(m_tr_pos, 1)
        g.stloc(L["vec3"])
        g.branch("Br", f"{tag_name}_pos_done")
        g.label(f"{tag_name}_pos_fb")
        g.ldloc(L["actor"])
        g.call(m_al_pos, 1)
        g.stloc(L["vec3"])
        g.label(f"{tag_name}_pos_done")
        # ---------------- ESP MINIMAP (icon that tren ban do nho) ----------------
        if is_hero:
            g.ldloc(L["omm"])
            g.branch("Brfalse", f"{tag_name}_mmdone")
            g.ldloc(L["actor"])
            g.call(m_al_cfg, 1)
            g.stloc(L["cfg"])
            g.emit("Ldnull")
            g.stloc(L["p_tex"])
            for si, (fci, fti, fri) in enumerate(mm_slots):
                g.emit("Ldsfld", fci)
                g.branch("Brfalse", f"{tag_name}_mmtry{si}")
                g.emit("Ldsfld", fci)
                g.ldloc(L["cfg"])
                g.emit("Ceq")
                g.branch("Brtrue", f"{tag_name}_mmhit{si}")
                g.branch("Br", f"{tag_name}_mmskip{si}")
                g.label(f"{tag_name}_mmtry{si}")
                g.ldloc(L["cfg"])
                g.emit("Conv_U4")
                g.call(m_cui_sq, 1)
                g.stloc(L["p_sq"])
                g.ldloc(L["p_sq"])
                g.branch("Brtrue", f"{tag_name}_mmsqok{si}")
                g.branch("Br", f"{tag_name}_mmfail{si}")
                g.label(f"{tag_name}_mmsqok{si}")
                g.ldloc(L["p_sq"])
                g.ldc_i4(1)
                g.ldc_i4(0)
                g.call(m_cui_prefab, 3)
                g.stloc(L["p_pf"])
                g.ldloc(L["p_pf"])
                g.branch("Brtrue", f"{tag_name}_mmpfok{si}")
                g.branch("Br", f"{tag_name}_mmfail{si}")
                g.label(f"{tag_name}_mmpfok{si}")
                g.ldloc(L["p_pf"])
                g.call(m_cui_spr, 1)
                g.stloc(L["p_spr"])
                g.ldloc(L["p_spr"])
                g.branch("Brtrue", f"{tag_name}_mmspok{si}")
                g.branch("Br", f"{tag_name}_mmfail{si}")
                g.label(f"{tag_name}_mmspok{si}")
                g.ldloc(L["p_spr"])
                g.call(m_spr_tex, 1)
                g.stloc(L["p_tex"])
                g.ldloc(L["p_tex"])
                g.branch("Brtrue", f"{tag_name}_mmtxok{si}")
                g.branch("Br", f"{tag_name}_mmfail{si}")
                g.label(f"{tag_name}_mmtxok{si}")
                g.ldloc(L["p_tex"])
                g.call(m_tex_w, 1)
                g.stloc(L["p_tw"])
                g.ldloc(L["p_tex"])
                g.call(m_tex_h, 1)
                g.stloc(L["p_th"])
                g.ldloc(L["p_spr"])
                g.call(m_spr_trect, 1)
                g.stloc(L["p_rect"])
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
                g.ldloc(L["p_tex"]); g.emit("Stsfld", fti)
                g.ldloc(L["p_uv"]); g.emit("Stsfld", fri)
                g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
                g.branch("Br", f"{tag_name}_mmloaded")
                g.label(f"{tag_name}_mmfail{si}")
                g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
                g.branch("Br", f"{tag_name}_mmloaded")
                g.label(f"{tag_name}_mmskip{si}")
            g.branch("Br", f"{tag_name}_mmloaded")
            for si, (fci, fti, fri) in enumerate(mm_slots):
                g.label(f"{tag_name}_mmhit{si}")
                g.emit("Ldsfld", fti); g.stloc(L["p_tex"])
                g.emit("Ldsfld", fri); g.stloc(L["p_uv"])
                g.branch("Br", f"{tag_name}_mmloaded")
            g.label(f"{tag_name}_mmloaded")

            # toa do GUI: left=91.125, top=55.35, size=182.25; world -> [0..1] = w/109 + 0.5
            g.ldc_r4(91.125)
            g.ldc_r4(0.5)
            g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x)
            g.ldc_r4(0.009174312); g.emit("Mul"); g.emit("Add")
            g.ldc_r4(182.25); g.emit("Mul"); g.emit("Add")
            g.stloc(L["gx1"])
            g.ldc_r4(55.35)
            g.ldc_r4(0.5)
            g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z)
            g.ldc_r4(0.009174312); g.emit("Mul"); g.emit("Sub")
            g.ldc_r4(182.25); g.emit("Mul"); g.emit("Add")
            g.stloc(L["gy1"])
            # clamp trong minimap
            g.ldloc(L["gx1"]); g.ldc_r4(102.0); g.emit("Clt")
            g.branch("Brfalse", f"{tag_name}_mmx1")
            g.ldc_r4(102.0); g.stloc(L["gx1"]); g.branch("Br", f"{tag_name}_mmx2")
            g.label(f"{tag_name}_mmx1")
            g.ldloc(L["gx1"]); g.ldc_r4(262.5); g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_mmx2")
            g.ldc_r4(262.5); g.stloc(L["gx1"])
            g.label(f"{tag_name}_mmx2")
            g.ldloc(L["gy1"]); g.ldc_r4(66.5); g.emit("Clt")
            g.branch("Brfalse", f"{tag_name}_mmy1")
            g.ldc_r4(66.5); g.stloc(L["gy1"]); g.branch("Br", f"{tag_name}_mmy2")
            g.label(f"{tag_name}_mmy1")
            g.ldloc(L["gy1"]); g.ldc_r4(226.5); g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_mmy2")
            g.ldc_r4(226.5); g.stloc(L["gy1"])
            g.label(f"{tag_name}_mmy2")
            # nen toi + vien do
            ex = ("l", L["gx1"])
            ey = ("l", L["gy1"])
            D.fill(("sub", ex, 11.0), ("sub", ey, 11.0), 22, 22, (0.02, 0.03, 0.05, 0.86))
            D.frame(("sub", ex, 11.0), ("sub", ey, 11.0), 22, 22, 1.6, c_edge)
            g.ldloc(L["p_tex"])
            g.branch("Brfalse", f"{tag_name}_mmnotex")
            D.set_color((1.0, 1.0, 1.0, 1.0))
            g.ldloc(L["gx1"]); g.ldc_r4(9.0); g.emit("Sub")
            g.ldloc(L["gy1"]); g.ldc_r4(9.0); g.emit("Sub")
            g.ldc_r4(18.0)
            g.ldc_r4(18.0)
            g.newobj(m_rect_ctor, 4)
            g.stloc(L["p_pos"])
            g.ldloc(L["p_pos"])
            g.ldloc(L["p_tex"])
            g.ldloc(L["p_uv"])
            g.call(m_gui_drawtc, 3)
            g.branch("Br", f"{tag_name}_mmnotex_end")
            g.label(f"{tag_name}_mmnotex")
            D.fill(("sub", ex, 4.0), ("sub", ey, 4.0), 8, 8, c_edge)
            g.label(f"{tag_name}_mmnotex_end")
            g.label(f"{tag_name}_mmdone")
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

        # hero: cfg + icon cache + hp (quai khong doc HP de giam tai)
        if is_hero:
            g.ldloc(L["actor"])
            g.call(m_al_cfg, 1)
            g.stloc(L["cfg"])
            # ---- icon cache: 4 slot tinh, nap 1 lan theo cfg (khong ghi prefs) ----
            g.emit("Ldnull"); g.stloc(L["p_tex"])
            for si, (fci, fti, fri) in enumerate(ic_slots):
                g.emit("Ldsfld", fci)
                g.branch("Brfalse", f"hero_ic_try{si}")
                g.emit("Ldsfld", fci)
                g.ldloc(L["cfg"])
                g.emit("Ceq")
                g.branch("Brtrue", f"hero_ic_hit{si}")
                g.branch("Br", f"hero_ic_skip{si}")
                g.label(f"hero_ic_try{si}")
                g.ldloc(L["cfg"])
                g.emit("Conv_U4")
                g.call(m_cui_sq, 1)
                g.stloc(L["p_sq"])
                g.ldloc(L["p_sq"])
                g.branch("Brtrue", f"hero_ic_sqok{si}")
                g.branch("Br", f"hero_ic_fail{si}")
                g.label(f"hero_ic_sqok{si}")
                g.ldloc(L["p_sq"])
                g.ldc_i4(1)
                g.ldc_i4(0)
                g.call(m_cui_prefab, 3)
                g.stloc(L["p_pf"])
                g.ldloc(L["p_pf"])
                g.branch("Brtrue", f"hero_ic_pfok{si}")
                g.branch("Br", f"hero_ic_fail{si}")
                g.label(f"hero_ic_pfok{si}")
                g.ldloc(L["p_pf"])
                g.call(m_cui_spr, 1)
                g.stloc(L["p_spr"])
                g.ldloc(L["p_spr"])
                g.branch("Brtrue", f"hero_ic_spok{si}")
                g.branch("Br", f"hero_ic_fail{si}")
                g.label(f"hero_ic_spok{si}")
                g.ldloc(L["p_spr"])
                g.call(m_spr_tex, 1)
                g.stloc(L["p_tex"])
                g.ldloc(L["p_tex"])
                g.branch("Brtrue", f"hero_ic_txok{si}")
                g.branch("Br", f"hero_ic_fail{si}")
                g.label(f"hero_ic_txok{si}")
                g.ldloc(L["p_tex"])
                g.call(m_tex_w, 1)
                g.stloc(L["p_tw"])
                g.ldloc(L["p_tex"])
                g.call(m_tex_h, 1)
                g.stloc(L["p_th"])
                g.ldloc(L["p_spr"])
                g.call(m_spr_trect, 1)
                g.stloc(L["p_rect"])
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
                g.ldloc(L["p_tex"]); g.emit("Stsfld", fti)
                g.ldloc(L["p_uv"]); g.emit("Stsfld", fri)
                g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
                g.branch("Br", "hero_ic_done")
                g.label(f"hero_ic_fail{si}")
                g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
                g.branch("Br", "hero_ic_done")
                g.label(f"hero_ic_skip{si}")
            g.branch("Br", "hero_ic_done")
            for si, (fci, fti, fri) in enumerate(ic_slots):
                g.label(f"hero_ic_hit{si}")
                g.emit("Ldsfld", fti); g.stloc(L["p_tex"])
                g.emit("Ldsfld", fri); g.stloc(L["p_uv"])
                g.branch("Br", "hero_ic_done")
            g.label("hero_ic_done")
            # HP: doc 1 lan, khong ghi debug prefs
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

        # ---- nhanh: trong man hinh hay ngoai ----
        # Da bo hoan toan badge chi huong ngoai man hinh: dich ngoai khung hinh thi bo qua.
        g.ldloc(L["inside"])
        g.branch("Brtrue", f"{tag_name}_inview")
        g.branch("Br", f"{tag_name}_loop")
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

        # (da bo duong noi toi dich)
        if not is_hero:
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
            cyc = ("sub", sy, bh / 2.0)
            # ---- KHUNG + GOC + THANH HP (giam manh so lenh ve moi frame) ----
            g.ldloc(L["obox"])
            g.branch("Brfalse", f"{tag_name}_nobox")
            # 1 nen mo (gop gradient cu)
            D.fill(x0, y0, bw, bh, (0.02, 0.025, 0.04, 0.32))
            # khung ngoai (set mau 1 lan, 4 canh)
            D.frame(x0, y0, bw, bh, 1.8, c_edge)
            # 4 goc nho (set mau 1 lan)
            D.set_color(c_corner)
            D.fill_raw(("sub", x0, 2.0), ("sub", y0, 2.0), 7, 7)
            D.fill_raw(("sub", x1, 5.0), ("sub", y0, 2.0), 7, 7)
            D.fill_raw(("sub", x0, 2.0), ("sub", y1, 5.0), 7, 7)
            D.fill_raw(("sub", x1, 5.0), ("sub", y1, 5.0), 7, 7)
            # thanh HP: nen + mau (khong vien/glow)
            g.ldloc(L["hpt"])
            g.branch("Brfalse", f"{tag_name}_nohp")
            D.fill(x0, ("sub", y0, 12.0), bw, 8, (0.03, 0.03, 0.05, 0.90))
            g.ldloc(L["hp"])
            g.emit("Conv_R4")
            g.ldloc(L["hpt"])
            g.emit("Conv_R4")
            g.emit("Div")
            g.stloc(L["tmpf"])
            g.ldloc(L["tmpf"]); g.ldc_r4(1.0); g.emit("Cgt")
            g.branch("Brfalse", f"{tag_name}_ratio_ok")
            g.ldc_r4(1.0); g.stloc(L["tmpf"])
            g.label(f"{tag_name}_ratio_ok")
            w_hp = ("mul", ("l", L["tmpf"]), bw - 4.0)
            g.ldloc(L["tmpf"]); g.ldc_r4(0.5); g.emit("Cgt"); g.branch("Brfalse", f"{tag_name}_hp_mid")
            D.fill(("add", x0, 2.0), ("sub", y0, 10.0), w_hp, 4, (0.20, 0.95, 0.45, 1.0))
            g.branch("Br", f"{tag_name}_hp_col_done")
            g.label(f"{tag_name}_hp_mid")
            g.ldloc(L["tmpf"]); g.ldc_r4(0.25); g.emit("Cgt"); g.branch("Brfalse", f"{tag_name}_hp_low")
            D.fill(("add", x0, 2.0), ("sub", y0, 10.0), w_hp, 4, (1.0, 0.82, 0.22, 1.0))
            g.branch("Br", f"{tag_name}_hp_col_done")
            g.label(f"{tag_name}_hp_low")
            D.fill(("add", x0, 2.0), ("sub", y0, 10.0), w_hp, 4, (1.0, 0.26, 0.26, 1.0))
            g.label(f"{tag_name}_hp_col_done")
            g.label(f"{tag_name}_nohp")
            g.label(f"{tag_name}_nobox")

            # ---- ICON TUONG O GIUA KHUNG ----
            g.ldloc(L["oicon"])
            g.branch("Brfalse", f"{tag_name}_icon_done")
            g.ldloc(L["p_tex"])
            g.branch("Brfalse", f"{tag_name}_ic_txt")
            # dat GUI.color = trang de icon that hien dung mau (khong bi nhuom do)
            D.set_color((1.0, 1.0, 1.0, 1.0))
            g.ldloc(L["sx"]); g.ldc_r4(24.0); g.emit("Sub")
            g.ldloc(L["sy"]); g.ldc_r4(bh / 2.0 + 24.0); g.emit("Sub")
            g.ldc_r4(48.0)
            g.ldc_r4(48.0)
            g.newobj(m_rect_ctor, 4)
            g.stloc(L["p_pos"])
            g.ldloc(L["p_pos"])
            g.ldloc(L["p_tex"])
            g.ldloc(L["p_uv"])
            g.call(m_gui_drawtc, 3)
            g.branch("Br", f"{tag_name}_icon_done")
            g.label(f"{tag_name}_ic_txt")
            D.fill(("sub", sx, 20.0), ("sub", cyc, 20.0), 40, 40, c_icon_bg)
            D.label(("sub", sx, 20.0), ("sub", cyc, 10.0), 40, 20, icon_txt, L["st_center"], c_icon)
            g.label(f"{tag_name}_icon_done")

            # ---- TEN + KHOANG CACH + HP TEXT ----
            g.ldloc(L["oname"])
            g.branch("Brfalse", f"{tag_name}_noname")
            g.ldloc(L["z"])
            g.emit("Conv_I4")
            g.stloc(L["zdist"])
            D.cat([c_prefix, ("int", L["cfg"]), " · ", ("int", L["zdist"]), "m"])
            g.stloc(L["lblname"])
            D.fill(("sub", sx, 82.0), ("sub", y0, 38.0), 164, 22, (0.02, 0.03, 0.05, 0.80))
            D.label_var(("sub", sx, 82.0), ("sub", y0, 37.0), 164, 20, L["lblname"], L["st_center"], c_name)
            g.ldloc(L["hpt"])
            g.branch("Brfalse", f"{tag_name}_nohptxt")
            D.cat([("f2i", L["hp"]), "/", ("f2i", L["hpt"])])
            g.stloc(L["lblname"])
            D.fill(("sub", sx, 34.0), ("add", sy, 3.0), 68, 15, (0.02, 0.03, 0.05, 0.62))
            D.label_var(("sub", sx, 34.0), ("add", sy, 4.0), 68, 14, L["lblname"], L["st_micro"], (1, 1, 1, 0.95))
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
    # 3) VE MENU (an/hien bang omenu)
    # =====================================================================
    mx_e = ("i", L["mmx"])
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "menu_done")

    # bong + vien phat sang + than panel
    D.fill(("sub", mx_e, 4.0), 12, 488, 356, (0.0, 0.0, 0.0, 0.35))
    D.frame(("sub", mx_e, 2.0), 14, 484, 352, 2.0, (0.0, 0.65, 0.95, 0.16))
    D.fill(mx_e, 16, 480, 348, (0.035, 0.048, 0.075, 0.95))
    D.frame(mx_e, 16, 480, 348, 1.5, (0.0, 0.72, 1.0, 0.72))

    # header gradient 3 dai + vach sang
    D.fill(("add", mx_e, 2), 18, 476, 32, (0.02, 0.13, 0.25, 0.96))
    D.fill(("add", mx_e, 2), 18, 476, 22, (0.03, 0.22, 0.40, 0.96))
    D.fill(("add", mx_e, 2), 18, 476, 12, (0.05, 0.34, 0.58, 0.96))
    D.fill(("add", mx_e, 2), 48, 476, 2, (0.35, 0.88, 1.0, 0.92))
    D.fill(("add", mx_e, 12), 24, 4, 20, (0.25, 0.95, 1.0, 1.0))
    D.label(("add", mx_e, 24), 21, 220, 28, "KOI CHEAT", L["st_title"], (1, 1, 1, 1))
    D.label(("add", mx_e, 280), 26, 140, 20, "v4.1 · IFIX", L["st_right"], (0.78, 0.92, 1.0, 0.95))
    # status dot
    g.ldloc(L["esp"])
    g.branch("Brfalse", "dot_off")
    D.fill(("add", mx_e, 430), 29, 13, 13, (0.25, 1.0, 0.55, 0.18))
    D.fill(("add", mx_e, 432), 31, 9, 9, (0.25, 1.0, 0.55, 1.0))
    g.branch("Br", "dot_done")
    g.label("dot_off")
    D.fill(("add", mx_e, 430), 29, 13, 13, (1.0, 0.35, 0.35, 0.18))
    D.fill(("add", mx_e, 432), 31, 9, 9, (1.0, 0.35, 0.35, 1.0))
    g.label("dot_done")
    # nut thu gon header (32x26) - dau X ro rang
    D.fill(("add", mx_e, 436), 18, 36, 30, (0.0, 0.24, 0.42, 0.95))
    D.frame(("add", mx_e, 436), 18, 36, 30, 1.0, (0.35, 0.88, 1.0, 0.85))
    D.label(("add", mx_e, 436), 21, 36, 24, "×", L["st_center"], (1, 1, 1, 0.98))

    # tabs
    tab_names = ["TƯỚNG", "QUÁI", "CÀI ĐẶT"]
    for i, tn in enumerate(tab_names):
        tx = ("add", mx_e, i * 160)
        g.ldloc(L["tab"])
        g.ldc_i4(i)
        g.emit("Ceq")
        g.branch("Brfalse", f"tab{i}_off")
        D.fill(tx, 54, 160, 34, (0.0, 0.52, 0.88, 0.96))
        D.fill(tx, 54, 160, 14, (0.10, 0.66, 0.98, 0.96))
        D.fill(tx, 86, 160, 2.5, (0.62, 0.96, 1.0, 1.0))
        D.label(tx, 59, 160, 24, tn, L["st_tab"], (1, 1, 1, 1))
        g.branch("Br", f"tab{i}_done")
        g.label(f"tab{i}_off")
        D.fill(tx, 54, 160, 34, (0.085, 0.11, 0.155, 0.94))
        D.fill(tx, 87, 160, 1.0, (0.20, 0.27, 0.36, 0.85))
        D.label(tx, 59, 160, 24, tn, L["st_tab"], (0.58, 0.66, 0.75, 0.95))
        g.label(f"tab{i}_done")

    row_uid = [0]

    def draw_row(idx: int, title: str, on_loc: str) -> None:
        y = 96 + idx * 44
        uid = row_uid[0]
        row_uid[0] += 1
        g.ldloc(L[on_loc])
        g.branch("Brfalse", f"row{uid}_off")
        D.fill(("add", mx_e, 8), y, 464, 40, (0.075, 0.12, 0.175, 0.96))
        D.fill(("add", mx_e, 8), y, 4, 40, (0.0, 0.85, 1.0, 0.95))
        D.fill(("add", mx_e, 8), y, 464, 1, (1.0, 1.0, 1.0, 0.05))
        D.label(("add", mx_e, 24), y + 9, 300, 22, title, L["st_lbl"], (0.95, 0.98, 1.0, 1.0))
        D.label(("add", mx_e, 330), y + 9, 68, 22, "BẬT", L["st_val"], (0.35, 1.0, 0.55, 1.0))
        D.fill(("add", mx_e, 414), y + 12, 46, 16, (0.0, 0.25, 0.38, 0.85))
        D.fill(("add", mx_e, 416), y + 14, 42, 12, (0.0, 0.62, 0.95, 0.98))
        D.fill(("add", mx_e, 442), y + 13, 14, 14, (1.0, 1.0, 1.0, 0.98))
        g.branch("Br", f"row{uid}_done")
        g.label(f"row{uid}_off")
        D.fill(("add", mx_e, 8), y, 464, 40, (0.06, 0.075, 0.10, 0.92))
        D.fill(("add", mx_e, 8), y, 4, 40, (0.28, 0.33, 0.40, 0.90))
        D.label(("add", mx_e, 24), y + 9, 300, 22, title, L["st_lbl"], (0.60, 0.66, 0.74, 0.95))
        D.label(("add", mx_e, 330), y + 9, 68, 22, "TẮT", L["st_val"], (1.0, 0.44, 0.44, 0.95))
        D.fill(("add", mx_e, 414), y + 12, 46, 16, (0.10, 0.12, 0.16, 0.92))
        D.fill(("add", mx_e, 416), y + 14, 42, 12, (0.17, 0.20, 0.25, 0.95))
        D.fill(("add", mx_e, 418), y + 13, 14, 14, (0.55, 0.60, 0.68, 0.98))
        g.label(f"row{uid}_done")

    # tab 0: 4 rows
    g.ldloc(L["tab"])
    g.branch("Brtrue", "content_not0")
    draw_row(0, "ESP TƯỚNG", "esp")
    draw_row(1, "KHUNG + MÁU", "obox")
    draw_row(2, "ICON TƯỚNG", "oicon")
    draw_row(3, "TÊN + KHOẢNG CÁCH", "oname")
    draw_row(4, "ESP MINIMAP", "omm")
    g.branch("Br", "content_done")
    g.label("content_not0")
    # tab 1: placeholder
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not1")
    D.fill(("add", mx_e, 120), 128, 240, 120, (0.06, 0.08, 0.11, 0.85))
    D.frame(("add", mx_e, 120), 128, 240, 120, 1.0, (0.22, 0.30, 0.40, 0.85))
    D.label(("add", mx_e, 120), 140, 240, 30, "ESP QUÁI / LÍNH", L["st_hdr"], (0.78, 0.84, 0.92, 0.95))
    D.fill(("add", mx_e, 170), 174, 140, 20, (0.0, 0.30, 0.48, 0.75))
    D.frame(("add", mx_e, 170), 174, 140, 20, 1.0, (0.25, 0.80, 1.0, 0.55))
    D.label(("add", mx_e, 170), 176, 140, 18, "SẮP RA MẮT", L["st_center"], (0.70, 0.95, 1.0, 0.98))
    D.label(("add", mx_e, 120), 208, 240, 20, "Bản này ưu tiên hoàn thiện ESP tướng địch.", L["st_small"], (0.55, 0.62, 0.72, 0.95))
    g.branch("Br", "content_done")
    g.label("content_not1")
    # tab 2: cai dat
    y0 = 96
    D.fill(("add", mx_e, 8), y0, 464, 40, (0.075, 0.12, 0.175, 0.96))
    D.fill(("add", mx_e, 8), y0, 4, 40, (0.0, 0.85, 1.0, 0.95))
    D.label(("add", mx_e, 24), y0 + 9, 300, 22, "VỊ TRÍ MENU", L["st_lbl"], (0.95, 0.98, 1.0, 1.0))
    g.ldloc(L["opos"])
    g.branch("Brfalse", "pos_center")
    D.label(("add", mx_e, 300), y0 + 9, 160, 22, "PHẢI", L["st_val"], (0.35, 1.0, 0.55, 1.0))
    g.branch("Br", "pos_txt_done")
    g.label("pos_center")
    D.label(("add", mx_e, 300), y0 + 9, 160, 22, "GIỮA", L["st_val"], (0.35, 1.0, 0.55, 1.0))
    g.label("pos_txt_done")
    D.fill(("add", mx_e, 8), y0 + 44, 464, 40, (0.06, 0.075, 0.10, 0.92))
    D.fill(("add", mx_e, 8), y0 + 44, 4, 40, (0.28, 0.33, 0.40, 0.90))
    D.label(("add", mx_e, 24), y0 + 53, 300, 22, "PHIÊN BẢN", L["st_lbl"], (0.60, 0.66, 0.74, 0.95))
    D.label(("add", mx_e, 300), y0 + 53, 160, 22, "4.1 · IFIX", L["st_val"], (0.65, 0.74, 0.84, 0.95))
    D.fill(("add", mx_e, 8), y0 + 88, 464, 40, (0.06, 0.075, 0.10, 0.92))
    D.fill(("add", mx_e, 8), y0 + 88, 4, 40, (0.28, 0.33, 0.40, 0.90))
    D.label(("add", mx_e, 24), y0 + 97, 300, 22, "ẨN MENU", L["st_lbl"], (0.75, 0.82, 0.90, 0.95))
    D.label(("add", mx_e, 300), y0 + 97, 160, 22, "BẤM", L["st_val"], (0.0, 0.85, 1.0, 0.95))
    g.label("content_done")

    # footer
    D.fill(("add", mx_e, 8), 322, 464, 1.0, (0.16, 0.22, 0.30, 0.85))
    D.label(("add", mx_e, 14), 329, 250, 16, "Hotfix IFix · bảng điều khiển trong trận", L["st_small"], (0.50, 0.58, 0.66, 0.90))
    D.label(("add", mx_e, 250), 329, 220, 16, "BẤM NÚT BÊN PHẢI: ẨN / HIỆN", L["st_small_r"], (0.45, 0.78, 0.95, 0.90))
    g.label("menu_done")

    # =====================================================================
    # 4) FAB bat/tat menu (luon hien, tren ben phai, to hon)
    # =====================================================================
    g.ldloc(L["sw"]); g.ldc_i4(52); g.emit("Sub"); g.stloc(L["fx"])
    g.ldloc(L["sh"]); g.ldc_i4(2); g.emit("Div"); g.ldc_i4(142); g.emit("Sub"); g.stloc(L["fy"])
    fx_i = ("i", L["fx"])
    fy_i = ("i", L["fy"])
    D.fill(("sub", fx_i, 3.0), ("sub", fy_i, 3.0), 46, 54, (0.0, 0.72, 1.0, 0.12))
    D.fill(fx_i, fy_i, 40, 48, (0.035, 0.048, 0.075, 0.93))
    D.frame(fx_i, fy_i, 40, 48, 1.5, (0.0, 0.72, 1.0, 0.80))
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "fab_draw_closed")
    # menu dang mo -> ve dau X
    D.label(fx_i, ("add", fy_i, 6.0), 40, 32, "×", L["st_center"], (1.0, 0.95, 0.55, 1.0))
    g.branch("Br", "fab_draw_done")
    g.label("fab_draw_closed")
    D.fill(("add", fx_i, 9.0), ("add", fy_i, 13.0), 22, 3.0, (0.75, 0.96, 1.0, 0.98))
    D.fill(("add", fx_i, 9.0), ("add", fy_i, 22.0), 22, 3.0, (0.75, 0.96, 1.0, 0.98))
    D.fill(("add", fx_i, 9.0), ("add", fy_i, 31.0), 22, 3.0, (0.75, 0.96, 1.0, 0.98))
    g.label("fab_draw_done")

    g.label("ongui_ret")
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
