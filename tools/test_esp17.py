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
from crimson_assets import get_embedded_assets  # noqa: E402
from koi_ui import Draw  # noqa: E402
from koi_vm import Asm  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
RECT = "UnityEngine.Rect, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
GUI = "UnityEngine.GUI, UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
SCREEN = "UnityEngine.Screen, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
EVENT = "UnityEngine.Event, UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
INPUT = "UnityEngine.Input, UnityEngine.InputLegacyModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
SKILLCOMP = f"Assets.Scripts.GameLogic.SkillComponent, {P}"
SKILLSLOT = f"Assets.Scripts.GameLogic.SkillSlot, {P}"
SKILLSLOT_ARR = f"Assets.Scripts.GameLogic.SkillSlot[], {P}"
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
VINT3 = "VInt3, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
CRYPTIC_INT = "CrypticInt32, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
SKILL = f"Assets.Scripts.GameLogic.Skill, {P}"
RESSKILLCFG = "ResData.ResSkillCfgInfo, AovTdr, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
TEXTCACHE = f"Assets.Scripts.Common.TextCache, {P}"
BLOGIC = f"Assets.Scripts.GameLogic.BattleLogic, {P}"
SLVLCTX = f"Assets.Scripts.GameLogic.SLevelContext, {P}"
SINGLETON_BL = f"Singleton`1[[{BLOGIC}]], CoreLib, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
CAMSYS = f"CameraSystem, {P}"
MONOSINGLETON_CAM = f"MonoSingleton`1[[{CAMSYS}]], Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
SCALEMODE = "UnityEngine.ScaleMode, UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
IMGCONV = "UnityEngine.ImageConversion, UnityEngine.ImageConversionModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
CONVERT = "System.Convert, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
BYTE_ARR = "System.Byte[], mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"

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
    t_input = kh.ensure_type(b, INPUT)
    t_skcomp = kh.ensure_type(b, SKILLCOMP)
    t_skslot = kh.ensure_type(b, SKILLSLOT)
    t_skarr = kh.ensure_type(b, SKILLSLOT_ARR)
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
    t_vint3 = kh.ensure_type(b, VINT3)
    t_cryptic = kh.ensure_type(b, CRYPTIC_INT)
    t_skill = kh.ensure_type(b, SKILL)
    t_rescfg = kh.ensure_type(b, RESSKILLCFG)
    t_textcache = kh.ensure_type(b, TEXTCACHE)
    t_blogic = kh.ensure_type(b, BLOGIC)
    t_slvlctx = kh.ensure_type(b, SLVLCTX)
    t_sbl = kh.ensure_type(b, SINGLETON_BL)
    t_camsys = kh.ensure_type(b, CAMSYS)
    t_mcam = kh.ensure_type(b, MONOSINGLETON_CAM)
    t_scalemode = kh.ensure_type(b, SCALEMODE)
    t_imgconv = kh.ensure_type(b, IMGCONV)
    t_convert = kh.ensure_type(b, CONVERT)
    t_byte_arr = kh.ensure_type(b, BYTE_ARR)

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
    m_evt_use = add_em(b, t_event, "Use", [])
    m_input_tc = add_em(b, t_input, "get_touchCount", [])
    m_pp_setfloat = add_em(b, i_pp, "SetFloat", [t_str, t_single])
    m_pp_getfloat = add_em(b, i_pp, "GetFloat", [t_str, t_single])
    m_al_bvis = add_em(b, t_al, "get_bVisible", [])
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
    m_unscaled_time = add_em(b, t_time, "get_unscaledTime", [])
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
    m_style_wrap = add_em(b, t_style, "set_wordWrap", [t_bool])
    m_slot_ready = add_em(b, t_skslot, "get_IsCDReady", [])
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
    m_rt_getactive = add_em(b, t_rt, "get_active", [])
    m_rt_setactive = add_em(b, t_rt, "set_active", [t_rt])
    m_tex2d_ctor = add_em(b, t_tex2d, ".ctor", [t_int, t_int, t_texfmt, t_bool])
    m_tex2d_read = add_em(b, t_tex2d, "ReadPixels", [t_rect, t_int, t_int])
    m_tex2d_getpx = add_em(b, t_tex2d, "GetPixel", [t_int, t_int])
    m_tex2d_setpx = add_em(b, t_tex2d, "SetPixel", [t_int, t_int, t_color])
    m_tex2d_apply = add_em(b, t_tex2d, "Apply", [])
    m_al_ishostplayer = add_em(b, t_al, "IsHostPlayer", [])
    m_al_objid = add_em(b, t_al, "get_ObjID", [])
    m_pp_getstr = add_em(b, i_pp, "GetString", [t_str, t_str])
    m_str_chars = add_em(b, t_str, "get_Chars", [t_int])
    m_str_neq = add_em(b, t_str, "op_Inequality", [t_str, t_str])
    t_int_arr = kh.ensure_type(b, "System.Int32[], mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089")
    t_str_arr = kh.ensure_type(b, "System.String[], mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089")
    m_str_idx1 = add_em(b, t_str, "IndexOf", [t_str])
    m_str_idx2 = add_em(b, t_str, "IndexOf", [t_str, t_int])
    m_str_sub2 = add_em(b, t_str, "Substring", [t_int, t_int])
    m_str_len = add_em(b, t_str, "get_Length", [])
    m_int_parse = add_em(b, t_int, "Parse", [t_str])
    m_concat3 = add_em(b, t_str, "Concat", [t_str, t_str, t_str])
    m_obj_bool = add_em(b, t_obj, "op_Implicit", [t_obj])
    m_al_loc = add_em(b, t_al, "get_location", [])
    m_vint3_vec3 = add_em(b, t_vint3, "op_Explicit", [t_vint3])
    m_slot_cd = add_em(b, t_skslot, "get_CurSkillCD", [])
    m_slot_id = add_em(b, t_skslot, "get_CurSkillID", [])
    m_slot_realsk = add_em(b, t_skslot, "get_RealSkillObj", [])
    m_cryptic_int = add_em(b, t_cryptic, "op_Implicit", [t_cryptic])
    m_skill_icon = add_em(b, t_skill, "get_IconName", [])
    m_tc_icon = add_em(b, t_textcache, "GetIconPath", [t_str])
    m_sbl_has = add_em(b, t_sbl, "HasInstance", [])
    m_sbl_get = add_em(b, t_sbl, "GetInstance", [])
    m_bl_ctx = add_em(b, t_blogic, "GetCurLvelContext", [])
    m_ctx_flip = add_em(b, t_slvlctx, "get_bMiniMapBgFlip", [])
    m_mcam_has = add_em(b, t_mcam, "HasInstance", [])
    m_mcam_get = add_em(b, t_mcam, "GetInstance", [])
    m_cam_hchg = add_em(b, t_camsys, "OnCameraHeightChanged", [])
    m_gui_drawtex8 = add_em(b, t_gui, "DrawTexture", [t_rect, t_tex, t_scalemode, t_bool, t_single, t_color, t_single, t_single])
    m_b64 = add_em(b, t_convert, "FromBase64String", [t_str])
    m_loadimg = add_em(b, t_imgconv, "LoadImage", [t_tex2d, t_byte_arr])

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
    f_skctrl = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "SkillControl"))
    f_skarr = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_skcomp, "SkillSlotArray"))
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
        fuvi = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_uv{i}", t_rect, -1))
        ic_slots.append((fci, fti, fuvi))

    # --- field append (Transform / cache tinh) ---
    f_mytr = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_al, "myTransform"))
    f_slot_initcfg = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_skslot, "InitSkillCfg"))
    f_rcfg_icon = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_rescfg, "szIconPath"))
    f_cui_addeddir = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_cui, "s_Sprite_Dynamic_AddedSkill_Dir"))
    f_ctx_mw = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_slvlctx, "mapWidth"))
    f_ctx_mh = len(b.fields)
    b.fields.append(ic.FieldDef(False, t_slvlctx, "mapHeight"))

    def add_static(name: str, ftype: int) -> int:
        fid = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_log, name, ftype, -1))
        return fid

    f_ic_rr = add_static("koi_s_ic_rr", t_int)
    f_sk_rr = add_static("koi_s_sk_rr", t_int)
    f_cam_drag = add_static("koi_s_cam_drag", t_int)
    SK_SLOTS = 32
    sk_slots = []
    for i in range(SK_SLOTS):
        fsi = add_static(f"koi_sk_id{i}", t_int)
        fst = add_static(f"koi_sk_t{i}", t_tex)
        fsu = add_static(f"koi_sk_uv{i}", t_rect)
        sk_slots.append((fsi, fst, fsu))
    hp_slots = []
    for i in range(IC_SLOTS):
        fi = add_static(f"koi_hp_i{i}", t_int)
        ft = add_static(f"koi_hp_t{i}", t_int)
        fs = add_static(f"koi_hp_s{i}", t_str)
        hp_slots.append((fi, ft, fs))

    f_cfg: dict[str, int] = {}
    for loc in ("esp", "tab", "obox", "oicon", "oname", "omon", "opos", "omenu", "omm",
                "onovis", "oline", "ohp", "odist", "oring", "owarn", "osum", "ocd",
                "ommm", "omnovis", "omhp", "omdist", "omboss", "ounlock"):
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
    f_touch_fr = add_static("koi_s_touch_fr", t_int)
    f_tri_down = add_static("koi_s_tri_down", t_int)
    f_tri_wait2 = add_static("koi_s_tri_wait2", t_int)
    f_tri_t1 = add_static("koi_s_tri_t1", t_single)
    f_es_off = add_static("koi_s_es_off", t_int)
    f_apply_t = add_static("koi_s_apply_t", t_single)
    f_diamond_tex = add_static("koi_s_diamond", t_tex)
    f_ui_tex_init = add_static("koi_s_uitex_init", t_int)
    f_tex_bg = add_static("koi_s_tex_bg", t_tex)
    f_tex_logo = add_static("koi_s_tex_logo", t_tex)
    f_tex_grad = add_static("koi_s_tex_grad", t_tex)
    f_cd_buf = add_static("koi_s_cd_buf", t_int_arr)
    f_cd_cnt = add_static("koi_s_cd_cnt", t_int)
    f_cd_str = add_static("koi_s_cd_str", t_str)
    boss_slots = []
    for bi in range(6):
        boss_slots.append((
            add_static(f"koi_boss_id{bi}", t_int),
            add_static(f"koi_boss_hp{bi}", t_int),
            add_static(f"koi_boss_hpt{bi}", t_int),
        ))
    f_boss_cnt = add_static("koi_s_boss_cnt", t_int)

    STYLE_SPECS = (
        ("st_lbl", 12, 0, 3),
        ("st_bold", 12, 1, 3),
        ("st_small", 11, 0, 3),
        ("st_small_r", 11, 0, 5),
        ("st_hdr", 17, 1, 3),
        ("st_title", 15, 1, 3),
        ("st_sec", 11, 1, 3),
        ("st_tab", 12, 1, 4),
        ("st_val", 13, 1, 5),
        ("st_center", 12, 0, 4),
        ("st_right", 11, 0, 5),
        ("st_micro", 10, 1, 4),
        ("st_micro_l", 10, 0, 3),
        ("st_tabn", 12, 0, 4),
        ("st_qtitle", 15, 1, 4),
        ("st_x", 18, 0, 4),
        ("st_hp", 9, 1, 4),
        ("st_cd", 13, 1, 4),
        ("st_cd_big", 16, 1, 4),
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
                 ("koi_o_hp", 1), ("koi_o_mm", 1),
                 ("koi_menu", 1), ("koi_o_m_in", 1), ("koi_cfg_v3", 1)):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.ldstr("koi_camera_zoom")
    a.ldc_r4(1.6)
    a.call(m_pp_setfloat, 2)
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
    a.ldstr("koi_cfg_v6")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "cfg6_done")
    for k, v in (("koi_menu", 1), ("koi_cfg_v6", 1)):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.label("cfg6_done")
    a.ldstr("koi_cfg_v7")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "cfg7_done")
    for k, v in (("koi_unlock_skin", 1), ("koi_o_line", 0), ("koi_cfg_v7", 1)):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.label("cfg7_done")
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
        "ui_s", "mmy", "vx", "vy", "tc", "now", "es", "skc", "ska", "sks", "sklen", "bx",
        "ounlock", "mml", "mmt", "mmw", "mmh", "mmo", "mmp", "mms",
        "sk_id", "sk_ready", "sk_cd", "sk_cfg", "sk_obj", "sk_path", "sk_y", "sk_x",
        "mm_invw", "mm_invh", "mm_flip", "lvl_ctx", "st_cd", "st_cd_big", "bt_idx",
        "h_tex", "h_uv",
        "cd_s", "cd_len", "cd_idx", "cd_val", "cd_ch", "cd_slot", "cd_buf", "cd_cnt", "cd_off", "obj_id",
        "bk_rt", "bk_old", "bk_dst", "bk_x", "bk_y", "bk_dx", "bk_dy", "bk_d2",
        "bk_col_clr", "bk_col_ring", "bk_tw", "bk_th", "bk_rx", "bk_ry", "bk_rw", "bk_rh",
        "sum_rdy", "sum_cd",
        "st_sec", "st_micro_l", "ui_tex", "act_cnt",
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
                ("koi_o_m_hp", "omhp"), ("koi_o_m_dist", "omdist"), ("koi_o_m_boss", "omboss"),
                ("koi_unlock_skin", "ounlock"))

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
    g.call(m_scr_w, 0)
    g.stloc(L["sw"])
    g.call(m_scr_h, 0)
    g.stloc(L["sh"])
    g.label("cfg_loaded")

    def calc_mmx(pfx: str) -> None:
        # ui_s = clamp(min(sw * 0.72 / 900, sh * 0.68 / 460), 0.72, 2.8)
        g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(0.72); g.emit("Mul"); g.ldc_r4(900.0); g.emit("Div")
        g.stloc(L["ui_s"])
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(0.68); g.emit("Mul"); g.ldc_r4(460.0); g.emit("Div")
        g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["ui_s"]); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_uis_min_ok")
        g.ldloc(L["tmpf"]); g.stloc(L["ui_s"])
        g.label(f"{pfx}_uis_min_ok")
        g.ldloc(L["ui_s"]); g.ldc_r4(0.72); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_uis_lo_ok")
        g.ldc_r4(0.72); g.stloc(L["ui_s"])
        g.label(f"{pfx}_uis_lo_ok")
        g.ldloc(L["ui_s"]); g.ldc_r4(2.8); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_uis_hi_ok")
        g.ldc_r4(2.8); g.stloc(L["ui_s"])
        g.label(f"{pfx}_uis_hi_ok")
        # mmx = (sw - 900 * ui_s) * 0.5 + opos * 110 * ui_s
        g.ldloc(L["sw"]); g.emit("Conv_R4")
        g.ldc_r4(900.0); g.ldloc(L["ui_s"]); g.emit("Mul"); g.emit("Sub")
        g.ldc_r4(0.5); g.emit("Mul")
        g.ldloc(L["opos"]); g.emit("Conv_R4"); g.ldc_r4(110.0); g.emit("Mul"); g.ldloc(L["ui_s"]); g.emit("Mul")
        g.emit("Add"); g.emit("Conv_I4"); g.stloc(L["mmx"])
        # mmy = (sh - 460 * ui_s) * 0.44 (can giua sach se, tranh nut chieu & joystick)
        g.ldloc(L["sh"]); g.emit("Conv_R4")
        g.ldc_r4(460.0); g.ldloc(L["ui_s"]); g.emit("Mul"); g.emit("Sub")
        g.ldc_r4(0.44); g.emit("Mul"); g.emit("Conv_I4"); g.stloc(L["mmy"])

    calc_mmx("m1")

    # ---- 3-finger double-tap toggle (1 lan/frame, khong can thiep cam ung game) ----
    g.call(m_time_frame, 0); g.stloc(L["frame"])
    g.ldloc(L["frame"]); g.emit("Ldsfld", f_touch_fr); g.emit("Ceq")
    g.branch("Brtrue", "tri_done")
    g.ldloc(L["frame"]); g.emit("Stsfld", f_touch_fr)
    g.call(m_input_tc, 0); g.stloc(L["tc"])
    g.ldloc(L["tc"]); g.ldc_i4(3); g.emit("Clt"); g.branch("Brtrue", "tri_lt3")
    # tc >= 3: chi xu ly khi vua cham xuong (tri_down == 0)
    g.emit("Ldsfld", f_tri_down); g.branch("Brtrue", "tri_done")
    g.ldc_i4(1); g.emit("Stsfld", f_tri_down)
    g.call(m_unscaled_time, 0); g.stloc(L["now"])
    g.emit("Ldsfld", f_tri_wait2); g.branch("Brfalse", "tri_first")
    g.ldloc(L["now"]); g.emit("Ldsfld", f_tri_t1); g.emit("Sub")
    g.ldc_r4(0.65); g.emit("Cgt"); g.branch("Brtrue", "tri_first")
    # lan 2 trong 0.65s -> toggle omenu
    g.ldc_i4(0); g.emit("Stsfld", f_tri_wait2)
    g.ldc_r4(0.0); g.emit("Stsfld", f_tri_t1)
    g.ldloc(L["omenu"]); g.branch("Brtrue", "tri_off")
    g.ldc_i4(1); g.stloc(L["omenu"])
    g.branch("Br", "tri_save")
    g.label("tri_off")
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.label("tri_save")
    g.ldloc(L["omenu"]); g.emit("Stsfld", f_cfg["omenu"])
    g.ldstr("koi_menu"); g.ldloc(L["omenu"]); g.call(set_, 2)
    g.call(save, 0)
    g.branch("Br", "tri_done")
    g.label("tri_first")
    g.ldc_i4(1); g.emit("Stsfld", f_tri_wait2)
    g.ldloc(L["now"]); g.emit("Stsfld", f_tri_t1)
    g.branch("Br", "tri_done")
    g.label("tri_lt3")
    g.ldloc(L["tc"]); g.branch("Brtrue", "tri_done")
    g.ldc_i4(0); g.emit("Stsfld", f_tri_down)
    g.emit("Ldsfld", f_tri_wait2); g.branch("Brfalse", "tri_done")
    g.call(m_unscaled_time, 0); g.emit("Ldsfld", f_tri_t1); g.emit("Sub")
    g.ldc_r4(0.65); g.emit("Cgt"); g.branch("Brfalse", "tri_done")
    g.ldc_i4(0); g.emit("Stsfld", f_tri_wait2)
    g.label("tri_done")

    # ---- click / drag / up handling (MouseDown == 0, MouseUp == 1, MouseDrag == 3) ----
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "click_done")
    g.ldloc(L["etype"]); g.branch("Brfalse", "click_ev_ok")
    g.ldloc(L["etype"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brtrue", "click_ev_ok")
    g.ldloc(L["etype"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "click_done")
    g.emit("Ldsfld", f_cam_drag); g.branch("Brfalse", "click_done")
    g.ldc_i4(0); g.emit("Stsfld", f_cam_drag)
    g.call(save, 0)
    g.ldloc(L["evt"]); g.call(m_evt_use, 1)
    g.branch("Br", "click_done")
    g.label("click_ev_ok")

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

    # chuyen toa do click sang virtual (vx in [0..900], vy in [0..460])
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.emit("Sub"); g.emit("Conv_R4")
    g.ldloc(L["ui_s"]); g.emit("Div"); g.emit("Conv_I4"); g.stloc(L["vx"])
    g.ldloc(L["my"]); g.ldloc(L["mmy"]); g.emit("Sub"); g.emit("Conv_R4")
    g.ldloc(L["ui_s"]); g.emit("Div"); g.emit("Conv_I4"); g.stloc(L["vy"])

    # neu dang keo thanh camera zoom (f_cam_drag == 1), cho phep vuot ngoai le ngang/doc nhe
    g.ldloc(L["etype"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brfalse", "click_chk_bounds")
    g.emit("Ldsfld", f_cam_drag); g.branch("Brtrue", "drag_slider_go")
    g.label("click_chk_bounds")
    g.ldloc(L["vx"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "click_done")
    g.ldloc(L["vx"]); g.ldc_i4(900); g.emit("Cgt"); g.branch("Brtrue", "click_done")
    g.ldloc(L["vy"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "click_done")
    g.ldloc(L["vy"]); g.ldc_i4(460); g.emit("Cgt"); g.branch("Brtrue", "click_done")

    # click nam trong menu -> consume IMGUI event de khong trung cam ung game
    g.ldloc(L["evt"]); g.call(m_evt_use, 1)

    # neu la MouseDrag (etype == 3): chi cho phep keo thanh camera zoom
    g.ldloc(L["etype"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brfalse", "click_is_down")
    g.ldloc(L["tab"]); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(390); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(446); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vx"]); g.ldc_i4(225); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vx"]); g.ldc_i4(724); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.label("drag_slider_go")
    g.ldc_i4(1); g.emit("Stsfld", f_cam_drag)
    g.ldloc(L["evt"]); g.call(m_evt_use, 1)
    g.ldloc(L["vx"]); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(240); g.emit("Clt"); g.branch("Brfalse", "drag_lo_ok")
    g.ldc_i4(240); g.stloc(L["tmp"])
    g.label("drag_lo_ok")
    g.ldloc(L["tmp"]); g.ldc_i4(709); g.emit("Cgt"); g.branch("Brfalse", "t0_slider_apply")
    g.ldc_i4(709); g.stloc(L["tmp"])
    g.branch("Br", "t0_slider_apply")
    g.label("click_is_down")

    # nut dong tron (x): vx in [835, 886], vy in [10, 58]
    g.ldloc(L["vy"]); g.ldc_i4(10); g.emit("Clt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["vy"]); g.ldc_i4(58); g.emit("Cgt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["vx"]); g.ldc_i4(835); g.emit("Clt"); g.branch("Brtrue", "min_hit_end")
    g.ldloc(L["vx"]); g.ldc_i4(886); g.emit("Cgt"); g.branch("Brtrue", "min_hit_end")
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.call(save, 0)
    g.branch("Br", "click_done")
    g.label("min_hit_end")

    # sidebar vertical tabs: vx in [12, 195], vy in [84, 278]
    g.ldloc(L["vx"]); g.ldc_i4(12); g.emit("Clt"); g.branch("Brtrue", "tabs_done")
    g.ldloc(L["vx"]); g.ldc_i4(195); g.emit("Cgt"); g.branch("Brtrue", "tabs_done")
    g.ldloc(L["vy"]); g.ldc_i4(84); g.emit("Clt"); g.branch("Brtrue", "tabs_done")
    g.ldloc(L["vy"]); g.ldc_i4(278); g.emit("Cgt"); g.branch("Brtrue", "tabs_done")
    g.ldc_i4(-1); g.stloc(L["tmp"])
    for ti, (ty0, ty1) in enumerate(((84, 128), (134, 178), (184, 228), (234, 278))):
        g.ldloc(L["vy"]); g.ldc_i4(ty0); g.emit("Clt"); g.branch("Brtrue", f"thit_{ti}_skip")
        g.ldloc(L["vy"]); g.ldc_i4(ty1); g.emit("Cgt"); g.branch("Brtrue", f"thit_{ti}_skip")
        g.ldc_i4(ti); g.stloc(L["tmp"])
        g.branch("Br", "thit_matched")
        g.label(f"thit_{ti}_skip")
    g.label("thit_matched")
    g.ldloc(L["tmp"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "tabs_done")
    g.ldstr("koi_tab"); g.ldloc(L["tmp"]); g.call(set_, 2); g.call(save, 0)
    g.ldloc(L["tmp"]); g.stloc(L["tab"])
    g.ldloc(L["tmp"]); g.emit("Stsfld", f_cfg["tab"])
    g.branch("Br", "rows_done")
    g.label("tabs_done")

    # right content region: vx in [220, 882], vy in [64, 446]
    g.ldloc(L["vy"]); g.ldc_i4(64); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(446); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vx"]); g.ldc_i4(220); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vx"]); g.ldc_i4(882); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vx"]); g.stloc(L["tmp"])

    _tg_uid = [0]

    def toggle(key: str, loc_name: str) -> None:
        uid = _tg_uid[0]
        _tg_uid[0] += 1
        g.ldstr(key)
        g.ldc_i4(0)
        g.call(get, 2)
        g.branch("Brfalse", f"tg_{uid}_on")
        g.ldstr(key)
        g.ldc_i4(0)
        g.call(set_, 2)
        g.ldc_i4(0)
        g.stloc(L[loc_name])
        g.ldc_i4(0)
        g.emit("Stsfld", f_cfg[loc_name])
        g.branch("Br", f"tg_{uid}_done")
        g.label(f"tg_{uid}_on")
        g.ldstr(key)
        g.ldc_i4(1)
        g.call(set_, 2)
        g.ldc_i4(1)
        g.stloc(L[loc_name])
        g.ldc_i4(1)
        g.emit("Stsfld", f_cfg[loc_name])
        g.label(f"tg_{uid}_done")
        g.call(save, 0)

    # tab 0: Tong quan (4 cards), Tuong dich (3x3), Quai (2x3), Bottom Camera + Lech phai
    g.ldloc(L["tab"])
    g.branch("Brtrue", "not_tab0")

    def emit_col_toggles(col_loc: int, items: tuple[tuple[str, str], ...], pfx: str) -> None:
        for c_idx, (key, loc_name) in enumerate(items):
            g.ldloc(col_loc); g.ldc_i4(c_idx); g.emit("Ceq")
            g.branch("Brfalse", f"{pfx}_c{c_idx}_skip")
            toggle(key, loc_name)
            g.branch("Br", "rows_done")
            g.label(f"{pfx}_c{c_idx}_skip")

    # Section 1 (Tong quan): vy in [80, 120], 4 cols (vx = 225 + col*165)
    g.ldloc(L["vy"]); g.ldc_i4(80); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(120); g.emit("Cgt"); g.branch("Brtrue", "t0_chk_b2")
    g.ldloc(L["tmp"]); g.ldc_i4(225); g.emit("Sub"); g.ldc_i4(165); g.emit("Div"); g.stloc(L["tmp"])
    emit_col_toggles(L["tmp"], (("koi_esp", "esp"), ("koi_o_mm", "omm"),
                                ("koi_o_icon", "oicon"), ("koi_o_novis", "onovis")), "t0b1")
    g.branch("Br", "rows_done")

    # Section 2 (Hien thi tuong dich): vy in [150, 268], 3x3 (vx = 225 + col*220, rows at 152/192/232)
    g.label("t0_chk_b2")
    g.ldloc(L["vy"]); g.ldc_i4(150); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(268); g.emit("Cgt"); g.branch("Brtrue", "t0_chk_b3")
    g.ldloc(L["tmp"]); g.ldc_i4(225); g.emit("Sub"); g.ldc_i4(220); g.emit("Div"); g.stloc(L["tmp"])
    g.ldloc(L["vy"]); g.ldc_i4(189); g.branch("Bge", "t0_b2_r1")
    emit_col_toggles(L["tmp"], (("koi_o_box", "obox"), ("koi_o_hp", "ohp"),
                                ("koi_o_icon", "oicon")), "t0b2r0")
    g.branch("Br", "rows_done")
    g.label("t0_b2_r1")
    g.ldloc(L["vy"]); g.ldc_i4(229); g.branch("Bge", "t0_b2_r2")
    emit_col_toggles(L["tmp"], (("koi_o_ring", "oring"), ("koi_o_name", "oname"),
                                ("koi_o_cd", "ocd")), "t0b2r1")
    g.branch("Br", "rows_done")
    g.label("t0_b2_r2")
    emit_col_toggles(L["tmp"], (("koi_o_sum", "osum"), ("koi_o_dist", "odist"),
                                ("koi_o_warn", "owarn")), "t0b2r2")
    g.branch("Br", "rows_done")

    # Section 3 (Quai rung & muc tieu lon): vy in [300, 378], 2x3 (vx = 225 + col*220, rows at 302/342)
    g.label("t0_chk_b3")
    g.ldloc(L["vy"]); g.ldc_i4(300); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(378); g.emit("Cgt"); g.branch("Brtrue", "t0_chk_bot")
    g.ldloc(L["tmp"]); g.ldc_i4(225); g.emit("Sub"); g.ldc_i4(220); g.emit("Div"); g.stloc(L["tmp"])
    g.ldloc(L["vy"]); g.ldc_i4(339); g.branch("Bge", "t0_b3_r1")
    emit_col_toggles(L["tmp"], (("koi_o_mon", "omon"), ("koi_o_m_mm", "ommm"),
                                ("koi_o_m_novis", "omnovis")), "t0b3r0")
    g.branch("Br", "rows_done")
    g.label("t0_b3_r1")
    emit_col_toggles(L["tmp"], (("koi_o_m_hp", "omhp"), ("koi_o_m_dist", "omdist"),
                                ("koi_o_m_boss", "omboss")), "t0b3r1")
    g.branch("Br", "rows_done")

    g.label("t0_chk_bot")
    # bottom bar: vy in [390, 444]; slider card vx in [225, 724]; Lech phai card vx >= 732
    g.ldloc(L["vy"]); g.ldc_i4(390); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(732); g.emit("Clt"); g.branch("Brtrue", "t0_chk_slider")
    toggle("koi_o_pos", "opos")
    g.branch("Br", "rows_done")
    g.label("t0_chk_slider")
    g.ldloc(L["tmp"]); g.ldc_i4(225); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(724); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldc_i4(1); g.emit("Stsfld", f_cam_drag)
    g.ldloc(L["tmp"]); g.ldc_i4(240); g.emit("Clt"); g.branch("Brfalse", "clk_lo_ok")
    g.ldc_i4(240); g.stloc(L["tmp"])
    g.label("clk_lo_ok")
    g.ldloc(L["tmp"]); g.ldc_i4(709); g.emit("Cgt"); g.branch("Brfalse", "t0_slider_apply")
    g.ldc_i4(709); g.stloc(L["tmp"])
    g.label("t0_slider_apply")
    g.ldloc(L["tmp"]); g.ldc_i4(240); g.emit("Sub"); g.emit("Conv_R4")
    g.ldc_r4(469.0); g.emit("Div")
    g.ldc_r4(1.5); g.emit("Mul"); g.ldc_r4(1.0); g.emit("Add")
    g.stloc(L["cam_zoom"])
    g.ldloc(L["cam_zoom"]); g.emit("Stsfld", f_cam_zoom)
    g.ldstr("koi_camera_zoom"); g.ldloc(L["cam_zoom"]); g.call(m_pp_setfloat, 2)
    # save ngay khi MouseDown (etype == 0), bo qua khi dang drag de tranh giat frame
    g.ldloc(L["etype"]); g.branch("Brtrue", "t0_slider_nosave")
    g.call(save, 0)
    g.label("t0_slider_nosave")
    # cap nhat camera ngay lap tuc trong tran
    g.call(m_mcam_has, 0); g.branch("Brfalse", "rows_done")
    g.call(m_mcam_get, 0); g.stloc(L["sk_obj"])
    g.ldloc(L["sk_obj"]); g.branch("Brfalse", "rows_done")
    g.ldloc(L["sk_obj"]); g.call(m_cam_hchg, 1)
    g.branch("Br", "rows_done")
    g.label("not_tab0")
    # tab 1: Trang phuc (Unlock Full Skin card: vx in [245, 856], vy in [170, 240])
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "not_tab1")
    g.ldloc(L["vy"]); g.ldc_i4(170); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(240); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(245); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(856); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    toggle("koi_unlock_skin", "ounlock")
    g.branch("Br", "rows_done")
    g.label("not_tab1")
    # tab 2: Quai rung (6 toggles: vy in [74, 152], 2x3 col = (vx - 225) / 220)
    g.ldloc(L["tab"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "not_tab2")
    g.ldloc(L["vy"]); g.ldc_i4(74); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(152); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["tmp"]); g.ldc_i4(225); g.emit("Sub"); g.ldc_i4(220); g.emit("Div"); g.stloc(L["tmp"])
    g.ldloc(L["vy"]); g.ldc_i4(113); g.branch("Bge", "t2_mon_r1")
    emit_col_toggles(L["tmp"], (("koi_o_mon", "omon"), ("koi_o_m_mm", "ommm"),
                                ("koi_o_m_novis", "omnovis")), "t2r0")
    g.branch("Br", "rows_done")
    g.label("t2_mon_r1")
    emit_col_toggles(L["tmp"], (("koi_o_m_hp", "omhp"), ("koi_o_m_dist", "omdist"),
                                ("koi_o_m_boss", "omboss")), "t2r1")
    g.branch("Br", "rows_done")
    g.label("not_tab2")
    # tab 3: Cai dat (rows at vy = 90..138, 148..196, 206..254)
    g.ldloc(L["tab"])
    g.ldc_i4(3)
    g.emit("Ceq")
    g.branch("Brfalse", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(88); g.emit("Clt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(258); g.emit("Cgt"); g.branch("Brtrue", "rows_done")
    g.ldloc(L["vy"]); g.ldc_i4(88); g.emit("Sub"); g.ldc_i4(58); g.emit("Div"); g.stloc(L["tmp"])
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
    calc_mmx("m2")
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
        if nm in ("st_hp", "st_cd", "st_cd_big"):
            g.ldc_i4(size)
        else:
            g.ldc_r4(float(size)); g.ldloc(L["ui_s"]); g.emit("Mul")
            g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4")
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
        g.ldc_i4(0)
        g.call(m_style_wrap, 2)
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

    # ---- green diamond texture (20x20, bake 1 lan) ----
    g.emit("Ldsfld", f_diamond_tex)
    g.branch("Brtrue", "diamond_ok")
    g.ldc_i4(20); g.ldc_i4(20); g.ldc_i4(4); g.ldc_i4(0); g.newobj(m_tex2d_ctor, 4); g.stloc(L["bk_dst"])
    g.ldc_r4(0.0); g.ldc_r4(0.0); g.ldc_r4(0.0); g.ldc_r4(0.0); g.newobj(m_color_ctor, 4); g.stloc(L["bk_col_clr"])
    g.ldc_r4(0.78); g.ldc_r4(0.96); g.ldc_r4(0.92); g.ldc_r4(1.0); g.newobj(m_color_ctor, 4); g.stloc(L["bk_col_ring"])
    g.ldc_r4(0.0); g.ldc_r4(0.95); g.ldc_r4(0.25); g.ldc_r4(1.0); g.newobj(m_color_ctor, 4); g.stloc(L["ic_col"])
    g.ldc_i4(0); g.stloc(L["bk_y"])
    g.label("dm_y_loop")
    g.ldloc(L["bk_y"]); g.ldc_i4(20); g.emit("Clt"); g.branch("Brfalse", "dm_y_done")
    g.ldloc(L["bk_y"]); g.emit("Conv_R4"); g.ldc_r4(9.5); g.emit("Sub"); g.stloc(L["bk_dy"])
    g.ldloc(L["bk_dy"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", "dm_dy_pos")
    g.ldloc(L["bk_dy"]); g.emit("Neg"); g.stloc(L["bk_dy"])
    g.label("dm_dy_pos")
    g.ldc_i4(0); g.stloc(L["bk_x"])
    g.label("dm_x_loop")
    g.ldloc(L["bk_x"]); g.ldc_i4(20); g.emit("Clt"); g.branch("Brfalse", "dm_x_done")
    g.ldloc(L["bk_x"]); g.emit("Conv_R4"); g.ldc_r4(9.5); g.emit("Sub"); g.stloc(L["bk_dx"])
    g.ldloc(L["bk_dx"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", "dm_dx_pos")
    g.ldloc(L["bk_dx"]); g.emit("Neg"); g.stloc(L["bk_dx"])
    g.label("dm_dx_pos")
    g.ldloc(L["bk_dx"]); g.ldloc(L["bk_dy"]); g.emit("Add"); g.stloc(L["bk_d2"])
    g.ldloc(L["bk_d2"]); g.ldc_r4(6.2); g.emit("Cgt"); g.branch("Brtrue", "dm_chk_bdr")
    g.ldloc(L["bk_dst"]); g.ldloc(L["bk_x"]); g.ldloc(L["bk_y"]); g.ldloc(L["ic_col"]); g.call(m_tex2d_setpx, 4)
    g.branch("Br", "dm_px_next")
    g.label("dm_chk_bdr")
    g.ldloc(L["bk_d2"]); g.ldc_r4(8.2); g.emit("Cgt"); g.branch("Brtrue", "dm_px_clr")
    g.ldloc(L["bk_dst"]); g.ldloc(L["bk_x"]); g.ldloc(L["bk_y"]); g.ldloc(L["bk_col_ring"]); g.call(m_tex2d_setpx, 4)
    g.branch("Br", "dm_px_next")
    g.label("dm_px_clr")
    g.ldloc(L["bk_dst"]); g.ldloc(L["bk_x"]); g.ldloc(L["bk_y"]); g.ldloc(L["bk_col_clr"]); g.call(m_tex2d_setpx, 4)
    g.label("dm_px_next")
    g.ldloc(L["bk_x"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["bk_x"])
    g.branch("Br", "dm_x_loop")
    g.label("dm_x_done")
    g.ldloc(L["bk_y"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["bk_y"])
    g.branch("Br", "dm_y_loop")
    g.label("dm_y_done")
    g.ldloc(L["bk_dst"]); g.call(m_tex2d_apply, 1)
    g.ldloc(L["bk_dst"]); g.emit("Stsfld", f_diamond_tex)
    g.label("diamond_ok")

    # ---- embedded Kính Lửa textures (Hoa Hoa bg, Golden Dragon logo, Fire gradient) ----
    _emb = get_embedded_assets()
    g.emit("Ldsfld", f_ui_tex_init)
    g.branch("Brtrue", "uitex_ok")
    for _b64_key, _fid in (("bg_b64", f_tex_bg), ("logo_b64", f_tex_logo), ("grad_b64", f_tex_grad)):
        g.ldc_i4(2); g.ldc_i4(2); g.ldc_i4(4); g.ldc_i4(0); g.newobj(m_tex2d_ctor, 4); g.stloc(L["ui_tex"])
        g.ldloc(L["ui_tex"])
        g.ldstr(_emb[_b64_key]); g.call(m_b64, 1)
        g.call(m_loadimg, 2); g.emit("Pop")
        g.ldloc(L["ui_tex"]); g.emit("Stsfld", _fid)
    g.ldc_i4(1); g.emit("Stsfld", f_ui_tex_init)
    g.label("uitex_ok")

    D = Draw(g, L["tex"], m_rect_ctor, m_color_ctor, m_gui_setcolor, m_gui_drawtex,
             m_label_style, m_i2s, m_concat, color_map=f_col, m_drawtex8=m_gui_drawtex8)

    # =====================================================================
    # 4) ESP (chay neu esp == 1 hoac omon == 1 hoac ommm == 1)
    # =====================================================================
    g.ldloc(L["esp"]); g.branch("Brtrue", "esp_need_cam")
    g.ldloc(L["omon"]); g.branch("Brtrue", "esp_need_cam")
    g.ldloc(L["ommm"]); g.branch("Brfalse", "esp_done")
    g.label("esp_need_cam")

    # camera: doc Camera.main moi frame Repaint (khong cache 30 frame gay tre)
    g.call(m_cam_main, 0)
    g.stloc(L["cam"])
    g.ldloc(L["cam"])
    g.branch("Brfalse", "esp_done")

    g.call(m_kf_am, 0)
    g.stloc(L["am"])
    g.ldloc(L["am"])
    g.branch("Brfalse", "esp_done")

    # ---- tinh rect minimap dong tu BattleFormHub.TheMinimapSys (khong lech tren iPhone) ----
    g.ldc_r4(0.0); g.stloc(L["mml"])
    g.ldc_r4(0.0); g.stloc(L["mmt"])
    g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(0.253125); g.emit("Mul"); g.stloc(L["mmw"])
    g.ldloc(L["mmw"]); g.stloc(L["mmh"])
    g.call(m_hub_mm, 0); g.stloc(L["mmo"])
    g.ldloc(L["mmo"]); g.branch("Brfalse", "mm_rect_done")
    g.ldloc(L["mmo"]); g.call(m_mm_screensize, 1); g.stloc(L["mms"])
    g.ldloc(L["mms"]); g.emit("Ldfld", f_v2x); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldc_r4(20.0); g.emit("Cgt"); g.branch("Brfalse", "mm_rect_done")
    g.ldloc(L["mms"]); g.emit("Ldfld", f_v2y); g.ldc_r4(20.0); g.emit("Cgt"); g.branch("Brfalse", "mm_rect_done")
    g.ldloc(L["tmpf"]); g.stloc(L["mmw"])
    g.ldloc(L["mms"]); g.emit("Ldfld", f_v2y); g.stloc(L["mmh"])
    g.ldloc(L["mmo"]); g.call(m_mm_screenpos, 1); g.stloc(L["mmp"])
    # mml = mmp.x - mmw * 0.5
    g.ldloc(L["mmp"]); g.emit("Ldfld", f_v2x)
    g.ldloc(L["mmw"]); g.ldc_r4(0.5); g.emit("Mul"); g.emit("Sub"); g.stloc(L["mml"])
    # mmt = (sh - mmp.y) - mmh * 0.5
    g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldloc(L["mmp"]); g.emit("Ldfld", f_v2y); g.emit("Sub")
    g.ldloc(L["mmh"]); g.ldc_r4(0.5); g.emit("Mul"); g.emit("Sub"); g.stloc(L["mmt"])
    g.label("mm_rect_done")

    # ---- doc kich thuoc map & flip tu BattleLogic.GetCurLvelContext ----
    g.ldc_r4(1.0 / 109.0); g.stloc(L["mm_invw"])
    g.ldc_r4(1.0 / 109.0); g.stloc(L["mm_invh"])
    g.ldc_i4(0); g.stloc(L["mm_flip"])
    g.call(m_sbl_has, 0); g.branch("Brfalse", "mm_ctx_done")
    g.call(m_sbl_get, 0); g.stloc(L["sk_obj"])
    g.ldloc(L["sk_obj"]); g.branch("Brfalse", "mm_ctx_done")
    g.ldloc(L["sk_obj"]); g.call(m_bl_ctx, 1); g.stloc(L["lvl_ctx"])
    g.ldloc(L["lvl_ctx"]); g.branch("Brfalse", "mm_ctx_done")
    g.ldloc(L["lvl_ctx"]); g.emit("Ldfld", f_ctx_mw); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(0); g.branch("Ble", "mm_mw_done")
    g.ldloc(L["tmp"]); g.emit("Conv_R4"); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldc_r4(1000.0); g.emit("Cgt"); g.branch("Brfalse", "mm_mw_m")
    g.ldloc(L["tmpf"]); g.ldc_r4(0.001); g.emit("Mul"); g.stloc(L["tmpf"])
    g.label("mm_mw_m")
    g.ldc_r4(1.0); g.ldloc(L["tmpf"]); g.emit("Div"); g.stloc(L["mm_invw"])
    g.label("mm_mw_done")
    g.ldloc(L["lvl_ctx"]); g.emit("Ldfld", f_ctx_mh); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(0); g.branch("Ble", "mm_mh_done")
    g.ldloc(L["tmp"]); g.emit("Conv_R4"); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldc_r4(1000.0); g.emit("Cgt"); g.branch("Brfalse", "mm_mh_m")
    g.ldloc(L["tmpf"]); g.ldc_r4(0.001); g.emit("Mul"); g.stloc(L["tmpf"])
    g.label("mm_mh_m")
    g.ldc_r4(1.0); g.ldloc(L["tmpf"]); g.emit("Div"); g.stloc(L["mm_invh"])
    g.label("mm_mh_done")
    g.ldloc(L["lvl_ctx"]); g.call(m_ctx_flip, 1); g.stloc(L["mm_flip"])
    g.label("mm_ctx_done")

    def emit_mm_coords(pfx: str) -> None:
        # u = 0.5 + vec3.x * mm_invw; v = 0.5 - vec3.z * mm_invh; flip if mm_flip != 0
        g.ldc_r4(0.5); g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x); g.ldloc(L["mm_invw"]); g.emit("Mul"); g.emit("Add"); g.stloc(L["tmpf"])
        g.ldloc(L["mm_flip"]); g.branch("Brfalse", f"{pfx}_noflip_x")
        g.ldc_r4(1.0); g.ldloc(L["tmpf"]); g.emit("Sub"); g.stloc(L["tmpf"])
        g.label(f"{pfx}_noflip_x")
        g.ldloc(L["tmpf"]); g.ldc_r4(0.02); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_x1")
        g.ldc_r4(0.02); g.stloc(L["tmpf"]); g.branch("Br", f"{pfx}_x2")
        g.label(f"{pfx}_x1")
        g.ldloc(L["tmpf"]); g.ldc_r4(0.98); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_x2")
        g.ldc_r4(0.98); g.stloc(L["tmpf"])
        g.label(f"{pfx}_x2")
        g.ldloc(L["mml"]); g.ldloc(L["tmpf"]); g.ldloc(L["mmw"]); g.emit("Mul"); g.emit("Add"); g.stloc(L["gx1"])

        g.ldc_r4(0.5); g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z); g.ldloc(L["mm_invh"]); g.emit("Mul"); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["mm_flip"]); g.branch("Brfalse", f"{pfx}_noflip_y")
        g.ldc_r4(1.0); g.ldloc(L["tmpf"]); g.emit("Sub"); g.stloc(L["tmpf"])
        g.label(f"{pfx}_noflip_y")
        g.ldloc(L["tmpf"]); g.ldc_r4(0.02); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_y1")
        g.ldc_r4(0.02); g.stloc(L["tmpf"]); g.branch("Br", f"{pfx}_y2")
        g.label(f"{pfx}_y1")
        g.ldloc(L["tmpf"]); g.ldc_r4(0.98); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_y2")
        g.ldc_r4(0.98); g.stloc(L["tmpf"])
        g.label(f"{pfx}_y2")
        g.ldloc(L["mmt"]); g.ldloc(L["tmpf"]); g.ldloc(L["mmh"]); g.emit("Mul"); g.emit("Add"); g.stloc(L["gy1"])

    # ---- helper: tinh UV rect cho sprite atlas (0 GPU stall, khong ReadPixels) ----
    def emit_calc_uv() -> None:
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rx); g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div")
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_ry); g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div")
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rw); g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div")
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rh); g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div")
        g.newobj(m_rect_ctor, 4); g.stloc(L["p_uv"])

    def emit_bake_circle(pfx: str, is_hero: bool) -> None:
        # Bake circular 48x48 Texture2D from p_tex + p_rect, saving/restoring RenderTexture.active
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rw); g.stloc(L["bk_rw"])
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rh); g.stloc(L["bk_rh"])
        g.ldloc(L["bk_rw"]); g.ldc_r4(1.0); g.emit("Clt"); g.branch("Brtrue", f"{pfx}_bk_skip")
        g.ldloc(L["bk_rh"]); g.ldc_r4(1.0); g.emit("Clt"); g.branch("Brtrue", f"{pfx}_bk_skip")

        # bk_tw = clamp(round(p_tw * 48 / bk_rw), 48, 2048)
        g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.ldc_r4(48.0); g.emit("Mul"); g.ldloc(L["bk_rw"]); g.emit("Div")
        g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4"); g.stloc(L["bk_tw"])
        g.ldloc(L["bk_tw"]); g.ldc_i4(48); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_tw_lo")
        g.ldc_i4(48); g.stloc(L["bk_tw"])
        g.label(f"{pfx}_tw_lo")
        g.ldloc(L["bk_tw"]); g.ldc_i4(2048); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_tw_hi")
        g.ldc_i4(2048); g.stloc(L["bk_tw"])
        g.label(f"{pfx}_tw_hi")

        # bk_th = clamp(round(p_th * 48 / bk_rh), 48, 2048)
        g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.ldc_r4(48.0); g.emit("Mul"); g.ldloc(L["bk_rh"]); g.emit("Div")
        g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4"); g.stloc(L["bk_th"])
        g.ldloc(L["bk_th"]); g.ldc_i4(48); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_th_lo")
        g.ldc_i4(48); g.stloc(L["bk_th"])
        g.label(f"{pfx}_th_lo")
        g.ldloc(L["bk_th"]); g.ldc_i4(2048); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_th_hi")
        g.ldc_i4(2048); g.stloc(L["bk_th"])
        g.label(f"{pfx}_th_hi")

        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rx); g.ldloc(L["bk_tw"]); g.emit("Conv_R4"); g.emit("Mul"); g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div"); g.stloc(L["bk_rx"])
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_ry); g.ldloc(L["bk_th"]); g.emit("Conv_R4"); g.emit("Mul"); g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div"); g.stloc(L["bk_ry"])

        g.call(m_rt_getactive, 0); g.stloc(L["bk_old"])
        g.ldloc(L["bk_tw"]); g.ldloc(L["bk_th"]); g.ldc_i4(0); g.call(m_rt_temp, 3); g.stloc(L["bk_rt"])
        g.ldloc(L["bk_rt"]); g.branch("Brfalse", f"{pfx}_bk_skip")
        g.ldloc(L["p_tex"]); g.ldloc(L["bk_rt"]); g.call(m_gfx_blit, 2)
        g.ldloc(L["bk_rt"]); g.call(m_rt_setactive, 1)
        g.ldc_i4(48); g.ldc_i4(48); g.ldc_i4(4); g.ldc_i4(0); g.newobj(m_tex2d_ctor, 4); g.stloc(L["bk_dst"])
        g.ldloc(L["bk_dst"])
        g.ldloc(L["bk_rx"]); g.ldloc(L["bk_ry"]); g.ldc_r4(48.0); g.ldc_r4(48.0); g.newobj(m_rect_ctor, 4)
        g.ldc_i4(0); g.ldc_i4(0); g.call(m_tex2d_read, 4)
        g.ldloc(L["bk_old"]); g.call(m_rt_setactive, 1)
        g.ldloc(L["bk_rt"]); g.call(m_rt_rel, 1)

        g.ldc_r4(0.0); g.ldc_r4(0.0); g.ldc_r4(0.0); g.ldc_r4(0.0); g.newobj(m_color_ctor, 4); g.stloc(L["bk_col_clr"])
        if is_hero:
            g.ldc_r4(0.75); g.ldc_r4(0.08); g.ldc_r4(0.08); g.ldc_r4(1.0); g.newobj(m_color_ctor, 4); g.stloc(L["bk_col_ring"])
            r_in2 = 0.1681  # (0.41)^2 -> thick red ring
        else:
            g.ldc_r4(0.10); g.ldc_r4(0.13); g.ldc_r4(0.18); g.ldc_r4(0.95); g.newobj(m_color_ctor, 4); g.stloc(L["bk_col_ring"])
            r_in2 = 0.2116  # (0.46)^2 -> thin clean dark rim

        g.ldc_i4(0); g.stloc(L["bk_y"])
        g.label(f"{pfx}_y")
        g.ldloc(L["bk_y"]); g.ldc_i4(48); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_ydone")
        g.ldloc(L["bk_y"]); g.emit("Conv_R4"); g.ldc_r4(0.5); g.emit("Add"); g.ldc_r4(48.0); g.emit("Div"); g.ldc_r4(0.5); g.emit("Sub"); g.stloc(L["bk_dy"])
        g.ldloc(L["bk_dy"]); g.ldloc(L["bk_dy"]); g.emit("Mul"); g.stloc(L["bk_dy"])
        g.ldc_i4(0); g.stloc(L["bk_x"])
        g.label(f"{pfx}_x")
        g.ldloc(L["bk_x"]); g.ldc_i4(48); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_xdone")
        g.ldloc(L["bk_x"]); g.emit("Conv_R4"); g.ldc_r4(0.5); g.emit("Add"); g.ldc_r4(48.0); g.emit("Div"); g.ldc_r4(0.5); g.emit("Sub"); g.stloc(L["bk_dx"])
        g.ldloc(L["bk_dx"]); g.ldloc(L["bk_dx"]); g.emit("Mul"); g.ldloc(L["bk_dy"]); g.emit("Add"); g.stloc(L["bk_d2"])
        g.ldloc(L["bk_d2"]); g.ldc_r4(0.25); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_chk_ring")
        g.ldloc(L["bk_dst"]); g.ldloc(L["bk_x"]); g.ldloc(L["bk_y"]); g.ldloc(L["bk_col_clr"]); g.call(m_tex2d_setpx, 4)
        g.branch("Br", f"{pfx}_xnext")
        g.label(f"{pfx}_chk_ring")
        g.ldloc(L["bk_d2"]); g.ldc_r4(r_in2); g.emit("Clt"); g.branch("Brtrue", f"{pfx}_xnext")
        g.ldloc(L["bk_dst"]); g.ldloc(L["bk_x"]); g.ldloc(L["bk_y"]); g.ldloc(L["bk_col_ring"]); g.call(m_tex2d_setpx, 4)
        g.label(f"{pfx}_xnext")
        g.ldloc(L["bk_x"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["bk_x"])
        g.branch("Br", f"{pfx}_x")
        g.label(f"{pfx}_xdone")
        g.ldloc(L["bk_y"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["bk_y"])
        g.branch("Br", f"{pfx}_y")
        g.label(f"{pfx}_ydone")
        g.ldloc(L["bk_dst"]); g.call(m_tex2d_apply, 1)
        g.ldloc(L["bk_dst"]); g.stloc(L["p_tex"])
        g.ldc_r4(0.0); g.ldc_r4(0.0); g.ldc_r4(1.0); g.ldc_r4(1.0); g.newobj(m_rect_ctor, 4); g.stloc(L["p_uv"])
        g.label(f"{pfx}_bk_skip")

    def emit_load_skill_icon(pfx: str) -> None:
        g.emit("Ldnull"); g.stloc(L["p_tex"])
        g.ldloc(L["sks"]); g.call(m_slot_id, 1); g.stloc(L["sk_id"])
        g.ldloc(L["sk_id"]); g.ldc_i4(0); g.branch("Ble", f"{pfx}_done")
        for si, (fsi, fst, fsu) in enumerate(sk_slots):
            g.emit("Ldsfld", fsi); g.ldloc(L["sk_id"]); g.emit("Ceq")
            g.branch("Brtrue", f"{pfx}_hit{si}")
        # miss: round-robin slot
        g.emit("Ldsfld", f_sk_rr); g.ldc_i4(SK_SLOTS - 1); g.emit("And"); g.stloc(L["hslot"])
        g.emit("Ldsfld", f_sk_rr); g.ldc_i4(1); g.emit("Add"); g.ldc_i4(SK_SLOTS - 1); g.emit("And"); g.emit("Stsfld", f_sk_rr)
        g.emit("Ldnull"); g.stloc(L["p_sq"])
        g.ldloc(L["sks"]); g.call(m_slot_realsk, 1); g.stloc(L["sk_obj"])
        g.ldloc(L["sk_obj"]); g.branch("Brfalse", f"{pfx}_try_cfg")
        g.ldloc(L["sk_obj"]); g.call(m_skill_icon, 1); g.stloc(L["p_sq"])
        g.ldloc(L["p_sq"]); g.branch("Brfalse", f"{pfx}_try_cfg")
        g.ldloc(L["p_sq"]); g.call(m_str_len, 1); g.ldc_i4(0); g.branch("Bgt", f"{pfx}_have_name")
        g.label(f"{pfx}_try_cfg")
        g.ldloc(L["sks"]); g.emit("Ldfld", f_slot_initcfg); g.stloc(L["sk_cfg"])
        g.ldloc(L["sk_cfg"]); g.branch("Brfalse", f"{pfx}_fail")
        g.ldloc(L["sk_cfg"]); g.emit("Ldfld", f_rcfg_icon); g.stloc(L["p_sq"])
        g.label(f"{pfx}_have_name")
        g.ldloc(L["p_sq"]); g.branch("Brfalse", f"{pfx}_fail")
        g.ldloc(L["p_sq"]); g.call(m_str_len, 1); g.ldc_i4(0); g.branch("Ble", f"{pfx}_fail")
        g.emit("Ldnull"); g.stloc(L["p_pf"])
        g.ldloc(L["p_sq"]); g.call(m_tc_icon, 1); g.stloc(L["sk_path"])
        g.ldloc(L["sk_path"]); g.branch("Brfalse", f"{pfx}_try_added")
        g.ldloc(L["sk_path"]); g.call(m_str_len, 1); g.ldc_i4(0); g.branch("Ble", f"{pfx}_try_added")
        g.ldloc(L["sk_path"]); g.ldc_i4(1); g.ldc_i4(0); g.call(m_cui_prefab, 3); g.stloc(L["p_pf"])
        g.ldloc(L["p_pf"]); g.branch("Brtrue", f"{pfx}_have_pf")
        g.label(f"{pfx}_try_added")
        g.emit("Ldsfld", f_cui_addeddir); g.ldloc(L["p_sq"]); g.call(m_concat, 2); g.stloc(L["sk_path"])
        g.ldloc(L["sk_path"]); g.ldc_i4(1); g.ldc_i4(0); g.call(m_cui_prefab, 3); g.stloc(L["p_pf"])
        g.ldloc(L["p_pf"]); g.branch("Brfalse", f"{pfx}_fail")
        g.label(f"{pfx}_have_pf")
        g.ldloc(L["p_pf"]); g.call(m_cui_spr, 1); g.stloc(L["p_spr"])
        g.ldloc(L["p_spr"]); g.branch("Brfalse", f"{pfx}_fail")
        g.ldloc(L["p_spr"]); g.call(m_spr_tex, 1); g.stloc(L["p_tex"])
        g.ldloc(L["p_tex"]); g.branch("Brfalse", f"{pfx}_fail")
        g.ldloc(L["p_tex"]); g.call(m_tex_w, 1); g.stloc(L["p_tw"])
        g.ldloc(L["p_tex"]); g.call(m_tex_h, 1); g.stloc(L["p_th"])
        g.ldloc(L["p_tw"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", f"{pfx}_fail")
        g.ldloc(L["p_th"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", f"{pfx}_fail")
        g.ldloc(L["p_spr"]); g.call(m_spr_trect, 1); g.stloc(L["p_rect"])
        emit_calc_uv()
        emit_bake_circle(f"{pfx}_bk", False)
        for si, (fsi, fst, fsu) in enumerate(sk_slots):
            g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq")
            g.branch("Brfalse", f"{pfx}_stn{si}")
            g.ldloc(L["sk_id"]); g.emit("Stsfld", fsi)
            g.ldloc(L["p_tex"]); g.emit("Stsfld", fst)
            g.ldloc(L["p_uv"]); g.emit("Stsfld", fsu)
            g.branch("Br", f"{pfx}_done")
            g.label(f"{pfx}_stn{si}")
        g.branch("Br", f"{pfx}_done")
        g.label(f"{pfx}_fail")
        for si, (fsi, fst, fsu) in enumerate(sk_slots):
            g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq")
            g.branch("Brfalse", f"{pfx}_fln{si}")
            g.ldloc(L["sk_id"]); g.emit("Stsfld", fsi)
            g.emit("Ldnull"); g.emit("Stsfld", fst)
            g.branch("Br", f"{pfx}_done")
            g.label(f"{pfx}_fln{si}")
        g.emit("Ldnull"); g.stloc(L["p_tex"])
        g.branch("Br", f"{pfx}_done")
        for si, (fsi, fst, fsu) in enumerate(sk_slots):
            g.label(f"{pfx}_hit{si}")
            g.emit("Ldsfld", fst); g.stloc(L["p_tex"])
            g.emit("Ldsfld", fsu); g.stloc(L["p_uv"])
            g.branch("Br", f"{pfx}_done")
        g.label(f"{pfx}_done")

    # ---- helper: ve ESP tuong dich (smooth, loc sach, icon tron) ----
    def esp_loop() -> None:
        bw, bh, side = 72.0, 130.0, 36.0
        c_edge = (1.0, 0.28, 0.28, 0.95)
        sx = ("l", L["sx"])
        sy = ("l", L["sy"])

        g.ldloc(L["esp"]); g.branch("Brfalse", "hero_end")

        # ---- doc & parse cooldown bridge tu HeroSkin_2 (PlayerPrefs "koi_cd_v1") ----
        g.emit("Ldsfld", f_cd_buf); g.stloc(L["cd_buf"])
        g.ldloc(L["cd_buf"]); g.branch("Brtrue", "cd_buf_ok")
        g.ldc_i4(108); g.emit("Newarr", t_int); g.stloc(L["cd_buf"])
        g.ldloc(L["cd_buf"]); g.emit("Stsfld", f_cd_buf)
        g.label("cd_buf_ok")
        g.ldstr("koi_cd_v1"); g.ldstr(""); g.call(m_pp_getstr, 2); g.stloc(L["cd_s"])
        g.ldloc(L["cd_s"]); g.branch("Brfalse", "cd_parse_done")
        g.ldloc(L["cd_s"]); g.emit("Ldsfld", f_cd_str); g.call(m_str_neq, 2)
        g.branch("Brfalse", "cd_parse_done")
        g.ldloc(L["cd_s"]); g.emit("Stsfld", f_cd_str)
        g.ldloc(L["cd_s"]); g.call(m_str_len, 1); g.stloc(L["cd_len"])
        g.ldc_i4(0); g.stloc(L["cd_idx"])
        g.ldc_i4(0); g.stloc(L["cd_cnt"])
        g.label("cd_slot_loop")
        g.ldloc(L["cd_cnt"]); g.ldc_i4(12); g.emit("Clt"); g.branch("Brfalse", "cd_parse_end")
        g.ldloc(L["cd_idx"]); g.ldloc(L["cd_len"]); g.emit("Clt"); g.branch("Brfalse", "cd_parse_end")
        g.ldloc(L["cd_cnt"]); g.ldc_i4(9); g.emit("Mul"); g.stloc(L["cd_off"])
        for fi in range(9):
            g.ldc_i4(0); g.stloc(L["cd_val"])
            g.label(f"cdp_num_{fi}")
            g.ldloc(L["cd_idx"]); g.ldloc(L["cd_len"]); g.emit("Clt"); g.branch("Brfalse", f"cdp_store_{fi}")
            g.ldloc(L["cd_s"]); g.ldloc(L["cd_idx"]); g.call(m_str_chars, 2); g.stloc(L["cd_ch"])
            g.ldloc(L["cd_idx"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["cd_idx"])
            g.ldloc(L["cd_ch"]); g.ldc_i4(48); g.emit("Clt"); g.branch("Brtrue", f"cdp_store_{fi}")
            g.ldloc(L["cd_ch"]); g.ldc_i4(57); g.emit("Cgt"); g.branch("Brtrue", f"cdp_store_{fi}")
            g.ldloc(L["cd_val"]); g.ldc_i4(10); g.emit("Mul")
            g.ldloc(L["cd_ch"]); g.ldc_i4(48); g.emit("Sub"); g.emit("Add"); g.stloc(L["cd_val"])
            g.branch("Br", f"cdp_num_{fi}")
            g.label(f"cdp_store_{fi}")
            g.ldloc(L["cd_buf"]); g.ldloc(L["cd_off"]); g.ldc_i4(fi); g.emit("Add"); g.ldloc(L["cd_val"]); g.emit("Stelem_I4")
        g.ldloc(L["cd_cnt"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["cd_cnt"])
        g.branch("Br", "cd_slot_loop")
        g.label("cd_parse_end")
        g.ldloc(L["cd_cnt"]); g.emit("Stsfld", f_cd_cnt)
        g.label("cd_parse_done")
        g.emit("Ldsfld", f_cd_cnt); g.stloc(L["cd_cnt"])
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
        g.ldc_i4(0)
        g.stloc(L["bt_idx"])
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
        # luu vi tri host player bang get_location (VInt3 -> Vector3)
        g.ldloc(L["actor"]); g.call(m_al_loc, 1); g.call(m_vint3_vec3, 1)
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
        # vi tri logic: get_location() -> VInt3 -> Vector3 (khong bi dong bang khi mat tam nhin)
        g.ldloc(L["actor"]); g.call(m_al_loc, 1); g.call(m_vint3_vec3, 1)
        g.stloc(L["vec3"])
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

        # ---- icon cache 8 slot + bake tron 1 lan ----
        g.emit("Ldnull"); g.stloc(L["p_tex"])
        g.ldc_i4(-1); g.stloc(L["hslot"])
        g.ldloc(L["oicon"]); g.branch("Brtrue", "hero_ic_want")
        g.ldloc(L["omm"]); g.branch("Brtrue", "hero_ic_want")
        g.ldloc(L["osum"]); g.branch("Brfalse", "hero_ic_none")
        g.label("hero_ic_want")
        for si, (fci, fti, fuvi) in enumerate(ic_slots):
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
        # nap sprite -> tinh UV rect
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
        g.ldloc(L["p_tw"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", "hero_ic_load_fail")
        g.ldloc(L["p_th"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", "hero_ic_load_fail")
        g.ldloc(L["p_spr"]); g.call(m_spr_trect, 1); g.stloc(L["p_rect"])
        emit_calc_uv()
        emit_bake_circle("hero_bk", True)
        # luu vao slot hslot
        for si, (fci, fti, fuvi) in enumerate(ic_slots):
            g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq")
            g.branch("Brfalse", f"hero_ic_stn{si}")
            g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
            g.ldloc(L["p_tex"]); g.emit("Stsfld", fti)
            g.ldloc(L["p_uv"]); g.emit("Stsfld", fuvi)
            g.branch("Br", "hero_ic_done")
            g.label(f"hero_ic_stn{si}")
        g.branch("Br", "hero_ic_done")
        g.label("hero_ic_load_fail")
        for si, (fci, fti, fuvi) in enumerate(ic_slots):
            g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq")
            g.branch("Brfalse", f"hero_ic_fln{si}")
            g.ldloc(L["cfg"]); g.emit("Stsfld", fci)
            g.emit("Ldnull"); g.emit("Stsfld", fti)
            g.branch("Br", "hero_ic_done")
            g.label(f"hero_ic_fln{si}")
        g.branch("Br", "hero_ic_done")
        for si, (fci, fti, fuvi) in enumerate(ic_slots):
            g.label(f"hero_ic_hit{si}")
            g.emit("Ldsfld", fti); g.stloc(L["p_tex"])
            g.emit("Ldsfld", fuvi); g.stloc(L["p_uv"])
            g.ldc_i4(si); g.stloc(L["hslot"])
            g.branch("Br", "hero_ic_done")
        g.label("hero_ic_none")
        g.label("hero_ic_done")
        # luu lai hero icon vao h_tex/h_uv de khoi bi ghi de boi skill icon
        g.ldloc(L["p_tex"]); g.stloc(L["h_tex"])
        g.ldloc(L["p_uv"]); g.stloc(L["h_uv"])

        # ---- ESP minimap: can dong theo MinimapSys + SLevelContext ----
        g.ldloc(L["omm"])
        g.branch("Brfalse", "hero_mm_done")
        emit_mm_coords("hero_mm")
        ex = ("l", L["gx1"])
        ey = ("l", L["gy1"])
        g.ldloc(L["p_tex"])
        g.branch("Brfalse", "hero_mm_notex")
        D.set_color((1.0, 1.0, 1.0, 1.0))
        g.ldloc(L["gx1"]); g.ldc_r4(14.0); g.emit("Sub")
        g.ldloc(L["gy1"]); g.ldc_r4(14.0); g.emit("Sub")
        g.ldc_r4(28.0)
        g.ldc_r4(28.0)
        g.newobj(m_rect_ctor, 4)
        g.ldloc(L["p_tex"])
        g.ldloc(L["p_uv"])
        g.call(m_gui_drawtc, 3)
        g.branch("Br", "hero_mm_tex_done")
        g.label("hero_mm_notex")
        D.fill(("sub", ex, 4.0), ("sub", ey, 4.0), 8, 8, c_edge)
        g.label("hero_mm_tex_done")
        g.label("hero_mm_done")

        # Khong ve khi thay (onovis): chi an ESP 3D, van ve minimap o tren
        g.ldloc(L["onovis"]); g.branch("Brfalse", "hero_vis_ok")
        g.ldloc(L["actor"]); g.call(m_al_bvis, 1)
        g.branch("Brtrue", "hero_loop")
        g.label("hero_vis_ok")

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

        # ---- Tim cooldown bridge cho actor theo ObjID ----
        g.ldc_i4(-1); g.stloc(L["cd_off"])
        g.ldloc(L["cd_cnt"]); g.ldc_i4(0); g.branch("Ble", "cd_lookup_done")
        g.ldloc(L["actor"]); g.call(m_al_objid, 1); g.emit("Conv_I4"); g.stloc(L["obj_id"])
        g.ldc_i4(0); g.stloc(L["cd_slot"])
        g.label("cd_lookup_loop")
        g.ldloc(L["cd_slot"]); g.ldloc(L["cd_cnt"]); g.emit("Clt"); g.branch("Brfalse", "cd_lookup_done")
        g.ldloc(L["cd_slot"]); g.ldc_i4(9); g.emit("Mul"); g.stloc(L["tmp"])
        g.ldloc(L["cd_buf"]); g.ldloc(L["tmp"]); g.emit("Ldelem_I4")
        g.ldloc(L["obj_id"]); g.emit("Ceq"); g.branch("Brfalse", "cd_lookup_next")
        g.ldloc(L["tmp"]); g.stloc(L["cd_off"])
        g.branch("Br", "cd_lookup_done")
        g.label("cd_lookup_next")
        g.ldloc(L["cd_slot"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["cd_slot"])
        g.branch("Br", "cd_lookup_loop")
        g.label("cd_lookup_done")

        # ---- VE (Target Image 2 stack) ----
        # ---- Vong 3D (oring): 12 diem elip quanh chan ----
        g.ldloc(L["oring"]); g.branch("Brfalse", "hero_noring")
        D.set_color((0.90, 0.94, 0.98, 0.90))
        import math as _math
        for ri in range(12):
            ang = 2.0 * _math.pi * ri / 12.0
            D.fill_raw(("add", sx, 28.0 * _math.cos(ang) - 2.0),
                       ("add", sy, 11.0 * _math.sin(ang) - 2.0), 4, 4)
        g.label("hero_noring")

        # ---- 1) Circular hero portrait (48x48, red ring baked) + Green diamond on top ----
        g.ldloc(L["oicon"])
        g.branch("Brfalse", "hero_icon_done")
        g.ldloc(L["h_tex"])
        g.branch("Brfalse", "hero_icon_done")
        D.set_color((1.0, 1.0, 1.0, 1.0))
        g.ldloc(L["sx"]); g.ldc_r4(24.0); g.emit("Sub")
        g.ldloc(L["sy"]); g.ldc_r4(120.0); g.emit("Sub")
        g.ldc_r4(48.0); g.ldc_r4(48.0)
        g.newobj(m_rect_ctor, 4)
        g.ldloc(L["h_tex"]); g.ldloc(L["h_uv"])
        g.call(m_gui_drawtc, 3)
        g.emit("Ldsfld", f_diamond_tex)
        g.branch("Brfalse", "hero_icon_done")
        g.ldloc(L["sx"]); g.ldc_r4(10.0); g.emit("Sub")
        g.ldloc(L["sy"]); g.ldc_r4(130.0); g.emit("Sub")
        g.ldc_r4(20.0); g.ldc_r4(20.0)
        g.newobj(m_rect_ctor, 4)
        g.emit("Ldsfld", f_diamond_tex)
        g.call(m_gui_drawtex, 2)
        g.label("hero_icon_done")

        # ---- 2) Clean flat light-blue HP bar directly below portrait (52x7) ----
        g.ldloc(L["ohp"]); g.branch("Brfalse", "hero_nohp")
        g.ldloc(L["hpt"]); g.branch("Brfalse", "hero_nohp")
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
        D.fill(("sub", sx, 26.0), ("sub", sy, 68.0), 52.0, 7.0, (0.05, 0.08, 0.12, 0.72))
        D.fill(("sub", sx, 26.0), ("sub", sy, 68.0), ("mul", ("l", L["tmpf"]), 52.0), 7.0, (0.42, 0.78, 0.98, 0.96))
        g.label("hero_nohp")

        # ---- SkillControl lookup (shared by osum + ocd) ----
        g.ldc_i4(0); g.stloc(L["sklen"])
        g.ldloc(L["actor"]); g.emit("Ldfld", f_skctrl); g.stloc(L["skc"])
        g.ldloc(L["skc"]); g.branch("Brfalse", "hero_sk_none")
        g.ldloc(L["skc"]); g.emit("Ldfld", f_skarr); g.stloc(L["ska"])
        g.ldloc(L["ska"]); g.branch("Brfalse", "hero_sk_none")
        g.ldloc(L["ska"]); g.emit("Ldlen"); g.emit("Conv_I4"); g.stloc(L["sklen"])
        g.label("hero_sk_none")

        # ---- 3) Bo tro (slot 5) circular icon directly below HP bar (30x30) ----
        g.ldloc(L["osum"]); g.branch("Brfalse", "hero_sum_done")
        g.ldloc(L["sklen"]); g.ldc_i4(6); g.emit("Clt"); g.branch("Brtrue", "hero_sum_done")
        g.ldloc(L["ska"]); g.ldc_i4(5); g.emit("Ldelem_Ref"); g.stloc(L["sks"])
        g.ldloc(L["sks"]); g.branch("Brfalse", "hero_sum_done")
        emit_load_skill_icon("skic_bt")
        # read (sum_rdy, sum_cd) from cd_buf[cd_off + 7..8] if cd_off >= 0, else fallback
        g.ldloc(L["cd_off"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "sum_fb")
        g.ldloc(L["cd_buf"]); g.ldloc(L["cd_off"]); g.ldc_i4(7); g.emit("Add"); g.emit("Ldelem_I4"); g.stloc(L["sum_rdy"])
        g.ldloc(L["cd_buf"]); g.ldloc(L["cd_off"]); g.ldc_i4(8); g.emit("Add"); g.emit("Ldelem_I4"); g.stloc(L["sum_cd"])
        g.branch("Br", "sum_val_ok")
        g.label("sum_fb")
        g.ldloc(L["sks"]); g.call(m_slot_ready, 1); g.stloc(L["sum_rdy"])
        g.ldloc(L["sks"]); g.call(m_slot_cd, 1); g.call(m_cryptic_int, 1)
        g.ldc_i4(999); g.emit("Add"); g.ldc_i4(1000); g.emit("Div"); g.stloc(L["sum_cd"])
        g.label("sum_val_ok")
        g.ldloc(L["sx"]); g.ldc_r4(15.0); g.emit("Sub"); g.stloc(L["bx"])
        g.ldloc(L["sy"]); g.ldc_r4(57.0); g.emit("Sub"); g.stloc(L["sk_y"])
        g.ldloc(L["sum_rdy"]); g.branch("Brfalse", "sum_cd_draw")
        g.ldloc(L["p_tex"]); g.branch("Brfalse", "hero_sum_done")
        D.set_color((1.0, 1.0, 1.0, 1.0))
        g.ldloc(L["bx"]); g.ldloc(L["sk_y"]); g.ldc_r4(30.0); g.ldc_r4(30.0)
        g.newobj(m_rect_ctor, 4); g.ldloc(L["p_tex"]); g.ldloc(L["p_uv"]); g.call(m_gui_drawtc, 3)
        g.branch("Br", "hero_sum_done")
        g.label("sum_cd_draw")
        g.ldloc(L["p_tex"]); g.branch("Brfalse", "sum_cd_notex")
        D.set_color((0.35, 0.35, 0.35, 0.95))
        g.ldloc(L["bx"]); g.ldloc(L["sk_y"]); g.ldc_r4(30.0); g.ldc_r4(30.0)
        g.newobj(m_rect_ctor, 4); g.ldloc(L["p_tex"]); g.ldloc(L["p_uv"]); g.call(m_gui_drawtc, 3)
        g.label("sum_cd_notex")
        g.ldloc(L["sum_cd"]); g.ldc_i4(0); g.branch("Ble", "hero_sum_done")
        g.ldloc(L["sum_cd"]); g.call(m_i2s, 1); g.stloc(L["lblname"])
        D.label_var(("add", ("l", L["bx"]), 1.0), ("add", ("l", L["sk_y"]), 1.0), 30.0, 30.0, L["lblname"], L["st_cd_big"], (0.0, 0.0, 0.0, 0.95))
        D.label_var(("l", L["bx"]), ("l", L["sk_y"]), 30.0, 30.0, L["lblname"], L["st_cd_big"], (1.0, 1.0, 1.0, 1.0))
        g.label("hero_sum_done")

        # ---- Ten / Khoang cach ----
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
        g.stloc(L["dist_f"])
        g.ldloc(L["dist_f"]); g.ldc_r4(0.001); g.emit("Clt"); g.branch("Brfalse", "hdist_pos")
        g.ldc_i4(0); g.stloc(L["tmp"]); g.branch("Br", "hdist_str")
        g.label("hdist_pos")
        g.ldc_r4(10.0); g.stloc(L["tmpf"])
        for _ in range(5):
            g.ldloc(L["tmpf"]); g.ldloc(L["dist_f"]); g.ldloc(L["tmpf"]); g.emit("Div"); g.emit("Add")
            g.ldc_r4(0.5); g.emit("Mul"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.emit("Conv_I4"); g.stloc(L["tmp"])
        g.label("hdist_str")
        g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("m"); g.call(m_concat, 2); g.stloc(L["lblname"])
        D.label_var(("sub", sx, 40.0), ("add", sy, 15.0), 80, 16, L["lblname"], L["st_hp"], (0.78, 0.86, 0.96, 1.0))
        g.label("hero_nodist")

        # ---- 4) S1 / S2 / S3 circular icons duoi chan dich (26x26) ----
        g.ldloc(L["ocd"]); g.branch("Brfalse", "hero_notag")
        g.ldloc(L["sklen"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", "hero_notag")
        g.ldloc(L["sy"]); g.ldc_r4(6.0); g.emit("Add"); g.stloc(L["sk_y"])
        g.ldloc(L["oname"]); g.branch("Brfalse", "sk_y_noname")
        g.ldloc(L["sk_y"]); g.ldc_r4(14.0); g.emit("Add"); g.stloc(L["sk_y"])
        g.label("sk_y_noname")
        g.ldloc(L["odist"]); g.branch("Brfalse", "sk_y_nodist")
        g.ldloc(L["sk_y"]); g.ldc_r4(14.0); g.emit("Add"); g.stloc(L["sk_y"])
        g.label("sk_y_nodist")
        g.ldloc(L["sx"]); g.ldc_r4(42.0); g.emit("Sub"); g.stloc(L["bx"])
        for sidx, (buf_r_off, buf_cd_off) in ((1, (1, 2)), (2, (3, 4)), (3, (5, 6))):
            g.ldloc(L["sklen"]); g.ldc_i4(sidx + 1); g.emit("Clt"); g.branch("Brtrue", f"sk_skip_{sidx}")
            g.ldloc(L["ska"]); g.ldc_i4(sidx); g.emit("Ldelem_Ref"); g.stloc(L["sks"])
            g.ldloc(L["sks"]); g.branch("Brfalse", f"sk_skip_{sidx}")
            emit_load_skill_icon(f"skic_{sidx}")
            g.ldloc(L["cd_off"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", f"sk_fb_{sidx}")
            g.ldloc(L["cd_buf"]); g.ldloc(L["cd_off"]); g.ldc_i4(buf_r_off); g.emit("Add"); g.emit("Ldelem_I4"); g.stloc(L["sk_ready"])
            g.ldloc(L["cd_buf"]); g.ldloc(L["cd_off"]); g.ldc_i4(buf_cd_off); g.emit("Add"); g.emit("Ldelem_I4"); g.stloc(L["sk_cd"])
            g.branch("Br", f"sk_val_ok_{sidx}")
            g.label(f"sk_fb_{sidx}")
            g.ldloc(L["sks"]); g.call(m_slot_ready, 1); g.stloc(L["sk_ready"])
            g.ldloc(L["sks"]); g.call(m_slot_cd, 1); g.call(m_cryptic_int, 1)
            g.ldc_i4(999); g.emit("Add"); g.ldc_i4(1000); g.emit("Div"); g.stloc(L["sk_cd"])
            g.label(f"sk_val_ok_{sidx}")
            g.ldloc(L["sk_ready"]); g.branch("Brfalse", f"sk_cd_{sidx}")
            g.ldloc(L["p_tex"]); g.branch("Brfalse", f"sk_skip_{sidx}")
            D.set_color((1.0, 1.0, 1.0, 1.0))
            g.ldloc(L["bx"]); g.ldloc(L["sk_y"]); g.ldc_r4(26.0); g.ldc_r4(26.0)
            g.newobj(m_rect_ctor, 4); g.ldloc(L["p_tex"]); g.ldloc(L["p_uv"]); g.call(m_gui_drawtc, 3)
            g.branch("Br", f"sk_skip_{sidx}")
            g.label(f"sk_cd_{sidx}")
            g.ldloc(L["p_tex"]); g.branch("Brfalse", f"sk_cd_num_{sidx}")
            D.set_color((0.35, 0.35, 0.35, 0.95))
            g.ldloc(L["bx"]); g.ldloc(L["sk_y"]); g.ldc_r4(26.0); g.ldc_r4(26.0)
            g.newobj(m_rect_ctor, 4); g.ldloc(L["p_tex"]); g.ldloc(L["p_uv"]); g.call(m_gui_drawtc, 3)
            g.label(f"sk_cd_num_{sidx}")
            g.ldloc(L["sk_cd"]); g.ldc_i4(0); g.branch("Ble", f"sk_skip_{sidx}")
            g.ldloc(L["sk_cd"]); g.call(m_i2s, 1); g.stloc(L["lblname"])
            D.label_var(("add", ("l", L["bx"]), 1.0), ("add", ("l", L["sk_y"]), 1.0), 26.0, 26.0, L["lblname"], L["st_cd"], (0.0, 0.0, 0.0, 0.95))
            D.label_var(("l", L["bx"]), ("l", L["sk_y"]), 26.0, 26.0, L["lblname"], L["st_cd"], (1.0, 1.0, 1.0, 1.0))
            g.label(f"sk_skip_{sidx}")
            g.ldloc(L["bx"]); g.ldc_r4(29.0); g.emit("Add"); g.stloc(L["bx"])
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
        g.ldc_i4(0); g.emit("Stsfld", f_boss_cnt)
        g.ldloc(L["omon"]); g.branch("Brtrue", "mon_start")
        g.ldloc(L["ommm"]); g.branch("Brtrue", "mon_start")
        g.ldloc(L["omenu"]); g.branch("Brfalse", "mon_end")
        g.ldloc(L["tab"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brfalse", "mon_end")
        g.label("mon_start")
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
        # luu toi da 6 boss/quai lon (hpt >= 4500) cho Tab Quai
        g.ldloc(L["hpt"]); g.ldc_r4(4500.0); g.emit("Clt"); g.branch("Brtrue", "mon_boss_rec_done")
        g.emit("Ldsfld", f_boss_cnt); g.stloc(L["tmp"])
        g.ldloc(L["tmp"]); g.ldc_i4(6); g.emit("Clt"); g.branch("Brfalse", "mon_boss_rec_done")
        g.ldloc(L["actor"]); g.call(m_al_cfg, 1); g.stloc(L["cfg"])
        for bi, (fbid, fbhp, fbhpt) in enumerate(boss_slots):
            g.ldloc(L["tmp"]); g.ldc_i4(bi); g.emit("Ceq"); g.branch("Brfalse", f"boss_rec_n{bi}")
            g.ldloc(L["cfg"]); g.emit("Stsfld", fbid)
            g.ldloc(L["hp"]); g.emit("Conv_I4"); g.emit("Stsfld", fbhp)
            g.ldloc(L["hpt"]); g.emit("Conv_I4"); g.emit("Stsfld", fbhpt)
            g.ldloc(L["tmp"]); g.ldc_i4(1); g.emit("Add"); g.emit("Stsfld", f_boss_cnt)
            g.branch("Br", "mon_boss_rec_done")
            g.label(f"boss_rec_n{bi}")
        g.label("mon_boss_rec_done")
        g.ldloc(L["esp"]); g.branch("Brfalse", "mon_loop")
        # Chi Quai Xin (omboss): hpt >= 4500
        g.ldloc(L["omboss"]); g.branch("Brfalse", "mon_boss_ok")
        g.ldloc(L["hpt"]); g.ldc_r4(4500.0); g.emit("Clt"); g.branch("Brtrue", "mon_loop")
        g.label("mon_boss_ok")
        # pos logic: get_location() -> VInt3 -> Vector3
        g.ldloc(L["actor"]); g.call(m_al_loc, 1); g.call(m_vint3_vec3, 1); g.stloc(L["vec3"])
        # minimap quai (can dong theo MinimapSys + SLevelContext)
        g.ldloc(L["ommm"]); g.branch("Brfalse", "mon_mm_done")
        emit_mm_coords("mon_mm")
        D.fill(("sub", ("l", L["gx1"]), 3.0), ("sub", ("l", L["gy1"]), 3.0), 6, 6, (0.98, 0.80, 0.20, 0.95))
        g.label("mon_mm_done")
        g.ldloc(L["omon"]); g.branch("Brfalse", "mon_loop")
        # Khong Ve Khi Thay (omnovis): chi an ESP 3D, van ve minimap o tren
        g.ldloc(L["omnovis"]); g.branch("Brfalse", "mon_vis_ok")
        g.ldloc(L["actor"]); g.call(m_al_bvis, 1); g.branch("Brtrue", "mon_loop")
        g.label("mon_vis_ok")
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
        g.stloc(L["dist_f"])
        g.ldloc(L["dist_f"]); g.ldc_r4(0.001); g.emit("Clt"); g.branch("Brfalse", "mdist_pos")
        g.ldc_i4(0); g.stloc(L["tmp"]); g.branch("Br", "mdist_str")
        g.label("mdist_pos")
        g.ldc_r4(10.0); g.stloc(L["tmpf"])
        for _ in range(5):
            g.ldloc(L["tmpf"]); g.ldloc(L["dist_f"]); g.ldloc(L["tmpf"]); g.emit("Div"); g.emit("Add")
            g.ldc_r4(0.5); g.emit("Mul"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.emit("Conv_I4"); g.stloc(L["tmp"])
        g.label("mdist_str")
        g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("m"); g.call(m_concat, 2); g.stloc(L["lblname"])
        D.label_var(("sub", ("l", L["sx"]), 30.0), ("add", ("l", L["sy"]), 2.0), 60, 14, L["lblname"], L["st_hp"], (0.98, 0.85, 0.35, 1.0))
        g.branch("Br", "mon_loop")
        g.label("mon_end")

    mon_loop()

    g.label("esp_done")
    # =====================================================================
    # 3) VE MENU (an/hien bang omenu, 2-Column Kính Lửa theme — 900x460)
    # =====================================================================
    mx_e = ("i", L["mmx"])
    my_e = ("i", L["mmy"])
    ui_s_e = ("l", L["ui_s"])

    def S(v):
        if isinstance(v, (int, float)):
            return ("mul", float(v), ui_s_e)
        return ("mul", v, ui_s_e)

    def X(vx):
        return ("add", mx_e, S(vx))

    def Y(vy):
        return ("add", my_e, S(vy))

    def s_fill(vx, vy, vw, vh, col):
        D.fill(X(vx), Y(vy), S(vw), S(vh), col)

    def s_frame(vx, vy, vw, vh, th, col):
        D.frame(X(vx), Y(vy), S(vw), S(vh), th, col)

    def s_rfill(vx, vy, vw, vh, col, rad, tex_static=None):
        D.draw_round(X(vx), Y(vy), S(vw), S(vh), col, 0.0, S(rad), tex_static=tex_static)

    def s_rborder(vx, vy, vw, vh, th, col, rad):
        D.draw_round(X(vx), Y(vy), S(vw), S(vh), col, S(th), S(rad))

    def s_label(vx, vy, vw, vh, txt, st, col):
        D.label(X(vx), Y(vy), S(vw), S(vh), txt, st, col)

    def s_label_var(vx, vy, vw, vh, loc, st, col):
        D.label_var(X(vx), Y(vy), S(vw), S(vh), loc, st, col)

    g.ldloc(L["omenu"])
    g.branch("Brfalse", "menu_done")

    # ---- Outer Kính Lửa Window (900x460 rounded + Hỏa Hoa glass background + copper glow border) ----
    # Drop shadow halo
    s_rfill(-3, -2, 906, 466, (0.02, 0.005, 0.008, 0.55), 16.0)
    # Main Hỏa Hoa dark glass canvas clipped to r=14
    s_rfill(0, 0, 900, 460, (1.0, 1.0, 1.0, 0.94), 14.0, tex_static=f_tex_bg)
    # Subtle outer glowing amber-orange border (r=14)
    s_rborder(0, 0, 900, 460, 1.4, (0.85, 0.42, 0.16, 0.82), 14.0)

    # Vertical fiery glass divider between left sidebar (205px) and right panel
    s_fill(205, 10, 1.2, 440, (0.80, 0.36, 0.14, 0.55))

    # ---- Animated subtle drifting ember sparks across top of right panel ----
    g.call(m_unscaled_time, 0); g.stloc(L["now"])
    _spark_specs = [
        (268.0, 16.0, 2.8, 0.25, (1.0, 0.78, 0.42, 0.85)),
        (332.0, 32.0, 3.4, 0.40, (1.0, 0.92, 0.72, 0.92)),
        (418.0, 12.0, 2.4, 0.18, (0.98, 0.52, 0.22, 0.80)),
        (492.0, 28.0, 3.2, 0.33, (1.0, 0.86, 0.55, 0.88)),
        (586.0, 18.0, 2.6, 0.28, (0.98, 0.62, 0.28, 0.82)),
        (652.0, 40.0, 3.6, 0.45, (1.0, 0.94, 0.78, 0.92)),
        (734.0, 22.0, 2.8, 0.22, (0.98, 0.56, 0.22, 0.80)),
    ]
    for _si, (_sx0, _sy0, _sr, _sp, _sc) in enumerate(_spark_specs):
        # Gentle vertical float: y = sy0 - ((now * sp + idx*0.17) % 1.0) * 14
        g.ldloc(L["now"]); g.ldc_r4(_sp); g.emit("Mul"); g.ldc_r4(_si * 0.19); g.emit("Add"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Conv_I4"); g.emit("Conv_R4"); g.emit("Sub")
        g.ldc_r4(14.0); g.emit("Mul"); g.stloc(L["tmpf"])
        s_rfill(_sx0, ("sub", _sy0, ("l", L["tmpf"])), _sr, _sr, _sc, _sr * 0.5)

    # ---- Left Sidebar Branding: Golden Dragon Logo + Koi Cheat + Phiên bản 2.5 ----
    D.set_color((1.0, 1.0, 1.0, 1.0))
    for _v in (X(19), Y(19), S(36), S(37)):
        D.val(_v)
    g.newobj(m_rect_ctor, 4)
    g.emit("Ldsfld", f_tex_logo)
    g.call(m_gui_drawtex, 2)
    s_label(62, 17, 134, 24, "Koi Cheat", L["st_hdr"], (0.99, 0.96, 0.94, 1.0))
    s_label(62, 40, 134, 18, "Phiên bản 2.5", L["st_small"], (0.86, 0.58, 0.34, 1.0))

    # ---- Left Sidebar Vertical Tabs (4 rounded pills with indicator dots) ----
    sidebar_tabs = [
        ("Chức năng chính", 86),
        ("Trang phục", 136),
        ("Quái rừng", 186),
        ("Cài đặt", 236),
    ]
    for i, (tn, ty) in enumerate(sidebar_tabs):
        g.ldloc(L["tab"])
        g.ldc_i4(i)
        g.emit("Ceq")
        g.branch("Brfalse", f"tab{i}_off")
        s_rfill(16, ty, 173, 40, (1.0, 1.0, 1.0, 0.98), 10.0, tex_static=f_tex_grad)
        s_rborder(16, ty, 173, 40, 1.0, (1.0, 0.72, 0.38, 0.85), 10.0)
        s_rfill(29, ty + 16.5, 7.0, 7.0, (1.0, 0.98, 0.96, 1.0), 3.5)
        s_label(43, ty, 140, 40, tn, L["st_bold"], (1.0, 0.98, 0.96, 1.0))
        g.branch("Br", f"tab{i}_done")
        g.label(f"tab{i}_off")
        s_rfill(16, ty, 173, 40, (0.11, 0.045, 0.05, 0.74), 10.0)
        s_rborder(16, ty, 173, 40, 1.0, (0.58, 0.28, 0.18, 0.36), 10.0)
        s_rfill(29, ty + 16.5, 7.0, 7.0, (0.64, 0.50, 0.50, 0.85), 3.5)
        s_label(43, ty, 140, 40, tn, L["st_lbl"], (0.84, 0.78, 0.78, 0.96))
        g.label(f"tab{i}_done")

    # ---- Left Sidebar Bottom Status Card ("Đang bật X mục" + "Vuốt Camera trực tiếp") ----
    g.ldc_i4(0); g.stloc(L["act_cnt"])
    for _tloc in ("esp", "omm", "oicon", "onovis", "obox", "ohp", "oring", "oname",
                  "ocd", "osum", "odist", "owarn", "omon", "ommm", "omnovis", "omhp",
                  "omdist", "omboss"):
        g.ldloc(L[_tloc]); g.branch("Brfalse", f"cnt_skip_{_tloc}")
        g.ldloc(L["act_cnt"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["act_cnt"])
        g.label(f"cnt_skip_{_tloc}")
    g.ldstr("Đang bật "); g.ldloc(L["act_cnt"]); g.call(m_i2s, 1); g.ldstr(" mục")
    g.call(m_concat3, 3); g.stloc(L["lblname"])

    s_rfill(16, 392, 173, 50, (0.11, 0.042, 0.048, 0.84), 10.0)
    s_rborder(16, 392, 173, 50, 1.0, (0.80, 0.36, 0.16, 0.62), 10.0)
    s_rfill(28, 406, 8.0, 8.0, (0.98, 0.52, 0.18, 1.0), 4.0)
    s_label_var(42, 399, 140, 20, L["lblname"], L["st_bold"], (0.98, 0.94, 0.92, 1.0))
    s_label(42, 419, 140, 16, "Vuốt Camera trực tiếp", L["st_micro_l"], (0.72, 0.54, 0.48, 0.95))

    # ---- Right Panel Header Title (per tab) + Circular Close Button (×) ----
    for ti, (tn, _) in enumerate(sidebar_tabs):
        g.ldloc(L["tab"]); g.ldc_i4(ti); g.emit("Ceq"); g.branch("Brfalse", f"hdr_skip_{ti}")
        s_label(225, 18, 460, 30, tn, L["st_hdr"], (0.99, 0.96, 0.94, 1.0))
        g.label(f"hdr_skip_{ti}")
    s_rfill(843, 17, 34, 34, (0.14, 0.06, 0.065, 0.88), 17.0)
    s_rborder(843, 17, 34, 34, 1.1, (0.86, 0.44, 0.20, 0.72), 17.0)
    s_label(843, 16, 34, 34, "×", L["st_x"], (0.98, 0.88, 0.78, 1.0))

    # ---- Kính Lửa Toggle Card Helper (rounded glass card + left accent bar + pill switch) ----
    row_uid = [0]

    def draw_card(cx, cy, cw, ch, title, on_loc):
        uid = row_uid[0]
        row_uid[0] += 1
        sw_x = cx + cw - 41.0
        sw_y = cy + (ch - 17.0) * 0.5
        bar_y = cy + (ch - 16.0) * 0.5
        g.ldloc(L[on_loc])
        g.branch("Brfalse", f"crd{uid}_off")
        # ON state: warm crimson glass + glowing copper border + amber accent bar + fire-gradient pill toggle
        s_rfill(cx, cy, cw, ch, (0.18, 0.062, 0.070, 0.82), 9.0)
        s_rborder(cx, cy, cw, ch, 1.0, (0.80, 0.32, 0.16, 0.68), 9.0)
        s_rfill(cx + 8.0, bar_y, 3.0, 16.0, (0.96, 0.54, 0.22, 0.96), 1.5)
        s_label(cx + 17.0, cy, cw - 62.0, ch, title, L["st_lbl"], (0.98, 0.95, 0.94, 1.0))
        s_rfill(sw_x, sw_y, 32.0, 17.0, (1.0, 1.0, 1.0, 0.98), 8.5, tex_static=f_tex_grad)
        s_rfill(sw_x + 17.0, sw_y + 2.0, 13.0, 13.0, (1.0, 0.98, 0.95, 1.0), 6.5)
        g.branch("Br", f"crd{uid}_done")
        g.label(f"crd{uid}_off")
        # OFF state: smoked dark glass + subtle border + dark track + gray knob left
        s_rfill(cx, cy, cw, ch, (0.09, 0.052, 0.058, 0.72), 9.0)
        s_rborder(cx, cy, cw, ch, 1.0, (0.42, 0.26, 0.26, 0.36), 9.0)
        s_label(cx + 14.0, cy, cw - 58.0, ch, title, L["st_lbl"], (0.62, 0.56, 0.56, 0.96))
        s_rfill(sw_x, sw_y, 32.0, 17.0, (0.18, 0.14, 0.15, 0.92), 8.5)
        s_rborder(sw_x, sw_y, 32.0, 17.0, 0.9, (0.40, 0.32, 0.32, 0.52), 8.5)
        s_rfill(sw_x + 2.0, sw_y + 2.0, 13.0, 13.0, (0.56, 0.52, 0.52, 0.95), 6.5)
        g.label(f"crd{uid}_done")

    # ---- noi dung theo tab ----
    g.ldloc(L["tab"])
    g.branch("Brtrue", "content_not0")

    # Section 1: Tổng quan (4 cards)
    s_label(225, 62, 240, 18, "Tổng quan", L["st_sec"], (0.90, 0.58, 0.32, 1.0))
    draw_card(225, 82, 157, 36, "Vẽ ESP", "esp")
    draw_card(390, 82, 157, 36, "Vẽ Minimap", "omm")
    draw_card(555, 82, 157, 36, "Icon Tướng", "oicon")
    draw_card(720, 82, 157, 36, "Ẩn Khi Thấy", "onovis")

    # Section 2: Hiển thị tướng địch (3x3)
    s_label(225, 132, 260, 18, "Hiển thị tướng địch", L["st_sec"], (0.90, 0.58, 0.32, 1.0))
    draw_card(225, 152, 212, 34, "Hộp", "obox")
    draw_card(445, 152, 212, 34, "Thanh máu", "ohp")
    draw_card(665, 152, 212, 34, "Biểu tượng", "oicon")
    draw_card(225, 192, 212, 34, "Vòng 3D", "oring")
    draw_card(445, 192, 212, 34, "Tên tướng", "oname")
    draw_card(665, 192, 212, 34, "Hồi chiêu", "ocd")
    draw_card(225, 232, 212, 34, "Bổ trợ", "osum")
    draw_card(445, 232, 212, 34, "Khoảng cách", "odist")
    draw_card(665, 232, 212, 34, "Cảnh báo", "owarn")

    # Section 3: Quái rừng & mục tiêu lớn (2x3)
    s_label(225, 282, 300, 18, "Quái rừng & mục tiêu lớn", L["st_sec"], (0.90, 0.58, 0.32, 1.0))
    draw_card(225, 302, 212, 34, "ESP Quái", "omon")
    draw_card(445, 302, 212, 34, "Minimap Quái", "ommm")
    draw_card(665, 302, 212, 34, "Ẩn Khi Thấy", "omnovis")
    draw_card(225, 342, 212, 34, "Máu Quái", "omhp")
    draw_card(445, 342, 212, 34, "Khoảng cách", "omdist")
    draw_card(665, 342, 212, 34, "Chỉ Quái Lớn", "omboss")

    # Bottom Bar: Tầm nhìn Camera slider card + Lệch phải toggle card
    s_rfill(225, 392, 499, 50, (0.11, 0.048, 0.054, 0.84), 10.0)
    s_rborder(225, 392, 499, 50, 1.0, (0.76, 0.34, 0.16, 0.58), 10.0)
    s_label(240, 398, 220, 18, "Tầm nhìn Camera", L["st_small"], (0.90, 0.58, 0.32, 1.0))

    # Pure-int formatting for cam_zoom + "x" (tranh Ldloca + Single.ToString tren IL2CPP)
    g.ldloc(L["cam_zoom"]); g.ldc_r4(1000.0); g.emit("Mul"); g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4"); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(1000); g.emit("Div"); g.call(m_i2s, 1); g.ldstr("."); g.call(m_concat, 2); g.stloc(L["zoom_str"])
    g.ldloc(L["tmp"]); g.ldc_i4(1000); g.emit("Rem"); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(10); g.emit("Clt"); g.branch("Brfalse", "z_pad10")
    g.ldloc(L["zoom_str"]); g.ldstr("00"); g.call(m_concat, 2); g.stloc(L["zoom_str"])
    g.branch("Br", "z_pad_done")
    g.label("z_pad10")
    g.ldloc(L["tmp"]); g.ldc_i4(100); g.emit("Clt"); g.branch("Brfalse", "z_pad_done")
    g.ldloc(L["zoom_str"]); g.ldstr("0"); g.call(m_concat, 2); g.stloc(L["zoom_str"])
    g.label("z_pad_done")
    g.ldloc(L["zoom_str"]); g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("x")
    g.call(m_concat3, 3); g.stloc(L["zoom_str"])
    s_label_var(615, 397, 94, 20, L["zoom_str"], L["st_val"], (0.99, 0.96, 0.94, 1.0))

    # Slider track + fiery fill + glowing circular thumb (x in [240..709], width=469)
    # Clamp normalized slider ratio to [0.0, 1.0] in tmpf so thumb never escapes track
    g.ldloc(L["cam_zoom"]); g.ldc_r4(1.0); g.emit("Sub"); g.ldc_r4(1.5); g.emit("Div"); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", "sl_lo_ok")
    g.ldc_r4(0.0); g.stloc(L["tmpf"])
    g.label("sl_lo_ok")
    g.ldloc(L["tmpf"]); g.ldc_r4(1.0); g.emit("Cgt"); g.branch("Brfalse", "sl_hi_ok")
    g.ldc_r4(1.0); g.stloc(L["tmpf"])
    g.label("sl_hi_ok")
    s_rfill(240, 423, 469, 7, (0.24, 0.14, 0.16, 0.92), 3.5)
    fill_vw = ("mul", ("l", L["tmpf"]), 469.0)
    s_rfill(240, 423, fill_vw, 7, (1.0, 1.0, 1.0, 0.98), 3.5, tex_static=f_tex_grad)
    thumb_cx = ("add", 240.0, fill_vw)
    s_rfill(("sub", thumb_cx, 8.0), 418.5, 16.0, 16.0, (0.98, 0.56, 0.22, 0.95), 8.0)
    s_rfill(("sub", thumb_cx, 5.5), 421.0, 11.0, 11.0, (1.0, 0.97, 0.92, 1.0), 5.5)

    # Bottom right card: Lệch phải
    draw_card(734, 392, 143, 50, "Lệch phải", "opos")
    g.branch("Br", "content_done")

    # ---- Tab 1: Trang phục ----
    g.label("content_not0")
    g.ldloc(L["tab"])
    g.ldc_i4(1)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not1")
    s_rfill(225, 68, 652, 374, (0.10, 0.045, 0.052, 0.78), 12.0)
    s_rborder(225, 68, 652, 374, 1.0, (0.76, 0.34, 0.16, 0.52), 12.0)
    s_label(248, 94, 460, 26, "Mở khóa trang phục", L["st_hdr"], (0.99, 0.96, 0.94, 1.0))
    s_label(248, 124, 600, 22, "Bật để mở khóa toàn bộ trang phục ngay trong sảnh & trận đấu.", L["st_lbl"], (0.80, 0.72, 0.70, 0.96))
    g.ldloc(L["ounlock"]); g.branch("Brfalse", "unlock_off")
    s_rfill(248, 172, 606, 66, (1.0, 1.0, 1.0, 0.96), 12.0, tex_static=f_tex_grad)
    s_rborder(248, 172, 606, 66, 1.2, (1.0, 0.76, 0.40, 0.92), 12.0)
    s_label(268, 172, 460, 66, "Unlock Full Skin : BẬT", L["st_hdr"], (1.0, 0.98, 0.96, 1.0))
    s_rfill(798, 195, 38, 20, (0.18, 0.05, 0.05, 0.45), 10.0)
    s_rfill(818, 197, 16, 16, (1.0, 0.98, 0.95, 1.0), 8.0)
    g.branch("Br", "content_done")
    g.label("unlock_off")
    s_rfill(248, 172, 606, 66, (0.11, 0.05, 0.058, 0.85), 12.0)
    s_rborder(248, 172, 606, 66, 1.0, (0.68, 0.30, 0.16, 0.55), 12.0)
    s_label(268, 172, 460, 66, "Unlock Full Skin : TẮT", L["st_hdr"], (0.84, 0.76, 0.76, 0.96))
    s_rfill(798, 195, 38, 20, (0.20, 0.15, 0.16, 0.92), 10.0)
    s_rfill(800, 197, 16, 16, (0.58, 0.54, 0.54, 0.95), 8.0)
    g.branch("Br", "content_done")

    # ---- Tab 2: Quái rừng ----
    g.label("content_not1")
    g.ldloc(L["tab"])
    g.ldc_i4(2)
    g.emit("Ceq")
    g.branch("Brfalse", "content_not2")
    s_label(225, 58, 300, 16, "Hiển thị quái & mục tiêu", L["st_sec"], (0.90, 0.58, 0.32, 1.0))
    draw_card(225, 76, 212, 34, "ESP Quái", "omon")
    draw_card(445, 76, 212, 34, "Minimap Quái", "ommm")
    draw_card(665, 76, 212, 34, "Ẩn Khi Thấy", "omnovis")
    draw_card(225, 116, 212, 34, "Máu Quái", "omhp")
    draw_card(445, 116, 212, 34, "Khoảng cách", "omdist")
    draw_card(665, 116, 212, 34, "Chỉ Quái Lớn", "omboss")

    s_rfill(225, 164, 652, 278, (0.10, 0.045, 0.052, 0.80), 12.0)
    s_rborder(225, 164, 652, 278, 1.0, (0.76, 0.34, 0.16, 0.52), 12.0)
    s_label(242, 174, 420, 22, "Mục tiêu lớn / Boss đang sống", L["st_sec"], (0.90, 0.58, 0.32, 1.0))
    g.emit("Ldsfld", f_boss_cnt); g.branch("Brtrue", "t2_has_boss")
    s_label(242, 278, 618, 24, "Chưa phát hiện Boss / Quái lớn trên bản đồ.", L["st_center"], (0.74, 0.64, 0.62, 0.95))
    g.branch("Br", "content_done")
    g.label("t2_has_boss")
    for bi, (fbid, fbhp, fbhpt) in enumerate(boss_slots):
        ry = 204 + bi * 36
        g.emit("Ldsfld", f_boss_cnt); g.ldc_i4(bi + 1); g.emit("Clt"); g.branch("Brtrue", f"boss_draw_done_{bi}")
        s_rfill(240, ry, 622, 28, (0.14, 0.06, 0.065, 0.78), 7.0)
        g.ldstr("Boss #"); g.emit("Ldsfld", fbid); g.call(m_i2s, 1); g.call(m_concat, 2); g.stloc(L["lblname"])
        s_label_var(252, ry, 140, 28, L["lblname"], L["st_bold"], (0.98, 0.74, 0.32, 1.0))
        g.emit("Ldsfld", fbhp); g.call(m_i2s, 1); g.ldstr("/"); g.call(m_concat, 2)
        g.emit("Ldsfld", fbhpt); g.call(m_i2s, 1); g.call(m_concat, 2); g.stloc(L["lblname"])
        s_label_var(395, ry, 160, 28, L["lblname"], L["st_lbl"], (0.96, 0.93, 0.92, 1.0))
        g.emit("Ldsfld", fbhp); g.emit("Conv_R4"); g.emit("Ldsfld", fbhpt); g.emit("Conv_R4"); g.emit("Div"); g.stloc(L["tmpf"])
        s_rfill(562, ry + 9, 286, 10, (0.06, 0.03, 0.04, 0.88), 5.0)
        s_rfill(562, ry + 9, ("mul", ("l", L["tmpf"]), 286.0), 10, (1.0, 1.0, 1.0, 0.96), 5.0, tex_static=f_tex_grad)
        g.label(f"boss_draw_done_{bi}")
    g.branch("Br", "content_done")

    # ---- Tab 3: Cài đặt ----
    g.label("content_not2")
    s_rfill(225, 68, 652, 374, (0.10, 0.045, 0.052, 0.80), 12.0)
    s_rborder(225, 68, 652, 374, 1.0, (0.76, 0.34, 0.16, 0.52), 12.0)

    # Row 0: Vị trí menu
    s_rfill(245, 90, 612, 48, (0.15, 0.06, 0.068, 0.80), 10.0)
    s_rborder(245, 90, 612, 48, 1.0, (0.74, 0.32, 0.16, 0.52), 10.0)
    s_label(264, 90, 340, 48, "Vị trí menu", L["st_bold"], (0.98, 0.94, 0.93, 1.0))
    g.ldloc(L["opos"])
    g.branch("Brfalse", "pos_txt_center")
    s_label(680, 90, 158, 48, "Lệch phải", L["st_val"], (0.96, 0.62, 0.30, 1.0))
    g.branch("Br", "pos_txt_done")
    g.label("pos_txt_center")
    s_label(680, 90, 158, 48, "Căn giữa", L["st_val"], (0.96, 0.62, 0.30, 1.0))
    g.label("pos_txt_done")

    # Row 1: Phiên bản
    s_rfill(245, 148, 612, 48, (0.12, 0.052, 0.058, 0.72), 10.0)
    s_rborder(245, 148, 612, 48, 1.0, (0.50, 0.26, 0.20, 0.38), 10.0)
    s_label(264, 148, 340, 48, "Phiên bản giao diện", L["st_lbl"], (0.86, 0.78, 0.78, 0.96))
    s_label(660, 148, 178, 48, "2.5 · Kính Lửa", L["st_val"], (0.86, 0.58, 0.34, 1.0))

    # Row 2: Ẩn menu
    s_rfill(245, 206, 612, 48, (0.15, 0.06, 0.068, 0.80), 10.0)
    s_rborder(245, 206, 612, 48, 1.0, (0.74, 0.32, 0.16, 0.52), 10.0)
    s_label(264, 206, 340, 48, "Ẩn menu nổi", L["st_bold"], (0.98, 0.94, 0.93, 1.0))
    s_label(680, 206, 158, 48, "Bấm để ẩn", L["st_val"], (0.96, 0.52, 0.26, 1.0))

    s_label(248, 398, 608, 22, "Mẹo: Chạm đúp 3 ngón tay bất kỳ lúc nào để ẩn hoặc hiện lại menu.", L["st_small"], (0.74, 0.58, 0.52, 0.92))
    g.label("content_done")
    g.label("menu_done")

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
