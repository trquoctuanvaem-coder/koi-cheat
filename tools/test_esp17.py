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
RENDERTEX = "UnityEngine.RenderTexture, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GRAPHICS = "UnityEngine.Graphics, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
VHOST = "Kyrios.VHostLogic, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
LGAM = "NucleusDrive.Logic.LGameActorMgr, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
LHPLAYER = "LHostPlayer, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
LBLOGIC = "NucleusDrive.Logic.LBattleLogic, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
LFEP = "NucleusDrive.Proxy.LFrameworkEditorProxy, Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GAMEPLAYERCENTER = "NucleusDrive.Logic.GameKernal.GamePlayerCenter, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
LPLAYER = "NucleusDrive.Logic.GameKernal.LPlayer, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
LFRAMEWORK = "NucleusDrive.Logic.LFramework, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
TEXFMT = "UnityEngine.TextureFormat, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"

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


def add_koi_menu(b: ic.IFixBinary, tag: str = "esp21") -> None:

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
    t_rt = kh.ensure_type(b, RENDERTEX)
    t_gfx = kh.ensure_type(b, GRAPHICS)
    t_texfmt = kh.ensure_type(b, TEXFMT)
    t_vhost = kh.ensure_type(b, VHOST)
    t_lgam = kh.ensure_type(b, LGAM)
    t_lhp = kh.ensure_type(b, LHPLAYER)
    t_bl = kh.ensure_type(b, LBLOGIC)
    t_lfep = kh.ensure_type(b, LFEP)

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
    t_double = kh.ensure_type(b, "System.Double, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089")
    t_math = kh.ensure_type(b, "System.Math, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089")
    m_math_sqrt = add_em(b, t_math, "Sqrt", [t_double])
    m_pp_setfloat = add_em(b, i_pp, "SetFloat", [t_str, t_single])
    m_pp_getfloat = add_em(b, i_pp, "GetFloat", [t_str, t_single])
    m_al_bvis = add_em(b, t_al, "get_bVisible", [])
    m_vec3_dist = add_em(b, t_vec3, "Distance", [t_vec3, t_vec3])
    m_single_tostr = add_em(b, t_single, "ToString", [t_str])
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
    # --- extern methods cat icon tron (RenderTexture -> Texture2D) ---
    m_gfx_blit = add_em(b, t_gfx, "Blit", [t_tex, t_rt])
    m_rt_temp = add_em(b, t_rt, "GetTemporary", [t_int, t_int, t_int])
    m_rt_rel = add_em(b, t_rt, "ReleaseTemporary", [t_rt])
    m_rt_setactive = add_em(b, t_rt, "set_active", [t_rt])
    m_tex2d_ctor = add_em(b, t_tex2d, ".ctor", [t_int, t_int, t_texfmt, t_bool])
    m_tex2d_read = add_em(b, t_tex2d, "ReadPixels", [t_rect, t_int, t_int])
    m_tex2d_getpx = add_em(b, t_tex2d, "GetPixel", [t_int, t_int])
    m_tex2d_setpx = add_em(b, t_tex2d, "SetPixel", [t_int, t_int, t_color])
    m_tex2d_apply = add_em(b, t_tex2d, "Apply", [])
    m_al_ishostplayer = add_em(b, t_al, "IsHostPlayer", [])
    t_int_arr = kh.ensure_type(b, "System.Int32[], mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089")
    t_str_arr = kh.ensure_type(b, "System.String[], mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089")
    m_str_idx1 = add_em(b, t_str, "IndexOf", [t_str])
    m_str_idx2 = add_em(b, t_str, "IndexOf", [t_str, t_int])
    m_str_sub2 = add_em(b, t_str, "Substring", [t_int, t_int])
    m_str_len = add_em(b, t_str, "get_Length", [])
    m_int_parse = add_em(b, t_int, "Parse", [t_str])
    m_concat3 = add_em(b, t_str, "Concat", [t_str, t_str, t_str])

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
    f_cr = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_color, "r"))
    f_cg = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_color, "g"))
    f_cb = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_color, "b"))
    f_ca = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_color, "a"))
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
    IC_SLOTS = 8
    ic_slots = []
    for i in range(IC_SLOTS):
        fci = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_c{i}", t_int, -1))
        fti = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_t{i}", t_tex, -1))
        ic_slots.append((fci, fti))

    # --- field append (Transform / cache tinh) ---
    f_mytr = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "myTransform"))

    def add_static(name: str, ftype: int) -> int:
        fid = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_log, name, ftype, -1))
        return fid

    f_ic_rr = add_static("koi_s_ic_rr", t_int)
    hp_slots = []
    for i in range(IC_SLOTS):
        fi = add_static(f"koi_hp_i{i}", t_int)
        ft = add_static(f"koi_hp_t{i}", t_int)
        fs = add_static(f"koi_hp_s{i}", t_str)
        hp_slots.append((fi, ft, fs))

    f_cfg: dict[str, int] = {}
    for loc in ("esp", "tab", "obox", "oicon", "oname", "omon", "opos", "omenu", "omm",
                "onovis", "oline", "ohp", "odist", "oring", "owarn", "osum", "ocd",
                "ommm", "omnovis", "omhp", "omdist", "omboss"):
        f_cfg[loc] = add_static(f"koi_s_cfg_{loc}", t_int)
    f_cam_zoom = add_static("koi_s_cam_zoom", t_single)
    f_has_host = add_static("koi_s_has_host", t_int)
    f_hx = add_static("koi_s_hx", t_single)
    f_hz = add_static("koi_s_hz", t_single)
    f_created = add_static("koi_s_created", t_int)
    f_init = add_static("koi_s_init", t_int)
    f_cfgfr = add_static("koi_s_cfgfr", t_int)
    f_stinit = add_static("koi_s_stinit", t_int)
    f_colinit = add_static("koi_s_colinit", t_int)
    f_white = add_static("koi_s_white", t_tex)
    f_cam = add_static("koi_s_cam", t_cam)
    f_camfr = add_static("koi_s_camfr", t_int)
    f_sw = add_static("koi_s_sw", t_int)
    f_sh = add_static("koi_s_sh", t_int)
    f_cur_hero = add_static("koi_s_cur_hero", t_int)
    f_parsed_hero = add_static("koi_s_parsed_hero", t_int)
    f_hero_name = add_static("koi_s_hero_name", t_str)
    f_skin_cnt = add_static("koi_s_skin_cnt", t_int)
    f_skin_pages = add_static("koi_s_skin_pages", t_int)
    f_skin_idxs = add_static("koi_s_skin_idxs", t_int_arr)
    f_skin_names = add_static("koi_s_skin_names", t_str_arr)
    f_hero_scan_fr = add_static("koi_s_hscan_fr", t_int)

    STYLE_SPECS = (
        ("st_lbl", 14, 0, 3),
        ("st_bold", 14, 1, 3),
        ("st_small", 11, 0, 3),
        ("st_small_r", 11, 0, 5),
        ("st_hdr", 19, 1, 3),
        ("st_title", 19, 1, 3),
        ("st_tab", 13, 1, 4),
        ("st_val", 13, 1, 5),
        ("st_center", 13, 0, 4),
        ("st_right", 11, 0, 5),
        ("st_micro", 10, 1, 4),
        ("st_tabn", 13, 0, 4),
        ("st_qtitle", 16, 1, 4),
        ("st_x", 20, 0, 4),
        ("st_hp", 9, 1, 4),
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
    a.emit("Ldsfld", f_created)
    a.branch("Brtrue", "end")
    a.ldc_i4(1)
    a.emit("Stsfld", f_created)
    a.ldstr("KoiOverlay")
    a.newobj(m_go_ctor, 1)
    a.stloc(0)
    a.ldloc(0)
    a.call(m_dontdestroy, 1)
    a.ldloc(0)
    a.call(m_addcomp, 1)
    a.emit("Pop")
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
        "omm", "gx1", "gy1", "st_tabn", "st_qtitle", "st_x", "st_hp",
        "hslot", "hpi", "hpti",
        "ic_sw", "ic_sh", "ic_y", "ic_x", "ic_sx", "ic_sy", "ic_rt", "ic_src", "ic_dst",
        "ic_col", "ic_r", "ic_g", "ic_b", "ic_a", "ic_fx", "ic_fy", "ic_r2",
        "scol", "sidx", "srow", "sel", "rid", "hl",
        "cur_hero", "skin_page", "skin_pages", "skin_cnt", "skin_slot",
        "skin_idx_arr", "skin_nm_arr", "p_cat", "p_pos", "p_eol", "p_line",
        "p_bar", "p_nbar", "p_col1", "p_col2", "p_str", "p_hdr", "p_pglbl", "p_cname",
        "onovis", "ohp", "odist", "oring", "owarn", "osum", "ocd",
        "ommm", "omnovis", "omhp", "omdist", "omboss",
        "cam_zoom", "zoom_str", "dist_f", "hpos", "step_i", "wx", "wy",
    ]
    L = {n: i for i, n in enumerate(names)}
    g = Asm(b, locals_count=len(names) + 2, max_stack=32)

    CFG_KEYS = (("koi_esp", "esp"), ("koi_tab", "tab"), ("koi_o_box", "obox"),
                ("koi_o_icon", "oicon"), ("koi_o_name", "oname"), ("koi_o_mon", "omon"),
                ("koi_o_pos", "opos"), ("koi_menu", "omenu"), ("koi_o_mm", "omm"),
                ("koi_o_novis", "onovis"), ("koi_o_line", "oline"), ("koi_o_hp", "ohp"),
                ("koi_o_dist", "odist"), ("koi_o_ring", "oring"), ("koi_o_warn", "owarn"),
                ("koi_o_sum", "osum"), ("koi_o_cd", "ocd"),
                ("koi_o_m_mm", "ommm"), ("koi_o_m_novis", "omnovis"),
                ("koi_o_m_hp", "omhp"), ("koi_o_m_dist", "omdist"), ("koi_o_m_boss", "omboss"))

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
    g.ldstr("koi_camera_zoom"); g.ldc_r4(1.6); g.call(m_pp_getfloat, 2)
    g.emit("Stsfld", f_cam_zoom)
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
    g.emit("Ldsfld", f_cam_zoom)
    g.stloc(L["cam_zoom"])
    g.emit("Ldsfld", f_sw)
    g.stloc(L["sw"])
    g.emit("Ldsfld", f_sh)
    g.stloc(L["sh"])
    g.label("cfg_loaded")

    def calc_mmx() -> None:
        # menu rong 920: giua = 340, phai = 580
        g.ldc_i4(340)
        g.ldloc(L["opos"])
        g.ldc_i4(240)
        g.emit("Mul")
        g.emit("Add")
        g.stloc(L["mmx"])

    calc_mmx()

    # ---- auto-detect cur_hero + parse catalog khi o tab Trang phuc ----
    g.emit("Ldsfld", f_cur_hero); g.stloc(L["cur_hero"])
    g.ldloc(L["cur_hero"]); g.branch("Brtrue", "curh_have")
    g.ldstr("koi_cur_hero"); g.ldc_i4(150); g.call(get, 2); g.stloc(L["cur_hero"])
    g.ldloc(L["cur_hero"]); g.ldc_i4(0); g.branch("Bgt", "curh_set")
    g.ldc_i4(150); g.stloc(L["cur_hero"])
    g.label("curh_set")
    g.ldloc(L["cur_hero"]); g.emit("Stsfld", f_cur_hero)
    g.label("curh_have")

    # neu dang mo menu & tab == 1: quet GetAllHeros moi 60 frame de cap nhat cur_hero (ke ca khi tat ESP)
    g.ldloc(L["omenu"]); g.branch("Brfalse", "skin_prep_done")
    g.ldloc(L["tab"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "skin_prep_done")

    g.call(m_time_frame, 0); g.stloc(L["frame"])
    g.ldloc(L["frame"]); g.emit("Ldsfld", f_hero_scan_fr); g.emit("Sub")
    g.ldc_i4(60); g.emit("Clt"); g.branch("Brtrue", "hscan_done")
    g.ldloc(L["frame"]); g.emit("Stsfld", f_hero_scan_fr)
    g.call(m_kf_am, 0); g.stloc(L["am"])
    g.ldloc(L["am"]); g.branch("Brfalse", "hscan_done")
    g.ldloc(L["am"]); g.call(m_am_heros, 1); g.stloc(L["list"])
    g.ldloc(L["list"]); g.branch("Brfalse", "hscan_done")
    g.ldloc(L["list"]); g.call(m_ienum_getenum, 1); g.stloc(L["enum"])
    g.ldloc(L["enum"]); g.branch("Brfalse", "hscan_done")
    g.label("hscan_loop")
    g.ldloc(L["enum"]); g.call(m_ienum_move, 1); g.branch("Brfalse", "hscan_done")
    g.ldloc(L["enum"]); g.call(m_ienum_cur, 1); g.stloc(L["actor"])
    g.ldloc(L["actor"]); g.branch("Brfalse", "hscan_loop")
    g.ldloc(L["actor"]); g.call(handle_ext, 1); g.stloc(L["actor"])
    g.ldloc(L["actor"]); g.branch("Brfalse", "hscan_loop")
    g.ldloc(L["actor"]); g.call(m_al_ishostplayer, 1); g.branch("Brfalse", "hscan_loop")
    g.ldloc(L["actor"]); g.call(m_al_cfg, 1); g.stloc(L["cfg"])
    g.ldloc(L["cfg"]); g.ldc_i4(0); g.branch("Ble", "hscan_done")
    g.ldloc(L["cfg"]); g.ldloc(L["cur_hero"]); g.emit("Ceq"); g.branch("Brtrue", "hscan_done")
    g.ldloc(L["cfg"]); g.stloc(L["cur_hero"])
    g.ldloc(L["cfg"]); g.emit("Stsfld", f_cur_hero)
    g.ldstr("koi_cur_hero"); g.ldloc(L["cfg"]); g.call(set_, 2); g.call(save, 0)
    g.label("hscan_done")

    # parse catalog cho cur_hero neu chua parse hoac cur_hero doi
    g.emit("Ldsfld", f_parsed_hero); g.ldloc(L["cur_hero"]); g.emit("Ceq")
    g.branch("Brtrue", "cat_parsed_ok")
    g.emit("Ldsfld", f_skin_idxs); g.branch("Brtrue", "cat_arr_ok")
    g.ldc_i4(48); g.emit("Newarr", t_int); g.emit("Stsfld", f_skin_idxs)
    g.ldc_i4(48); g.emit("Newarr", t_str); g.emit("Stsfld", f_skin_names)
    g.label("cat_arr_ok")
    g.emit("Ldsfld", f_skin_idxs); g.stloc(L["skin_idx_arr"])
    g.emit("Ldsfld", f_skin_names); g.stloc(L["skin_nm_arr"])
    import koi_skin_db as _ksdb
    _PACK_CAT = "\n" + _ksdb.pack_catalog() + "\n"
    g.ldstr(_PACK_CAT); g.stloc(L["p_cat"])
    g.ldstr("\n"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.ldstr(":"); g.call(m_concat3, 3); g.stloc(L["p_str"])
    g.ldloc(L["p_cat"]); g.ldloc(L["p_str"]); g.call(m_str_idx1, 2); g.stloc(L["p_pos"])
    g.ldloc(L["p_pos"]); g.ldc_i4(0); g.branch("Bge", "cat_found")
    g.ldc_i4(150); g.stloc(L["cur_hero"])
    g.ldloc(L["cur_hero"]); g.emit("Stsfld", f_cur_hero)
    g.ldstr("\n150:"); g.stloc(L["p_str"])
    g.ldloc(L["p_cat"]); g.ldloc(L["p_str"]); g.call(m_str_idx1, 2); g.stloc(L["p_pos"])
    g.label("cat_found")
    g.ldloc(L["p_pos"]); g.ldloc(L["p_str"]); g.call(m_str_len, 1); g.emit("Add"); g.stloc(L["p_pos"])
    g.ldloc(L["p_cat"]); g.ldstr("\n"); g.ldloc(L["p_pos"]); g.call(m_str_idx2, 3); g.stloc(L["p_eol"])
    g.ldloc(L["p_cat"]); g.ldloc(L["p_pos"]); g.ldloc(L["p_eol"]); g.ldloc(L["p_pos"]); g.emit("Sub")
    g.call(m_str_sub2, 3); g.stloc(L["p_line"])
    g.ldloc(L["p_line"]); g.ldstr("|"); g.call(m_str_idx1, 2); g.stloc(L["p_bar"])
    g.ldloc(L["p_line"]); g.ldc_i4(0); g.ldloc(L["p_bar"]); g.call(m_str_sub2, 3); g.emit("Stsfld", f_hero_name)
    g.ldc_i4(0); g.stloc(L["skin_cnt"])
    g.ldloc(L["p_bar"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["p_bar"])
    g.label("cat_loop")
    g.ldloc(L["skin_cnt"]); g.ldc_i4(48); g.emit("Clt"); g.branch("Brfalse", "cat_loop_end")
    g.ldloc(L["p_bar"]); g.ldloc(L["p_line"]); g.call(m_str_len, 1); g.emit("Clt"); g.branch("Brfalse", "cat_loop_end")
    g.ldloc(L["p_line"]); g.ldstr("|"); g.ldloc(L["p_bar"]); g.call(m_str_idx2, 3); g.stloc(L["p_nbar"])
    g.ldloc(L["p_nbar"]); g.ldc_i4(0); g.branch("Bge", "cat_has_nbar")
    g.ldloc(L["p_line"]); g.call(m_str_len, 1); g.stloc(L["p_nbar"])
    g.label("cat_has_nbar")
    g.ldloc(L["p_line"]); g.ldstr(":"); g.ldloc(L["p_bar"]); g.call(m_str_idx2, 3); g.stloc(L["p_col1"])
    g.ldloc(L["p_col1"]); g.ldc_i4(0); g.branch("Blt", "cat_loop_end")
    g.ldloc(L["p_line"]); g.ldstr(":"); g.ldloc(L["p_col1"]); g.ldc_i4(1); g.emit("Add"); g.call(m_str_idx2, 3); g.stloc(L["p_col2"])
    g.ldloc(L["p_col2"]); g.ldc_i4(0); g.branch("Blt", "cat_loop_end")
    # skin_idx_arr[skin_cnt] = Int32.Parse(line.Substring(p_bar, p_col1 - p_bar))
    g.ldloc(L["skin_idx_arr"]); g.ldloc(L["skin_cnt"])
    g.ldloc(L["p_line"]); g.ldloc(L["p_bar"]); g.ldloc(L["p_col1"]); g.ldloc(L["p_bar"]); g.emit("Sub")
    g.call(m_str_sub2, 3); g.call(m_int_parse, 1)
    g.emit("Stelem_I4")
    # skin_nm_arr[skin_cnt] = line.Substring(p_col2 + 1, p_nbar - p_col2 - 1)
    g.ldloc(L["skin_nm_arr"]); g.ldloc(L["skin_cnt"])
    g.ldloc(L["p_line"]); g.ldloc(L["p_col2"]); g.ldc_i4(1); g.emit("Add")
    g.ldloc(L["p_nbar"]); g.ldloc(L["p_col2"]); g.emit("Sub"); g.ldc_i4(1); g.emit("Sub")
    g.call(m_str_sub2, 3)
    g.emit("Stelem_Ref")
    g.ldloc(L["skin_cnt"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["skin_cnt"])
    g.ldloc(L["p_nbar"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["p_bar"])
    g.branch("Br", "cat_loop")
    g.label("cat_loop_end")
    g.ldloc(L["skin_cnt"]); g.emit("Stsfld", f_skin_cnt)
    g.ldloc(L["skin_cnt"]); g.ldc_i4(7); g.emit("Add"); g.ldc_i4(8); g.emit("Div"); g.stloc(L["skin_pages"])
    g.ldloc(L["skin_pages"]); g.ldc_i4(1); g.branch("Bge", "cat_pg_ok")
    g.ldc_i4(1); g.stloc(L["skin_pages"])
    g.label("cat_pg_ok")
    g.ldloc(L["skin_pages"]); g.emit("Stsfld", f_skin_pages)
    g.ldloc(L["cur_hero"]); g.emit("Stsfld", f_parsed_hero)
    g.label("cat_parsed_ok")
    g.emit("Ldsfld", f_skin_idxs); g.stloc(L["skin_idx_arr"])
    g.emit("Ldsfld", f_skin_names); g.stloc(L["skin_nm_arr"])
    g.emit("Ldsfld", f_skin_cnt); g.stloc(L["skin_cnt"])
    g.emit("Ldsfld", f_skin_pages); g.stloc(L["skin_pages"])
    g.emit("Ldsfld", f_hero_name); g.stloc(L["p_hdr"])
    g.ldstr("koi_sp_"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldc_i4(0); g.call(get, 2); g.stloc(L["skin_page"])
    g.ldloc(L["skin_page"]); g.ldc_i4(0); g.branch("Bge", "sp_ge0")
    g.ldc_i4(0); g.stloc(L["skin_page"])
    g.label("sp_ge0")
    g.ldloc(L["skin_page"]); g.ldloc(L["skin_pages"]); g.emit("Clt"); g.branch("Brtrue", "skin_prep_done")
    g.ldloc(L["skin_pages"]); g.ldc_i4(1); g.emit("Sub"); g.stloc(L["skin_page"])
    g.label("skin_prep_done")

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

    # nut dong (x): mx in [mmx+880, mmx+920], my in [160, 194]
    g.ldloc(L["my"]); g.ldc_i4(160); g.emit("Clt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["my"]); g.ldc_i4(194); g.emit("Cgt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(880); g.emit("Add"); g.emit("Clt")
    g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.ldc_i4(920); g.emit("Add"); g.emit("Cgt")
    g.branch("Brtrue", "min_hit_end")
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.call(save, 0)
    g.branch("Br", "click_done")
    g.label("min_hit_end")

    # tabs rectangular: my in [200, 226], x_rel in [14, 582], stride 144
    g.ldloc(L["my"]); g.ldc_i4(200); g.emit("Clt"); g.branch("Brtrue", "tabs_done")
    g.ldloc(L["my"]); g.ldc_i4(226); g.emit("Cgt"); g.branch("Brtrue", "tabs_done")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.emit("Sub"); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(14); g.emit("Clt"); g.branch("Brtrue", "tabs_done")
    g.ldloc(L["tmp"]); g.ldc_i4(582); g.emit("Cgt"); g.branch("Brtrue", "tabs_done")
    g.ldloc(L["tmp"]); g.ldc_i4(14); g.emit("Sub"); g.ldc_i4(144); g.emit("Div"); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(3); g.emit("Cgt"); g.branch("Brtrue", "tabs_done")
    g.ldstr("koi_tab"); g.ldloc(L["tmp"]); g.call(set_, 2); g.call(save, 0)
    g.ldloc(L["tmp"]); g.stloc(L["tab"])
    g.ldloc(L["tmp"]); g.emit("Stsfld", f_cfg["tab"])
    g.label("tabs_done")

    # content region: my in [240, 514], x_rel in [14, 906]
    g.ldloc(L["my"]); g.ldc_i4(240); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"]); g.ldc_i4(514); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.emit("Sub"); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(14); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(906); g.emit("Cgt"); g.branch("Brtrue", "rows_done")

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

    # tab 0: Box 1, Box 2, Box 3, Bottom Bar
    g.ldloc(L["tab"])
    g.branch("Brtrue", "not_tab0")

    def emit_col_toggles(col_loc: int, items: tuple[tuple[str, str], ...], pfx: str) -> None:
        for c_idx, (key, loc_name) in enumerate(items):
            g.ldloc(col_loc); g.ldc_i4(c_idx); g.emit("Ceq")
            g.branch("Brfalse", f"{pfx}_c{c_idx}_skip")
            toggle(key, loc_name)
            g.branch("Br", "rows_done")
            g.label(f"{pfx}_c{c_idx}_skip")

    # Box 1: my in [240, 286], col = (x_rel - 26) / 180
    g.ldloc(L["my"]); g.ldc_i4(286); g.emit("Cgt"); g.branch("Brtrue", "t0_chk_b2")
    g.ldloc(L["tmp"]); g.ldc_i4(26); g.emit("Sub"); g.ldc_i4(180); g.emit("Div"); g.stloc(L["tmp"])
    emit_col_toggles(L["tmp"], (("koi_esp", "esp"), ("koi_o_mm", "omm"),
                                ("koi_o_novis", "onovis"), ("koi_o_icon", "oicon")), "t0b1")
    g.branch("Br", "rows_done")

    # Box 2: my in [294, 372], col = (x_rel - 26) / 180
    g.label("t0_chk_b2")
    g.ldloc(L["my"]); g.ldc_i4(294); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"]); g.ldc_i4(372); g.emit("Cgt"); g.branch("Brtrue", "t0_chk_b3")
    g.ldloc(L["tmp"]); g.ldc_i4(26); g.emit("Sub"); g.ldc_i4(180); g.emit("Div"); g.stloc(L["tmp"])
    g.ldloc(L["my"]); g.ldc_i4(334); g.branch("Bge", "t0_b2_r1")
    emit_col_toggles(L["tmp"], (("koi_o_line", "oline"), ("koi_o_sum", "osum"),
                                ("koi_o_icon", "oicon"), ("koi_o_ring", "oring"),
                                ("koi_o_hp", "ohp")), "t0b2r0")
    g.branch("Br", "rows_done")
    g.label("t0_b2_r1")
    emit_col_toggles(L["tmp"], (("koi_o_box", "obox"), ("koi_o_dist", "odist"),
                                ("koi_o_cd", "ocd"), ("koi_o_warn", "owarn"),
                                ("koi_o_name", "oname")), "t0b2r1")
    g.branch("Br", "rows_done")

    # Box 3: my in [380, 458], col = (x_rel - 26) / 180
    g.label("t0_chk_b3")
    g.ldloc(L["my"]); g.ldc_i4(380); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"]); g.ldc_i4(458); g.emit("Cgt"); g.branch("Brtrue", "t0_chk_bot")
    g.ldloc(L["tmp"]); g.ldc_i4(26); g.emit("Sub"); g.ldc_i4(180); g.emit("Div"); g.stloc(L["tmp"])
    g.ldloc(L["my"]); g.ldc_i4(420); g.branch("Bge", "t0_b3_r1")
    emit_col_toggles(L["tmp"], (("koi_o_mon", "omon"), ("koi_o_m_mm", "ommm"),
                                ("koi_o_m_novis", "omnovis")), "t0b3r0")
    g.branch("Br", "rows_done")
    g.label("t0_b3_r1")
    emit_col_toggles(L["tmp"], (("koi_o_m_hp", "omhp"), ("koi_o_m_dist", "omdist"),
                                ("koi_o_m_boss", "omboss")), "t0b3r1")
    g.branch("Br", "rows_done")

    g.label("t0_chk_bot")
    # bottom bar: my in [466, 512]; slider x_rel in [26, 662]; checkbox x_rel >= 676
    g.ldloc(L["my"]); g.ldc_i4(466); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(676); g.emit("Clt"); g.branch("Brtrue", "t0_chk_slider")
    toggle("koi_o_pos", "opos")
    g.branch("Br", "rows_done")
    g.label("t0_chk_slider")
    g.ldloc(L["tmp"]); g.ldc_i4(26); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(662); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(26); g.emit("Sub"); g.emit("Conv_R4")
    g.ldc_r4(636.0); g.emit("Div")
    g.ldc_r4(1.5); g.emit("Mul"); g.ldc_r4(1.0); g.emit("Add")
    g.stloc(L["cam_zoom"])
    g.ldloc(L["cam_zoom"]); g.emit("Stsfld", f_cam_zoom)
    g.ldstr("koi_camera_zoom"); g.ldloc(L["cam_zoom"]); g.call(m_pp_setfloat, 2)
    g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("not_tab0")
    # tab 1: Trang phuc all-hero (prev/next + 2x4 cards + nut Kich hoat)
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "not_tab1")

    # header < / >: my in [244, 278]
    g.ldloc(L["my"]); g.ldc_i4(278); g.emit("Cgt"); g.branch("Brtrue", "t1_not_hdr")
    # <: x_rel in [794, 840]
    g.ldloc(L["tmp"]); g.ldc_i4(794); g.emit("Clt"); g.branch("Brtrue", "t1_chk_next")
    g.ldloc(L["tmp"]); g.ldc_i4(840); g.emit("Cgt"); g.branch("Brtrue", "t1_chk_next")
    g.ldloc(L["skin_page"]); g.ldc_i4(0); g.branch("Ble", "rows_done")
    g.ldloc(L["skin_page"]); g.ldc_i4(1); g.emit("Sub"); g.stloc(L["skin_page"])
    g.ldstr("koi_sp_"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldloc(L["skin_page"]); g.call(set_, 2); g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("t1_chk_next")
    # >: x_rel in [844, 892]
    g.ldloc(L["tmp"]); g.ldc_i4(844); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(892); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["skin_page"]); g.ldc_i4(1); g.emit("Add"); g.ldloc(L["skin_pages"]); g.emit("Clt")
    g.branch("Brfalse", "rows_done")
    g.ldloc(L["skin_page"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["skin_page"])
    g.ldstr("koi_sp_"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldloc(L["skin_page"]); g.call(set_, 2); g.call(save, 0)
    g.branch("Br", "rows_done")

    g.label("t1_not_hdr")
    # nut Kich hoat: my in [462, 504]
    g.ldloc(L["my"]); g.ldc_i4(462); g.emit("Clt"); g.branch("Brtrue", "t1_cards")
    g.ldstr("koi_skin_"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldc_i4(0); g.call(get, 2); g.stloc(L["sel"])
    g.ldstr("koi_apply_hero"); g.ldloc(L["cur_hero"]); g.call(set_, 2)
    g.ldstr("koi_apply_skin"); g.ldloc(L["sel"]); g.call(set_, 2)
    g.ldstr("koi_apply"); g.ldc_i4(1); g.call(set_, 2)
    g.call(save, 0)
    g.branch("Br", "rows_done")

    g.label("t1_cards")
    # 2 cot x 4 hang: my in [282, 458], row = (my - 282) / 44
    g.ldloc(L["my"]); g.ldc_i4(282); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["my"]); g.ldc_i4(282); g.emit("Sub"); g.ldc_i4(44); g.emit("Div"); g.stloc(L["srow"])
    g.ldloc(L["srow"]); g.ldc_i4(4); g.emit("Clt"); g.branch("Brfalse", "rows_done")
    g.ldc_i4(0); g.stloc(L["scol"])
    g.ldloc(L["tmp"]); g.ldc_i4(460); g.emit("Clt"); g.branch("Brtrue", "skin_col_ok")
    g.ldc_i4(1); g.stloc(L["scol"])
    g.label("skin_col_ok")
    g.ldloc(L["skin_page"]); g.ldc_i4(8); g.emit("Mul")
    g.ldloc(L["srow"]); g.ldc_i4(2); g.emit("Mul"); g.emit("Add")
    g.ldloc(L["scol"]); g.emit("Add"); g.stloc(L["skin_slot"])
    g.ldloc(L["skin_slot"]); g.ldloc(L["skin_cnt"]); g.emit("Clt"); g.branch("Brfalse", "rows_done")
    g.ldloc(L["skin_idx_arr"]); g.ldloc(L["skin_slot"]); g.emit("Ldelem_I4"); g.stloc(L["sel"])
    g.ldstr("koi_skin_"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldloc(L["sel"]); g.call(set_, 2); g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("not_tab1")
    # tab 2: Quai (placeholder)
    g.ldloc(L["tab"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "not_tab2")
    g.branch("Br", "rows_done")
    g.label("not_tab2")
    # tab 3: Cai dat (row = (my - 240) / 44)
    g.ldloc(L["tab"])
    g.ldc_i4(3)
    g.emit("Ceq")
    g.branch("Brfalse", "rows_done")
    g.ldloc(L["my"]); g.ldc_i4(240); g.emit("Sub"); g.ldc_i4(44); g.emit("Div"); g.stloc(L["tmp"])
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
    g.ldstr("koi_camera_zoom"); g.ldc_r4(1.6); g.call(m_pp_getfloat, 2)
    g.stloc(L["cam_zoom"]); g.ldloc(L["cam_zoom"]); g.emit("Stsfld", f_cam_zoom)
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
    # 4) ESP (chay neu esp == 1 hoac omon == 1 hoac ommm == 1)
    # =====================================================================
    g.ldloc(L["esp"]); g.branch("Brtrue", "esp_need_cam")
    g.ldloc(L["omon"]); g.branch("Brtrue", "esp_need_cam")
    g.ldloc(L["ommm"]); g.branch("Brfalse", "esp_done")
    g.label("esp_need_cam")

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

    # ---- helper: cat icon tron 64x64 tu sprite texture (RenderTexture -> pixels) ----
    def emit_bake_circle(prefix: str) -> None:
        # vao: p_tex (Texture goc), p_rect (textureRect), p_tw, p_th
        # ra:  p_tex = Texture2D tron 64x64 (hoac null neu loi)
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rw); g.emit("Conv_I4"); g.stloc(L["ic_sw"])
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rh); g.emit("Conv_I4"); g.stloc(L["ic_sh"])
        g.ldloc(L["ic_sw"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", f"{prefix}_fail")
        g.ldloc(L["ic_sh"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", f"{prefix}_fail")
        g.ldloc(L["p_tw"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", f"{prefix}_fail")
        g.ldloc(L["p_th"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", f"{prefix}_fail")
        # RenderTexture tam + blit atlas
        g.ldloc(L["p_tw"]); g.ldloc(L["p_th"]); g.ldc_i4(0)
        g.call(m_rt_temp, 3); g.stloc(L["ic_rt"])
        g.ldloc(L["ic_rt"]); g.branch("Brfalse", f"{prefix}_fail")
        g.ldloc(L["p_tex"]); g.ldloc(L["ic_rt"]); g.call(m_gfx_blit, 2)
        g.ldloc(L["ic_rt"]); g.call(m_rt_setactive, 1)
        # copy dung vung sprite ra Texture2D tam
        g.ldloc(L["ic_sw"]); g.ldloc(L["ic_sh"]); g.ldc_i4(4); g.ldc_i4(0)
        g.newobj(m_tex2d_ctor, 4); g.stloc(L["ic_src"])
        g.ldloc(L["ic_src"]); g.ldloc(L["p_rect"]); g.ldc_i4(0); g.ldc_i4(0)
        g.call(m_tex2d_read, 4)
        g.emit("Ldnull"); g.call(m_rt_setactive, 1)
        g.ldloc(L["ic_rt"]); g.call(m_rt_rel, 1)
        # Texture2D dich 64x64 RGBA32
        g.ldc_i4(64); g.ldc_i4(64); g.ldc_i4(4); g.ldc_i4(0)
        g.newobj(m_tex2d_ctor, 4); g.stloc(L["ic_dst"])
        g.ldc_i4(0); g.stloc(L["ic_y"])
        g.label(f"{prefix}_yl")
        g.ldloc(L["ic_y"]); g.ldc_i4(64); g.emit("Clt"); g.branch("Brfalse", f"{prefix}_yd")
        g.ldc_i4(0); g.stloc(L["ic_x"])
        g.label(f"{prefix}_xl")
        g.ldloc(L["ic_x"]); g.ldc_i4(64); g.emit("Clt"); g.branch("Brfalse", f"{prefix}_xd")
        g.ldloc(L["ic_x"]); g.ldloc(L["ic_sw"]); g.emit("Mul"); g.ldc_i4(64); g.emit("Div"); g.stloc(L["ic_sx"])
        g.ldloc(L["ic_y"]); g.ldloc(L["ic_sh"]); g.emit("Mul"); g.ldc_i4(64); g.emit("Div"); g.stloc(L["ic_sy"])
        g.ldloc(L["ic_src"]); g.ldloc(L["ic_sx"]); g.ldloc(L["ic_sy"])
        g.call(m_tex2d_getpx, 3); g.stloc(L["ic_col"])
        for fld, locn in ((f_cr, "ic_r"), (f_cg, "ic_g"), (f_cb, "ic_b"), (f_ca, "ic_a")):
            g.ldloc(L["ic_col"]); g.emit("Ldfld", fld); g.stloc(L[locn])
        # tam + ban kinh: tam (32,32) tren texture 64
        g.ldloc(L["ic_x"]); g.emit("Conv_R4"); g.ldc_r4(0.5); g.emit("Add"); g.ldc_r4(32.0); g.emit("Sub"); g.stloc(L["ic_fx"])
        g.ldloc(L["ic_y"]); g.emit("Conv_R4"); g.ldc_r4(0.5); g.emit("Add"); g.ldc_r4(32.0); g.emit("Sub"); g.stloc(L["ic_fy"])
        g.ldloc(L["ic_fx"]); g.ldloc(L["ic_fx"]); g.emit("Mul")
        g.ldloc(L["ic_fy"]); g.ldloc(L["ic_fy"]); g.emit("Mul")
        g.emit("Add"); g.stloc(L["ic_r2"])
        # vung icon: r < 27  (729)
        g.ldloc(L["ic_r2"]); g.ldc_r4(729.0); g.emit("Cgt"); g.branch("Brfalse", f"{prefix}_pix")
        # vong do: 27..30.5 (729..930.25)
        g.ldc_r4(1.0); g.stloc(L["ic_r"])
        g.ldc_r4(0.369); g.stloc(L["ic_g"])
        g.ldc_r4(0.408); g.stloc(L["ic_b"])
        g.ldc_r4(1.0); g.stloc(L["ic_a"])
        g.ldloc(L["ic_r2"]); g.ldc_r4(930.25); g.emit("Cgt"); g.branch("Brfalse", f"{prefix}_pix")
        # vien toi ngoai + vien mo dan: 30.5..31.5 (930.25..992.25)
        g.ldc_r4(0.027); g.stloc(L["ic_r"])
        g.ldc_r4(0.039); g.stloc(L["ic_g"])
        g.ldc_r4(0.063); g.stloc(L["ic_b"])
        g.ldc_r4(992.25); g.ldloc(L["ic_r2"]); g.emit("Sub"); g.ldc_r4(0.01567); g.emit("Mul"); g.stloc(L["ic_a"])
        g.ldloc(L["ic_a"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", f"{prefix}_pix")
        g.ldc_r4(0.0); g.stloc(L["ic_a"])
        g.label(f"{prefix}_pix")
        g.ldloc(L["ic_dst"]); g.ldloc(L["ic_x"]); g.ldloc(L["ic_y"])
        g.ldloc(L["ic_r"]); g.ldloc(L["ic_g"]); g.ldloc(L["ic_b"]); g.ldloc(L["ic_a"])
        g.newobj(m_color_ctor, 4)
        g.call(m_tex2d_setpx, 4)
        g.ldloc(L["ic_x"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["ic_x"])
        g.branch("Br", f"{prefix}_xl")
        g.label(f"{prefix}_xd")
        g.ldloc(L["ic_y"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["ic_y"])
        g.branch("Br", f"{prefix}_yl")
        g.label(f"{prefix}_yd")
        g.ldloc(L["ic_dst"]); g.call(m_tex2d_apply, 1)
        g.ldloc(L["ic_dst"]); g.stloc(L["p_tex"])
        g.branch("Br", f"{prefix}_done")
        g.label(f"{prefix}_fail")
        g.emit("Ldnull"); g.stloc(L["p_tex"])
        g.label(f"{prefix}_done")

    # ---- helper: ve ESP tuong dich (smooth, loc sach, icon tron) ----
    def esp_loop() -> None:
        bw, bh, side = 72.0, 130.0, 36.0
        c_edge = (1.0, 0.28, 0.28, 0.95)
        sx = ("l", L["sx"])
        sy = ("l", L["sy"])

        g.ldloc(L["esp"]); g.branch("Brfalse", "hero_end")
        g.ldloc(L["am"])
        g.call(m_am_heros, 1)
        g.stloc(L["list"])
        g.ldloc(L["list"])
        g.branch("Brfalse", "hero_end")
        g.ldloc(L["list"])
        g.call(m_ienum_getenum, 1)
        g.stloc(L["enum"])
        g.ldloc(L["enum"])
        g.branch("Brfalse", "hero_end")
        g.ldc_i4(0)
        g.stloc(L["count"])
        g.ldc_i4(0)
        g.stloc(L["draw"])
        g.label("hero_loop")
        g.ldloc(L["count"])
        g.ldc_i4(32)
        g.emit("Cgt")
        g.branch("Brtrue", "hero_end")
        g.ldloc(L["enum"])
        g.call(m_ienum_move, 1)
        g.branch("Brfalse", "hero_end")
        g.ldloc(L["count"])
        g.ldc_i4(1)
        g.emit("Add")
        g.stloc(L["count"])
        g.ldloc(L["enum"])
        g.call(m_ienum_cur, 1)
        g.stloc(L["actor"])
        g.ldloc(L["actor"])
        g.branch("Brfalse", "hero_loop")
        g.ldloc(L["actor"])
        g.call(handle_ext, 1)
        g.stloc(L["actor"])
        g.ldloc(L["actor"])
        g.branch("Brfalse", "hero_loop")
        g.ldloc(L["actor"])
        g.call(m_al_ishost, 1)
        g.branch("Brfalse", "hero_not_ally")
        g.ldloc(L["actor"])
        g.call(m_al_ishostplayer, 1)
        g.branch("Brfalse", "hero_loop")
        # luu vi tri host player cho odist/omdist (dung float f_hx, f_hz)
        g.ldloc(L["actor"]); g.emit("Ldfld", f_mytr); g.stloc(L["tr"])
        g.ldloc(L["tr"]); g.branch("Brfalse", "hpos_fb")
        g.ldloc(L["tr"]); g.call(m_tr_pos, 1); g.branch("Br", "hpos_st")
        g.label("hpos_fb")
        g.ldloc(L["actor"]); g.call(m_al_pos, 1)
        g.label("hpos_st")
        g.stloc(L["hpos"])
        g.ldloc(L["hpos"]); g.emit("Ldfld", f_v3x); g.emit("Stsfld", f_hx)
        g.ldloc(L["hpos"]); g.emit("Ldfld", f_v3z); g.emit("Stsfld", f_hz)
        g.ldc_i4(1); g.emit("Stsfld", f_has_host)
        g.ldloc(L["actor"])
        g.call(m_al_cfg, 1)
        g.stloc(L["cfg"])
        g.ldloc(L["cfg"]); g.ldc_i4(0); g.branch("Ble", "hero_loop")
        g.ldloc(L["cfg"]); g.emit("Ldsfld", f_cur_hero); g.emit("Ceq"); g.branch("Brtrue", "hero_loop")
        g.ldloc(L["cfg"]); g.emit("Stsfld", f_cur_hero)
        g.ldstr("koi_cur_hero"); g.ldloc(L["cfg"]); g.call(set_, 2); g.call(save, 0)
        g.branch("Br", "hero_loop")
        g.label("hero_not_ally")
        # vi tri: uu tien Transform cua model
        g.ldloc(L["actor"])
        g.emit("Ldfld", f_mytr)
        g.stloc(L["tr"])
        g.ldloc(L["tr"])
        g.branch("Brfalse", "hero_pos_fb")
        g.ldloc(L["tr"])
        g.call(m_tr_pos, 1)
        g.stloc(L["vec3"])
        g.branch("Br", "hero_pos_done")
        g.label("hero_pos_fb")
        g.ldloc(L["actor"])
        g.call(m_al_pos, 1)
        g.stloc(L["vec3"])
        g.label("hero_pos_done")
        # cfg
        g.ldloc(L["actor"])
        g.call(m_al_cfg, 1)
        g.stloc(L["cfg"])
        # HP: doc 1 lan; loc tuong chet / chua hop le -> khong ve (khong ESP ao)
        g.ldc_r4(0.0); g.stloc(L["hp"])
        g.ldc_r4(0.0); g.stloc(L["hpt"])
        g.ldloc(L["actor"])
        g.emit("Ldfld", f_vc)
        g.stloc(L["vc"])
        g.ldloc(L["vc"])
        g.branch("Brfalse", "hero_hp_read_done")
        g.ldloc(L["vc"])
        g.call(m_al_hp, 1)
        g.emit("Conv_R4")
        g.stloc(L["hp"])
        g.ldloc(L["vc"])
        g.call(m_al_hpt, 1)
        g.emit("Conv_R4")
        g.stloc(L["hpt"])
        g.label("hero_hp_read_done")
        g.ldloc(L["hpt"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "hero_loop")
        g.ldloc(L["hp"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "hero_loop")

        # Khong ve khi thay (onovis)
        g.ldloc(L["onovis"]); g.branch("Brfalse", "hero_vis_ok")
        g.ldloc(L["actor"]); g.call(m_al_bvis, 1)
        g.branch("Brtrue", "hero_loop")
        g.label("hero_vis_ok")

        # ---- icon cache 8 slot + bake tron 1 lan ----
        g.emit("Ldnull"); g.stloc(L["p_tex"])
        g.ldc_i4(-1); g.stloc(L["hslot"])
        g.ldloc(L["oicon"]); g.branch("Brtrue", "hero_ic_want")
        g.ldloc(L["omm"]); g.branch("Brfalse", "hero_ic_none")
        g.label("hero_ic_want")
        for si, (fci, fti) in enumerate(ic_slots):
            g.emit("Ldsfld", fci)
            g.ldloc(L["cfg"])
            g.emit("Ceq")
            g.branch("Brtrue", f"hero_ic_hit{si}")
        # miss: chon slot vong tron
        g.emit("Ldsfld", f_ic_rr)
        g.ldc_i4(IC_SLOTS - 1)
        g.emit("And")
        g.stloc(L["hslot"])
        g.emit("Ldsfld", f_ic_rr)
        g.ldc_i4(1)
        g.emit("Add")
        g.ldc_i4(IC_SLOTS - 1)
        g.emit("And")
        g.emit("Stsfld", f_ic_rr)
        # nap sprite -> bake
        g.ldloc(L["cfg"]); g.emit("Conv_U4"); g.call(m_cui_sq, 1); g.stloc(L["p_sq"])
        g.ldloc(L["p_sq"]); g.branch("Brfalse", "hero_ic_load_fail")
        g.ldloc(L["p_sq"]); g.ldc_i4(1); g.ldc_i4(0); g.call(m_cui_prefab, 3); g.stloc(L["p_pf"])
        g.ldloc(L["p_pf"]); g.branch("Brfalse", "hero_ic_load_fail")
        g.ldloc(L["p_pf"]); g.call(m_cui_spr, 1); g.stloc(L["p_spr"])
        g.ldloc(L["p_spr"]); g.branch("Brfalse", "hero_ic_load_fail")
        g.ldloc(L["p_spr"]); g.call(m_spr_tex, 1); g.stloc(L["p_tex"])
        g.ldloc(L["p_tex"]); g.branch("Brfalse", "hero_ic_load_fail")
        g.ldloc(L["p_tex"]); g.call(m_tex_w, 1); g.stloc(L["p_tw"])
        g.ldloc(L["p_tex"]); g.call(m_tex_h, 1); g.stloc(L["p_th"])
        g.ldloc(L["p_spr"]); g.call(m_spr_trect, 1); g.stloc(L["p_rect"])
        emit_bake_circle("hero_bake")
        # luu vao slot hslot
        for si, (fci, fti) in enumerate(ic_slots):
            g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq")
            g.branch("Brfalse", f"hero_ic_stn{si}")
            g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
            g.ldloc(L["p_tex"]); g.emit("Stsfld", fti)
            g.branch("Br", "hero_ic_done")
            g.label(f"hero_ic_stn{si}")
        g.branch("Br", "hero_ic_done")
        g.label("hero_ic_load_fail")
        for si, (fci, fti) in enumerate(ic_slots):
            g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq")
            g.branch("Brfalse", f"hero_ic_fln{si}")
            g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
            g.emit("Ldnull"); g.emit("Stsfld", fti)
            g.branch("Br", "hero_ic_done")
            g.label(f"hero_ic_fln{si}")
        g.branch("Br", "hero_ic_done")
        for si, (fci, fti) in enumerate(ic_slots):
            g.label(f"hero_ic_hit{si}")
            g.emit("Ldsfld", fti); g.stloc(L["p_tex"])
            g.ldc_i4(si); g.stloc(L["hslot"])
            g.branch("Br", "hero_ic_done")
        g.label("hero_ic_none")
        g.label("hero_ic_done")

        # ---- ESP minimap: icon tron + vong do (dung chung texture tron) ----
        g.ldloc(L["omm"])
        g.branch("Brfalse", "hero_mm_done")
        g.ldc_r4(0.5)
        g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x)
        g.ldc_r4(0.009174312); g.emit("Mul"); g.emit("Add")
        g.ldc_r4(227.8125); g.emit("Mul")
        g.stloc(L["gx1"])
        g.ldc_r4(0.5)
        g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z)
        g.ldc_r4(0.009174312); g.emit("Mul"); g.emit("Sub")
        g.ldc_r4(227.8125); g.emit("Mul")
        g.stloc(L["gy1"])
        g.ldloc(L["gx1"]); g.ldc_r4(15.0); g.emit("Clt")
        g.branch("Brfalse", "hero_mmx1")
        g.ldc_r4(15.0); g.stloc(L["gx1"]); g.branch("Br", "hero_mmx2")
        g.label("hero_mmx1")
        g.ldloc(L["gx1"]); g.ldc_r4(212.8); g.emit("Cgt")
        g.branch("Brfalse", "hero_mmx2")
        g.ldc_r4(212.8); g.stloc(L["gx1"])
        g.label("hero_mmx2")
        g.ldloc(L["gy1"]); g.ldc_r4(15.0); g.emit("Clt")
        g.branch("Brfalse", "hero_mmy1")
        g.ldc_r4(15.0); g.stloc(L["gy1"]); g.branch("Br", "hero_mmy2")
        g.label("hero_mmy1")
        g.ldloc(L["gy1"]); g.ldc_r4(212.8); g.emit("Cgt")
        g.branch("Brfalse", "hero_mmy2")
        g.ldc_r4(212.8); g.stloc(L["gy1"])
        g.label("hero_mmy2")
        ex = ("l", L["gx1"])
        ey = ("l", L["gy1"])
        g.ldloc(L["p_tex"])
        g.branch("Brfalse", "hero_mm_notex")
        D.set_color((1.0, 1.0, 1.0, 1.0))
        g.ldloc(L["gx1"]); g.ldc_r4(15.0); g.emit("Sub")
        g.ldloc(L["gy1"]); g.ldc_r4(15.0); g.emit("Sub")
        g.ldc_r4(30.0)
        g.ldc_r4(30.0)
        g.newobj(m_rect_ctor, 4)
        g.ldloc(L["p_tex"])
        g.call(m_gui_drawtex, 2)
        g.branch("Br", "hero_mm_tex_done")
        g.label("hero_mm_notex")
        D.fill(("sub", ex, 4.0), ("sub", ey, 4.0), 8, 8, c_edge)
        g.label("hero_mm_tex_done")
        g.label("hero_mm_done")

        # ---- W2S + Canh bao ngoai man hinh (owarn) ----
        g.ldloc(L["cam"])
        g.ldloc(L["vec3"])
        g.call(m_w2s, 2)
        g.stloc(L["sp"])
        g.ldloc(L["sp"]); g.emit("Ldfld", f_v3z); g.stloc(L["z"])
        g.ldloc(L["sp"]); g.emit("Ldfld", f_v3x); g.stloc(L["sx"])
        g.ldloc(L["sh"]); g.emit("Conv_R4")
        g.ldloc(L["sp"]); g.emit("Ldfld", f_v3y); g.emit("Sub")
        g.stloc(L["sy"])

        g.ldloc(L["z"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "hero_offscr")
        g.ldloc(L["sx"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", "hero_offscr")
        g.ldloc(L["sx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.emit("Cgt"); g.branch("Brtrue", "hero_offscr")
        g.ldloc(L["sy"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", "hero_offscr")
        g.ldloc(L["sy"]); g.ldloc(L["sh"]); g.emit("Conv_R4"); g.emit("Cgt"); g.branch("Brfalse", "hero_onscr")

        g.label("hero_offscr")
        g.ldloc(L["owarn"]); g.branch("Brfalse", "hero_loop")
        # neu z <= 0, dao nguoc x, y
        g.ldloc(L["z"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brtrue", "warn_zpos")
        g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldloc(L["sx"]); g.emit("Sub"); g.stloc(L["sx"])
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldloc(L["sy"]); g.emit("Sub"); g.stloc(L["sy"])
        g.label("warn_zpos")
        g.ldloc(L["sx"]); g.stloc(L["wx"])
        g.ldloc(L["sy"]); g.stloc(L["wy"])
        g.ldloc(L["wx"]); g.ldc_r4(32.0); g.emit("Clt"); g.branch("Brfalse", "wx_hi")
        g.ldc_r4(32.0); g.stloc(L["wx"])
        g.label("wx_hi")
        g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(32.0); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["wx"]); g.ldloc(L["tmpf"]); g.emit("Cgt"); g.branch("Brfalse", "wy_lo")
        g.ldloc(L["tmpf"]); g.stloc(L["wx"])
        g.label("wy_lo")
        g.ldloc(L["wy"]); g.ldc_r4(32.0); g.emit("Clt"); g.branch("Brfalse", "wy_hi")
        g.ldc_r4(32.0); g.stloc(L["wy"])
        g.label("wy_hi")
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(32.0); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["wy"]); g.ldloc(L["tmpf"]); g.emit("Cgt"); g.branch("Brfalse", "warn_draw")
        g.ldloc(L["tmpf"]); g.stloc(L["wy"])
        g.label("warn_draw")
        D.fill(("sub", ("l", L["wx"]), 13.0), ("sub", ("l", L["wy"]), 13.0), 26, 26, (0.88, 0.18, 0.18, 0.90))
        D.frame(("sub", ("l", L["wx"]), 13.0), ("sub", ("l", L["wy"]), 13.0), 26, 26, 1.5, (1.0, 0.84, 0.40, 0.98))
        D.label(("sub", ("l", L["wx"]), 13.0), ("sub", ("l", L["wy"]), 13.0), 26, 26, "!", L["st_tab"], (1.0, 1.0, 1.0, 1.0))
        g.branch("Br", "hero_loop")

        g.label("hero_onscr")

        # ---- cache chuoi HP theo slot icon (khong tao string moi frame) ----
        def emit_hp_text() -> None:
            g.ldloc(L["hp"]); g.emit("Conv_I4"); g.stloc(L["hpi"])
            g.ldloc(L["hpt"]); g.emit("Conv_I4"); g.stloc(L["hpti"])
            g.ldloc(L["hslot"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "hero_hp_rebuild")
            for si, (fi, ft, fs) in enumerate(hp_slots):
                g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq")
                g.branch("Brfalse", f"hero_hp_n{si}")
                g.emit("Ldsfld", fi); g.ldloc(L["hpi"]); g.emit("Ceq")
                g.branch("Brfalse", "hero_hp_rebuild")
                g.emit("Ldsfld", ft); g.ldloc(L["hpti"]); g.emit("Ceq")
                g.branch("Brfalse", "hero_hp_rebuild")
                g.emit("Ldsfld", fs); g.stloc(L["lblname"])
                g.branch("Br", "hero_hp_done")
                g.label(f"hero_hp_n{si}")
            g.branch("Br", "hero_hp_rebuild")
            g.label("hero_hp_rebuild")
            D.cat([("f2i", L["hp"]), "/", ("f2i", L["hpt"])])
            g.stloc(L["lblname"])
            for si, (fi, ft, fs) in enumerate(hp_slots):
                g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq")
                g.branch("Brfalse", f"hero_hp_sn{si}")
                g.ldloc(L["hpi"]); g.emit("Stsfld", fi)
                g.ldloc(L["hpti"]); g.emit("Stsfld", ft)
                g.ldloc(L["lblname"]); g.emit("Stsfld", fs)
                g.branch("Br", "hero_hp_done")
                g.label(f"hero_hp_sn{si}")
            g.label("hero_hp_done")

        # ---- VE ----
        x0 = ("sub", sx, side)
        y0 = ("sub", sy, bh)
        x1 = ("add", sx, side)
        y1 = sy
        cyc = ("sub", sy, bh / 2.0)

        # ---- Duong ke (oline): 11 diem tu giua day man hinh toi (sx, sy) ----
        g.ldloc(L["oline"]); g.branch("Brfalse", "hero_noline")
        g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(0.5); g.emit("Mul"); g.stloc(L["wx"])
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.stloc(L["wy"])
        D.set_color((0.88, 0.91, 0.96, 0.85))
        for si in range(1, 12):
            t_f = si / 12.0
            lx = ("add", ("mul", ("l", L["wx"]), 1.0 - t_f), ("mul", sx, t_f))
            ly = ("add", ("mul", ("l", L["wy"]), 1.0 - t_f), ("mul", sy, t_f))
            D.fill_raw(("sub", lx, 1.5), ("sub", ly, 1.5), 3, 3)
        g.label("hero_noline")

        # ---- Vong 3D (oring): 12 diem elip quanh chan ----
        g.ldloc(L["oring"]); g.branch("Brfalse", "hero_noring")
        D.set_color((0.90, 0.94, 0.98, 0.90))
        import math as _math
        for ri in range(12):
            ang = 2.0 * _math.pi * ri / 12.0
            D.fill_raw(("add", sx, 28.0 * _math.cos(ang) - 2.0),
                       ("add", sy, 11.0 * _math.sin(ang) - 2.0), 4, 4)
        g.label("hero_noring")

        g.ldloc(L["obox"])
        g.branch("Brfalse", "hero_nobox")
        D.fill(x0, y0, bw, bh, (0.02, 0.035, 0.06, 0.24))
        D.frame(("sub", x0, 1.5), ("sub", y0, 1.5), bw + 3.0, bh + 3.0, 1.5, (0.0, 0.0, 0.0, 0.55))
        D.frame(x0, y0, bw, bh, 1.5, (0.973, 0.443, 0.443, 0.92))
        D.set_color((1.0, 0.84, 0.55, 0.98))
        Lg = 13.0
        Tk = 2.4
        D.fill_raw(("sub", x0, 2.0), ("sub", y0, 2.0), Lg, Tk)
        D.fill_raw(("sub", x0, 2.0), ("sub", y0, 2.0), Tk, Lg)
        D.fill_raw(("sub", ("add", x1, 2.0), Lg), ("sub", y0, 2.0), Lg, Tk)
        D.fill_raw(("sub", ("add", x1, 2.0), Tk), ("sub", y0, 2.0), Tk, Lg)
        D.fill_raw(("sub", x0, 2.0), ("sub", ("add", y1, 2.0), Tk), Lg, Tk)
        D.fill_raw(("sub", x0, 2.0), ("sub", ("add", y1, 2.0), Lg), Tk, Lg)
        D.fill_raw(("sub", ("add", x1, 2.0), Lg), ("sub", ("add", y1, 2.0), Tk), Lg, Tk)
        D.fill_raw(("sub", ("add", x1, 2.0), Tk), ("sub", ("add", y1, 2.0), Lg), Tk, Lg)
        g.label("hero_nobox")

        # thanh mau HUD 84x16 (tach rieng khoi obox -> ohp)
        g.ldloc(L["ohp"]); g.branch("Brfalse", "hero_nohp")
        g.ldloc(L["hpt"])
        g.branch("Brfalse", "hero_nohp")
        D.fill(("sub", sx, 42.0), ("sub", y0, 21.0), 84, 16, (0.016, 0.031, 0.055, 0.94))
        D.frame(("sub", sx, 41.5), ("sub", y0, 20.5), 83, 15, 1.0, (0.67, 0.82, 0.96, 0.28))
        D.fill(("sub", sx, 40.0), ("sub", y0, 19.0), 80, 12, (0.035, 0.059, 0.098, 0.98))
        D.fill(("sub", sx, 40.0), ("sub", y0, 19.0), 80, 2, (0.0, 0.0, 0.0, 0.55))
        g.ldloc(L["hp"]); g.emit("Conv_R4")
        g.ldloc(L["hpt"]); g.emit("Conv_R4")
        g.emit("Div")
        g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldc_r4(1.0); g.emit("Cgt"); g.branch("Brfalse", "hero_ratio_hi")
        g.ldc_r4(1.0); g.stloc(L["tmpf"])
        g.label("hero_ratio_hi")
        g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", "hero_ratio_ok")
        g.ldc_r4(0.0); g.stloc(L["tmpf"])
        g.label("hero_ratio_ok")
        w_hp = ("mul", ("l", L["tmpf"]), 80.0)
        tx = ("sub", sx, 40.0)
        ty = ("sub", y0, 19.0)
        g.ldloc(L["tmpf"]); g.ldc_r4(0.5); g.emit("Cgt"); g.branch("Brfalse", "hero_hp_mid")
        D.fill(tx, ty, w_hp, 12, (0.122, 0.749, 0.388, 1.0))
        D.fill(tx, ty, w_hp, 3, (0.29, 0.871, 0.50, 1.0))
        D.fill(tx, ("add", ty, 10.0), w_hp, 2, (0.071, 0.502, 0.255, 1.0))
        D.fill(("sub", ("add", tx, w_hp), 2.0), ty, 2, 12, (0.82, 0.98, 0.90, 1.0))
        g.branch("Br", "hero_hp_col_done")
        g.label("hero_hp_mid")
        g.ldloc(L["tmpf"]); g.ldc_r4(0.25); g.emit("Cgt"); g.branch("Brfalse", "hero_hp_low")
        D.fill(tx, ty, w_hp, 12, (0.918, 0.702, 0.031, 1.0))
        D.fill(tx, ty, w_hp, 3, (0.992, 0.878, 0.278, 1.0))
        D.fill(tx, ("add", ty, 10.0), w_hp, 2, (0.631, 0.384, 0.027, 1.0))
        D.fill(("sub", ("add", tx, w_hp), 2.0), ty, 2, 12, (0.996, 0.976, 0.765, 1.0))
        g.branch("Br", "hero_hp_col_done")
        g.label("hero_hp_low")
        D.fill(tx, ty, w_hp, 12, (0.937, 0.267, 0.267, 1.0))
        D.fill(tx, ty, w_hp, 3, (0.973, 0.443, 0.443, 1.0))
        D.fill(tx, ("add", ty, 10.0), w_hp, 2, (0.6, 0.106, 0.106, 1.0))
        D.fill(("sub", ("add", tx, w_hp), 2.0), ty, 2, 12, (0.996, 0.886, 0.886, 1.0))
        g.label("hero_hp_col_done")
        D.set_color((0.008, 0.024, 0.047, 0.42))
        for ti in range(1, 10):
            D.fill_raw(("add", tx, 80.0 * ti / 10.0), ty, 1, 12)
        D.fill(tx, ty, 80, 1, (1.0, 1.0, 1.0, 0.10))
        emit_hp_text()
        D.label_var(tx, ("sub", y0, 20.0), 80, 14, L["lblname"], L["st_hp"], (0.0, 0.0, 0.0, 0.85))
        D.label_var(tx, ("sub", y0, 21.0), 80, 14, L["lblname"], L["st_hp"], (0.97, 0.98, 0.99, 1.0))
        g.label("hero_nohp")
        g.label("hero_nobox")

        # ---- ICON TUONG TRON O GIUA KHUNG ----
        g.ldloc(L["oicon"])
        g.branch("Brfalse", "hero_icon_done")
        g.ldloc(L["p_tex"])
        g.branch("Brfalse", "hero_icon_done")
        D.set_color((1.0, 1.0, 1.0, 1.0))
        g.ldloc(L["sx"]); g.ldc_r4(24.0); g.emit("Sub")
        g.ldloc(L["sy"]); g.ldc_r4(bh / 2.0 + 24.0); g.emit("Sub")
        g.ldc_r4(48.0)
        g.ldc_r4(48.0)
        g.newobj(m_rect_ctor, 4)
        g.ldloc(L["p_tex"])
        g.call(m_gui_drawtex, 2)
        g.label("hero_icon_done")

        # ---- Ten / Khoang cach / Bo tro & Hoi chieu ----
        g.ldloc(L["oname"]); g.branch("Brfalse", "hero_noname")
        g.ldstr("#"); g.ldloc(L["cfg"]); g.call(m_i2s, 1); g.call(m_concat, 2); g.stloc(L["lblname"])
        D.label_var(("sub", sx, 40.0), ("add", sy, 2.0), 80, 16, L["lblname"], L["st_hp"], (0.95, 0.97, 1.0, 1.0))
        g.label("hero_noname")

        g.ldloc(L["odist"]); g.branch("Brfalse", "hero_nodist")
        g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "hero_nodist")
        g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x); g.emit("Ldsfld", f_hx); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Mul")
        g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z); g.emit("Ldsfld", f_hz); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Mul"); g.emit("Add")
        g.emit("Conv_R8"); g.call(m_math_sqrt, 1); g.emit("Conv_I4"); g.stloc(L["tmp"])
        g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("m"); g.call(m_concat, 2); g.stloc(L["lblname"])
        D.label_var(("sub", sx, 40.0), ("add", sy, 15.0), 80, 16, L["lblname"], L["st_hp"], (0.78, 0.86, 0.96, 1.0))
        g.label("hero_nodist")

        g.ldloc(L["osum"]); g.branch("Brtrue", "hero_want_tag")
        g.ldloc(L["ocd"]); g.branch("Brfalse", "hero_notag")
        g.label("hero_want_tag")
        g.ldloc(L["hp"]); g.ldloc(L["hpt"]); g.emit("Div"); g.ldc_r4(0.35); g.emit("Clt")
        g.branch("Brfalse", "hero_notag")
        D.fill(("sub", sx, 22.0), ("sub", y0, 36.0), 44, 13, (0.85, 0.22, 0.22, 0.90))
        D.label(("sub", sx, 22.0), ("sub", y0, 37.0), 44, 14, "THẤP MÁU", L["st_hp"], (1.0, 1.0, 1.0, 1.0))
        g.label("hero_notag")

        g.ldloc(L["draw"])
        g.ldc_i4(1)
        g.emit("Add")
        g.stloc(L["draw"])
        g.branch("Br", "hero_loop")
        g.label("hero_end")

    esp_loop()

    # ---- Monster ESP loop (omon / ommm) ----
    def mon_loop() -> None:
        g.ldloc(L["omon"]); g.branch("Brtrue", "mon_start")
        g.ldloc(L["ommm"]); g.branch("Brfalse", "mon_end")
        g.label("mon_start")
        g.ldloc(L["esp"]); g.branch("Brfalse", "hero_end")
        g.ldloc(L["am"]); g.call(m_am_monsters, 1); g.stloc(L["mlist"])
        g.ldloc(L["mlist"]); g.branch("Brfalse", "mon_end")
        g.ldloc(L["mlist"]); g.call(m_ienum_getenum, 1); g.stloc(L["menum"])
        g.ldloc(L["menum"]); g.branch("Brfalse", "mon_end")
        g.ldc_i4(0); g.stloc(L["mcnt"])
        g.label("mon_loop")
        g.ldloc(L["mcnt"]); g.ldc_i4(48); g.emit("Cgt"); g.branch("Brtrue", "mon_end")
        g.ldloc(L["menum"]); g.call(m_ienum_move, 1); g.branch("Brfalse", "mon_end")
        g.ldloc(L["mcnt"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["mcnt"])
        g.ldloc(L["menum"]); g.call(m_ienum_cur, 1); g.stloc(L["actor"])
        g.ldloc(L["actor"]); g.branch("Brfalse", "mon_loop")
        g.ldloc(L["actor"]); g.call(handle_ext, 1); g.stloc(L["actor"])
        g.ldloc(L["actor"]); g.branch("Brfalse", "mon_loop")
        g.ldloc(L["actor"]); g.call(m_al_ishost, 1); g.branch("Brtrue", "mon_loop")
        g.ldloc(L["actor"]); g.emit("Ldfld", f_vc); g.stloc(L["vc"])
        g.ldloc(L["vc"]); g.branch("Brfalse", "mon_loop")
        g.ldloc(L["vc"]); g.call(m_al_hp, 1); g.emit("Conv_R4"); g.stloc(L["hp"])
        g.ldloc(L["vc"]); g.call(m_al_hpt, 1); g.emit("Conv_R4"); g.stloc(L["hpt"])
        g.ldloc(L["hpt"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "mon_loop")
        g.ldloc(L["hp"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "mon_loop")
        # Chi Quai Xin (omboss): hpt >= 4500
        g.ldloc(L["omboss"]); g.branch("Brfalse", "mon_boss_ok")
        g.ldloc(L["hpt"]); g.ldc_r4(4500.0); g.emit("Clt"); g.branch("Brtrue", "mon_loop")
        g.label("mon_boss_ok")
        # Khong Ve Khi Thay (omnovis)
        g.ldloc(L["omnovis"]); g.branch("Brfalse", "mon_vis_ok")
        g.ldloc(L["actor"]); g.call(m_al_bvis, 1); g.branch("Brtrue", "mon_loop")
        g.label("mon_vis_ok")
        # pos
        g.ldloc(L["actor"]); g.emit("Ldfld", f_mytr); g.stloc(L["tr"])
        g.ldloc(L["tr"]); g.branch("Brfalse", "mon_pos_fb")
        g.ldloc(L["tr"]); g.call(m_tr_pos, 1); g.stloc(L["vec3"]); g.branch("Br", "mon_pos_ok")
        g.label("mon_pos_fb")
        g.ldloc(L["actor"]); g.call(m_al_pos, 1); g.stloc(L["vec3"])
        g.label("mon_pos_ok")
        # minimap quai
        g.ldloc(L["ommm"]); g.branch("Brfalse", "mon_mm_done")
        g.ldc_r4(0.5); g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x); g.ldc_r4(0.009174312); g.emit("Mul"); g.emit("Add")
        g.ldc_r4(227.8125); g.emit("Mul"); g.stloc(L["gx1"])
        g.ldc_r4(0.5); g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z); g.ldc_r4(0.009174312); g.emit("Mul"); g.emit("Sub")
        g.ldc_r4(227.8125); g.emit("Mul"); g.stloc(L["gy1"])
        g.ldloc(L["gx1"]); g.ldc_r4(15.0); g.emit("Clt"); g.branch("Brfalse", "mon_mmx1")
        g.ldc_r4(15.0); g.stloc(L["gx1"]); g.branch("Br", "mon_mmx2")
        g.label("mon_mmx1")
        g.ldloc(L["gx1"]); g.ldc_r4(212.8); g.emit("Cgt"); g.branch("Brfalse", "mon_mmx2")
        g.ldc_r4(212.8); g.stloc(L["gx1"])
        g.label("mon_mmx2")
        g.ldloc(L["gy1"]); g.ldc_r4(15.0); g.emit("Clt"); g.branch("Brfalse", "mon_mmy1")
        g.ldc_r4(15.0); g.stloc(L["gy1"]); g.branch("Br", "mon_mmy2")
        g.label("mon_mmy1")
        g.ldloc(L["gy1"]); g.ldc_r4(212.8); g.emit("Cgt"); g.branch("Brfalse", "mon_mmy2")
        g.ldc_r4(212.8); g.stloc(L["gy1"])
        g.label("mon_mmy2")
        D.fill(("sub", ("l", L["gx1"]), 3.0), ("sub", ("l", L["gy1"]), 3.0), 6, 6, (0.98, 0.80, 0.20, 0.95))
        g.label("mon_mm_done")
        g.ldloc(L["omon"]); g.branch("Brfalse", "mon_loop")
        g.ldloc(L["cam"]); g.ldloc(L["vec3"]); g.call(m_w2s, 2); g.stloc(L["sp"])
        g.ldloc(L["sp"]); g.emit("Ldfld", f_v3z); g.stloc(L["z"])
        g.ldloc(L["z"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "mon_loop")
        g.ldloc(L["sp"]); g.emit("Ldfld", f_v3x); g.stloc(L["sx"])
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldloc(L["sp"]); g.emit("Ldfld", f_v3y); g.emit("Sub"); g.stloc(L["sy"])
        g.ldloc(L["sx"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", "mon_loop")
        g.ldloc(L["sx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.emit("Cgt"); g.branch("Brtrue", "mon_loop")
        g.ldloc(L["sy"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", "mon_loop")
        g.ldloc(L["sy"]); g.ldloc(L["sh"]); g.emit("Conv_R4"); g.emit("Cgt"); g.branch("Brtrue", "mon_loop")
        D.frame(("sub", ("l", L["sx"]), 18.0), ("sub", ("l", L["sy"]), 36.0), 36, 36, 1.2, (0.98, 0.80, 0.20, 0.90))
        g.ldloc(L["omhp"]); g.branch("Brfalse", "mon_nohp")
        g.ldloc(L["hp"]); g.ldloc(L["hpt"]); g.emit("Div"); g.stloc(L["tmpf"])
        D.fill(("sub", ("l", L["sx"]), 20.0), ("sub", ("l", L["sy"]), 44.0), 40, 5, (0.04, 0.06, 0.08, 0.88))
        D.fill(("sub", ("l", L["sx"]), 20.0), ("sub", ("l", L["sy"]), 44.0), ("mul", ("l", L["tmpf"]), 40.0), 5, (0.98, 0.80, 0.20, 0.98))
        g.label("mon_nohp")
        g.ldloc(L["omdist"]); g.branch("Brfalse", "mon_loop")
        g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "mon_loop")
        g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x); g.emit("Ldsfld", f_hx); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Mul")
        g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z); g.emit("Ldsfld", f_hz); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Mul"); g.emit("Add")
        g.emit("Conv_R8"); g.call(m_math_sqrt, 1); g.emit("Conv_I4"); g.stloc(L["tmp"])
        g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("m"); g.call(m_concat, 2); g.stloc(L["lblname"])
        D.label_var(("sub", ("l", L["sx"]), 30.0), ("add", ("l", L["sy"]), 2.0), 60, 14, L["lblname"], L["st_hp"], (0.98, 0.85, 0.35, 1.0))
        g.branch("Br", "mon_loop")
        g.label("mon_end")

    mon_loop()

    g.label("esp_done")
    # =====================================================================
    # 3) VE MENU (an/hien bang omenu)
    # =====================================================================
    mx_e = ("i", L["mmx"])
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "menu_done")

    def _off(a, d):
        if isinstance(a, (int, float)):
            return a + d
        return ("add", a, d)

    _RR_INSETS = {4: (2, 1), 6: (3, 1), 8: (4, 2), 10: (6, 4, 2, 1), 12: (6, 4, 2, 1), 14: (7, 4, 2, 1), 18: (8, 5, 3, 1)}
    def rr_fill(x, y, w, h, radius, c):
        n = len(_RR_INSETS[radius])
        for k, ins in enumerate(_RR_INSETS[radius]):
            D.fill(_off(x, ins), _off(y, k), w - 2 * ins, 1, c)
            D.fill(_off(x, ins), _off(y, h - 1 - k), w - 2 * ins, 1, c)
        D.fill(x, _off(y, n), w, h - 2 * n, c)

    # ---- Silver Metallic Glass Window (920x366, y=160..526) ----
    D.fill(mx_e, 160, 920, 366, (0.04, 0.055, 0.075, 0.78))
    D.frame(mx_e, 160, 920, 366, 1.5, (0.80, 0.84, 0.90, 0.90))

    # thanh tieu de bac anh kim (chi co ▼ Koi Cheat va ×, khong badge)
    D.fill(mx_e, 160, 920, 34, (0.80, 0.84, 0.89, 0.96))
    D.fill(mx_e, 160, 920, 2, (0.94, 0.96, 0.99, 0.95))
    D.label(_off(mx_e, 10), 163, 24, 28, "▼", L["st_tab"], (0.08, 0.10, 0.14, 1.0))
    D.label(_off(mx_e, 36), 162, 260, 30, "Koi Cheat", L["st_hdr"], (0.08, 0.10, 0.14, 1.0))
    D.label(_off(mx_e, 882), 161, 30, 32, "×", L["st_x"], (0.08, 0.10, 0.14, 1.0))

    # hang tab compact vien bac + duong ke ngang ben duoi
    tab_names = ["Chức Năng Chính", "Trang Phục", "Quái", "Cài Đặt"]
    for i, tn in enumerate(tab_names):
        tx = _off(mx_e, 14 + i * 144.0)
        g.ldloc(L["tab"])
        g.ldc_i4(i)
        g.emit("Ceq")
        g.branch("Brfalse", f"tab{i}_off")
        D.fill(tx, 200, 136.0, 26, (0.80, 0.84, 0.89, 0.95))
        D.frame(tx, 200, 136.0, 26, 1.0, (0.95, 0.97, 0.99, 0.95))
        D.label(tx, 200, 136.0, 26, tn, L["st_tab"], (0.08, 0.10, 0.14, 1.0))
        g.branch("Br", f"tab{i}_done")
        g.label(f"tab{i}_off")
        D.fill(tx, 200, 136.0, 26, (0.05, 0.07, 0.10, 0.72))
        D.frame(tx, 200, 136.0, 26, 1.0, (0.76, 0.80, 0.86, 0.65))
        D.label(tx, 200, 136.0, 26, tn, L["st_tabn"], (0.90, 0.93, 0.96, 1.0))
        g.label(f"tab{i}_done")
    D.fill(_off(mx_e, 10), 232, 900, 1.0, (0.78, 0.82, 0.88, 0.75))

    row_uid = [0]

    def draw_chk(cx_off, cy, title, on_loc):
        uid = row_uid[0]
        row_uid[0] += 1
        cx = _off(mx_e, cx_off)
        if on_loc is None:
            D.fill(cx, cy + 2, 20, 20, (0.04, 0.06, 0.08, 0.65))
            D.frame(cx, cy + 2, 20, 20, 1.2, (0.76, 0.80, 0.86, 0.70))
            D.label(_off(cx, 28), cy, 146, 24, title, L["st_lbl"], (0.86, 0.89, 0.93, 1.0))
            return
        g.ldloc(L[on_loc])
        g.branch("Brfalse", f"chk{uid}_off")
        D.fill(cx, cy + 2, 20, 20, (0.82, 0.86, 0.91, 0.96))
        D.frame(cx, cy + 2, 20, 20, 1.2, (0.95, 0.97, 1.0, 0.95))
        D.label(cx, cy + 1, 20, 22, "✓", L["st_tab"], (0.06, 0.08, 0.12, 1.0))
        D.label(_off(cx, 28), cy, 146, 24, title, L["st_bold"], (0.96, 0.98, 1.0, 1.0))
        g.branch("Br", f"chk{uid}_done")
        g.label(f"chk{uid}_off")
        D.fill(cx, cy + 2, 20, 20, (0.04, 0.06, 0.08, 0.65))
        D.frame(cx, cy + 2, 20, 20, 1.2, (0.76, 0.80, 0.86, 0.70))
        D.label(_off(cx, 28), cy, 146, 24, title, L["st_lbl"], (0.86, 0.89, 0.93, 1.0))
        g.label(f"chk{uid}_done")

    def draw_setting_row(idx, title):
        ry = 248 + idx * 44
        D.frame(_off(mx_e, 26), ry + 4, 20, 20, 1.2, (0.78, 0.82, 0.88, 0.80))
        D.fill(_off(mx_e, 27), ry + 5, 18, 18, (0.04, 0.06, 0.08, 0.60))
        D.label(_off(mx_e, 56), ry + 2, 420, 24, title, L["st_lbl"], (0.90, 0.93, 0.96, 1.0))

    # ---- noi dung theo tab ----
    g.ldloc(L["tab"])
    g.branch("Brtrue", "content_not0")
    # Box 1: Tong quan ESP
    D.frame(_off(mx_e, 14), 240, 892, 46, 1.0, (0.78, 0.82, 0.88, 0.65))
    draw_chk(26, 251, "Vẽ ESP", "esp")
    draw_chk(206, 251, "Vẽ Minimap", "omm")
    draw_chk(386, 251, "Không Vẽ Khi Thấy", "onovis")
    draw_chk(566, 251, "Icon Tướng", "oicon")

    # Box 2: Chi tiet Tuong (2 hang)
    D.frame(_off(mx_e, 14), 294, 892, 78, 1.0, (0.78, 0.82, 0.88, 0.65))
    draw_chk(26, 304, "Đường Kẻ", "oline")
    draw_chk(206, 304, "Bổ Trợ", "osum")
    draw_chk(386, 304, "Biểu Tượng", "oicon")
    draw_chk(566, 304, "Vòng 3D", "oring")
    draw_chk(746, 304, "Máu", "ohp")
    draw_chk(26, 340, "Hộp", "obox")
    draw_chk(206, 340, "Khoảng Cách", "odist")
    draw_chk(386, 340, "Hồi Chiêu", "ocd")
    draw_chk(566, 340, "Cảnh Báo", "owarn")
    draw_chk(746, 340, "Tên", "oname")

    # Box 3: Quai & Linh (2 hang)
    D.frame(_off(mx_e, 14), 380, 892, 78, 1.0, (0.78, 0.82, 0.88, 0.65))
    draw_chk(26, 390, "ESP Quái", "omon")
    draw_chk(206, 390, "Minimap Quái", "ommm")
    draw_chk(386, 390, "Không Vẽ Khi Thấy", "omnovis")
    draw_chk(26, 426, "Máu Quái", "omhp")
    draw_chk(206, 426, "Khoảng Cách", "omdist")
    draw_chk(386, 426, "Chỉ Quái Xịn", "omboss")

    # Bottom bar: slider cam_zoom [1.0..2.5] + checkbox Lech Phai
    D.frame(_off(mx_e, 14), 466, 892, 46, 1.0, (0.78, 0.82, 0.88, 0.65))
    D.fill(_off(mx_e, 26), 477, 636, 24, (0.04, 0.06, 0.08, 0.72))
    D.frame(_off(mx_e, 26), 477, 636, 24, 1.0, (0.78, 0.82, 0.88, 0.75))
    thumb_x = ("add", mx_e, ("add", 26.0, ("mul", ("div", ("sub", ("l", L["cam_zoom"]), 1.0), 1.5), 622.0)))
    D.fill(thumb_x, 477, 14, 24, (0.82, 0.86, 0.91, 0.96))
    g.emit("Ldloca", L["cam_zoom"]); g.ldstr("F3"); g.call(m_single_tostr, 2); g.stloc(L["zoom_str"])
    D.label_var(_off(mx_e, 26), 477, 636, 24, L["zoom_str"], L["st_center"], (0.94, 0.96, 0.98, 1.0))
    draw_chk(682, 477, "Lệch Phải", "opos")
    g.branch("Br", "content_done")

    g.label("content_not0")
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not1")
    # ---- Trang phuc all-hero: framed box + header + 2x4 card + Kich hoat ----
    D.frame(_off(mx_e, 14), 240, 892, 272, 1.0, (0.78, 0.82, 0.88, 0.65))
    D.label_var(_off(mx_e, 28), 246, 360, 26, L["p_hdr"], L["st_bold"], (0.96, 0.98, 1.0, 1.0))
    # "Trang x/y"
    g.ldstr("Trang ")
    g.ldloc(L["skin_page"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldstr("/"); g.call(m_concat, 2)
    g.ldloc(L["skin_pages"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.stloc(L["p_pglbl"])
    D.label_var(_off(mx_e, 672), 246, 112, 26, L["p_pglbl"], L["st_small_r"], (0.80, 0.84, 0.90, 1.0))
    D.fill(_off(mx_e, 796), 246, 42, 26, (0.05, 0.07, 0.10, 0.72))
    D.frame(_off(mx_e, 796), 246, 42, 26, 1.0, (0.78, 0.82, 0.88, 0.75))
    D.label(_off(mx_e, 796), 246, 42, 26, "<", L["st_tabn"], (0.94, 0.96, 0.98, 1.0))
    D.fill(_off(mx_e, 846), 246, 42, 26, (0.05, 0.07, 0.10, 0.72))
    D.frame(_off(mx_e, 846), 246, 42, 26, 1.0, (0.78, 0.82, 0.88, 0.75))
    D.label(_off(mx_e, 846), 246, 42, 26, ">", L["st_tabn"], (0.94, 0.96, 0.98, 1.0))

    g.ldstr("koi_skin_"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldc_i4(0); g.call(get, 2); g.stloc(L["sel"])

    for k in range(8):
        cx = _off(mx_e, 28 + (k % 2) * 436)
        cy = 282 + (k // 2) * 44
        g.ldloc(L["skin_page"]); g.ldc_i4(8); g.emit("Mul"); g.ldc_i4(k); g.emit("Add"); g.stloc(L["skin_slot"])
        g.ldloc(L["skin_slot"]); g.ldloc(L["skin_cnt"]); g.emit("Clt")
        g.branch("Brfalse", f"card{k}_done")
        g.ldloc(L["skin_nm_arr"]); g.ldloc(L["skin_slot"]); g.emit("Ldelem_Ref"); g.stloc(L["p_cname"])
        g.ldloc(L["skin_idx_arr"]); g.ldloc(L["skin_slot"]); g.emit("Ldelem_I4")
        g.ldloc(L["sel"]); g.emit("Ceq")
        g.branch("Brfalse", f"card{k}_norm")
        D.fill(cx, cy, 424, 38, (0.80, 0.84, 0.89, 0.24))
        D.frame(cx, cy, 424, 38, 1.2, (0.94, 0.96, 0.99, 0.95))
        D.label_var(_off(cx, 12), cy + 2, 400, 20, L["p_cname"], L["st_bold"], (0.98, 0.99, 1.0, 1.0))
        D.label(_off(cx, 12), cy + 19, 400, 16, "ĐANG CHỌN", L["st_small"], (0.86, 0.90, 0.96, 1.0))
        g.branch("Br", f"card{k}_done")
        g.label(f"card{k}_norm")
        D.fill(cx, cy, 424, 38, (0.04, 0.06, 0.08, 0.65))
        D.frame(cx, cy, 424, 38, 1.0, (0.76, 0.80, 0.86, 0.55))
        D.label_var(_off(cx, 12), cy + 2, 400, 20, L["p_cname"], L["st_lbl"], (0.88, 0.91, 0.95, 1.0))
        D.label(_off(cx, 12), cy + 19, 400, 16, "Chạm để chọn", L["st_small"], (0.60, 0.64, 0.70, 1.0))
        g.label(f"card{k}_done")

    D.fill(_off(mx_e, 28), 464, 860, 36, (0.80, 0.84, 0.89, 0.95))
    D.frame(_off(mx_e, 28), 464, 860, 36, 1.0, (0.95, 0.97, 1.0, 0.95))
    D.label(_off(mx_e, 28), 464, 860, 36, "Kích hoạt skin", L["st_tab"], (0.08, 0.10, 0.14, 1.0))
    g.branch("Br", "content_done")

    g.label("content_not1")
    g.ldloc(L["tab"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not2")
    D.frame(_off(mx_e, 14), 240, 892, 272, 1.0, (0.78, 0.82, 0.88, 0.65))
    D.label(_off(mx_e, 14), 340, 892, 26, "Quái & lính", L["st_qtitle"], (0.96, 0.98, 1.0, 1.0))
    D.label(_off(mx_e, 14), 372, 892, 22, "ESP quái rừng và lính đang được hoàn thiện.", L["st_center"], (0.72, 0.76, 0.82, 1.0))
    D.fill(_off(mx_e, 396), 410, 128, 28, (0.05, 0.07, 0.10, 0.72))
    D.frame(_off(mx_e, 396), 410, 128, 28, 1.0, (0.78, 0.82, 0.88, 0.65))
    D.label(_off(mx_e, 396), 410, 128, 28, "SẮP RA MẮT", L["st_micro"], (0.88, 0.91, 0.95, 1.0))
    g.branch("Br", "content_done")

    g.label("content_not2")
    D.frame(_off(mx_e, 14), 240, 892, 272, 1.0, (0.78, 0.82, 0.88, 0.65))
    draw_setting_row(0, "Vị trí menu")
    g.ldloc(L["opos"])
    g.branch("Brfalse", "pos_txt_center")
    D.label(_off(mx_e, 720), 250, 160, 24, "Phải", L["st_val"], (0.92, 0.94, 0.97, 1.0))
    g.branch("Br", "pos_txt_done")
    g.label("pos_txt_center")
    D.label(_off(mx_e, 720), 250, 160, 24, "Giữa", L["st_val"], (0.92, 0.94, 0.97, 1.0))
    g.label("pos_txt_done")
    draw_setting_row(1, "Phiên bản")
    D.label(_off(mx_e, 720), 294, 160, 24, "v4.2", L["st_val"], (0.72, 0.76, 0.82, 1.0))
    draw_setting_row(2, "Ẩn menu")
    D.label(_off(mx_e, 720), 338, 160, 24, "Bấm", L["st_val"], (0.92, 0.94, 0.97, 1.0))
    g.label("content_done")
    g.label("menu_done")

    # =====================================================================
    # 4) FAB bat/tat menu (luon hien, tren ben phai, to hon)
    # =====================================================================
    g.ldloc(L["sw"]); g.ldc_i4(50); g.emit("Sub"); g.stloc(L["fx"])
    g.ldloc(L["sh"]); g.ldc_i4(2); g.emit("Div"); g.ldc_i4(138); g.emit("Sub"); g.stloc(L["fy"])
    fx_i = ("i", L["fx"])
    fy_i = ("i", L["fy"])
    rr_fill(_off(fx_i, -1), _off(fy_i, 2), 42, 40, 8, (0.0, 0.0, 0.0, 0.35))
    rr_fill(fx_i, fy_i, 40, 40, 8, (0.067, 0.071, 0.082, 0.95))
    D.frame(fx_i, fy_i, 40, 40, 1.0, (1.0, 1.0, 1.0, 0.12))
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "fab_draw_closed")
    D.label(fx_i, _off(fy_i, 6), 40, 28, "×", L["st_x"], (0.93, 0.93, 0.94, 1.0))
    g.branch("Br", "fab_draw_done")
    g.label("fab_draw_closed")
    D.fill(_off(fx_i, 12), _off(fy_i, 13.5), 16, 1.8, (0.93, 0.93, 0.94, 0.98))
    D.fill(_off(fx_i, 12), _off(fy_i, 20.0), 16, 1.8, (0.93, 0.93, 0.94, 0.98))
    D.fill(_off(fx_i, 12), _off(fy_i, 26.5), 16, 1.8, (0.93, 0.93, 0.94, 0.98))
    g.label("fab_draw_done")

    g.label("ongui_ret")
    g.emit("Ret", 0)
    mid_ongui = g.add_method()
    kh.add_fix(b, LOG, "OnGUI", [], mid_ongui)

    return None


def build_standalone(tag: str = "esp21") -> None:
    b = ic.parse(PLAIN.read_bytes())
    add_koi_menu(b, tag)
    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    assert len(b2.extern_methods) == len(b.extern_methods)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods),
          "plain", len(plain), "wrapped", len(blob), "->", out)


if __name__ == "__main__":
    build_standalone(sys.argv[1] if len(sys.argv) > 1 else "esp21")
