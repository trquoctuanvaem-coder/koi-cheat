#!/usr/bin/env python3
"""ESP & Menu UI (HeroSkin_1 / Project_d) — crisp 920x380 dark-glass UI, 0 DrawTexture/8, 0 ReadPixels.

- Menu: 920x380 virtual canvas (ui_s scaled), pure GUI.DrawTexture(2) + GUI.Label primitives.
- 4 tabs: Chuc Nang Chinh / Trang Phuc (134-hero koi_skin_db) / Quai Rung / Cai Dat.
- ESP tuong dich: duong ke, hop + 4 goc vang, thanh mau co chu & canh bao thap mau, icon + diamond,
  vong 3D, ten, khoang cach, hoi chieu S1-S3 + bo tro, canh bao ngoai man hinh, minimap.
- ESP quai rung: hoat dong doc lap voi ESP tuong dich + Boss HP live o Tab 2.
- Tat ca cache/throttle: Camera.main (15f + op_Implicit), MinimapSys/SLevelContext (30f),
  koi_cd_v1 (8f), OnCameraHeightChanged drag (4f), cur_hero scan (60f), IC_SLOTS=16, SK_SLOTS=64.
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
import ifix_codec as ic  # noqa: E402
import ifix_writer  # noqa: E402
import koi_hooklib as kh  # noqa: E402
import koi_skin_db as _ksdb  # noqa: E402
from crimson_assets import get_embedded_assets  # noqa: E402
from koi_ui import Draw  # noqa: E402
from koi_vm import Asm  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
MSC = "mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
CORE = "UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
IMGUI = "UnityEngine.IMGUIModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
TEXTMOD = "UnityEngine.TextRenderingModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
INPUTMOD = "UnityEngine.InputLegacyModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"

RECT = f"UnityEngine.Rect, {CORE}"
TR = f"UnityEngine.Transform, {CORE}"
GUI = f"UnityEngine.GUI, {IMGUI}"
SCREEN = f"UnityEngine.Screen, {CORE}"
EVENT = f"UnityEngine.Event, {IMGUI}"
INPUT = f"UnityEngine.Input, {INPUTMOD}"
SKILLCOMP = f"Assets.Scripts.GameLogic.SkillComponent, {P}"
SKILLSLOT = f"Assets.Scripts.GameLogic.SkillSlot, {P}"
SKILLSLOT_ARR = f"Assets.Scripts.GameLogic.SkillSlot[], {P}"
VEC2 = f"UnityEngine.Vector2, {CORE}"
VEC3 = f"UnityEngine.Vector3, {CORE}"
CAM = f"UnityEngine.Camera, {CORE}"
COLOR = f"UnityEngine.Color, {CORE}"
TEX2D = f"UnityEngine.Texture2D, {CORE}"
TEX = f"UnityEngine.Texture, {CORE}"
GUISTYLE = f"UnityEngine.GUIStyle, {IMGUI}"
GUISKIN = f"UnityEngine.GUISkin, {IMGUI}"
FONTSTYLE = f"UnityEngine.FontStyle, {TEXTMOD}"
TEXTANCHOR = f"UnityEngine.TextAnchor, {TEXTMOD}"
STRING = f"System.String, {MSC}"
SINGLE = f"System.Single, {MSC}"
INT32 = f"System.Int32, {MSC}"
INT_ARR = f"System.Int32[], {MSC}"
STR_ARR = f"System.String[], {MSC}"
OBJ = f"UnityEngine.Object, {CORE}"
BEHAVIOUR = f"UnityEngine.Behaviour, {CORE}"
GO = f"UnityEngine.GameObject, {CORE}"
VINT3 = "VInt3, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
IDISP = f"System.IDisposable, {MSC}"
LOG = f"com.tencent.pandora.LogConsole, {P}"
KF = f"Kyrios.KyriosFramework, {P}"
AM = f"Kyrios.Actor.ActorManager, {P}"
AL = f"Kyrios.Actor.ActorLinker, {P}"
VLC = f"Kyrios.Actor.ValueLinkerComponent, {P}"
IENUM = f"System.Collections.IEnumerable, {MSC}"
IENUMERATOR = f"System.Collections.IEnumerator, {MSC}"
TIME = f"UnityEngine.Time, {CORE}"
BOOL = f"System.Boolean, {MSC}"
UINT16 = f"System.UInt16, {MSC}"
UINT32 = f"System.UInt32, {MSC}"
EQUIPLINK = f"Kyrios.Actor.VEquipLinkerComponent, {P}"
BATTLESYS = f"Assets.Scripts.GameSystem.CBattleSystem, {P}"
SINGLETON_BATTLE = f"Singleton`1[[{BATTLESYS}]], CoreLib, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
BLOGIC = f"Assets.Scripts.GameLogic.BattleLogic, {P}"
SINGLETON_BLOGIC = f"Singleton`1[[{BLOGIC}]], CoreLib, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
BEQUIPSYS = f"Assets.Scripts.GameSystem.CBattleEquipSystem, {P}"
CEQUIPINFO = "ResData.CEquipInfo, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
STEQUIP = "stEquipInfo, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
SKILLSLOTTYPE = "SkillSlotType, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
SPRITE = f"UnityEngine.Sprite, {CORE}"
TRANSFORM = f"UnityEngine.Transform, {CORE}"
CUI = f"Assets.Scripts.UI.CUIUtility, {P}"
HUB = f"Assets.Scripts.GameSystem.BattleFormHub, {P}"
MMSYS = f"Assets.Scripts.GameSystem.MinimapSys, {P}"
MMSYS_UT = f"Assets.Scripts.GameSystem.MiniMapSysUT, {P}"
TEXFMT = f"UnityEngine.TextureFormat, {CORE}"
CRYPTIC_INT = "CrypticInt32, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
HEROWRAP = f"Kyrios.Actor.HeroWrapperData, {P}"
HEROWRAPSK = "NucleusDrive.Share.HeroWrapSkillData, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
SKILL = f"Assets.Scripts.GameLogic.Skill, {P}"
RESSKILLCFG = "ResData.ResSkillCfgInfo, AovTdr, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
TEXTCACHE = f"Assets.Scripts.Common.TextCache, {P}"
CAMSYS = f"CameraSystem, {P}"
MONOSINGLETON_CAM = f"MonoSingleton`1[[{CAMSYS}]], Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
IMGCONV = "UnityEngine.ImageConversion, UnityEngine.ImageConversionModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
CONVERT = f"System.Convert, {MSC}"
BYTE_ARR = f"System.Byte[], {MSC}"

_SRC_TEXT = Path(__file__).read_text(encoding="utf-8")
_COLORS: list[tuple[float, float, float, float]] = []
for _m in re.finditer(r"\(([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)\s*,\s*([-+]?\d*\.?\d+)\)", _SRC_TEXT):
    _c = tuple(float(x) for x in _m.groups())
    if _c not in _COLORS:
        _COLORS.append(_c)
if (1.0, 1.0, 1.0, 1.0) not in _COLORS:
    _COLORS.append((1.0, 1.0, 1.0, 1.0))


def add_em(b: ic.IFixBinary, decl_idx: int, name: str, params: list[int],
           gen_args: list[int] | None = None) -> int:
    sig = ic.ExternMethodSig(bool(gen_args), decl_idx, name, list(gen_args or []), list(params))
    b.extern_methods.append(sig)
    return len(b.extern_methods) - 1


def add_koi_menu(b: ic.IFixBinary, tag: str = "esp21") -> None:
    t_str = kh.ensure_type(b, STRING)
    t_single = kh.ensure_type(b, SINGLE)
    t_int = kh.ensure_type(b, INT32)
    t_int_arr = kh.ensure_type(b, INT_ARR)
    t_str_arr = kh.ensure_type(b, STR_ARR)
    t_obj = kh.ensure_type(b, OBJ)
    t_beh = kh.ensure_type(b, BEHAVIOUR)
    t_go = kh.ensure_type(b, GO)
    t_vint3 = kh.ensure_type(b, VINT3)
    t_idisp = kh.ensure_type(b, IDISP)
    t_log = kh.ensure_type(b, LOG)
    t_rect = kh.ensure_type(b, RECT)
    t_tr = kh.ensure_type(b, TR)
    t_gui = kh.ensure_type(b, GUI)
    t_screen = kh.ensure_type(b, SCREEN)
    t_event = kh.ensure_type(b, EVENT)
    t_input = kh.ensure_type(b, INPUT)
    t_skcomp = kh.ensure_type(b, SKILLCOMP)
    t_skslot = kh.ensure_type(b, SKILLSLOT)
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
    t_uint16 = kh.ensure_type(b, UINT16)
    t_uint = kh.ensure_type(b, UINT32)
    t_eqlink = kh.ensure_type(b, EQUIPLINK)
    t_bsys = kh.ensure_type(b, BATTLESYS)
    t_sbsys = kh.ensure_type(b, SINGLETON_BATTLE)
    t_beqsys = kh.ensure_type(b, BEQUIPSYS)
    t_ceqinfo = kh.ensure_type(b, CEQUIPINFO)
    t_steq = kh.ensure_type(b, STEQUIP)
    t_skslottype = kh.ensure_type(b, SKILLSLOTTYPE)
    t_sprite = kh.ensure_type(b, SPRITE)
    t_cui = kh.ensure_type(b, CUI)
    t_hub = kh.ensure_type(b, HUB)
    t_mm = kh.ensure_type(b, MMSYS)
    t_mm_ut = kh.ensure_type(b, MMSYS_UT)
    t_single_ref = kh.ensure_type(b, f"System.Single&, {MSC}")
    t_texfmt = kh.ensure_type(b, TEXFMT)
    t_cryptic = kh.ensure_type(b, CRYPTIC_INT)
    t_hw = kh.ensure_type(b, HEROWRAP)
    t_hwsk = kh.ensure_type(b, HEROWRAPSK)
    t_skill = kh.ensure_type(b, SKILL)
    t_rescfg = kh.ensure_type(b, RESSKILLCFG)
    t_textcache = kh.ensure_type(b, TEXTCACHE)
    t_camsys = kh.ensure_type(b, CAMSYS)
    t_mcam = kh.ensure_type(b, MONOSINGLETON_CAM)
    t_imgconv = kh.ensure_type(b, IMGCONV)
    t_convert = kh.ensure_type(b, CONVERT)
    t_byte_arr = kh.ensure_type(b, BYTE_ARR)
    t_blogic = kh.ensure_type(b, BLOGIC)
    t_sblogic = kh.ensure_type(b, SINGLETON_BLOGIC)

    i_pp = next(i for i, s in enumerate(b.extern_types) if s.startswith("UnityEngine.PlayerPrefs,"))

    # --- extern methods ---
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
    m_al_ishost = add_em(b, t_al, "IsHostCamp", [])
    m_al_hp = add_em(b, t_vlc, "get_actorHp", [])
    m_al_hpt = add_em(b, t_vlc, "get_actorHpTotal", [])
    m_cam_main = add_em(b, t_cam, "get_main", [])
    m_w2s = add_em(b, t_cam, "WorldToScreenPoint", [t_vec3])
    m_unscaled_time = add_em(b, t_time, "get_unscaledTime", [])
    m_unscaled_dt = add_em(b, t_time, "get_unscaledDeltaTime", [])
    t_mathf = kh.ensure_type(b, f"UnityEngine.Mathf, {CORE}")
    m_mathf_sin = add_em(b, t_mathf, "Sin", [t_single])
    m_mathf_cos = add_em(b, t_mathf, "Cos", [t_single])
    m_time_frame = add_em(b, t_time, "get_frameCount", [])
    m_i2s = add_em(b, t_int, "ToString", [])
    m_concat = add_em(b, t_str, "Concat", [t_str, t_str])
    handle_ext = next(i for i, m in enumerate(b.extern_methods)
                      if m.decl_type == 217 and m.name == "get_handle")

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
    m_tex_w = add_em(b, t_tex, "get_width", [])
    m_tex_h = add_em(b, t_tex, "get_height", [])
    m_cui_sq = add_em(b, t_cui, "GetSquareHeroIconPath", [t_uint])
    m_cui_prefab = add_em(b, t_cui, "GetSpritePrefeb", [t_str, t_bool, t_bool])
    m_cui_spr = add_em(b, t_cui, "GetSpriteByPrefab", [t_go])
    m_spr_tex = add_em(b, t_sprite, "get_texture", [])
    m_spr_trect = add_em(b, t_sprite, "get_textureRect", [])
    m_gui_drawtc = add_em(b, t_gui, "DrawTextureWithTexCoords", [t_rect, t_tex, t_rect])
    m_hub_mm = add_em(b, t_hub, "get_TheMinimapSys", [])
    m_mm_worldpos = add_em(b, t_mm_ut, "Set3DUIWorldPos_ByScreenPoint",
                           [t_vec3, t_bool, t_single_ref, t_single_ref])

    # Diamond bake in LobbyLogic.LateUpdate only (0 SetPixel in OnGUI)
    m_tex2d_ctor = add_em(b, t_tex2d, ".ctor", [t_int, t_int, t_texfmt, t_bool])
    m_tex2d_setpx = add_em(b, t_tex2d, "SetPixel", [t_int, t_int, t_color])
    m_tex2d_apply = add_em(b, t_tex2d, "Apply", [])

    m_al_ishostplayer = add_em(b, t_al, "IsHostPlayer", [])
    m_str_idx1 = add_em(b, t_str, "IndexOf", [t_str])
    m_str_idx2 = add_em(b, t_str, "IndexOf", [t_str, t_int])
    m_str_sub2 = add_em(b, t_str, "Substring", [t_int, t_int])
    m_str_len = add_em(b, t_str, "get_Length", [])
    m_int_parse = add_em(b, t_int, "Parse", [t_str])
    m_concat3 = add_em(b, t_str, "Concat", [t_str, t_str, t_str])
    m_obj_bool = add_em(b, t_obj, "op_Implicit", [t_obj])
    m_beh_active = add_em(b, t_beh, "get_isActiveAndEnabled", [])
    m_al_pos = add_em(b, t_al, "get_position", [])
    m_al_loc = add_em(b, t_al, "get_location", [])
    m_tr_pos = add_em(b, t_tr, "get_position", [])
    m_v3_ctor = add_em(b, t_vec3, ".ctor", [t_single, t_single, t_single])
    m_camsys_main = add_em(b, t_camsys, "get_MainCamera", [])
    m_mm_isshow = add_em(b, t_mm, "get_IsShow", [])
    m_idisp_disp = add_em(b, t_idisp, "Dispose", [])
    m_slot_cd = add_em(b, t_skslot, "get_CurSkillCD", [])
    m_slot_id = add_em(b, t_skslot, "get_CurSkillID", [])
    m_slot_realsk = add_em(b, t_skslot, "get_RealSkillObj", [])
    m_cryptic_int = add_em(b, t_cryptic, "op_Implicit", [t_cryptic])
    m_al_ashero = add_em(b, t_al, "AsHero", [])
    m_hw_s3rdy = add_em(b, t_hw, "get_SkillSlot3Ready", [])
    m_hw_s3cd = add_em(b, t_hw, "get_SkillSlot3CD", [])
    m_hw_s5cd = add_em(b, t_hw, "get_SkillSlot5CD", [])
    m_skill_icon = add_em(b, t_skill, "get_IconName", [])
    m_tc_icon = add_em(b, t_textcache, "GetIconPath", [t_str])
    m_mcam_has = add_em(b, t_mcam, "HasInstance", [])
    m_mcam_get = add_em(b, t_mcam, "GetInstance", [])
    m_cam_hchg = add_em(b, t_camsys, "OnCameraHeightChanged", [])
    m_b64 = add_em(b, t_convert, "FromBase64String", [t_str])
    m_loadimg = add_em(b, t_imgconv, "LoadImage", [t_tex2d, t_byte_arr])
    m_eq_amt = add_em(b, t_eqlink, "GetEquipAmount", [t_uint16])
    m_eq_info = add_em(b, t_eqlink, "GetEquipInfo", [t_int])
    m_vlc_lvl = add_em(b, t_vlc, "get_actorSoulLevel", [])
    m_sk_req = add_em(b, t_skcomp, "RequestUseSkillSlot", [t_skslottype])
    m_sbsys_has = add_em(b, t_sbsys, "HasInstance", [])
    m_sbsys_get = add_em(b, t_sbsys, "GetInstance", [])
    m_sbl_has = add_em(b, t_sblogic, "HasInstance", [])
    m_sbl_get = add_em(b, t_sblogic, "GetInstance", [])
    m_hub_show = add_em(b, t_hub, "get_IsFormShow", [])
    m_bsys_eq = add_em(b, t_bsys, "get_TheBattleEquipSystem", [])
    m_beq_host = add_em(b, t_beqsys, "get_HostEquipComp", [])
    m_beq_sell = add_em(b, t_beqsys, "SendSellEquipFrameCommand", [t_int])
    m_beq_buy = add_em(b, t_beqsys, "SendBuyEquipFrameCommand", [t_uint16, t_bool])
    m_beq_info = add_em(b, t_beqsys, "GetEquipInfo", [t_uint16])

    # --- instance fields ---
    f_bl_fighting = len(b.fields); b.fields.append(ic.FieldDef(False, t_blogic, "isFighting"))
    f_v2x = len(b.fields); b.fields.append(ic.FieldDef(False, t_vec2, "x"))
    f_v2y = len(b.fields); b.fields.append(ic.FieldDef(False, t_vec2, "y"))
    f_v3x = len(b.fields); b.fields.append(ic.FieldDef(False, t_vec3, "x"))
    f_v3y = len(b.fields); b.fields.append(ic.FieldDef(False, t_vec3, "y"))
    f_v3z = len(b.fields); b.fields.append(ic.FieldDef(False, t_vec3, "z"))
    f_vi3x = len(b.fields); b.fields.append(ic.FieldDef(False, t_vint3, "x"))
    f_vi3y = len(b.fields); b.fields.append(ic.FieldDef(False, t_vint3, "y"))
    f_vi3z = len(b.fields); b.fields.append(ic.FieldDef(False, t_vint3, "z"))
    f_vc = len(b.fields); b.fields.append(ic.FieldDef(False, t_al, "ValueComponent"))
    f_mytr = len(b.fields); b.fields.append(ic.FieldDef(False, t_al, "myTransform"))
    f_skctrl = len(b.fields); b.fields.append(ic.FieldDef(False, t_al, "SkillControl"))
    f_eqcomp = len(b.fields); b.fields.append(ic.FieldDef(False, t_al, "EquipLinkerComp"))
    f_skarr = len(b.fields); b.fields.append(ic.FieldDef(False, t_skcomp, "SkillSlotArray"))
    f_sk_curslot = len(b.fields); b.fields.append(ic.FieldDef(False, t_skcomp, "curSkilSlot"))
    f_slot_type = len(b.fields); b.fields.append(ic.FieldDef(False, t_skslot, "SlotType"))
    f_am_towers = len(b.fields); b.fields.append(ic.FieldDef(False, t_am, "TowerActors"))
    f_steq_id = len(b.fields); b.fields.append(ic.FieldDef(False, t_steq, "m_equipID"))
    f_ceq_icon = len(b.fields); b.fields.append(ic.FieldDef(False, t_ceqinfo, "m_equipIconPath"))
    f_rx = len(b.fields); b.fields.append(ic.FieldDef(False, t_rect, "m_XMin"))
    f_ry = len(b.fields); b.fields.append(ic.FieldDef(False, t_rect, "m_YMin"))
    f_rw = len(b.fields); b.fields.append(ic.FieldDef(False, t_rect, "m_Width"))
    f_rh = len(b.fields); b.fields.append(ic.FieldDef(False, t_rect, "m_Height"))
    f_slot_initcfg = len(b.fields); b.fields.append(ic.FieldDef(False, t_skslot, "InitSkillCfg"))
    f_rcfg_icon = len(b.fields); b.fields.append(ic.FieldDef(False, t_rescfg, "szIconPath"))
    f_cui_addeddir = len(b.fields); b.fields.append(ic.FieldDef(False, t_cui, "s_Sprite_Dynamic_AddedSkill_Dir"))
    f_hw_sk1 = len(b.fields); b.fields.append(ic.FieldDef(False, t_hw, "heroWrapSkillData_1"))
    f_hw_sk2 = len(b.fields); b.fields.append(ic.FieldDef(False, t_hw, "heroWrapSkillData_2"))
    f_hw_sk3 = len(b.fields); b.fields.append(ic.FieldDef(False, t_hw, "heroWrapSkillData_3"))
    f_hw_sk4 = len(b.fields); b.fields.append(ic.FieldDef(False, t_hw, "heroWrapSkillData_4"))
    f_hw_sk5 = len(b.fields); b.fields.append(ic.FieldDef(False, t_hw, "heroWrapSkillData_5"))
    f_hwsk_cd = len(b.fields); b.fields.append(ic.FieldDef(False, t_hwsk, "Skill1SlotCD"))

    # Hero icon cache: 16 slots (power-of-2)
    IC_SLOTS = 16
    ic_slots = []
    for i in range(IC_SLOTS):
        fci = len(b.fields); b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_c{i}", t_int, -1))
        fti = len(b.fields); b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_t{i}", t_tex, -1))
        fuvi = len(b.fields); b.fields.append(ic.FieldDef(True, t_cui, f"koi_ic_uv{i}", t_rect, -1))
        ic_slots.append((fci, fti, fuvi))

    def add_static(name: str, ftype: int) -> int:
        fid = len(b.fields)
        b.fields.append(ic.FieldDef(True, t_log, name, ftype, -1))
        return fid

    f_ic_rr = add_static("koi_s_ic_rr", t_int)
    f_sk_rr = add_static("koi_s_sk_rr", t_int)
    f_cam_drag = add_static("koi_s_cam_drag", t_int)
    f_cam_hfr = add_static("koi_s_cam_hfr", t_int)

    # Skill icon cache: 32 slots (power-of-2; 5v5 max 20 enemy skills)
    SK_SLOTS = 32
    sk_slots = []
    for i in range(SK_SLOTS):
        fsi = add_static(f"koi_sk_id{i}", t_int)
        fst = add_static(f"koi_sk_t{i}", t_tex)
        fsu = add_static(f"koi_sk_uv{i}", t_rect)
        sk_slots.append((fsi, fst, fsu))

    hp_slots = []
    hname_slots = []
    for i in range(IC_SLOTS):
        fi = add_static(f"koi_hp_i{i}", t_int)
        ft = add_static(f"koi_hp_t{i}", t_int)
        fs = add_static(f"koi_hp_s{i}", t_str)
        hp_slots.append((fi, ft, fs))
        hname_slots.append((
            add_static(f"koi_hn_c{i}", t_int),
            add_static(f"koi_hn_s{i}", t_str),
        ))

    f_cfg: dict[str, int] = {}
    for loc in ("esp", "tab", "obox", "oicon", "oname", "omon", "opos", "omenu", "omm",
                "onovis", "ohp", "odist", "oring", "owarn", "osum", "ocd",
                "ommm", "omnovis", "omdist", "omboss",
                "oline", "ojtmr", "ogult", "orecall", "oequip", "otower",
                "oesp_sc", "oesp_th", "osmite", "oqswap"):
        f_cfg[loc] = add_static(f"koi_s_cfg_{loc}", t_int)
    f_cam_zoom = add_static("koi_s_cam_zoom", t_single)
    f_has_host = add_static("koi_s_has_host", t_int)
    f_in_battle = add_static("koi_s_in_battle", t_int)
    f_fight_t0 = add_static("koi_s_fight_t0", t_single)
    f_host_actor = add_static("koi_s_host_actor", t_al)
    f_host_lvl = add_static("koi_s_host_lvl", t_int)
    f_smite_cd = add_static("koi_s_smite_cd", t_single)
    f_swap_cd = add_static("koi_s_swap_cd", t_single)
    f_smite_tex = add_static("koi_s_smite_tex", t_tex)
    f_smite_uv = add_static("koi_s_smite_uv", t_rect)
    f_smite_try = add_static("koi_s_smite_try", t_int)
    f_ghm_tex = add_static("koi_s_ghm_tex", t_tex)
    f_ghm_uv = add_static("koi_s_ghm_uv", t_rect)
    f_ghm_try = add_static("koi_s_ghm_try", t_int)
    f_hx = add_static("koi_s_hx", t_single)
    f_hy = add_static("koi_s_hy", t_single)
    f_hz = add_static("koi_s_hz", t_single)
    f_gult_until = add_static("koi_s_gult_until", t_single)
    f_gult_name = add_static("koi_s_gult_name", t_str)
    f_jtmr_cnt = add_static("koi_s_jtmr_cnt", t_int)
    prev_ult_slots = [add_static(f"koi_s_pult{i}", t_int) for i in range(6)]
    rc_slots = [(add_static(f"koi_s_rc_c{i}", t_int), add_static(f"koi_s_rc_t{i}", t_single)) for i in range(6)]
    eq_slots = [(add_static(f"koi_s_eq_c{i}", t_int), add_static(f"koi_s_eq_t{i}", t_single), add_static(f"koi_s_eq_m{i}", t_int)) for i in range(6)]
    jt_slots = [(
        add_static(f"koi_jt_cfg{i}", t_int),
        add_static(f"koi_jt_dur{i}", t_single),
        add_static(f"koi_jt_x{i}", t_single),
        add_static(f"koi_jt_z{i}", t_single),
        add_static(f"koi_jt_seen{i}", t_int),
        add_static(f"koi_jt_end{i}", t_single),
    ) for i in range(10)]
    f_created = add_static("koi_s_created", t_int)
    f_init = add_static("koi_s_init", t_int)
    f_cfgfr = add_static("koi_s_cfgfr", t_int)
    f_stinit = add_static("koi_s_stinit", t_int)
    f_st_sw = add_static("koi_s_st_sw", t_int)
    f_st_sh = add_static("koi_s_st_sh", t_int)
    f_colinit = add_static("koi_s_colinit", t_int)
    f_white = add_static("koi_s_white", t_tex)
    f_cam = add_static("koi_s_cam", t_cam)
    f_camfr = add_static("koi_s_camfr", t_int)
    f_sw = add_static("koi_s_sw", t_int)
    f_sh = add_static("koi_s_sh", t_int)
    f_mm_fr = add_static("koi_s_mm_fr", t_int)
    f_mmo = add_static("koi_s_mmo", t_mm)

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
    f_diamond_tex = add_static("koi_s_diamond", t_tex)
    f_tex_disc = add_static("koi_s_disc_tex", t_tex)
    f_tex_ring = add_static("koi_s_ring_tex", t_tex)
    f_tex_ring_thin = add_static("koi_s_ringthin_tex", t_tex)
    f_tex_halo = add_static("koi_s_halo_tex", t_tex)
    f_mmx_val = add_static("koi_s_mmx", t_int)
    f_mmy_val = add_static("koi_s_mmy", t_int)
    f_ui_s_val = add_static("koi_s_uis", t_single)
    f_hud_s_val = add_static("koi_s_huds", t_single)
    f_mmx_sw = add_static("koi_s_mmx_sw", t_int)
    f_mmx_sh = add_static("koi_s_mmx_sh", t_int)
    f_mmx_opos = add_static("koi_s_mmx_op", t_int)
    f_zoom_str = add_static("koi_s_zoom_str", t_str)
    f_prev_zoom = add_static("koi_s_prev_zoom", t_single)
    f_skin_page = add_static("koi_s_skin_page", t_int)
    f_sp_hero = add_static("koi_s_sp_hero", t_int)
    f_sel_skin = add_static("koi_s_sel_skin", t_int)
    f_sel_hero = add_static("koi_s_sel_hero", t_int)
    f_cd_strs = add_static("koi_s_cd_strs", t_str_arr)
    f_m_strs = add_static("koi_s_m_strs", t_str_arr)
    _TEX_FIELDS = (
        ("dock_b64", "koi_s_tex_dock"), ("nav_b64", "koi_s_tex_nav"),
        ("pill_on_b64", "koi_s_tex_pill"), ("fps_b64", "koi_s_tex_fps"),
        ("close_b64", "koi_s_tex_close"), ("orb_b64", "koi_s_tex_orb"),
        ("totem_b64", "koi_s_tex_totem"), ("combat_b64", "koi_s_tex_combat"),
        ("cam_b64", "koi_s_tex_cam"), ("right_b64", "koi_s_tex_right"),
        ("tile_off_b64", "koi_s_tex_tile_off"), ("tile_on_b64", "koi_s_tex_tile_on"),
        ("row_off_b64", "koi_s_tex_row_off"), ("row_on_b64", "koi_s_tex_row_on"),
        ("roww_off_b64", "koi_s_tex_roww_off"), ("roww_on_b64", "koi_s_tex_roww_on"),
        ("mini_off_b64", "koi_s_tex_mini_off"), ("mini_on_b64", "koi_s_tex_mini_on"),
        ("master_off_b64", "koi_s_tex_master_off"), ("master_on_b64", "koi_s_tex_master_on"),
        ("wide_btn_b64", "koi_s_tex_wide"), ("dash_b64", "koi_s_tex_dash"),
        ("pill_dark_b64", "koi_s_tex_pill_dark"), ("sw_off_b64", "koi_s_tex_sw_off"),
        ("sw_on_b64", "koi_s_tex_sw_on"), ("step_off_b64", "koi_s_tex_step_off"),
        ("step_on_b64", "koi_s_tex_step_on"), ("navcircle_b64", "koi_s_tex_navcirc"),
        ("campill_b64", "koi_s_tex_campill"), ("badge_b64", "koi_s_tex_badge"),
        ("icobox_b64", "koi_s_tex_icobox"), ("grad_b64", "koi_s_tex_grad"),
        ("tall_b64", "koi_s_tex_tall"),
        ("ico_box_b64", "koi_s_tex_ico_box"), ("ico_hp_b64", "koi_s_tex_ico_hp"),
        ("ico_ring_b64", "koi_s_tex_ico_ring"), ("ico_cd_b64", "koi_s_tex_ico_cd"),
        ("ico_sum_b64", "koi_s_tex_ico_sum"), ("ico_warn_b64", "koi_s_tex_ico_warn"),
        ("ico_extra_b64", "koi_s_tex_ico_extra"), ("ico_shield_b64", "koi_s_tex_ico_shield"),
        ("ico_skin_b64", "koi_s_tex_ico_skin"),
        ("ico_eye_b64", "koi_s_tex_ico_eye"), ("ico_plus_b64", "koi_s_tex_ico_plus"),
        ("ico_gear_b64", "koi_s_tex_ico_gear"),
    )
    for _dk, _dn in _TEX_FIELDS:
        globals()[_dn] = add_static(_dn, t_tex)
    f_tex_dock = globals()["koi_s_tex_dock"]
    f_tex_nav = globals()["koi_s_tex_nav"]
    f_tex_pill = globals()["koi_s_tex_pill"]
    f_tex_fps = globals()["koi_s_tex_fps"]
    f_tex_close = globals()["koi_s_tex_close"]
    f_tex_orb = globals()["koi_s_tex_orb"]
    f_tex_totem = globals()["koi_s_tex_totem"]
    f_tex_combat = globals()["koi_s_tex_combat"]
    f_tex_cam = globals()["koi_s_tex_cam"]
    f_tex_right = globals()["koi_s_tex_right"]
    f_tex_tile_off = globals()["koi_s_tex_tile_off"]
    f_tex_tile_on = globals()["koi_s_tex_tile_on"]
    f_tex_row_off = globals()["koi_s_tex_row_off"]
    f_tex_row_on = globals()["koi_s_tex_row_on"]
    f_tex_roww_off = globals()["koi_s_tex_roww_off"]
    f_tex_roww_on = globals()["koi_s_tex_roww_on"]
    f_tex_mini_off = globals()["koi_s_tex_mini_off"]
    f_tex_mini_on = globals()["koi_s_tex_mini_on"]
    f_tex_master_off = globals()["koi_s_tex_master_off"]
    f_tex_master_on = globals()["koi_s_tex_master_on"]
    f_tex_wide = globals()["koi_s_tex_wide"]
    f_tex_dash = globals()["koi_s_tex_dash"]
    f_tex_pill_dark = globals()["koi_s_tex_pill_dark"]
    f_tex_sw_off = globals()["koi_s_tex_sw_off"]
    f_tex_sw_on = globals()["koi_s_tex_sw_on"]
    f_tex_step_off = globals()["koi_s_tex_step_off"]
    f_tex_step_on = globals()["koi_s_tex_step_on"]
    f_tex_navcirc = globals()["koi_s_tex_navcirc"]
    f_tex_campill = globals()["koi_s_tex_campill"]
    f_tex_badge = globals()["koi_s_tex_badge"]
    f_tex_icobox = globals()["koi_s_tex_icobox"]
    f_tex_gradh = globals()["koi_s_tex_grad"]
    f_tex_tall = globals()["koi_s_tex_tall"]
    f_ico_box = globals()["koi_s_tex_ico_box"]
    f_ico_hp = globals()["koi_s_tex_ico_hp"]
    f_ico_ring = globals()["koi_s_tex_ico_ring"]
    f_ico_cd = globals()["koi_s_tex_ico_cd"]
    f_ico_sum = globals()["koi_s_tex_ico_sum"]
    f_ico_warn = globals()["koi_s_tex_ico_warn"]
    f_ico_extra = globals()["koi_s_tex_ico_extra"]
    f_ico_shield = globals()["koi_s_tex_ico_shield"]
    f_ico_skin = globals()["koi_s_tex_ico_skin"]
    f_ico_eye = globals()["koi_s_tex_ico_eye"]
    f_ico_plus = globals()["koi_s_tex_ico_plus"]
    f_ico_gear = globals()["koi_s_tex_ico_gear"]
    f_ui_tex_init = add_static("koi_s_uitex_init", t_int)
    f_tab_x = add_static("koi_s_tab_x", t_single)
    f_tab_w = add_static("koi_s_tab_w", t_single)
    f_tab_ready = add_static("koi_s_tab_ready", t_int)
    f_page = add_static("koi_s_page", t_int)
    f_press_t = add_static("koi_s_press_t", t_single)
    f_press_x = add_static("koi_s_press_x", t_single)
    f_press_y = add_static("koi_s_press_y", t_single)
    f_press_on = add_static("koi_s_press_on", t_int)
    f_cat_str = add_static("koi_s_cat", t_str)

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
        ("st_hdr", 15, 1, 3),
        ("st_title", 14, 1, 3),
        ("st_sec", 11, 1, 3),
        ("st_tab", 12, 1, 4),
        ("st_tabn", 12, 0, 4),
        ("st_val", 12, 1, 5),
        ("st_center", 12, 0, 4),
        ("st_right", 11, 0, 5),
        ("st_micro", 10, 1, 4),
        ("st_micro_l", 10, 0, 3),
        ("st_qtitle", 14, 1, 4),
        ("st_x", 17, 1, 4),
        ("st_hp", 9, 1, 4),
        ("st_cd", 13, 1, 4),
        ("st_cd_big", 16, 1, 4),
        ("st_brand", 15, 1, 3),
        ("st_fps", 12, 1, 4),
        ("st_tile", 13, 1, 3),
        ("st_sub", 10, 0, 3),
        ("st_tinyt", 10, 1, 4),
        ("st_secr", 11, 1, 5),
        ("st_badge", 11, 1, 4),
        ("st_master", 14, 1, 3),
        ("st_masters", 10, 0, 3),
        ("st_camstep", 11, 1, 4),
        ("st_campill", 13, 1, 4),
        ("st_captl", 10, 0, 3),
        ("st_captr", 10, 0, 5),
        ("st_btn", 14, 1, 4),
        ("st_btnl", 14, 1, 3),
        ("st_smallb", 11, 1, 3),
        ("st_colhdr", 14, 1, 3),
        ("st_tothdr", 12, 1, 3),
        ("st_hudcd", 18, 1, 4),
        ("st_skillcd", 11, 1, 4),
        ("st_worldhp", 10, 1, 4),
        ("st_tabl", 12, 1, 3),
        ("st_captc", 10, 0, 4),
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
    # 1) Tao overlay + bake diamond 1 lan + khoi tao tuy chon (LobbyLogic.LateUpdate)
    # =====================================================================
    a = Asm(b, locals_count=12, max_stack=8)
    a.emit("Ldsfld", f_created)
    a.branch("Brtrue", "end")

    # Bake 20x20 green diamond once at init (zero SetPixel in OnGUI)
    a.emit("Ldsfld", f_diamond_tex)
    a.branch("Brtrue", "dm_done")
    a.ldc_i4(20); a.ldc_i4(20); a.ldc_i4(4); a.ldc_i4(0); a.newobj(m_tex2d_ctor, 4); a.stloc(1)
    a.ldc_r4(0.0); a.ldc_r4(0.0); a.ldc_r4(0.0); a.ldc_r4(0.0); a.newobj(m_color_ctor, 4); a.stloc(2)
    a.ldc_r4(0.78); a.ldc_r4(0.96); a.ldc_r4(0.92); a.ldc_r4(1.0); a.newobj(m_color_ctor, 4); a.stloc(3)
    a.ldc_r4(0.0); a.ldc_r4(0.95); a.ldc_r4(0.25); a.ldc_r4(1.0); a.newobj(m_color_ctor, 4); a.stloc(4)
    a.ldc_i4(0); a.stloc(5)
    a.label("dm_y_loop")
    a.ldloc(5); a.ldc_i4(20); a.emit("Clt"); a.branch("Brfalse", "dm_y_done")
    a.ldloc(5); a.emit("Conv_R4"); a.ldc_r4(9.5); a.emit("Sub"); a.stloc(7)
    a.ldloc(7); a.ldc_r4(0.0); a.emit("Clt"); a.branch("Brfalse", "dm_dy_pos")
    a.ldloc(7); a.emit("Neg"); a.stloc(7)
    a.label("dm_dy_pos")
    a.ldc_i4(0); a.stloc(6)
    a.label("dm_x_loop")
    a.ldloc(6); a.ldc_i4(20); a.emit("Clt"); a.branch("Brfalse", "dm_x_done")
    a.ldloc(6); a.emit("Conv_R4"); a.ldc_r4(9.5); a.emit("Sub"); a.stloc(8)
    a.ldloc(8); a.ldc_r4(0.0); a.emit("Clt"); a.branch("Brfalse", "dm_dx_pos")
    a.ldloc(8); a.emit("Neg"); a.stloc(8)
    a.label("dm_dx_pos")
    a.ldloc(8); a.ldloc(7); a.emit("Add"); a.stloc(9)
    a.ldloc(9); a.ldc_r4(6.2); a.emit("Cgt"); a.branch("Brtrue", "dm_chk_bdr")
    a.ldloc(1); a.ldloc(6); a.ldloc(5); a.ldloc(4); a.call(m_tex2d_setpx, 4)
    a.branch("Br", "dm_px_next")
    a.label("dm_chk_bdr")
    a.ldloc(9); a.ldc_r4(8.2); a.emit("Cgt"); a.branch("Brtrue", "dm_px_clr")
    a.ldloc(1); a.ldloc(6); a.ldloc(5); a.ldloc(3); a.call(m_tex2d_setpx, 4)
    a.branch("Br", "dm_px_next")
    a.label("dm_px_clr")
    a.ldloc(1); a.ldloc(6); a.ldloc(5); a.ldloc(2); a.call(m_tex2d_setpx, 4)
    a.label("dm_px_next")
    a.ldloc(6); a.ldc_i4(1); a.emit("Add"); a.stloc(6)
    a.branch("Br", "dm_x_loop")
    a.label("dm_x_done")
    a.ldloc(5); a.ldc_i4(1); a.emit("Add"); a.stloc(5)
    a.branch("Br", "dm_y_loop")
    a.label("dm_y_done")
    a.ldloc(1); a.call(m_tex2d_apply, 1)
    a.ldloc(1); a.emit("Stsfld", f_diamond_tex)
    a.label("dm_done")

    # Bake 48x48 white disc / ring / soft halo ONCE at init (0 SetPixel in OnGUI)
    def emit_bake_shape(pfx: str, ftex: int, mode: str) -> None:
        a.emit("Ldsfld", ftex)
        a.branch("Brtrue", f"{pfx}_skip")
        a.ldc_i4(48); a.ldc_i4(48); a.ldc_i4(4); a.ldc_i4(0); a.newobj(m_tex2d_ctor, 4); a.stloc(1)
        a.ldc_r4(0.0); a.ldc_r4(0.0); a.ldc_r4(0.0); a.ldc_r4(0.0); a.newobj(m_color_ctor, 4); a.stloc(2)
        a.ldc_r4(1.0); a.ldc_r4(1.0); a.ldc_r4(1.0); a.ldc_r4(1.0); a.newobj(m_color_ctor, 4); a.stloc(10)
        a.ldc_r4(0.0); a.ldc_r4(0.0); a.ldc_r4(0.0); a.ldc_r4(0.0); a.newobj(m_color_ctor, 4); a.stloc(3)
        a.ldc_i4(0); a.stloc(4)
        a.label(f"{pfx}_y")
        a.ldloc(4); a.ldc_i4(48); a.emit("Clt"); a.branch("Brfalse", f"{pfx}_ydone")
        a.ldloc(4); a.emit("Conv_R4"); a.ldc_r4(0.5); a.emit("Add"); a.ldc_r4(48.0); a.emit("Div"); a.ldc_r4(0.5); a.emit("Sub"); a.stloc(7)
        a.ldloc(7); a.ldloc(7); a.emit("Mul"); a.stloc(7)
        a.ldc_i4(0); a.stloc(5)
        a.label(f"{pfx}_x")
        a.ldloc(5); a.ldc_i4(48); a.emit("Clt"); a.branch("Brfalse", f"{pfx}_xdone")
        a.ldloc(5); a.emit("Conv_R4"); a.ldc_r4(0.5); a.emit("Add"); a.ldc_r4(48.0); a.emit("Div"); a.ldc_r4(0.5); a.emit("Sub"); a.stloc(6)
        a.ldloc(6); a.ldloc(6); a.emit("Mul"); a.ldloc(7); a.emit("Add"); a.stloc(8)
        if mode == "disc":
            a.ldloc(8); a.ldc_r4(0.2304); a.emit("Cgt"); a.branch("Brtrue", f"{pfx}_clr")
            a.ldloc(10); a.stloc(3)
            a.branch("Br", f"{pfx}_set")
            a.label(f"{pfx}_clr")
            a.ldloc(2); a.stloc(3)
            a.branch("Br", f"{pfx}_set")
        elif mode == "ring":
            a.ldloc(8); a.ldc_r4(0.2304); a.emit("Cgt"); a.branch("Brtrue", f"{pfx}_clr")
            a.ldloc(8); a.ldc_r4(0.1156); a.emit("Clt"); a.branch("Brtrue", f"{pfx}_clr")
            a.ldloc(10); a.stloc(3)
            a.branch("Br", f"{pfx}_set")
            a.label(f"{pfx}_clr")
            a.ldloc(2); a.stloc(3)
        elif mode == "thin":
            a.ldloc(8); a.ldc_r4(0.2190); a.emit("Cgt"); a.branch("Brtrue", f"{pfx}_clr")
            a.ldloc(8); a.ldc_r4(0.1936); a.emit("Clt"); a.branch("Brtrue", f"{pfx}_clr")
            a.ldloc(10); a.stloc(3)
            a.branch("Br", f"{pfx}_set")
            a.label(f"{pfx}_clr")
            a.ldloc(2); a.stloc(3)
            a.branch("Br", f"{pfx}_set")
        else:  # halo soft radial falloff
            a.ldloc(8); a.ldc_r4(0.2304); a.emit("Cgt"); a.branch("Brtrue", f"{pfx}_clr")
            a.ldc_r4(1.0); a.ldloc(8); a.ldc_r4(0.2304); a.emit("Div"); a.emit("Sub"); a.stloc(8)
            a.ldloc(8); a.ldloc(8); a.emit("Mul"); a.ldc_r4(0.55); a.emit("Mul"); a.stloc(9)
            a.ldc_r4(1.0); a.ldc_r4(1.0); a.ldc_r4(1.0); a.ldloc(9); a.newobj(m_color_ctor, 4); a.stloc(3)
            a.branch("Br", f"{pfx}_set")
            a.label(f"{pfx}_clr")
            a.ldloc(2); a.stloc(3)
        a.label(f"{pfx}_set")
        a.ldloc(1); a.ldloc(5); a.ldloc(4); a.ldloc(3); a.call(m_tex2d_setpx, 4)
        a.ldloc(5); a.ldc_i4(1); a.emit("Add"); a.stloc(5)
        a.branch("Br", f"{pfx}_x")
        a.label(f"{pfx}_xdone")
        a.ldloc(4); a.ldc_i4(1); a.emit("Add"); a.stloc(4)
        a.branch("Br", f"{pfx}_y")
        a.label(f"{pfx}_ydone")
        a.ldloc(1); a.call(m_tex2d_apply, 1)
        a.ldloc(1); a.emit("Stsfld", ftex)
        a.label(f"{pfx}_skip")

    emit_bake_shape("bk_disc", f_tex_disc, "disc")
    emit_bake_shape("bk_ring", f_tex_ring, "ring")
    emit_bake_shape("bk_ringthin", f_tex_ring_thin, "thin")
    emit_bake_shape("bk_halo", f_tex_halo, "halo")

    a.ldstr("KoiOverlay")
    a.newobj(m_go_ctor, 1)
    a.stloc(0)
    a.ldloc(0)
    a.call(m_dontdestroy, 1)
    a.ldloc(0)
    a.call(m_addcomp, 1)
    a.emit("Pop")
    # Chi danh dau da tao sau khi overlay + LogConsole đã tồn tại (lỗi bake không khoá vĩnh viễn).
    a.ldc_i4(1)
    a.emit("Stsfld", f_created)

    # Khoi tao mac dinh koi_cfg_v8
    a.ldstr("koi_cfg_v8")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "cfg8_done")
    for k, v in (
        ("koi_esp", 1), ("koi_menu", 1), ("koi_tab", 0),
        ("koi_o_box", 1), ("koi_o_hp", 1), ("koi_o_icon", 1),
        ("koi_o_name", 1), ("koi_o_dist", 1), ("koi_o_ring", 1),
        ("koi_o_sum", 1), ("koi_o_cd", 1), ("koi_o_warn", 1),
        ("koi_o_mm", 1), ("koi_o_m_mm", 1), ("koi_o_novis", 0),
        ("koi_o_m_dist", 1), ("koi_o_m_boss", 1), ("koi_cfg_v8", 1),
    ):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.ldstr("koi_camera_zoom")
    a.ldc_r4(1.6)
    a.call(m_pp_setfloat, 2)
    a.label("cfg8_done")
    # Khoi tao mac dinh cac chuc nang moi v9 (khong ghi de tuy chon cu)
    a.ldstr("koi_cfg_v9")
    a.ldc_i4(0)
    a.call(get, 2)
    a.branch("Brtrue", "cfg9_done")
    for k, v in (
        ("koi_o_line", 1), ("koi_o_jtmr", 1), ("koi_o_gult", 1),
        ("koi_o_recall", 1), ("koi_o_equip", 1), ("koi_o_tower", 1),
        ("koi_esp_scale", 1), ("koi_esp_theme", 0), ("koi_o_smite", 0),
        ("koi_o_qswap", 1), ("koi_cfg_v9", 1),
    ):
        a.ldstr(k)
        a.ldc_i4(v)
        a.call(set_, 2)
    a.label("cfg9_done")
    a.call(save, 0)
    a.label("end")
    a.emit("Ret", 0)
    mid_create = a.add_method()
    kh.add_fix(b, f"Assets.Scripts.GameLogic.LobbyLogic, {P}", "LateUpdate", [], mid_create)

    # =====================================================================
    # 2) OnGUI
    # =====================================================================
    raw_names = [
        "evt", "etype", "mpos", "mx", "my", "esp", "tab", "obox", "oname", "omon", "opos",
        "mmx", "tex", "skin", "base", "st_lbl", "st_bold", "st_small", "st_hdr", "st_center",
        "st_right", "st_micro", "st_small_r", "st_title", "st_tab", "st_val",
        "am", "list", "enum", "actor", "vec3", "vi3", "disp", "cam", "cam_ok", "sp", "sx", "sy", "z",
        "cfg", "hp", "hpt", "vc", "draw", "count", "sw", "sh", "lblname",
        "tmp", "tmpf", "mlist", "menum", "mcnt",
        "p_sq", "p_pf", "p_spr", "p_tex", "p_rect", "p_uv", "p_tw", "p_th",
        "omenu", "oicon", "frame",
        "omm", "gx1", "gy1", "st_tabn", "st_qtitle", "st_x", "st_hp",
        "hslot", "hpi", "hpti", "sel",
        "cur_hero", "skin_page", "skin_pages", "skin_cnt",
        "skin_idx_arr", "skin_nm_arr", "p_cat", "p_pos", "p_eol", "p_line",
        "p_bar", "p_nbar", "p_col1", "p_col2", "p_str", "p_hdr",
        "onovis", "ohp", "odist", "oring", "owarn", "osum", "ocd",
        "ommm", "omnovis", "omdist", "omboss",
        "oline", "ojtmr", "ogult", "orecall", "oequip", "otower", "oesp_sc", "oesp_th",
        "osmite", "oqswap", "steq", "eqsys", "smite_dmg", "swap_slot", "swap_next",
        "hsx", "hsy", "eqc", "eqm", "rc_rem", "jt_dur", "jt_idx", "esc_f",
        "cam_zoom", "zoom_str", "dist_f", "hpos", "wx", "wy",
        "ui_s", "hud_s", "mmy", "vx", "vy", "tc", "now", "skc", "ska", "sks", "sklen",
        "mmo", "mm_fx", "mm_fy", "mm_ok",
        "sk_id", "sk_cd", "sk_cfg", "sk_obj", "sk_path", "sk_y",
        "st_cd", "st_cd_big", "h_tex", "h_uv",
        "cd_val", "cd_cnt", "cd_off",
        "st_sec", "st_micro_l", "cd_strs", "m_strs", "ui_tex", "tr",
        "ratio", "acc_glow", "sk_slot_i",
        "s3_rdy", "s3_cd", "hudn", "hudx", "sk_cx", "sk_cy", "act",
        "sum_tex", "sum_uv", "sum_cd", "hw", "sum_idx",
        "anim_f", "press_a", "pp_t", "xx", "tabn", "p_r",
    ]
    names: list[str] = []
    for _n in raw_names:
        if _n not in names:
            names.append(_n)
    for _nm, _sz, _fst, _al in STYLE_SPECS:
        if _nm not in names:
            names.append(_nm)
    L = {n: i for i, n in enumerate(names)}
    g = Asm(b, locals_count=len(names) + 2, max_stack=32)

    CFG_KEYS = (
        ("koi_esp", "esp"), ("koi_tab", "tab"), ("koi_o_box", "obox"),
        ("koi_o_icon", "oicon"), ("koi_o_name", "oname"), ("koi_o_mon", "omon"),
        ("koi_o_pos", "opos"), ("koi_menu", "omenu"), ("koi_o_mm", "omm"),
        ("koi_o_novis", "onovis"), ("koi_o_hp", "ohp"),
        ("koi_o_dist", "odist"), ("koi_o_ring", "oring"), ("koi_o_warn", "owarn"),
        ("koi_o_sum", "osum"), ("koi_o_cd", "ocd"),
        ("koi_o_m_mm", "ommm"), ("koi_o_m_novis", "omnovis"),
        ("koi_o_m_dist", "omdist"), ("koi_o_m_boss", "omboss"),
        ("koi_o_line", "oline"), ("koi_o_jtmr", "ojtmr"),
        ("koi_o_gult", "ogult"), ("koi_o_recall", "orecall"),
        ("koi_o_equip", "oequip"), ("koi_o_tower", "otower"),
        ("koi_esp_scale", "oesp_sc"), ("koi_esp_theme", "oesp_th"),
        ("koi_o_smite", "osmite"), ("koi_o_qswap", "oqswap"),
    )

    def getint(key: str, dflt: int) -> None:
        g.ldstr(key)
        g.ldc_i4(dflt)
        g.call(get, 2)

    # ---- event info + fast early-exit on Layout (8) & unused events ----
    g.call(m_evt_current, 0)
    g.stloc(L["evt"])
    g.ldloc(L["evt"])
    g.call(m_evt_type, 1)
    g.stloc(L["etype"])
    g.ldloc(L["etype"]); g.ldc_i4(7); g.emit("Ceq"); g.branch("Brtrue", "ongui_go")
    g.emit("Ldsfld", f_init); g.branch("Brfalse", "ongui_ret")
    g.emit("Ldsfld", f_cfg["omenu"]); g.branch("Brtrue", "ongui_ev_ok")
    g.ldloc(L["etype"]); g.branch("Brtrue", "ongui_ret")
    g.emit("Ldsfld", f_cfg["oqswap"]); g.branch("Brtrue", "ongui_go")
    g.emit("Ldsfld", f_cfg["esp"]); g.branch("Brtrue", "ongui_go")
    g.branch("Br", "ongui_ret")
    g.label("ongui_ev_ok")
    g.ldloc(L["etype"]); g.branch("Brfalse", "ongui_go")
    g.ldloc(L["etype"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brtrue", "ongui_go")
    g.ldloc(L["etype"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brfalse", "ongui_ret")
    g.label("ongui_go")

    # ---- config cache ----
    g.emit("Ldsfld", f_init)
    g.branch("Brtrue", "cfg_load")
    for key, loc in CFG_KEYS:
        getint(key, 0)
        g.emit("Stsfld", f_cfg[loc])
    g.ldstr("koi_camera_zoom"); g.ldc_r4(1.6); g.call(m_pp_getfloat, 2)
    g.emit("Stsfld", f_cam_zoom)
    g.call(m_scr_w, 0); g.emit("Stsfld", f_sw)
    g.call(m_scr_h, 0); g.emit("Stsfld", f_sh)
    g.call(m_time_frame, 0); g.emit("Stsfld", f_cfgfr)
    g.ldc_i4(1); g.emit("Stsfld", f_page)
    g.ldc_i4(1); g.emit("Stsfld", f_init)
    g.label("cfg_load")
    for key, loc in CFG_KEYS:
        g.emit("Ldsfld", f_cfg[loc])
        g.stloc(L[loc])
    g.emit("Ldsfld", f_cam_zoom); g.stloc(L["cam_zoom"])
    g.call(m_scr_w, 0); g.stloc(L["sw"])
    g.call(m_scr_h, 0); g.stloc(L["sh"])
    g.call(m_unscaled_time, 0); g.stloc(L["now"])

    def calc_mmx(pfx: str) -> None:
        g.emit("Ldsfld", f_mmx_sw); g.ldloc(L["sw"]); g.emit("Ceq"); g.branch("Brfalse", f"{pfx}_recalc")
        g.emit("Ldsfld", f_mmx_sh); g.ldloc(L["sh"]); g.emit("Ceq"); g.branch("Brfalse", f"{pfx}_recalc")
        g.emit("Ldsfld", f_mmx_opos); g.ldloc(L["opos"]); g.emit("Ceq"); g.branch("Brfalse", f"{pfx}_recalc")
        g.emit("Ldsfld", f_mmx_val); g.stloc(L["mmx"])
        g.emit("Ldsfld", f_mmy_val); g.stloc(L["mmy"])
        g.emit("Ldsfld", f_ui_s_val); g.stloc(L["ui_s"])
        g.emit("Ldsfld", f_hud_s_val); g.stloc(L["hud_s"])
        g.branch("Br", f"{pfx}_done")
        g.label(f"{pfx}_recalc")
        # hud_s = clamp(min(sw / 2050.0, sh / 960.0), 0.70, 1.24)
        g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(2050.0); g.emit("Div"); g.stloc(L["hud_s"])
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(960.0); g.emit("Div"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["hud_s"]); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_hs_min_ok")
        g.ldloc(L["tmpf"]); g.stloc(L["hud_s"])
        g.label(f"{pfx}_hs_min_ok")
        g.ldloc(L["hud_s"]); g.ldc_r4(0.70); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_hs_lo_ok")
        g.ldc_r4(0.70); g.stloc(L["hud_s"])
        g.label(f"{pfx}_hs_lo_ok")
        g.ldloc(L["hud_s"]); g.ldc_r4(1.24); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_hs_hi_ok")
        g.ldc_r4(1.24); g.stloc(L["hud_s"])
        g.label(f"{pfx}_hs_hi_ok")
        # ui_s = clamp(min(sw * 0.72 / 900, sh * 0.76 / 460), 0.70, 2.6)
        g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(0.72); g.emit("Mul"); g.ldc_r4(900.0); g.emit("Div")
        g.stloc(L["ui_s"])
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(0.76); g.emit("Mul"); g.ldc_r4(460.0); g.emit("Div")
        g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["ui_s"]); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_uis_min_ok")
        g.ldloc(L["tmpf"]); g.stloc(L["ui_s"])
        g.label(f"{pfx}_uis_min_ok")
        g.ldloc(L["ui_s"]); g.ldc_r4(0.70); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_uis_lo_ok")
        g.ldc_r4(0.70); g.stloc(L["ui_s"])
        g.label(f"{pfx}_uis_lo_ok")
        g.ldloc(L["ui_s"]); g.ldc_r4(2.6); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_uis_hi_ok")
        g.ldc_r4(2.6); g.stloc(L["ui_s"])
        g.label(f"{pfx}_uis_hi_ok")
        # mmx = clamp((sw - 900 * ui_s) * 0.5 + opos * 110 * ui_s, 0.0, max(0.0, sw - 900.0 * ui_s))
        g.ldloc(L["sw"]); g.emit("Conv_R4")
        g.ldc_r4(900.0); g.ldloc(L["ui_s"]); g.emit("Mul"); g.emit("Sub")
        g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldc_r4(0.5); g.emit("Mul")
        g.ldloc(L["opos"]); g.emit("Conv_R4"); g.ldc_r4(110.0); g.emit("Mul"); g.ldloc(L["ui_s"]); g.emit("Mul")
        g.emit("Add"); g.stloc(L["wx"])
        g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_max_ok")
        g.ldc_r4(0.0); g.stloc(L["tmpf"])
        g.label(f"{pfx}_max_ok")
        g.ldloc(L["wx"]); g.ldloc(L["tmpf"]); g.emit("Cgt"); g.branch("Brfalse", f"{pfx}_mmx_hi_ok")
        g.ldloc(L["tmpf"]); g.stloc(L["wx"])
        g.label(f"{pfx}_mmx_hi_ok")
        g.ldloc(L["wx"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_mmx_lo_ok")
        g.ldc_r4(0.0); g.stloc(L["wx"])
        g.label(f"{pfx}_mmx_lo_ok")
        g.ldloc(L["wx"]); g.emit("Conv_I4"); g.stloc(L["mmx"])
        # mmy = max(0, (sh - 460 * ui_s) * 0.44)
        g.ldloc(L["sh"]); g.emit("Conv_R4")
        g.ldc_r4(460.0); g.ldloc(L["ui_s"]); g.emit("Mul"); g.emit("Sub")
        g.ldc_r4(0.44); g.emit("Mul"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", f"{pfx}_mmy_lo_ok")
        g.ldc_r4(0.0); g.stloc(L["tmpf"])
        g.label(f"{pfx}_mmy_lo_ok")
        g.ldloc(L["tmpf"]); g.emit("Conv_I4"); g.stloc(L["mmy"])
        g.ldloc(L["mmx"]); g.emit("Stsfld", f_mmx_val)
        g.ldloc(L["mmy"]); g.emit("Stsfld", f_mmy_val)
        g.ldloc(L["ui_s"]); g.emit("Stsfld", f_ui_s_val)
        g.ldloc(L["hud_s"]); g.emit("Stsfld", f_hud_s_val)
        g.ldloc(L["sw"]); g.emit("Stsfld", f_mmx_sw)
        g.ldloc(L["sh"]); g.emit("Stsfld", f_mmx_sh)
        g.ldloc(L["opos"]); g.emit("Stsfld", f_mmx_opos)
        g.label(f"{pfx}_done")

    calc_mmx("m1")

    # ---- 3-finger double-tap toggle (1 lan/frame) ----
    g.call(m_time_frame, 0); g.stloc(L["frame"])
    g.ldloc(L["frame"]); g.emit("Ldsfld", f_touch_fr); g.emit("Ceq")
    g.branch("Brtrue", "tri_done")
    g.ldloc(L["frame"]); g.emit("Stsfld", f_touch_fr)
    g.call(m_input_tc, 0); g.stloc(L["tc"])
    g.ldloc(L["tc"]); g.ldc_i4(3); g.emit("Clt"); g.branch("Brtrue", "tri_lt3")
    g.emit("Ldsfld", f_tri_down); g.branch("Brtrue", "tri_done")
    g.ldc_i4(1); g.emit("Stsfld", f_tri_down)
    g.call(m_unscaled_time, 0); g.stloc(L["now"])
    g.emit("Ldsfld", f_tri_wait2); g.branch("Brfalse", "tri_first")
    g.ldloc(L["now"]); g.emit("Ldsfld", f_tri_t1); g.emit("Sub")
    g.ldc_r4(0.65); g.emit("Cgt"); g.branch("Brtrue", "tri_first")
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

    # ---- auto-detect cur_hero + parse catalog khi o Tab 1 (doc lap voi ESP) ----
    g.emit("Ldsfld", f_cur_hero); g.stloc(L["cur_hero"])
    g.ldloc(L["cur_hero"]); g.branch("Brtrue", "curh_have")
    g.ldstr("koi_cur_hero"); g.ldc_i4(150); g.call(get, 2); g.stloc(L["cur_hero"])
    g.ldloc(L["cur_hero"]); g.ldc_i4(0); g.branch("Bgt", "curh_set")
    g.ldc_i4(150); g.stloc(L["cur_hero"])
    g.label("curh_set")
    g.ldloc(L["cur_hero"]); g.emit("Stsfld", f_cur_hero)
    g.label("curh_have")

    g.ldloc(L["omenu"]); g.branch("Brfalse", "skin_prep_done")
    g.ldloc(L["tab"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "skin_prep_done")

    # Quet GetAllHeros moi 60 frame de cap nhat cur_hero (chay ke ca khi esp == 0 && omon == 0 && ommm == 0)
    g.emit("Ldsfld", f_hero_scan_fr); g.branch("Brfalse", "hscan_go")
    g.ldloc(L["frame"]); g.emit("Ldsfld", f_hero_scan_fr); g.emit("Sub")
    g.ldc_i4(60); g.emit("Clt_Un"); g.branch("Brtrue", "hscan_done")
    g.label("hscan_go")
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

    # Parse packed catalog 134 hero khi cur_hero doi hoac chua parse
    g.emit("Ldsfld", f_parsed_hero); g.ldloc(L["cur_hero"]); g.emit("Ceq")
    g.branch("Brtrue", "cat_parsed_ok")
    g.emit("Ldsfld", f_skin_idxs); g.branch("Brtrue", "cat_arr_ok")
    g.ldc_i4(48); g.emit("Newarr", t_int); g.emit("Stsfld", f_skin_idxs)
    g.ldc_i4(48); g.emit("Newarr", t_str); g.emit("Stsfld", f_skin_names)
    g.label("cat_arr_ok")
    g.emit("Ldsfld", f_skin_idxs); g.stloc(L["skin_idx_arr"])
    g.emit("Ldsfld", f_skin_names); g.stloc(L["skin_nm_arr"])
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
    g.ldloc(L["skin_idx_arr"]); g.ldloc(L["skin_cnt"])
    g.ldloc(L["p_line"]); g.ldloc(L["p_bar"]); g.ldloc(L["p_col1"]); g.ldloc(L["p_bar"]); g.emit("Sub")
    g.call(m_str_sub2, 3); g.call(m_int_parse, 1)
    g.emit("Stelem_I4")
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

    # Cache koi_sp_<hero> & koi_skin_<hero> in statics (avoid PlayerPrefs.GetInt every OnGUI event)
    g.emit("Ldsfld", f_sp_hero); g.ldloc(L["cur_hero"]); g.emit("Ceq")
    g.branch("Brtrue", "sp_cached")
    g.ldstr("koi_sp_"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldc_i4(0); g.call(get, 2); g.stloc(L["skin_page"])
    g.ldloc(L["skin_page"]); g.ldc_i4(0); g.branch("Bge", "sp_ge0")
    g.ldc_i4(0); g.stloc(L["skin_page"])
    g.label("sp_ge0")
    g.ldloc(L["skin_page"]); g.ldloc(L["skin_pages"]); g.emit("Clt"); g.branch("Brtrue", "sp_store")
    g.ldloc(L["skin_pages"]); g.ldc_i4(1); g.emit("Sub"); g.stloc(L["skin_page"])
    g.label("sp_store")
    g.ldloc(L["skin_page"]); g.emit("Stsfld", f_skin_page)
    g.ldloc(L["cur_hero"]); g.emit("Stsfld", f_sp_hero)
    g.label("sp_cached")
    g.emit("Ldsfld", f_skin_page); g.stloc(L["skin_page"])

    g.emit("Ldsfld", f_sel_hero); g.ldloc(L["cur_hero"]); g.emit("Ceq")
    g.branch("Brtrue", "sel_cached")
    g.ldstr("koi_skin_"); g.ldloc(L["cur_hero"]); g.call(m_i2s, 1); g.call(m_concat, 2)
    g.ldc_i4(0); g.call(get, 2); g.emit("Stsfld", f_sel_skin)
    g.ldloc(L["cur_hero"]); g.emit("Stsfld", f_sel_hero)
    g.label("sel_cached")
    g.emit("Ldsfld", f_sel_skin); g.stloc(L["sel"])
    g.label("skin_prep_done")

    # ---- click / drag / up handling (MouseDown=0, MouseUp=1, MouseDrag=3) ----
    g.ldloc(L["omenu"])
    g.branch("Brfalse", "click_done")
    g.ldloc(L["etype"]); g.branch("Brfalse", "click_ev_ok")
    g.ldloc(L["etype"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brtrue", "click_ev_ok")
    g.ldloc(L["etype"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "click_done")
    g.emit("Ldsfld", f_cam_drag); g.branch("Brfalse", "click_done")
    g.ldc_i4(0); g.emit("Stsfld", f_cam_drag)
    g.call(save, 0)
    # Luon cap nhat camera khi nha tay (MouseUp)
    g.call(m_mcam_has, 0); g.branch("Brfalse", "up_cam_done")
    g.call(m_mcam_get, 0); g.stloc(L["sk_obj"])
    g.ldloc(L["sk_obj"]); g.branch("Brfalse", "up_cam_done")
    g.ldloc(L["sk_obj"]); g.call(m_cam_hchg, 1)
    g.label("up_cam_done")
    g.ldloc(L["evt"]); g.call(m_evt_use, 1)
    g.branch("Br", "click_done")
    g.label("click_ev_ok")

    g.ldloc(L["evt"])
    g.call(m_evt_mousepos, 1)
    g.stloc(L["mpos"])
    g.ldloc(L["mpos"]); g.emit("Ldfld", f_v2x); g.emit("Conv_I4"); g.stloc(L["mx"])
    g.ldloc(L["mpos"]); g.emit("Ldfld", f_v2y); g.emit("Conv_I4"); g.stloc(L["my"])

    # toa do virtual (vx in [0..900], vy in [0..460])
    g.ldloc(L["mx"]); g.ldloc(L["mmx"]); g.emit("Sub"); g.emit("Conv_R4")
    g.ldloc(L["ui_s"]); g.emit("Div"); g.emit("Conv_I4"); g.stloc(L["vx"])
    g.ldloc(L["my"]); g.ldloc(L["mmy"]); g.emit("Sub"); g.emit("Conv_R4")
    g.ldloc(L["ui_s"]); g.emit("Div"); g.emit("Conv_I4"); g.stloc(L["vy"])

    def in_rect(x0: int, y0: int, x1: int, y1: int, skip_lbl: str) -> None:
        g.ldloc(L["vx"]); g.ldc_i4(x0); g.emit("Clt"); g.branch("Brtrue", skip_lbl)
        g.ldloc(L["vx"]); g.ldc_i4(x1); g.emit("Cgt"); g.branch("Brtrue", skip_lbl)
        g.ldloc(L["vy"]); g.ldc_i4(y0); g.emit("Clt"); g.branch("Brtrue", skip_lbl)
        g.ldloc(L["vy"]); g.ldc_i4(y1); g.emit("Cgt"); g.branch("Brtrue", skip_lbl)

    _tg_uid = [0]

    def toggle(key: str, loc_name: str) -> None:
        uid = _tg_uid[0]
        _tg_uid[0] += 1
        g.ldstr(key); g.ldc_i4(0); g.call(get, 2)
        g.branch("Brfalse", f"tg_{uid}_on")
        g.ldstr(key); g.ldc_i4(0); g.call(set_, 2)
        g.ldc_i4(0); g.stloc(L[loc_name]); g.ldc_i4(0); g.emit("Stsfld", f_cfg[loc_name])
        g.branch("Br", f"tg_{uid}_done")
        g.label(f"tg_{uid}_on")
        g.ldstr(key); g.ldc_i4(1); g.call(set_, 2)
        g.ldc_i4(1); g.stloc(L[loc_name]); g.ldc_i4(1); g.emit("Stsfld", f_cfg[loc_name])
        g.label(f"tg_{uid}_done")
        g.call(save, 0)

    def rect_toggle(x0: int, y0: int, x1: int, y1: int, key: str, loc_name: str, pfx: str) -> None:
        in_rect(x0, y0, x1, y1, pfx + "_skip")
        toggle(key, loc_name)
        g.branch("Br", "rows_done")
        g.label(pfx + "_skip")

    def emit_col_toggles(col_loc: int, items: tuple[tuple[str, str], ...], pfx: str) -> None:
        for c_idx, (key, loc_name) in enumerate(items):
            g.ldloc(col_loc); g.ldc_i4(c_idx); g.emit("Ceq")
            g.branch("Brfalse", f"{pfx}_c{c_idx}_skip")
            toggle(key, loc_name)
            g.branch("Br", "rows_done")
            g.label(f"{pfx}_c{c_idx}_skip")

    def emit_grid_idx(pfx: str) -> None:
        # col = vx < 402 ? 0 : (vx < 542 ? 1 : 2); row = vy < 208 ? 0 : 1; tmp = row * 3 + col
        g.ldloc(L["vx"]); g.ldc_i4(402); g.emit("Clt"); g.branch("Brfalse", pfx + "_c1")
        g.ldc_i4(0); g.stloc(L["tmp"]); g.branch("Br", pfx + "_cok")
        g.label(pfx + "_c1")
        g.ldloc(L["vx"]); g.ldc_i4(542); g.emit("Clt"); g.branch("Brfalse", pfx + "_c2")
        g.ldc_i4(1); g.stloc(L["tmp"]); g.branch("Br", pfx + "_cok")
        g.label(pfx + "_c2")
        g.ldc_i4(2); g.stloc(L["tmp"])
        g.label(pfx + "_cok")
        g.ldloc(L["vy"]); g.ldc_i4(208); g.emit("Clt"); g.branch("Brtrue", pfx + "_rok")
        g.ldloc(L["tmp"]); g.ldc_i4(3); g.emit("Add"); g.stloc(L["tmp"])
        g.label(pfx + "_rok")

    def emit_zoom_apply(pfx: str) -> None:
        g.ldloc(L["vx"]); g.stloc(L["tmp"])
        g.ldloc(L["tmp"]); g.ldc_i4(262); g.emit("Clt"); g.branch("Brfalse", pfx + "_lo")
        g.ldc_i4(262); g.stloc(L["tmp"])
        g.label(pfx + "_lo")
        g.ldloc(L["tmp"]); g.ldc_i4(674); g.emit("Cgt"); g.branch("Brfalse", pfx + "_hi")
        g.ldc_i4(674); g.stloc(L["tmp"])
        g.label(pfx + "_hi")
        g.ldloc(L["tmp"]); g.ldc_i4(262); g.emit("Sub"); g.emit("Conv_R4")
        g.ldc_r4(412.0); g.emit("Div"); g.ldc_r4(1.0); g.emit("Add"); g.stloc(L["cam_zoom"])
        g.ldloc(L["cam_zoom"]); g.emit("Stsfld", f_cam_zoom)
        g.ldstr("koi_camera_zoom"); g.ldloc(L["cam_zoom"]); g.call(m_pp_setfloat, 2)
        g.ldloc(L["etype"]); g.branch("Brtrue", pfx + "_nosave")
        g.call(save, 0)
        g.label(pfx + "_nosave")
        g.ldloc(L["etype"]); g.branch("Brfalse", pfx + "_camcall")
        g.emit("Ldsfld", f_cam_hfr); g.branch("Brfalse", pfx + "_camcall")
        g.ldloc(L["frame"]); g.emit("Ldsfld", f_cam_hfr); g.emit("Sub")
        g.ldc_i4(4); g.emit("Clt"); g.branch("Brtrue", pfx + "_cams")
        g.label(pfx + "_camcall")
        g.ldloc(L["frame"]); g.emit("Stsfld", f_cam_hfr)
        g.call(m_mcam_has, 0); g.branch("Brfalse", pfx + "_cams")
        g.call(m_mcam_get, 0); g.stloc(L["sk_obj"])
        g.ldloc(L["sk_obj"]); g.branch("Brfalse", pfx + "_cams")
        g.ldloc(L["sk_obj"]); g.call(m_cam_hchg, 1)
        g.label(pfx + "_cams")

    def emit_cam_ping(pfx: str) -> None:
        g.call(m_mcam_has, 0); g.branch("Brfalse", pfx + "_done")
        g.call(m_mcam_get, 0); g.stloc(L["sk_obj"])
        g.ldloc(L["sk_obj"]); g.branch("Brfalse", pfx + "_done")
        g.ldloc(L["sk_obj"]); g.call(m_cam_hchg, 1)
        g.label(pfx + "_done")

    # MouseDrag (etype == 3): keo thanh camera zoom o tab 0 (vx in [258,678], vy in [372,404])
    g.ldloc(L["etype"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brfalse", "click_chk_bounds")
    g.emit("Ldsfld", f_cam_drag); g.branch("Brfalse", "click_done")
    g.ldloc(L["tab"]); g.branch("Brtrue", "click_done")
    in_rect(258, 372, 678, 404, "click_done")
    g.ldc_i4(1); g.emit("Stsfld", f_cam_drag)
    g.ldloc(L["evt"]); g.call(m_evt_use, 1)
    emit_zoom_apply("zdr")
    g.branch("Br", "rows_done")

    g.label("click_chk_bounds")
    g.ldloc(L["vx"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "click_done")
    g.ldloc(L["vx"]); g.ldc_i4(900); g.emit("Cgt"); g.branch("Brtrue", "click_done")
    g.ldloc(L["vy"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "click_done")
    g.ldloc(L["vy"]); g.ldc_i4(460); g.emit("Cgt"); g.branch("Brtrue", "click_done")

    # Touch isolation inside menu bounds
    g.ldloc(L["evt"]); g.call(m_evt_use, 1)

    # Ghi nhan diem nhan (MouseDown) cho hieu ung song sang
    g.ldloc(L["etype"]); g.branch("Brtrue", "press_rec_done")
    g.ldloc(L["vx"]); g.emit("Conv_R4"); g.emit("Stsfld", f_press_x)
    g.ldloc(L["vy"]); g.emit("Conv_R4"); g.emit("Stsfld", f_press_y)
    g.call(m_unscaled_time, 0); g.emit("Stsfld", f_press_t)
    g.ldc_i4(1); g.emit("Stsfld", f_press_on)
    g.label("press_rec_done")

    # Nut dong tron (x): vx in [856, 894], vy in [10, 48]
    in_rect(856, 10, 894, 48, "close_orb_skip")
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.call(save, 0)
    g.branch("Br", "click_done")
    g.label("close_orb_skip")

    # Dock nav tabs: vy in [8, 50], vx in [206, 692]
    in_rect(206, 8, 692, 50, "tabs_done")
    g.ldloc(L["vx"]); g.ldc_i4(296); g.emit("Clt"); g.branch("Brfalse", "nt_1")
    g.ldc_i4(0); g.stloc(L["tabn"]); g.branch("Br", "nt_ok")
    g.label("nt_1")
    g.ldloc(L["vx"]); g.ldc_i4(398); g.emit("Clt"); g.branch("Brfalse", "nt_2")
    g.ldc_i4(1); g.stloc(L["tabn"]); g.branch("Br", "nt_ok")
    g.label("nt_2")
    g.ldloc(L["vx"]); g.ldc_i4(498); g.emit("Clt"); g.branch("Brfalse", "nt_3")
    g.ldc_i4(2); g.stloc(L["tabn"]); g.branch("Br", "nt_ok")
    g.label("nt_3")
    g.ldloc(L["vx"]); g.ldc_i4(598); g.emit("Clt"); g.branch("Brfalse", "nt_4")
    g.ldc_i4(3); g.stloc(L["tabn"]); g.branch("Br", "nt_ok")
    g.label("nt_4")
    g.ldc_i4(4); g.stloc(L["tabn"])
    g.label("nt_ok")
    g.ldloc(L["tabn"]); g.ldloc(L["tab"]); g.emit("Ceq"); g.branch("Brtrue", "rows_done")
    g.ldstr("koi_tab"); g.ldloc(L["tabn"]); g.call(set_, 2); g.call(save, 0)
    g.ldloc(L["tabn"]); g.stloc(L["tab"])
    g.ldloc(L["tabn"]); g.emit("Stsfld", f_cfg["tab"])
    g.branch("Br", "rows_done")
    g.label("tabs_done")

    # ================= Tab 0 (Chinh) =================
    g.ldloc(L["tab"]); g.branch("Brtrue", "c_not_tab0")

    # Totem master button: vx [14, 222], vy [331, 387]
    rect_toggle(14, 331, 222, 387, "koi_esp", "esp", "t0_master")
    # Mini Minimap: vx [14, 114], vy [396, 442]
    rect_toggle(14, 396, 114, 442, "koi_o_mm", "omm", "t0_mini1")
    # Mini Icon Tron: vx [122, 222], vy [396, 442]
    rect_toggle(122, 396, 222, 442, "koi_o_icon", "oicon", "t0_mini2")

    # Pagination: left circle [542,575]x[74,104], right circle [643,676]x[74,104]
    in_rect(542, 74, 575, 104, "pg_l_skip")
    g.emit("Ldsfld", f_page); g.ldc_i4(1); g.emit("Cgt"); g.branch("Brfalse", "rows_done")
    g.ldc_i4(1); g.emit("Stsfld", f_page)
    g.branch("Br", "rows_done")
    g.label("pg_l_skip")
    in_rect(643, 74, 676, 104, "pg_r_skip")
    g.ldc_i4(2); g.emit("Stsfld", f_page)
    g.branch("Br", "rows_done")
    g.label("pg_r_skip")

    # Combat tile grid page 1 & page 2: x [262,672], y [112,294]
    in_rect(262, 112, 672, 294, "ct_skip")
    emit_grid_idx("ctg")
    g.emit("Ldsfld", f_page); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "ct_p2_clk")
    emit_col_toggles(L["tmp"], (("koi_o_box", "obox"), ("koi_o_hp", "ohp"),
                                ("koi_o_ring", "oring"), ("koi_o_cd", "ocd"),
                                ("koi_o_sum", "osum"), ("koi_o_warn", "owarn")), "ct")
    g.branch("Br", "rows_done")
    g.label("ct_p2_clk")
    emit_col_toggles(L["tmp"], (("koi_o_tower", "otower"), ("koi_o_jtmr", "ojtmr"),
                                ("koi_o_line", "oline"), ("koi_o_recall", "orecall"),
                                ("koi_o_equip", "oequip"), ("koi_o_gult", "ogult")), "ctp2")
    g.branch("Br", "rows_done")
    g.label("ct_skip")

    # Camera step buttons: y [330,358], x starting 376, width 34, gap 5
    g.ldloc(L["vy"]); g.ldc_i4(330); g.emit("Clt"); g.branch("Brtrue", "step_skip_all")
    g.ldloc(L["vy"]); g.ldc_i4(358); g.emit("Cgt"); g.branch("Brtrue", "step_skip_all")
    for idx, zv in enumerate((1.0, 1.4, 1.6, 1.8)):
        sx = 376 + idx * 39
        in_rect(sx, 330, sx + 34, 358, f"step{idx}_skip")
        g.ldc_r4(zv); g.stloc(L["cam_zoom"])
        g.ldc_r4(zv); g.emit("Stsfld", f_cam_zoom)
        g.ldstr("koi_camera_zoom"); g.ldc_r4(zv); g.call(m_pp_setfloat, 2)
        g.call(save, 0)
        emit_cam_ping(f"step{idx}_cam")
        g.branch("Br", "rows_done")
        g.label(f"step{idx}_skip")
    g.label("step_skip_all")

    # Camera slider click: x [258,678], y [372,404]
    in_rect(258, 372, 678, 404, "sl_skip")
    g.ldc_i4(1); g.emit("Stsfld", f_cam_drag)
    emit_zoom_apply("zcl")
    g.branch("Br", "rows_done")
    g.label("sl_skip")

    # Right "Bo sung" rows: x [714,888], rows y 110..150, 159..199, 208..248, 257..297
    rect_toggle(714, 110, 888, 150, "koi_o_name", "oname", "t0r0")
    rect_toggle(714, 159, 888, 199, "koi_o_dist", "odist", "t0r1")
    rect_toggle(714, 208, 888, 248, "koi_o_novis", "onovis", "t0r2")
    rect_toggle(714, 257, 888, 297, "koi_o_line", "oline", "t0r3")
    g.branch("Br", "rows_done")
    g.label("c_not_tab0")

    # ================= Tab 1 (Trang phuc: Unlock Full Skin) =================
    g.ldloc(L["tab"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "c_not_tab1")
    in_rect(262, 239, 674, 283, "c_t1_skip")
    g.ldstr("koi_apply_hero"); g.ldloc(L["cur_hero"]); g.call(set_, 2)
    g.ldstr("koi_apply_skin"); g.ldloc(L["sel"]); g.call(set_, 2)
    g.ldstr("koi_apply"); g.ldc_i4(1); g.call(set_, 2)
    g.call(save, 0)
    g.label("c_t1_skip")
    g.branch("Br", "rows_done")
    g.label("c_not_tab1")

    # ================= Tab 2 (Quai rung) =================
    g.ldloc(L["tab"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brfalse", "c_not_tab2")
    in_rect(262, 112, 672, 294, "c_t2_skip")
    emit_grid_idx("ct2g")
    emit_col_toggles(L["tmp"], (("koi_o_mon", "omon"), ("koi_o_m_mm", "ommm"),
                                ("koi_o_m_novis", "omnovis"), ("koi_o_m_dist", "omdist"),
                                ("koi_o_m_boss", "omboss"), ("koi_o_jtmr", "ojtmr")), "ct2")
    g.branch("Br", "rows_done")
    g.label("c_t2_skip")
    g.branch("Br", "rows_done")
    g.label("c_not_tab2")

    # ================= Tab 3 (Mo rong) =================
    g.ldloc(L["tab"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brfalse", "c_not_tab3")
    in_rect(262, 110, 674, 150, "t3_r0_skip")
    g.ldloc(L["oesp_sc"]); g.ldc_i4(1); g.emit("Add"); g.ldc_i4(3); g.emit("Rem"); g.stloc(L["oesp_sc"])
    g.ldloc(L["oesp_sc"]); g.emit("Stsfld", f_cfg["oesp_sc"])
    g.ldstr("koi_esp_scale"); g.ldloc(L["oesp_sc"]); g.call(set_, 2); g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("t3_r0_skip")
    in_rect(262, 159, 674, 199, "t3_r1_skip")
    g.ldloc(L["oesp_th"]); g.ldc_i4(1); g.emit("Add"); g.ldc_i4(3); g.emit("Rem"); g.stloc(L["oesp_th"])
    g.ldloc(L["oesp_th"]); g.emit("Stsfld", f_cfg["oesp_th"])
    g.ldstr("koi_esp_theme"); g.ldloc(L["oesp_th"]); g.call(set_, 2); g.call(save, 0)
    g.branch("Br", "rows_done")
    g.label("t3_r1_skip")
    rect_toggle(262, 218, 463, 258, "koi_o_jtmr", "ojtmr", "t3_q0")
    rect_toggle(473, 218, 674, 258, "koi_o_equip", "oequip", "t3_q1")
    rect_toggle(262, 267, 463, 307, "koi_o_recall", "orecall", "t3_q2")
    rect_toggle(473, 267, 674, 307, "koi_o_gult", "ogult", "t3_q3")
    rect_toggle(262, 316, 463, 356, "koi_o_tower", "otower", "t3_q4")
    rect_toggle(473, 316, 674, 356, "koi_o_line", "oline", "t3_q5")
    rect_toggle(262, 365, 463, 405, "koi_o_smite", "osmite", "t3_q6")
    rect_toggle(473, 365, 674, 405, "koi_o_qswap", "oqswap", "t3_q7")
    g.branch("Br", "rows_done")
    g.label("c_not_tab3")

    # ================= Tab 4 (Cai dat) =================
    g.ldloc(L["tab"]); g.ldc_i4(4); g.emit("Ceq"); g.branch("Brfalse", "c_not_tab4")
    rect_toggle(262, 110, 674, 150, "koi_o_pos", "opos", "cfg_r1")
    in_rect(262, 159, 674, 199, "cfg_r2_skip")
    g.ldstr("koi_menu"); g.ldc_i4(0); g.call(set_, 2)
    g.ldc_i4(0); g.stloc(L["omenu"])
    g.ldc_i4(0); g.emit("Stsfld", f_cfg["omenu"])
    g.call(save, 0)
    g.branch("Br", "click_done")
    g.label("cfg_r2_skip")
    g.label("c_not_tab4")

    g.label("rows_done")
    g.label("click_done")

    # ---- Floating nut Ban Doi Do tron (MouseDown khi oqswap == 1: x in [sw-64, sw-10], y in [sh*0.42+2, sh*0.42+50]) ----
    g.emit("Ldsfld", f_in_battle); g.branch("Brfalse", "qswap_clk_done")
    g.ldloc(L["oqswap"]); g.branch("Brfalse", "qswap_clk_done")
    g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "qswap_clk_done")
    g.ldloc(L["etype"]); g.branch("Brtrue", "qswap_clk_done")
    g.ldloc(L["evt"]); g.call(m_evt_mousepos, 1); g.stloc(L["mpos"])
    g.ldloc(L["mpos"]); g.emit("Ldfld", f_v2x); g.stloc(L["wx"])
    g.ldloc(L["mpos"]); g.emit("Ldfld", f_v2y); g.stloc(L["wy"])
    g.ldloc(L["wx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(64.0); g.emit("Sub"); g.emit("Clt"); g.branch("Brtrue", "qswap_clk_done")
    g.ldloc(L["wx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(10.0); g.emit("Sub"); g.emit("Cgt"); g.branch("Brtrue", "qswap_clk_done")
    g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(0.42); g.emit("Mul"); g.ldc_r4(2.0); g.emit("Add"); g.stloc(L["tmpf"])
    g.ldloc(L["wy"]); g.ldloc(L["tmpf"]); g.emit("Clt"); g.branch("Brtrue", "qswap_clk_done")
    g.ldloc(L["wy"]); g.ldloc(L["tmpf"]); g.ldc_r4(48.0); g.emit("Add"); g.emit("Cgt"); g.branch("Brtrue", "qswap_clk_done")
    g.ldloc(L["evt"]); g.call(m_evt_use, 1)
    g.ldloc(L["now"]); g.emit("Ldsfld", f_swap_cd); g.emit("Clt"); g.branch("Brtrue", "qswap_clk_done")
    g.ldloc(L["now"]); g.ldc_r4(0.35); g.emit("Add"); g.emit("Stsfld", f_swap_cd)
    g.call(m_sbsys_has, 0); g.branch("Brfalse", "qswap_clk_done")
    g.call(m_sbsys_get, 0); g.stloc(L["sk_obj"])
    g.ldloc(L["sk_obj"]); g.branch("Brfalse", "qswap_clk_done")
    g.ldloc(L["sk_obj"]); g.call(m_bsys_eq, 1); g.stloc(L["eqsys"])
    g.ldloc(L["eqsys"]); g.branch("Brfalse", "qswap_clk_done")
    g.ldloc(L["eqsys"]); g.call(m_beq_host, 1); g.stloc(L["eqc"])
    g.ldloc(L["eqc"]); g.branch("Brfalse", "qswap_clk_done")
    g.ldc_i4(-1); g.stloc(L["swap_slot"])
    g.ldc_i4(1337); g.stloc(L["swap_next"])
    g.ldc_i4(0); g.stloc(L["tmp"])
    g.label("qsw_loop")
    g.ldloc(L["tmp"]); g.ldc_i4(6); g.emit("Clt"); g.branch("Brfalse", "qsw_exec")
    g.ldloc(L["eqc"]); g.ldloc(L["tmp"]); g.call(m_eq_info, 2); g.stloc(L["steq"])
    g.ldloc(L["steq"]); g.emit("Ldfld", f_steq_id); g.stloc(L["sk_id"])
    for cur_eids, nxt_eid, lbl_p in (
        ((1337, 13370), 1242, "ghm"),
        ((1242, 12420, 1422), 1127, "bs"),
        ((1127, 11270, 11271), 1338, "ldm"),
        ((1338,), 1337, "tnt"),
    ):
        for ceid in cur_eids:
            g.ldloc(L["sk_id"]); g.ldc_i4(ceid); g.emit("Ceq"); g.branch("Brfalse", f"qsw_{lbl_p}_{ceid}")
            g.ldloc(L["tmp"]); g.stloc(L["swap_slot"])
            g.ldc_i4(nxt_eid); g.stloc(L["swap_next"])
            g.branch("Br", "qsw_exec")
            g.label(f"qsw_{lbl_p}_{ceid}")
    g.ldloc(L["tmp"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["tmp"])
    g.branch("Br", "qsw_loop")
    g.label("qsw_exec")
    g.ldloc(L["swap_slot"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "qsw_buy_only")
    g.ldloc(L["eqsys"]); g.ldloc(L["swap_slot"]); g.call(m_beq_sell, 2)
    g.label("qsw_buy_only")
    g.ldloc(L["eqsys"]); g.ldloc(L["swap_next"]); g.ldc_i4(1); g.call(m_beq_buy, 3)
    g.label("qswap_clk_done")

    # ---- Floating nut Trung Tri tron (MouseDown: x in [sw-64, sw-10], y in [sh*0.42-54, sh*0.42-6]) ----
    g.emit("Ldsfld", f_in_battle); g.branch("Brfalse", "smite_clk_done")
    g.ldloc(L["etype"]); g.branch("Brtrue", "smite_clk_done")
    g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "smite_clk_done")
    g.ldloc(L["esp"]); g.branch("Brtrue", "sm_clk_chk")
    g.ldloc(L["osmite"]); g.branch("Brfalse", "smite_clk_done")
    g.label("sm_clk_chk")
    g.call(m_sbsys_has, 0); g.branch("Brfalse", "smite_clk_done")
    g.ldloc(L["evt"]); g.call(m_evt_mousepos, 1); g.stloc(L["mpos"])
    g.ldloc(L["mpos"]); g.emit("Ldfld", f_v2x); g.stloc(L["wx"])
    g.ldloc(L["mpos"]); g.emit("Ldfld", f_v2y); g.stloc(L["wy"])
    g.ldloc(L["wx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(64.0); g.emit("Sub"); g.emit("Clt"); g.branch("Brtrue", "smite_clk_done")
    g.ldloc(L["wx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(10.0); g.emit("Sub"); g.emit("Cgt"); g.branch("Brtrue", "smite_clk_done")
    g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldc_r4(0.42); g.emit("Mul"); g.ldc_r4(54.0); g.emit("Sub"); g.stloc(L["tmpf"])
    g.ldloc(L["wy"]); g.ldloc(L["tmpf"]); g.emit("Clt"); g.branch("Brtrue", "smite_clk_done")
    g.ldloc(L["wy"]); g.ldloc(L["tmpf"]); g.ldc_r4(48.0); g.emit("Add"); g.emit("Cgt"); g.branch("Brtrue", "smite_clk_done")
    g.ldloc(L["evt"]); g.call(m_evt_use, 1)
    toggle("koi_o_smite", "osmite")
    g.label("smite_clk_done")

    # ---- chi ve o Repaint (etype == 7) ----
    g.ldloc(L["etype"])
    g.ldc_i4(7)
    g.emit("Ceq")
    g.branch("Brfalse", "ongui_ret")

    # Refresh prefs moi 120 frame (~2s)
    g.ldloc(L["frame"]); g.emit("Ldsfld", f_cfgfr); g.emit("Sub")
    g.ldc_i4(120); g.emit("Clt_Un"); g.branch("Brtrue", "cfg_upd_done")
    for key, loc in CFG_KEYS:
        getint(key, 0)
        g.stloc(L[loc])
        g.ldloc(L[loc])
        g.emit("Stsfld", f_cfg[loc])
    g.ldstr("koi_camera_zoom"); g.ldc_r4(1.6); g.call(m_pp_getfloat, 2)
    g.stloc(L["cam_zoom"]); g.ldloc(L["cam_zoom"]); g.emit("Stsfld", f_cam_zoom)
    g.ldloc(L["frame"]); g.emit("Stsfld", f_cfgfr)
    calc_mmx("m2")
    g.label("cfg_upd_done")

    # ---- white texture cache ----
    g.emit("Ldsfld", f_white); g.branch("Brtrue", "tex_ok")
    g.call(m_tex_white, 0); g.emit("Stsfld", f_white)
    g.label("tex_ok")
    g.emit("Ldsfld", f_white); g.stloc(L["tex"])

    # ---- styles: tao 1 lan va recompute khi (sw, sh) thay doi ----
    g.emit("Ldsfld", f_stinit); g.branch("Brfalse", "st_rebuild")
    g.ldloc(L["sw"]); g.emit("Ldsfld", f_st_sw); g.emit("Ceq"); g.branch("Brfalse", "st_rebuild")
    g.ldloc(L["sh"]); g.emit("Ldsfld", f_st_sh); g.emit("Ceq"); g.branch("Brtrue", "st_ok")
    g.label("st_rebuild")
    g.call(m_gui_skin, 0); g.stloc(L["skin"])
    g.ldloc(L["skin"]); g.call(m_skin_label, 1); g.stloc(L["base"])
    for nm, size, fstyle, align in STYLE_SPECS:
        g.ldloc(L["base"]); g.newobj(m_style_ctor, 1); g.stloc(L[nm])
        g.ldloc(L[nm])
        if nm in ("st_hp", "st_cd", "st_cd_big", "st_skillcd", "st_worldhp"):
            g.ldc_i4(size)
        elif nm == "st_hudcd":
            g.ldc_r4(float(size)); g.ldloc(L["hud_s"]); g.emit("Mul")
            g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4")
        else:
            g.ldc_r4(float(size)); g.ldloc(L["ui_s"]); g.emit("Mul")
            g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4")
        g.call(m_style_font, 2)
        if fstyle:
            g.ldloc(L[nm]); g.ldc_i4(fstyle); g.call(m_style_fstyle, 2)
        if align >= 0:
            g.ldloc(L[nm]); g.ldc_i4(align); g.call(m_style_align, 2)
        g.ldloc(L[nm]); g.ldc_i4(0); g.call(m_style_wrap, 2)
        g.ldloc(L[nm]); g.emit("Stsfld", f_st[nm])
    g.ldloc(L["sw"]); g.emit("Stsfld", f_st_sw)
    g.ldloc(L["sh"]); g.emit("Stsfld", f_st_sh)
    g.ldc_i4(1); g.emit("Stsfld", f_stinit)
    g.label("st_ok")
    for nm, _, _, _ in STYLE_SPECS:
        g.emit("Ldsfld", f_st[nm]); g.stloc(L[nm])

    # ---- static colors cache ----
    g.emit("Ldsfld", f_colinit); g.branch("Brtrue", "col_ok")
    for col in _COLORS:
        for x in col:
            g.ldc_r4(float(x))
        g.newobj(m_color_ctor, 4)
        g.emit("Stsfld", f_col[col])
    g.ldc_i4(1); g.emit("Stsfld", f_colinit)
    g.label("col_ok")

    D = Draw(g, L["tex"], m_rect_ctor, m_color_ctor, m_gui_setcolor, m_gui_drawtex,
             m_label_style, m_i2s, m_concat, color_map=f_col, m_drawtc=m_gui_drawtc)

    _dts_n = [0]

    def draw_tex_static(ftex, x, y, w, h, c=None):
        if c is not None:
            D.set_color(c)
        _dts_n[0] += 1
        skip_lbl = f"_dts_skip{_dts_n[0]}"
        g.emit("Ldsfld", ftex)
        g.branch("Brfalse", skip_lbl)
        D.val(x); D.val(y); D.val(w); D.val(h)
        g.newobj(m_rect_ctor, 4)
        g.emit("Ldsfld", ftex)
        g.call(m_gui_drawtex, 2)
        g.label(skip_lbl)

    def draw_tex_local(ftex, x, y, w, h, col_loc):
        g.ldloc(col_loc); g.call(m_gui_setcolor, 1)
        D.val(x); D.val(y); D.val(w); D.val(h)
        g.newobj(m_rect_ctor, 4)
        g.emit("Ldsfld", ftex)
        g.call(m_gui_drawtex, 2)

    # ---- ESP badge texture (loaded ONCE before ESP; 40+ menu textures lazy-loaded only when omenu == 1) ----
    _emb = get_embedded_assets()
    g.emit("Ldsfld", f_tex_badge)
    g.branch("Brtrue", "badge_tex_ok")
    g.ldc_i4(2); g.ldc_i4(2); g.ldc_i4(4); g.ldc_i4(0); g.newobj(m_tex2d_ctor, 4); g.stloc(L["ui_tex"])
    g.ldloc(L["ui_tex"])
    g.ldstr(_emb["badge_b64"]); g.call(m_b64, 1)
    g.call(m_loadimg, 2); g.emit("Pop")
    g.ldloc(L["ui_tex"]); g.emit("Stsfld", f_tex_badge)
    g.label("badge_tex_ok")

    # ---- static string tables (0 GC alloc per frame for CDs 0..199 & distances 0..119) ----
    g.emit("Ldsfld", f_cd_strs); g.branch("Brtrue", "str_tbl_ok")
    g.ldc_i4(200); g.emit("Newarr", t_str); g.stloc(L["cd_strs"])
    g.ldc_i4(0); g.stloc(L["tmp"])
    g.label("cd_tbl_loop")
    g.ldloc(L["tmp"]); g.ldc_i4(200); g.emit("Clt"); g.branch("Brfalse", "cd_tbl_done")
    g.ldloc(L["cd_strs"]); g.ldloc(L["tmp"]); g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.emit("Stelem_Ref")
    g.ldloc(L["tmp"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["tmp"])
    g.branch("Br", "cd_tbl_loop")
    g.label("cd_tbl_done")
    g.ldloc(L["cd_strs"]); g.emit("Stsfld", f_cd_strs)

    g.ldc_i4(120); g.emit("Newarr", t_str); g.stloc(L["m_strs"])
    g.ldc_i4(0); g.stloc(L["tmp"])
    g.label("m_tbl_loop")
    g.ldloc(L["tmp"]); g.ldc_i4(120); g.emit("Clt"); g.branch("Brfalse", "m_tbl_done")
    g.ldloc(L["m_strs"]); g.ldloc(L["tmp"])
    g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("m"); g.call(m_concat, 2); g.emit("Stelem_Ref")
    g.ldloc(L["tmp"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["tmp"])
    g.branch("Br", "m_tbl_loop")
    g.label("m_tbl_done")
    g.ldloc(L["m_strs"]); g.emit("Stsfld", f_m_strs)
    g.label("str_tbl_ok")
    g.emit("Ldsfld", f_cd_strs); g.stloc(L["cd_strs"])
    g.emit("Ldsfld", f_m_strs); g.stloc(L["m_strs"])

    # Catalog string cached once (used for real hero names in ESP)
    g.emit("Ldsfld", f_cat_str); g.branch("Brtrue", "catstr_ok")
    g.ldstr(_PACK_CAT); g.emit("Stsfld", f_cat_str)
    g.label("catstr_ok")
    g.emit("Ldsfld", f_cat_str); g.stloc(L["p_cat"])

    # =====================================================================
    # 4) IN-MATCH BATTLE GATE & ESP / MONSTER SCAN
    #    Chan tuyet doi trong man hinh loading (88%) va lobby:
    #    chi chay khi BattleLogic.isFighting == true && BattleFormHub.IsFormShow == true
    # =====================================================================
    g.ldc_i4(0); g.emit("Stsfld", f_boss_cnt)
    g.ldc_i4(0); g.emit("Stsfld", f_in_battle)
    g.call(m_sbl_has, 0); g.branch("Brfalse", "battle_gate_off")
    g.call(m_sbl_get, 0); g.stloc(L["sk_obj"])
    g.ldloc(L["sk_obj"]); g.branch("Brfalse", "battle_gate_off")
    g.ldloc(L["sk_obj"]); g.emit("Ldfld", f_bl_fighting); g.branch("Brfalse", "battle_gate_off")
    g.call(m_hub_show, 0); g.branch("Brfalse", "battle_gate_off")
    g.ldc_i4(1); g.emit("Stsfld", f_in_battle)
    g.emit("Ldsfld", f_fight_t0); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brtrue", "battle_gate_on")
    g.ldloc(L["now"]); g.emit("Stsfld", f_fight_t0)
    g.branch("Br", "battle_gate_on")

    g.label("battle_gate_off")
    g.ldc_i4(0); g.emit("Stsfld", f_has_host)
    g.emit("Ldnull"); g.emit("Stsfld", f_host_actor)
    g.ldc_r4(0.0); g.emit("Stsfld", f_gult_until)
    g.ldc_i4(0); g.emit("Stsfld", f_jtmr_cnt)
    g.emit("Ldsfld", f_fight_t0); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "esp_done")
    g.ldc_r4(0.0); g.emit("Stsfld", f_fight_t0)
    g.emit("Ldnull"); g.emit("Stsfld", f_ghm_tex)
    g.emit("Ldnull"); g.emit("Stsfld", f_smite_tex)
    g.ldc_i4(0); g.emit("Stsfld", f_ghm_try)
    g.ldc_i4(0); g.emit("Stsfld", f_smite_try)
    g.branch("Br", "esp_done")

    g.label("battle_gate_on")
    g.ldloc(L["esp"]); g.branch("Brtrue", "esp_need_am")
    g.ldloc(L["omon"]); g.branch("Brtrue", "esp_need_am")
    g.ldloc(L["ommm"]); g.branch("Brtrue", "esp_need_am")
    g.ldloc(L["ojtmr"]); g.branch("Brtrue", "esp_need_am")
    g.ldloc(L["otower"]); g.branch("Brtrue", "esp_need_am")
    g.ldloc(L["osmite"]); g.branch("Brtrue", "esp_need_am")
    g.ldloc(L["oqswap"]); g.branch("Brtrue", "esp_need_am")
    g.ldloc(L["omenu"]); g.branch("Brfalse", "esp_done")
    g.ldloc(L["tab"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brfalse", "esp_done")
    g.label("esp_need_am")
    # Chi tinh ESP/monster o Repaint -> khong ton CPU cho MouseDown/Drag
    g.ldloc(L["etype"]); g.ldc_i4(7); g.emit("Ceq"); g.branch("Brfalse", "esp_done")

    g.call(m_kf_am, 0); g.stloc(L["am"])
    g.ldloc(L["am"]); g.branch("Brfalse", "esp_done")

    # ---- Camera smart cache: CameraSystem.MainCamera -> fallback Camera.main (4 frames + active check) ----
    g.ldc_i4(0); g.stloc(L["cam_ok"])
    g.ldloc(L["esp"]); g.branch("Brtrue", "need_cam_yes")
    g.ldloc(L["omon"]); g.branch("Brtrue", "need_cam_yes")
    g.ldloc(L["osmite"]); g.branch("Brtrue", "need_cam_yes")
    g.ldloc(L["oqswap"]); g.branch("Brtrue", "need_cam_yes")
    g.ldloc(L["otower"]); g.branch("Brfalse", "need_cam_done")
    g.label("need_cam_yes")
    g.emit("Ldsfld", f_cam); g.stloc(L["cam"])
    g.ldloc(L["cam"]); g.branch("Brfalse", "cam_reload")
    g.ldloc(L["cam"]); g.call(m_obj_bool, 1); g.branch("Brfalse", "cam_reload")
    g.ldloc(L["cam"]); g.call(m_beh_active, 1); g.branch("Brfalse", "cam_reload")
    g.ldloc(L["frame"]); g.emit("Ldsfld", f_camfr); g.emit("Sub")
    g.ldc_i4(4); g.emit("Clt_Un"); g.branch("Brtrue", "cam_ready")
    g.label("cam_reload")
    g.emit("Ldnull"); g.stloc(L["cam"])
    g.call(m_mcam_has, 0); g.branch("Brfalse", "cam_fb_main")
    g.call(m_mcam_get, 0); g.stloc(L["sk_obj"])
    g.ldloc(L["sk_obj"]); g.branch("Brfalse", "cam_fb_main")
    g.ldloc(L["sk_obj"]); g.call(m_camsys_main, 1); g.stloc(L["cam"])
    g.ldloc(L["cam"]); g.branch("Brfalse", "cam_fb_main")
    g.ldloc(L["cam"]); g.call(m_obj_bool, 1); g.branch("Brfalse", "cam_fb_main")
    g.ldloc(L["cam"]); g.call(m_beh_active, 1); g.branch("Brtrue", "cam_store")
    g.label("cam_fb_main")
    g.call(m_cam_main, 0); g.stloc(L["cam"])
    g.ldloc(L["cam"]); g.branch("Brfalse", "need_cam_done")
    g.ldloc(L["cam"]); g.call(m_obj_bool, 1); g.branch("Brfalse", "need_cam_done")
    g.ldloc(L["cam"]); g.call(m_beh_active, 1); g.branch("Brfalse", "need_cam_done")
    g.label("cam_store")
    g.ldloc(L["cam"]); g.emit("Stsfld", f_cam)
    g.ldloc(L["frame"]); g.emit("Stsfld", f_camfr)
    g.label("cam_ready")
    g.ldc_i4(1); g.stloc(L["cam_ok"])
    g.label("need_cam_done")

    # ---- MinimapSys live check (1 static read/frame + IsShow guard; never stale across matches) ----
    g.emit("Ldnull"); g.stloc(L["mmo"])
    g.ldloc(L["omm"]); g.branch("Brtrue", "mm_need")
    g.ldloc(L["ommm"]); g.branch("Brtrue", "mm_need")
    g.ldloc(L["ojtmr"]); g.branch("Brfalse", "mm_cache_done")
    g.label("mm_need")
    g.call(m_hub_mm, 0); g.stloc(L["mmo"])
    g.ldloc(L["mmo"]); g.branch("Brfalse", "mm_cache_done")
    g.ldloc(L["mmo"]); g.call(m_mm_isshow, 1); g.branch("Brtrue", "mm_cache_done")
    g.emit("Ldnull"); g.stloc(L["mmo"])
    g.label("mm_cache_done")

    def emit_mm_coords(pfx: str) -> None:
        # Toa do that cua game: MiniMapSysUT.Set3DUIWorldPos_ByScreenPoint(world, true, out x, out y)
        # tra ve pixel man hinh goc duoi-trai -> doi sang GUI goc tren-trai y = screenH - y.
        g.ldc_i4(0); g.stloc(L["mm_ok"])
        g.ldloc(L["mmo"]); g.branch("Brfalse", f"{pfx}_mm_skip")
        g.ldloc(L["vec3"])
        g.ldc_i4(1)
        g.emit("Ldloca", L["mm_fx"])
        g.emit("Ldloca", L["mm_fy"])
        g.call(m_mm_worldpos, 4)
        g.emit("Pop")
        g.ldloc(L["mm_fx"]); g.stloc(L["gx1"])
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldloc(L["mm_fy"]); g.emit("Sub"); g.stloc(L["gy1"])
        g.ldloc(L["gx1"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", f"{pfx}_mm_skip")
        g.ldloc(L["gx1"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.emit("Cgt"); g.branch("Brtrue", f"{pfx}_mm_skip")
        g.ldloc(L["gy1"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", f"{pfx}_mm_skip")
        g.ldloc(L["gy1"]); g.ldloc(L["sh"]); g.emit("Conv_R4"); g.emit("Cgt"); g.branch("Brtrue", f"{pfx}_mm_skip")
        g.ldc_i4(1); g.stloc(L["mm_ok"])
        g.label(f"{pfx}_mm_skip")

    def emit_actor_pos(pfx: str) -> None:
        # Visible hero/monster: smooth myTransform.position; Fog of war / hidden: live lockstep get_location() VInt3 * 0.001
        g.ldloc(L["actor"]); g.call(m_al_bvis, 1); g.branch("Brfalse", f"{pfx}_use_loc")
        g.ldloc(L["actor"]); g.emit("Ldfld", f_mytr); g.stloc(L["tr"])
        g.ldloc(L["tr"]); g.branch("Brfalse", f"{pfx}_use_loc")
        g.ldloc(L["tr"]); g.call(m_obj_bool, 1); g.branch("Brfalse", f"{pfx}_use_loc")
        g.ldloc(L["tr"]); g.call(m_tr_pos, 1); g.stloc(L["vec3"])
        g.branch("Br", f"{pfx}_pos_done")
        g.label(f"{pfx}_use_loc")
        g.ldloc(L["actor"]); g.call(m_al_loc, 1); g.stloc(L["vi3"])
        g.ldloc(L["vi3"]); g.emit("Ldfld", f_vi3x)
        g.ldloc(L["vi3"]); g.emit("Ldfld", f_vi3y); g.emit("Or")
        g.ldloc(L["vi3"]); g.emit("Ldfld", f_vi3z); g.emit("Or")
        g.branch("Brfalse", f"{pfx}_pos_fb")
        g.ldloc(L["vi3"]); g.emit("Ldfld", f_vi3x); g.emit("Conv_R4"); g.ldc_r4(0.001); g.emit("Mul")
        g.ldloc(L["vi3"]); g.emit("Ldfld", f_vi3y); g.emit("Conv_R4"); g.ldc_r4(0.001); g.emit("Mul")
        g.ldloc(L["vi3"]); g.emit("Ldfld", f_vi3z); g.emit("Conv_R4"); g.ldc_r4(0.001); g.emit("Mul")
        g.newobj(m_v3_ctor, 3); g.stloc(L["vec3"])
        g.branch("Br", f"{pfx}_pos_done")
        g.label(f"{pfx}_pos_fb")
        g.ldloc(L["actor"]); g.emit("Ldfld", f_mytr); g.stloc(L["tr"])
        g.ldloc(L["tr"]); g.branch("Brfalse", f"{pfx}_pos_al")
        g.ldloc(L["tr"]); g.call(m_obj_bool, 1); g.branch("Brfalse", f"{pfx}_pos_al")
        g.ldloc(L["tr"]); g.call(m_tr_pos, 1); g.stloc(L["vec3"])
        g.branch("Br", f"{pfx}_pos_done")
        g.label(f"{pfx}_pos_al")
        g.ldloc(L["actor"]); g.call(m_al_pos, 1); g.stloc(L["vec3"])
        g.label(f"{pfx}_pos_done")

    def emit_calc_uv() -> None:
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rx); g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div")
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_ry); g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div")
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rw); g.ldloc(L["p_tw"]); g.emit("Conv_R4"); g.emit("Div")
        g.ldloc(L["p_rect"]); g.emit("Ldfld", f_rh); g.ldloc(L["p_th"]); g.emit("Conv_R4"); g.emit("Div")
        g.newobj(m_rect_ctor, 4); g.stloc(L["p_uv"])

    def emit_load_skill_icon(pfx: str, have_id: bool = False) -> None:
        # Caller has already verified sks != null and stored non-null sks.InitSkillCfg in L["sk_cfg"].
        g.emit("Ldnull"); g.stloc(L["p_tex"])
        if not have_id:
            g.ldloc(L["sks"]); g.call(m_slot_id, 1); g.stloc(L["sk_id"])
            g.ldloc(L["sk_id"]); g.ldc_i4(0); g.branch("Ble", f"{pfx}_done")
        for si, (fsi, fst, fsu) in enumerate(sk_slots):
            g.emit("Ldsfld", fsi); g.ldloc(L["sk_id"]); g.emit("Ceq")
            g.branch("Brtrue", f"{pfx}_hit{si}")
        # miss: round-robin 32 slots (& 31)
        g.label(f"{pfx}_miss")
        g.emit("Ldsfld", f_sk_rr); g.ldc_i4(SK_SLOTS - 1); g.emit("And"); g.stloc(L["sk_slot_i"])
        g.emit("Ldsfld", f_sk_rr); g.ldc_i4(1); g.emit("Add"); g.ldc_i4(SK_SLOTS - 1); g.emit("And"); g.emit("Stsfld", f_sk_rr)
        g.emit("Ldnull"); g.stloc(L["p_sq"])
        g.ldloc(L["sks"]); g.call(m_slot_realsk, 1); g.stloc(L["sk_obj"])
        g.ldloc(L["sk_obj"]); g.branch("Brfalse", f"{pfx}_try_cfg")
        g.ldloc(L["sk_obj"]); g.call(m_skill_icon, 1); g.stloc(L["p_sq"])
        g.ldloc(L["p_sq"]); g.branch("Brfalse", f"{pfx}_try_cfg")
        g.ldloc(L["p_sq"]); g.call(m_str_len, 1); g.ldc_i4(0); g.branch("Bgt", f"{pfx}_have_name")
        g.label(f"{pfx}_try_cfg")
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
        for si, (fsi, fst, fsu) in enumerate(sk_slots):
            g.ldloc(L["sk_slot_i"]); g.ldc_i4(si); g.emit("Ceq")
            g.branch("Brfalse", f"{pfx}_stn{si}")
            g.ldloc(L["sk_id"]); g.emit("Stsfld", fsi)
            g.ldloc(L["p_tex"]); g.emit("Stsfld", fst)
            g.ldloc(L["p_uv"]); g.emit("Stsfld", fsu)
            g.branch("Br", f"{pfx}_done")
            g.label(f"{pfx}_stn{si}")
        g.branch("Br", f"{pfx}_done")
        g.label(f"{pfx}_fail")
        for si, (fsi, fst, fsu) in enumerate(sk_slots):
            g.ldloc(L["sk_slot_i"]); g.ldc_i4(si); g.emit("Ceq")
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
            g.ldloc(L["p_tex"]); g.branch("Brfalse", f"{pfx}_done")
            g.ldloc(L["p_tex"]); g.call(m_obj_bool, 1); g.branch("Brfalse", f"{pfx}_miss")
            g.branch("Br", f"{pfx}_done")
        g.label(f"{pfx}_done")

    # ---- Hero ESP loop ----
    def esp_loop() -> None:
        bh, side = 132.0, 40.0
        sx = ("l", L["sx"])
        sy = ("l", L["sy"])

        g.ldloc(L["esp"]); g.branch("Brtrue", "hero_go")
        g.ldloc(L["oline"]); g.branch("Brtrue", "hero_go")
        g.ldloc(L["otower"]); g.branch("Brtrue", "hero_go")
        g.ldloc(L["osmite"]); g.branch("Brtrue", "hero_go")
        g.ldloc(L["odist"]); g.branch("Brfalse", "hero_end")
        g.label("hero_go")
        g.ldloc(L["cam_ok"]); g.branch("Brfalse", "hero_end")
        g.ldc_i4(0); g.stloc(L["cd_cnt"])
        g.ldc_i4(0); g.emit("Stsfld", f_has_host)
        g.emit("Ldnull"); g.emit("Stsfld", f_host_actor)
        g.ldc_i4(1); g.emit("Stsfld", f_host_lvl)

        g.ldloc(L["am"]); g.call(m_am_heros, 1); g.stloc(L["list"])
        g.ldloc(L["list"]); g.branch("Brfalse", "hero_end")
        g.ldloc(L["list"]); g.call(m_ienum_getenum, 1); g.stloc(L["enum"])
        g.ldloc(L["enum"]); g.branch("Brfalse", "hero_end")
        g.ldc_i4(0); g.stloc(L["count"])
        g.ldc_i4(0); g.stloc(L["draw"])
        g.ldc_i4(0); g.stloc(L["hudn"])

        g.label("hero_loop")
        g.ldloc(L["count"]); g.ldc_i4(31); g.emit("Cgt"); g.branch("Brtrue", "hero_end")
        g.ldloc(L["enum"]); g.call(m_ienum_move, 1); g.branch("Brfalse", "hero_end")
        g.ldloc(L["count"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["count"])
        g.ldloc(L["enum"]); g.call(m_ienum_cur, 1); g.stloc(L["actor"])
        g.ldloc(L["actor"]); g.branch("Brfalse", "hero_loop")
        g.ldloc(L["actor"]); g.call(handle_ext, 1); g.stloc(L["actor"])
        g.ldloc(L["actor"]); g.branch("Brfalse", "hero_loop")
        g.ldloc(L["actor"]); g.call(m_al_ishost, 1); g.branch("Brfalse", "hero_not_ally")
        g.ldloc(L["actor"]); g.call(m_al_ishostplayer, 1); g.branch("Brfalse", "hero_loop")
        # Host player position & hero config id (V2: myTransform.position fallback get_position)
        g.ldloc(L["actor"]); g.emit("Ldfld", f_mytr); g.stloc(L["tr"])
        g.ldloc(L["tr"]); g.branch("Brfalse", "hpos_fb")
        g.ldloc(L["tr"]); g.call(m_tr_pos, 1); g.branch("Br", "hpos_st")
        g.label("hpos_fb")
        g.ldloc(L["actor"]); g.call(m_al_pos, 1)
        g.label("hpos_st")
        g.stloc(L["hpos"])
        g.ldloc(L["hpos"]); g.emit("Ldfld", f_v3x); g.emit("Stsfld", f_hx)
        g.ldloc(L["hpos"]); g.emit("Ldfld", f_v3y); g.emit("Stsfld", f_hy)
        g.ldloc(L["hpos"]); g.emit("Ldfld", f_v3z); g.emit("Stsfld", f_hz)
        g.ldc_i4(1); g.emit("Stsfld", f_has_host)
        g.ldloc(L["actor"]); g.emit("Stsfld", f_host_actor)
        g.ldloc(L["actor"]); g.emit("Ldfld", f_vc); g.stloc(L["vc"])
        g.ldloc(L["vc"]); g.branch("Brfalse", "hlvl_done")
        g.ldloc(L["vc"]); g.call(m_vlc_lvl, 1); g.stloc(L["tmp"])
        g.ldloc(L["tmp"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", "hlvl_done")
        g.ldloc(L["tmp"]); g.emit("Stsfld", f_host_lvl)
        g.label("hlvl_done")
        g.ldloc(L["actor"]); g.call(m_al_cfg, 1); g.stloc(L["cfg"])
        g.ldloc(L["cfg"]); g.ldc_i4(0); g.branch("Ble", "hero_loop")
        g.ldloc(L["cfg"]); g.emit("Ldsfld", f_cur_hero); g.emit("Ceq"); g.branch("Brtrue", "hero_loop")
        g.ldloc(L["cfg"]); g.emit("Stsfld", f_cur_hero)
        g.ldstr("koi_cur_hero"); g.ldloc(L["cfg"]); g.call(set_, 2); g.call(save, 0)
        g.branch("Br", "hero_loop")

        g.label("hero_not_ally")
        g.ldloc(L["esp"]); g.branch("Brfalse", "hero_loop")
        emit_actor_pos("hero")
        g.ldloc(L["actor"]); g.call(m_al_cfg, 1); g.stloc(L["cfg"])
        g.ldloc(L["cfg"]); g.ldc_i4(0); g.branch("Ble", "hero_loop")
        g.ldc_r4(0.0); g.stloc(L["hp"])
        g.ldc_r4(0.0); g.stloc(L["hpt"])
        g.ldloc(L["actor"]); g.emit("Ldfld", f_vc); g.stloc(L["vc"])
        g.ldloc(L["vc"]); g.branch("Brfalse", "hero_hp_read_done")
        g.ldloc(L["vc"]); g.call(m_al_hp, 1); g.emit("Conv_R4"); g.stloc(L["hp"])
        g.ldloc(L["vc"]); g.call(m_al_hpt, 1); g.emit("Conv_R4"); g.stloc(L["hpt"])
        g.label("hero_hp_read_done")
        g.ldloc(L["hpt"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "hero_loop")
        g.ldloc(L["hp"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "hero_loop")

        # ratio = clamp(hp/hpt, 0, 1) (khong chan tam nhin -> luon hien ESP/CD/HUD trong suong mu)
        g.ldloc(L["hp"]); g.ldloc(L["hpt"]); g.emit("Div"); g.stloc(L["ratio"])
        g.ldloc(L["ratio"]); g.ldc_r4(1.0); g.emit("Cgt"); g.branch("Brfalse", "hero_ratio_hi")
        g.ldc_r4(1.0); g.stloc(L["ratio"])
        g.label("hero_ratio_hi")
        g.ldloc(L["ratio"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", "hero_ratio_ok")
        g.ldc_r4(0.0); g.stloc(L["ratio"])
        g.label("hero_ratio_ok")

        # ---- Icon cache 16 slots (0 ReadPixels, 0 SetPixel -> DrawTextureWithTexCoords UV) ----
        g.emit("Ldnull"); g.stloc(L["p_tex"])
        g.emit("Ldnull"); g.stloc(L["p_uv"])
        g.ldc_i4(-1); g.stloc(L["hslot"])
        g.ldloc(L["oicon"]); g.branch("Brtrue", "hero_ic_want")
        g.ldloc(L["omm"]); g.branch("Brfalse", "hero_ic_none")
        g.label("hero_ic_want")
        for si, (fci, fti, fuvi) in enumerate(ic_slots):
            g.emit("Ldsfld", fci); g.ldloc(L["cfg"]); g.emit("Ceq")
            g.branch("Brtrue", f"hero_ic_hit{si}")
        g.label("hero_ic_miss")
        g.emit("Ldsfld", f_ic_rr); g.ldc_i4(IC_SLOTS - 1); g.emit("And"); g.stloc(L["hslot"])
        g.emit("Ldsfld", f_ic_rr); g.ldc_i4(1); g.emit("Add"); g.ldc_i4(IC_SLOTS - 1); g.emit("And"); g.emit("Stsfld", f_ic_rr)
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
            g.ldloc(L["p_tex"]); g.branch("Brfalse", "hero_ic_done")
            g.ldloc(L["p_tex"]); g.call(m_obj_bool, 1); g.branch("Brfalse", "hero_ic_miss")
            g.branch("Br", "hero_ic_done")
        g.label("hero_ic_none")
        g.label("hero_ic_done")
        g.ldloc(L["p_tex"]); g.stloc(L["h_tex"])
        g.ldloc(L["p_uv"]); g.stloc(L["h_uv"])

        # ---- SkillControl.SkillSlotArray (null-guard tuyet doi, chi doc khi actor hop le) ----
        g.ldc_i4(0); g.stloc(L["sklen"])
        g.ldc_i4(0); g.stloc(L["s3_rdy"])
        g.ldc_i4(0); g.stloc(L["s3_cd"])
        g.emit("Ldnull"); g.stloc(L["ska"])
        g.emit("Ldnull"); g.stloc(L["skc"])
        g.ldloc(L["actor"]); g.emit("Ldfld", f_skctrl); g.stloc(L["skc"])
        g.ldloc(L["skc"]); g.branch("Brfalse", "sk_lookup_done")
        g.ldloc(L["skc"]); g.emit("Ldfld", f_skarr); g.stloc(L["ska"])
        g.ldloc(L["ska"]); g.branch("Brfalse", "sk_lookup_done")
        g.ldloc(L["ska"]); g.emit("Ldlen"); g.emit("Conv_I4"); g.stloc(L["sklen"])
        g.label("sk_lookup_done")

        # HeroWrapperData (synced natively every frame for enemies: S3/S5 in ArraySync & S1..S5 in StructSync)
        g.ldloc(L["actor"]); g.call(m_al_ashero, 1); g.stloc(L["hw"])

        # s3_rdy: trang thai chieu cuoi (slot 3) cho vien goc — uu tien HeroWrapperData, fallback SkillSlot
        g.ldc_i4(0); g.stloc(L["s3_rdy"])
        g.ldc_i4(0); g.stloc(L["s3_cd"])
        g.ldloc(L["hw"]); g.branch("Brfalse", "s3_rdy_slot")
        g.ldloc(L["hw"]); g.call(m_hw_s3rdy, 1); g.stloc(L["s3_rdy"])
        g.branch("Br", "s3_state_done")
        g.label("s3_rdy_slot")
        g.ldloc(L["sklen"]); g.ldc_i4(4); g.emit("Clt"); g.branch("Brtrue", "s3_state_done")
        g.ldloc(L["ska"]); g.ldc_i4(3); g.emit("Ldelem_Ref"); g.stloc(L["sks"])
        g.ldloc(L["sks"]); g.branch("Brfalse", "s3_state_done")
        g.ldloc(L["sks"]); g.call(m_slot_ready, 1); g.stloc(L["s3_rdy"])
        g.label("s3_state_done")

        # reset per-enemy skill icon / CD locals
        g.emit("Ldnull"); g.stloc(L["sum_tex"])
        g.emit("Ldnull"); g.stloc(L["sum_uv"])
        g.ldc_i4(0); g.stloc(L["sum_cd"])
        g.ldc_i4(-1); g.stloc(L["sum_idx"])

        _hw_sk_field = {1: f_hw_sk1, 2: f_hw_sk2, 3: f_hw_sk3, 4: f_hw_sk4, 5: f_hw_sk5}

        def emit_slot_cd(pfx: str, dest_loc: int, slot_idx: int | None = None) -> None:
            g.ldc_i4(0); g.stloc(dest_loc)
            g.ldc_i4(0); g.stloc(L["cd_val"])
            g.ldloc(L["sks"]); g.branch("Brfalse", pfx + "_try_hw")
            g.ldloc(L["sks"]); g.call(m_slot_cd, 1); g.call(m_cryptic_int, 1); g.stloc(L["cd_val"])
            g.ldloc(L["cd_val"]); g.ldc_i4(0); g.branch("Bgt", pfx + "_cd_pos")
            g.label(pfx + "_try_hw")
            if slot_idx is not None:
                g.ldloc(L["hw"]); g.branch("Brfalse", pfx + "_cd_done")
                if slot_idx == 5:
                    g.ldloc(L["hw"]); g.call(m_hw_s5cd, 1); g.stloc(L["cd_val"])
                    g.ldloc(L["cd_val"]); g.ldc_i4(0); g.branch("Bgt", pfx + "_cd_pos")
                elif slot_idx == 3:
                    g.ldloc(L["hw"]); g.call(m_hw_s3cd, 1); g.emit("Conv_I4"); g.stloc(L["cd_val"])
                    g.ldloc(L["cd_val"]); g.ldc_i4(0); g.branch("Bgt", pfx + "_cd_pos")
                hwf = _hw_sk_field.get(slot_idx)
                if hwf is not None:
                    g.ldloc(L["hw"]); g.emit("Ldflda", hwf); g.emit("Ldfld", f_hwsk_cd); g.stloc(L["cd_val"])
                    g.ldloc(L["cd_val"]); g.ldc_i4(0); g.branch("Bgt", pfx + "_cd_pos")
            g.branch("Br", pfx + "_cd_done")
            g.label(pfx + "_cd_pos")
            g.ldloc(L["cd_val"]); g.ldc_i4(999); g.emit("Add"); g.ldc_i4(1000); g.emit("Div"); g.stloc(dest_loc)
            g.ldloc(dest_loc); g.ldc_i4(199); g.branch("Ble", pfx + "_cd_done")
            g.ldc_i4(199); g.stloc(dest_loc)
            g.label(pfx + "_cd_done")

        # Summoner / Bo Tro dynamic fallback: slot 5 -> 4 -> 6 (handles hero/mode slot variance)
        for _si, _sidx in enumerate((5, 4, 6)):
            g.ldloc(L["sklen"]); g.ldc_i4(_sidx + 1); g.emit("Clt"); g.branch("Brtrue", f"sum_try_next{_si}")
            g.ldloc(L["ska"]); g.ldc_i4(_sidx); g.emit("Ldelem_Ref"); g.stloc(L["sks"])
            g.ldloc(L["sks"]); g.branch("Brfalse", f"sum_try_next{_si}")
            g.ldloc(L["sks"]); g.emit("Ldfld", f_slot_initcfg); g.stloc(L["sk_cfg"])
            g.ldloc(L["sk_cfg"]); g.branch("Brfalse", f"sum_try_next{_si}")
            g.ldloc(L["sks"]); g.call(m_slot_id, 1); g.stloc(L["sk_id"])
            g.ldloc(L["sk_id"]); g.ldc_i4(0); g.branch("Ble", f"sum_try_next{_si}")
            g.ldc_i4(_sidx); g.stloc(L["sum_idx"])
            g.branch("Br", "sum_found")
            g.label(f"sum_try_next{_si}")
        # Fallback: even if SkillSlot icon missing, still read HeroWrapperData slot 5 CD
        g.emit("Ldnull"); g.stloc(L["sks"])
        emit_slot_cd("sumfb", L["sum_cd"], 5)
        g.branch("Br", "sumsk_done")
        g.label("sum_found")
        emit_load_skill_icon("huds", have_id=True)
        g.ldloc(L["p_tex"]); g.stloc(L["sum_tex"])
        g.ldloc(L["p_uv"]); g.stloc(L["sum_uv"])
        g.ldloc(L["sum_idx"]); g.ldc_i4(4); g.emit("Ceq"); g.branch("Brtrue", "sum_cd_s4")
        g.ldloc(L["sum_idx"]); g.ldc_i4(6); g.emit("Ceq"); g.branch("Brtrue", "sum_cd_s6")
        emit_slot_cd("sumsk5", L["sum_cd"], 5)
        g.branch("Br", "sumsk_done")
        g.label("sum_cd_s4")
        emit_slot_cd("sumsk4", L["sum_cd"], 4)
        g.branch("Br", "sumsk_done")
        g.label("sum_cd_s6")
        emit_slot_cd("sumsk6", L["sum_cd"], 6)
        g.label("sumsk_done")

        # ---- HUD BO TRO (dich phai can doi theo hud_s tren moi co iPhone, bo tron kin goc vuong) ----
        g.ldloc(L["osum"]); g.branch("Brfalse", "hud_done")
        g.ldloc(L["hudn"]); g.ldc_i4(6); g.emit("Clt"); g.branch("Brfalse", "hud_done")
        hs_e = ("l", L["hud_s"])

        def H(v: float):
            return ("mul", float(v), hs_e)

        # hudx = sw * 0.5 + (-190.0 + hudn * 92.0) * hud_s
        g.ldloc(L["hudn"]); g.emit("Conv_R4"); g.ldc_r4(92.0); g.emit("Mul")
        g.ldc_r4(190.0); g.emit("Sub"); g.ldloc(L["hud_s"]); g.emit("Mul")
        g.ldloc(L["sw"]); g.emit("Conv_R4"); g.ldc_r4(0.5); g.emit("Mul"); g.emit("Add")
        g.stloc(L["hudx"])
        hx = ("l", L["hudx"])
        # diamond top (center cx = hx + 50 * hud_s)
        draw_tex_static(f_diamond_tex, ("add", hx, H(40.0)), H(8.0), H(20.0), H(20.0), (1.0, 1.0, 1.0, 1.0))
        # round portrait: dark circular corner mask + subtle thin rim (no thick red donut)
        draw_tex_static(f_tex_disc, ("add", hx, H(24.0)), H(22.0), H(52.0), H(52.0), (0.02, 0.03, 0.05, 0.94))
        g.ldloc(L["h_tex"]); g.branch("Brfalse", "hud_p_none")
        D.tex_coords(("add", hx, H(32.0)), H(30.0), H(36.0), H(36.0), L["h_tex"], L["h_uv"])
        g.label("hud_p_none")
        draw_tex_static(f_tex_ring, ("add", hx, H(23.0)), H(21.0), H(54.0), H(54.0), (0.02, 0.03, 0.05, 0.98))
        draw_tex_static(f_tex_ring_thin, ("add", hx, H(23.0)), H(21.0), H(54.0), H(54.0), (0.95, 0.32, 0.34, 0.72))
        # thin HP bar
        D.fill(("add", hx, H(12.0)), H(78.0), H(76.0), H(6.0), (0.02, 0.03, 0.05, 0.88))
        D.fill(("add", hx, H(14.0)), H(79.0), ("mul", ("l", L["ratio"]), H(72.0)), H(4.0), (0.25, 0.62, 1.0, 0.96))
        # Bo Tro icon: 44x44 icon masked by 66px dark ring (r_in=22.44, r_out=31.68 > half-diag 31.11) + thin gold ring
        draw_tex_static(f_tex_disc, ("add", hx, H(18.0)), H(91.0), H(64.0), H(64.0), (0.02, 0.03, 0.05, 0.96))
        g.ldloc(L["sum_tex"]); g.branch("Brfalse", "hud_sum_notex")
        D.tex_coords(("add", hx, H(28.0)), H(101.0), H(44.0), H(44.0), L["sum_tex"], L["sum_uv"])
        g.label("hud_sum_notex")
        draw_tex_static(f_tex_ring, ("add", hx, H(17.0)), H(90.0), H(66.0), H(66.0), (0.03, 0.035, 0.055, 0.99))
        draw_tex_static(f_tex_ring_thin, ("add", hx, H(17.0)), H(90.0), H(66.0), H(66.0), (0.98, 0.82, 0.48, 0.98))
        g.ldloc(L["sum_cd"]); g.ldc_i4(0); g.branch("Ble", "hud_sum_cd_done")
        draw_tex_static(f_tex_disc, ("add", hx, H(27.0)), H(100.0), H(46.0), H(46.0), (0.02, 0.03, 0.05, 0.76))
        g.ldloc(L["sum_cd"]); g.ldc_i4(200); g.emit("Clt"); g.branch("Brfalse", "hud_sum_cd_i2s")
        g.emit("Ldsfld", f_cd_strs); g.ldloc(L["sum_cd"]); g.emit("Ldelem_Ref"); g.stloc(L["lblname"])
        g.branch("Br", "hud_sum_cd_str")
        g.label("hud_sum_cd_i2s")
        g.ldloc(L["sum_cd"]); g.call(m_i2s, 1); g.stloc(L["lblname"])
        g.label("hud_sum_cd_str")
        D.label_var(("add", hx, H(27.0)), H(100.0), H(46.0), H(46.0), L["lblname"], L["st_hudcd"], (1.0, 0.94, 0.86, 1.0))
        g.label("hud_sum_cd_done")
        g.ldloc(L["hudn"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["hudn"])
        g.label("hud_done")

        # onovis: hide 3D ESP when visible, keep minimap
        g.ldloc(L["onovis"]); g.branch("Brfalse", "hero_vis_ok")
        g.ldloc(L["actor"]); g.call(m_al_bvis, 1); g.branch("Brtrue", "hero_mm_draw")
        g.label("hero_vis_ok")

        # ---- W2S + offscreen warning (owarn) ----
        g.ldloc(L["cam"]); g.ldloc(L["vec3"]); g.call(m_w2s, 2); g.stloc(L["sp"])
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
        g.ldloc(L["owarn"]); g.branch("Brfalse", "hero_mm_draw")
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
        draw_tex_static(f_tex_disc, ("sub", ("l", L["wx"]), 14.0), ("sub", ("l", L["wy"]), 14.0), 28.0, 28.0, (0.88, 0.18, 0.18, 0.92))
        draw_tex_static(f_tex_ring_thin, ("sub", ("l", L["wx"]), 15.0), ("sub", ("l", L["wy"]), 15.0), 30.0, 30.0, (1.0, 0.84, 0.40, 0.96))
        D.label(("sub", ("l", L["wx"]), 14.0), ("sub", ("l", L["wy"]), 14.0), 28.0, 28.0, "!", L["st_tab"], (1.0, 1.0, 1.0, 1.0))
        g.branch("Br", "hero_mm_draw")

        g.label("hero_onscr")

        # ---- ESP scale factor (0=0.85x, 1=1.0x, 2=1.2x) ----
        g.ldc_r4(1.0); g.stloc(L["esc_f"])
        g.ldloc(L["oesp_sc"]); g.branch("Brtrue", "esc_not0")
        g.ldc_r4(0.85); g.stloc(L["esc_f"]); g.branch("Br", "esc_ok")
        g.label("esc_not0")
        g.ldloc(L["oesp_sc"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brfalse", "esc_ok")
        g.ldc_r4(1.2); g.stloc(L["esc_f"])
        g.label("esc_ok")

        # ---- emit_hp_text() cached per hslot ----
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

        g.ldc_i4(-1); g.stloc(L["cd_off"])

        esc_e = ("l", L["esc_f"])
        bh_e = ("mul", float(bh), esc_e)
        side_e = ("mul", float(side), esc_e)
        x0 = ("sub", sx, side_e)
        y0 = ("sub", sy, bh_e)
        x1 = ("add", sx, side_e)
        y1 = sy
        pcy = ("sub", sy, ("mul", 66.0, esc_e))

        # ---- 0) Duong ke Gank (oline): noi chan ban than -> chan dich ----
        g.ldloc(L["oline"]); g.branch("Brfalse", "hero_noline")
        g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "hero_noline")
        g.ldloc(L["cam"]); g.emit("Ldsfld", f_hx); g.emit("Ldsfld", f_hy); g.emit("Ldsfld", f_hz); g.newobj(m_v3_ctor, 3)
        g.call(m_w2s, 2); g.stloc(L["sp"])
        g.ldloc(L["sp"]); g.emit("Ldfld", f_v3z); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "hero_noline")
        g.ldloc(L["sp"]); g.emit("Ldfld", f_v3x); g.stloc(L["hsx"])
        g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldloc(L["sp"]); g.emit("Ldfld", f_v3y); g.emit("Sub"); g.stloc(L["hsy"])
        g.ldloc(L["ratio"]); g.ldc_r4(0.35); g.emit("Clt"); g.branch("Brtrue", "ln_col_low")
        g.ldloc(L["actor"]); g.call(m_al_bvis, 1); g.branch("Brfalse", "ln_col_fog")
        g.ldloc(L["oesp_th"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brtrue", "ln_col_fire")
        g.ldloc(L["oesp_th"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brtrue", "ln_col_neon")
        D.set_color((0.85, 0.94, 1.0, 0.42)); g.branch("Br", "ln_col_ok")
        g.label("ln_col_fire")
        D.set_color((1.0, 0.72, 0.36, 0.50)); g.branch("Br", "ln_col_ok")
        g.label("ln_col_neon")
        D.set_color((0.80, 0.58, 1.0, 0.48)); g.branch("Br", "ln_col_ok")
        g.label("ln_col_fog")
        D.set_color((1.0, 0.80, 0.32, 0.62)); g.branch("Br", "ln_col_ok")
        g.label("ln_col_low")
        D.set_color((1.0, 0.32, 0.38, 0.72))
        g.label("ln_col_ok")
        for li in range(1, 9):
            t_k = li / 9.0
            lx_e = ("add", ("l", L["hsx"]), ("mul", ("sub", sx, ("l", L["hsx"])), t_k))
            ly_e = ("add", ("l", L["hsy"]), ("mul", ("sub", sy, ("l", L["hsy"])), t_k))
            D.fill_raw(("sub", lx_e, 1.5), ("sub", ly_e, 1.5), 3.0, 3.0)
        g.label("hero_noline")

        # ---- 1) Vong radar duoi chan (oring): halo + ellip + 2 cung quet ----
        g.ldloc(L["oring"]); g.branch("Brfalse", "hero_noring")
        g.ldloc(L["ratio"]); g.ldc_r4(0.35); g.emit("Clt"); g.branch("Brtrue", "v3_ring_low")
        draw_tex_static(f_tex_halo, ("sub", sx, 42.0), ("sub", sy, 15.0), 84.0, 30.0, (0.35, 0.82, 1.0, 0.75))
        D.set_color((0.26, 0.73, 1.0, 0.92))
        g.branch("Br", "v3_ring_col_ok")
        g.label("v3_ring_low")
        draw_tex_static(f_tex_halo, ("sub", sx, 42.0), ("sub", sy, 15.0), 84.0, 30.0, (1.0, 0.35, 0.35, 0.75))
        D.set_color((1.0, 0.45, 0.45, 0.92))
        g.label("v3_ring_col_ok")
        # 1 draw ellip ring (0 per-frame Sin/Cos dot overhead)
        draw_tex_static(f_tex_ring, ("sub", sx, 33.0), ("sub", sy, 11.0), 66.0, 22.0, None)
        g.label("hero_noring")

        # ---- 2) Icon tuong tron + halo + vong sang mong (oicon) ----
        g.ldloc(L["oicon"]); g.branch("Brfalse", "v3_icon_done")
        g.ldloc(L["h_tex"]); g.branch("Brfalse", "v3_icon_done")
        g.ldloc(L["ratio"]); g.ldc_r4(0.35); g.emit("Clt"); g.branch("Brtrue", "v3_halo_low")
        draw_tex_static(f_tex_halo, ("sub", sx, 42.0), ("sub", pcy, 42.0), 84.0, 84.0, (0.35, 0.78, 1.0, 0.8))
        g.branch("Br", "v3_halo_done")
        g.label("v3_halo_low")
        draw_tex_static(f_tex_halo, ("sub", sx, 42.0), ("sub", pcy, 42.0), 84.0, 84.0, (1.0, 0.38, 0.38, 0.8))
        g.label("v3_halo_done")
        draw_tex_static(f_tex_disc, ("sub", sx, 25.0), ("sub", pcy, 25.0), 50.0, 50.0, (0.02, 0.03, 0.05, 0.96))
        D.tex_coords(("sub", sx, 16.0), ("sub", pcy, 16.0), 32.0, 32.0, L["h_tex"], L["h_uv"])
        draw_tex_static(f_tex_ring, ("sub", sx, 24.0), ("sub", pcy, 24.0), 48.0, 48.0, (0.02, 0.03, 0.05, 0.98))
        draw_tex_static(f_tex_ring_thin, ("sub", sx, 24.0), ("sub", pcy, 24.0), 48.0, 48.0, (1.0, 1.0, 1.0, 0.35))
        g.label("v3_icon_done")

        # ---- 3) Bracket 4 goc vat doi mau (obox): low do / ult ready vang / theme ----
        g.ldloc(L["obox"]); g.branch("Brfalse", "hero_nobox")
        g.ldloc(L["ratio"]); g.ldc_r4(0.35); g.emit("Clt"); g.branch("Brtrue", "v3_acc_low")
        g.ldloc(L["s3_rdy"]); g.branch("Brtrue", "v3_acc_gold")
        g.ldloc(L["oesp_th"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brtrue", "v3_acc_fire")
        g.ldloc(L["oesp_th"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brtrue", "v3_acc_neon")
        D.set_color((0.596, 0.918, 1.0, 0.96))
        g.branch("Br", "v3_acc_done")
        g.label("v3_acc_fire")
        D.set_color((1.0, 0.62, 0.28, 0.98))
        g.branch("Br", "v3_acc_done")
        g.label("v3_acc_neon")
        D.set_color((0.78, 0.52, 1.0, 0.98))
        g.branch("Br", "v3_acc_done")
        g.label("v3_acc_low")
        D.set_color((1.0, 0.52, 0.52, 0.98))
        g.branch("Br", "v3_acc_done")
        g.label("v3_acc_gold")
        D.set_color((1.0, 0.878, 0.643, 0.98))
        g.label("v3_acc_done")
        Lg, Tk = 18.0, 2.4
        D.fill_raw(("sub", x0, 1.5), ("sub", y0, 1.5), Lg, Tk)
        D.fill_raw(("sub", x0, 1.5), ("sub", y0, 1.5), Tk, Lg)
        D.fill_raw(("sub", ("add", x1, 1.5), Lg), ("sub", y0, 1.5), Lg, Tk)
        D.fill_raw(("sub", ("add", x1, 1.5), Tk), ("sub", y0, 1.5), Tk, Lg)
        D.fill_raw(("sub", x0, 1.5), ("sub", ("add", y1, 1.5), Tk), Lg, Tk)
        D.fill_raw(("sub", x0, 1.5), ("sub", ("add", y1, 1.5), Lg), Tk, Lg)
        D.fill_raw(("sub", ("add", x1, 1.5), Lg), ("sub", ("add", y1, 1.5), Tk), Lg, Tk)
        D.fill_raw(("sub", ("add", x1, 1.5), Tk), ("sub", ("add", y1, 1.5), Lg), Tk, Lg)
        g.label("hero_nobox")

        # ---- 4) Vong HP 20 cham quanh icon + pill so mau (ohp) ----
        g.ldloc(L["ohp"]); g.branch("Brfalse", "hero_nohp")
        # track tinh 1 draw thay vi 20 cham toi (giam draw-call/frame)
        draw_tex_static(f_tex_ring, ("sub", sx, 33.0), ("sub", pcy, 33.0), 66.0, 66.0, (0.05, 0.08, 0.13, 0.9))
        # chon mau theo ti le mau
        g.ldloc(L["ratio"]); g.ldc_r4(0.5); g.emit("Cgt"); g.branch("Brtrue", "v3_hp_green")
        g.ldloc(L["ratio"]); g.ldc_r4(0.35); g.emit("Cgt"); g.branch("Brtrue", "v3_hp_yellow")
        D.set_color((0.98, 0.44, 0.52, 1.0))
        g.branch("Br", "v3_hp_col_done")
        g.label("v3_hp_green")
        D.set_color((0.29, 0.87, 0.5, 1.0))
        g.branch("Br", "v3_hp_col_done")
        g.label("v3_hp_yellow")
        D.set_color((0.98, 0.8, 0.08, 1.0))
        g.label("v3_hp_col_done")
        # 1 draw vong HP mau (thay 20 cham) — giu nguyen vong track phia tren
        draw_tex_static(f_tex_ring, ("sub", sx, 33.0), ("sub", pcy, 33.0), 66.0, 66.0, None)
        emit_hp_text()
        draw_tex_static(f_tex_badge, ("sub", sx, 30.0), ("sub", sy, 22.0), 60.0, 16.0, (0.9, 1.0, 1.0, 0.92))
        D.label_var(("sub", sx, 30.0), ("sub", sy, 22.0), 60.0, 16.0, L["lblname"], L["st_hp"], (0.95, 0.97, 1.0, 1.0))
        g.ldloc(L["ratio"]); g.ldc_r4(0.25); g.emit("Clt"); g.branch("Brfalse", "hero_no_exec")
        draw_tex_static(f_tex_badge, ("sub", sx, 22.0), ("sub", y0, 18.0), 44.0, 15.0, (0.95, 0.16, 0.24, 0.95))
        D.label(("sub", sx, 22.0), ("sub", y0, 18.0), 44.0, 15.0, "[HẠ!]", L["st_hp"], (1.0, 0.96, 0.96, 1.0))
        g.label("hero_no_exec")
        g.label("hero_nohp")

        # ---- 5) Ten bat giac trong dinh khung (oname) ----
        _hnm_uid = [0]

        def emit_hero_name_lookup() -> None:
            hx = f"hnm{_hnm_uid[0]}"
            _hnm_uid[0] += 1
            # real hero name from packed catalog: "\n<cfg>:<name>|..."
            g.ldstr("#"); g.ldloc(L["cfg"]); g.call(m_i2s, 1); g.call(m_concat, 2); g.stloc(L["lblname"])
            g.emit("Ldsfld", f_cat_str); g.branch("Brfalse", hx + "_done")
            g.ldstr("\n"); g.ldloc(L["cfg"]); g.call(m_i2s, 1); g.ldstr(":"); g.call(m_concat3, 3); g.stloc(L["p_str"])
            g.emit("Ldsfld", f_cat_str); g.ldloc(L["p_str"]); g.call(m_str_idx1, 2); g.stloc(L["p_pos"])
            g.ldloc(L["p_pos"]); g.ldc_i4(0); g.branch("Blt", hx + "_done")
            g.ldloc(L["p_pos"]); g.ldloc(L["p_str"]); g.call(m_str_len, 1); g.emit("Add"); g.stloc(L["p_pos"])
            g.emit("Ldsfld", f_cat_str); g.ldstr("|"); g.ldloc(L["p_pos"]); g.call(m_str_idx2, 3); g.stloc(L["p_eol"])
            g.ldloc(L["p_eol"]); g.ldc_i4(0); g.branch("Bge", hx + "_eol_ok")
            g.emit("Ldsfld", f_cat_str); g.call(m_str_len, 1); g.stloc(L["p_eol"])
            g.label(hx + "_eol_ok")
            g.ldloc(L["p_eol"]); g.ldloc(L["p_pos"]); g.branch("Ble", hx + "_done")
            g.emit("Ldsfld", f_cat_str); g.ldloc(L["p_pos"])
            g.ldloc(L["p_eol"]); g.ldloc(L["p_pos"]); g.emit("Sub")
            g.call(m_str_sub2, 3); g.stloc(L["lblname"])
            g.label(hx + "_done")

        g.ldloc(L["oname"]); g.branch("Brfalse", "hero_noname")
        g.ldloc(L["hslot"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "hname_fb")
        for si, (fhc, fhs) in enumerate(hname_slots):
            g.ldloc(L["hslot"]); g.ldc_i4(si); g.emit("Ceq"); g.branch("Brfalse", f"hn_n{si}")
            g.emit("Ldsfld", fhc); g.ldloc(L["cfg"]); g.emit("Ceq"); g.branch("Brfalse", f"hn_set{si}")
            g.emit("Ldsfld", fhs); g.stloc(L["lblname"]); g.branch("Br", "hname_ok")
            g.label(f"hn_set{si}")
            emit_hero_name_lookup()
            g.ldloc(L["cfg"]); g.emit("Stsfld", fhc)
            g.ldloc(L["lblname"]); g.emit("Stsfld", fhs)
            g.branch("Br", "hname_ok")
            g.label(f"hn_n{si}")
        g.label("hname_fb")
        emit_hero_name_lookup()
        g.label("hname_ok")
        draw_tex_static(f_tex_badge, ("add", x0, 4.0), ("add", y0, 4.0), 72.0, 16.0, (0.9, 1.0, 1.0, 0.92))
        D.label_var(("add", x0, 4.0), ("add", y0, 4.0), 72.0, 16.0, L["lblname"], L["st_hp"], (0.96, 0.98, 1.0, 1.0))
        g.label("hero_noname")

        # ---- 5b) Canh bao Chieu cuoi toan ban do (ogult) ----
        g.ldloc(L["ogult"]); g.branch("Brfalse", "hero_gult_done")
        g.ldloc(L["draw"]); g.ldc_i4(6); g.emit("Clt"); g.branch("Brfalse", "hero_gult_done")
        for gid in (112, 136, 149, 180, 190, 191, 196, 530, 533):
            g.ldloc(L["cfg"]); g.ldc_i4(gid); g.emit("Ceq"); g.branch("Brtrue", "gult_is_hero")
        g.branch("Br", "hero_gult_done")
        g.label("gult_is_hero")
        g.ldloc(L["sklen"]); g.ldc_i4(4); g.emit("Clt"); g.branch("Brtrue", "hero_gult_done")
        g.ldloc(L["ska"]); g.ldc_i4(3); g.emit("Ldelem_Ref"); g.stloc(L["sks"])
        emit_slot_cd("gult", L["s3_cd"], 3)
        for gi in range(6):
            g.ldloc(L["draw"]); g.ldc_i4(gi); g.emit("Ceq"); g.branch("Brfalse", f"gult_n{gi}")
            g.emit("Ldsfld", prev_ult_slots[gi]); g.branch("Brtrue", f"gult_upd{gi}")
            g.ldloc(L["s3_cd"]); g.ldc_i4(15); g.emit("Clt"); g.branch("Brtrue", f"gult_upd{gi}")
            g.ldloc(L["now"]); g.ldc_r4(3.5); g.emit("Add"); g.emit("Stsfld", f_gult_until)
            emit_hero_name_lookup()
            g.ldloc(L["lblname"]); g.emit("Stsfld", f_gult_name)
            g.label(f"gult_upd{gi}")
            g.ldloc(L["s3_cd"]); g.emit("Stsfld", prev_ult_slots[gi])
            g.branch("Br", "hero_gult_done")
            g.label(f"gult_n{gi}")
        g.label("hero_gult_done")

        # ---- 5c) Theo doi Bien ve 8.0s (orecall) ----
        g.ldloc(L["orecall"]); g.branch("Brfalse", "hero_rc_done")
        g.ldloc(L["draw"]); g.ldc_i4(6); g.emit("Clt"); g.branch("Brfalse", "hero_rc_done")
        g.ldc_i4(0); g.stloc(L["tmp"])
        g.ldloc(L["skc"]); g.branch("Brfalse", "rc_chk_done")
        g.ldloc(L["skc"]); g.emit("Ldfld", f_sk_curslot); g.stloc(L["sks"])
        g.ldloc(L["sks"]); g.branch("Brfalse", "rc_chk_done")
        g.ldloc(L["sks"]); g.emit("Ldfld", f_slot_type); g.ldc_i4(6); g.emit("Ceq"); g.branch("Brfalse", "rc_chk_id")
        g.ldc_i4(1); g.stloc(L["tmp"]); g.branch("Br", "rc_chk_done")
        g.label("rc_chk_id")
        g.ldloc(L["sks"]); g.call(m_slot_id, 1); g.stloc(L["sk_id"])
        for rsid in (80100, 80101, 100001):
            g.ldloc(L["sk_id"]); g.ldc_i4(rsid); g.emit("Ceq"); g.branch("Brfalse", f"rc_id_{rsid}")
            g.ldc_i4(1); g.stloc(L["tmp"]); g.branch("Br", "rc_chk_done")
            g.label(f"rc_id_{rsid}")
        g.label("rc_chk_done")
        g.ldc_r4(0.0); g.stloc(L["rc_rem"])
        for ri, (frcc, frct) in enumerate(rc_slots):
            g.ldloc(L["draw"]); g.ldc_i4(ri); g.emit("Ceq"); g.branch("Brfalse", f"rc_s_n{ri}")
            g.ldloc(L["tmp"]); g.branch("Brfalse", f"rc_s_off{ri}")
            g.emit("Ldsfld", frcc); g.ldloc(L["cfg"]); g.emit("Ceq"); g.branch("Brfalse", f"rc_s_new{ri}")
            g.emit("Ldsfld", frct); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brtrue", f"rc_s_calc{ri}")
            g.label(f"rc_s_new{ri}")
            g.ldloc(L["cfg"]); g.emit("Stsfld", frcc)
            g.ldloc(L["now"]); g.emit("Stsfld", frct)
            g.label(f"rc_s_calc{ri}")
            g.ldc_r4(8.0); g.ldloc(L["now"]); g.emit("Ldsfld", frct); g.emit("Sub"); g.emit("Sub"); g.stloc(L["rc_rem"])
            g.branch("Br", "rc_draw")
            g.label(f"rc_s_off{ri}")
            g.ldc_r4(0.0); g.emit("Stsfld", frct)
            g.branch("Br", "hero_rc_done")
            g.label(f"rc_s_n{ri}")
        g.label("rc_draw")
        g.ldloc(L["rc_rem"]); g.ldc_r4(0.05); g.emit("Cgt"); g.branch("Brfalse", "hero_rc_done")
        g.ldloc(L["rc_rem"]); g.ldc_r4(8.2); g.emit("Cgt"); g.branch("Brtrue", "hero_rc_done")
        g.ldloc(L["rc_rem"]); g.ldc_r4(8.0); g.emit("Div"); g.stloc(L["tmpf"])
        D.fill(("sub", sx, 34.0), ("sub", y0, 34.0), 68.0, 12.0, (0.04, 0.06, 0.10, 0.90))
        D.fill(("sub", sx, 33.0), ("sub", y0, 33.0), ("mul", ("l", L["tmpf"]), 66.0), 10.0, (0.24, 0.86, 1.0, 0.96))
        g.ldloc(L["rc_rem"]); g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4"); g.stloc(L["tmp"])
        g.ldloc(L["tmp"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "hero_rc_done")
        g.ldloc(L["tmp"]); g.ldc_i4(10); g.emit("Clt"); g.branch("Brfalse", "hero_rc_done")
        g.ldstr("B.Về "); g.emit("Ldsfld", f_cd_strs); g.ldloc(L["tmp"]); g.emit("Ldelem_Ref"); g.ldstr("s"); g.call(m_concat3, 3); g.stloc(L["lblname"])
        D.label_var(("sub", sx, 34.0), ("sub", y0, 36.0), 68.0, 16.0, L["lblname"], L["st_hp"], (1.0, 0.98, 0.90, 1.0))
        g.label("hero_rc_done")

        # ---- 5d) Theo doi Do bao menh (oequip): GHM / BS / LDM / TNT (quet moi 1.2s) ----
        g.ldloc(L["oequip"]); g.branch("Brfalse", "hero_eq_done")
        g.ldloc(L["draw"]); g.ldc_i4(6); g.emit("Clt"); g.branch("Brfalse", "hero_eq_done")
        g.ldc_i4(0); g.stloc(L["eqm"])
        for ei, (feqc, feqt, feqm) in enumerate(eq_slots):
            g.ldloc(L["draw"]); g.ldc_i4(ei); g.emit("Ceq"); g.branch("Brfalse", f"eq_s_n{ei}")
            g.emit("Ldsfld", feqc); g.ldloc(L["cfg"]); g.emit("Ceq"); g.branch("Brfalse", f"eq_s_scan{ei}")
            g.ldloc(L["now"]); g.emit("Ldsfld", feqt); g.emit("Clt"); g.branch("Brfalse", f"eq_s_scan{ei}")
            g.emit("Ldsfld", feqm); g.stloc(L["eqm"]); g.branch("Br", "eq_draw")
            g.label(f"eq_s_scan{ei}")
            g.ldloc(L["cfg"]); g.emit("Stsfld", feqc)
            g.ldloc(L["now"]); g.ldc_r4(1.2); g.emit("Add"); g.emit("Stsfld", feqt)
            g.ldloc(L["actor"]); g.emit("Ldfld", f_eqcomp); g.stloc(L["eqc"])
            g.ldloc(L["eqc"]); g.branch("Brfalse", f"eq_s_store{ei}")
            for bit_i, eids in enumerate(((1337, 13370), (1242, 12420, 1422), (1127, 11270, 11271), (1338,))):
                for eid in eids:
                    g.ldloc(L["eqc"]); g.ldc_i4(eid); g.call(m_eq_amt, 2); g.ldc_i4(0); g.emit("Cgt")
                    g.branch("Brfalse", f"eq_b{ei}_{bit_i}_{eid}")
                    g.ldloc(L["eqm"]); g.ldc_i4(1 << bit_i); g.emit("Or"); g.stloc(L["eqm"])
                    g.branch("Br", f"eq_b{ei}_{bit_i}_ok")
                    g.label(f"eq_b{ei}_{bit_i}_{eid}")
                g.label(f"eq_b{ei}_{bit_i}_ok")
            g.label(f"eq_s_store{ei}")
            g.ldloc(L["eqm"]); g.emit("Stsfld", feqm)
            g.branch("Br", "eq_draw")
            g.label(f"eq_s_n{ei}")
        g.label("eq_draw")
        g.ldloc(L["eqm"]); g.branch("Brfalse", "hero_eq_done")
        g.ldc_r4(0.0); g.stloc(L["tmpf"])
        for bit_i, (btag, bcol) in enumerate((
            ("GHM", (1.0, 0.84, 0.36, 0.96)),
            ("BS", (0.38, 0.88, 1.0, 0.96)),
            ("LĐM", (1.0, 0.36, 0.46, 0.96)),
            ("TNT", (0.73, 0.61, 1.0, 0.96)),
        )):
            g.ldloc(L["eqm"]); g.ldc_i4(1 << bit_i); g.emit("And"); g.branch("Brfalse", f"eq_d_{bit_i}")
            bx_e = ("add", x1, 4.0)
            by_e = ("add", y0, ("l", L["tmpf"]))
            draw_tex_static(f_tex_badge, bx_e, by_e, 30.0, 14.0, (0.04, 0.05, 0.08, 0.92))
            D.label(bx_e, by_e, 30.0, 14.0, btag, L["st_hp"], bcol)
            g.ldloc(L["tmpf"]); g.ldc_r4(15.0); g.emit("Add"); g.stloc(L["tmpf"])
            g.label(f"eq_d_{bit_i}")
        g.label("hero_eq_done")

        # ---- 6) Fan S1/S2/S3 duoi chan + CD (ocd) ----
        g.ldloc(L["ocd"]); g.branch("Brfalse", "v3_fan_done")
        fan_specs = (
            (1, ("sub", sx, 38.46), ("add", sy, 21.17), "S1"),
            (2, sx, ("add", sy, 32.0), "S2"),
            (3, ("add", sx, 38.46), ("add", sy, 21.17), "S3"),
        )
        for slot_i, fcx, fcy, cap in fan_specs:
            p = f"v3fan{slot_i}"
            g.ldloc(L["sklen"]); g.ldc_i4(slot_i + 1); g.emit("Clt"); g.branch("Brtrue", p + "_end")
            g.ldloc(L["ska"]); g.ldc_i4(slot_i); g.emit("Ldelem_Ref"); g.stloc(L["sks"])
            g.ldloc(L["sks"]); g.branch("Brfalse", p + "_end")
            g.ldloc(L["sks"]); g.emit("Ldfld", f_slot_initcfg); g.stloc(L["sk_cfg"])
            g.ldloc(L["sk_cfg"]); g.branch("Brfalse", p + "_end")
            emit_load_skill_icon(p + "ic")
            emit_slot_cd(p + "fan", L["sk_cd"], slot_i)
            draw_tex_static(f_tex_disc, ("sub", fcx, 17.0), ("sub", fcy, 17.0), 34.0, 34.0, (0.02, 0.03, 0.05, 0.94))
            g.ldloc(L["p_tex"]); g.branch("Brfalse", p + "_notex")
            D.tex_coords(("sub", fcx, 11.0), ("sub", fcy, 11.0), 22.0, 22.0, L["p_tex"], L["p_uv"])
            g.label(p + "_notex")
            draw_tex_static(f_tex_ring, ("sub", fcx, 17.0), ("sub", fcy, 17.0), 34.0, 34.0, (0.02, 0.03, 0.05, 0.98))
            draw_tex_static(f_tex_ring_thin, ("sub", fcx, 17.0), ("sub", fcy, 17.0), 34.0, 34.0, (1.0, 1.0, 1.0, 0.35))
            g.ldloc(L["sk_cd"]); g.ldc_i4(0); g.branch("Ble", p + "_nocd")
            draw_tex_static(f_tex_disc, ("sub", fcx, 15.0), ("sub", fcy, 15.0), 30.0, 30.0, (0.02, 0.03, 0.05, 0.78))
            g.ldloc(L["sk_cd"]); g.ldc_i4(200); g.emit("Clt"); g.branch("Brfalse", p + "_cd_i2s")
            g.emit("Ldsfld", f_cd_strs); g.ldloc(L["sk_cd"]); g.emit("Ldelem_Ref"); g.stloc(L["lblname"])
            g.branch("Br", p + "_cd_str")
            g.label(p + "_cd_i2s")
            g.ldloc(L["sk_cd"]); g.call(m_i2s, 1); g.stloc(L["lblname"])
            g.label(p + "_cd_str")
            D.label_var(("sub", fcx, 15.0), ("sub", fcy, 15.0), 30.0, 30.0, L["lblname"], L["st_skillcd"], (1.0, 1.0, 1.0, 1.0))
            g.label(p + "_nocd")
            draw_tex_static(f_tex_badge, ("sub", fcx, 12.0), ("add", fcy, 18.0), 24.0, 12.0, (0.85, 1.0, 1.0, 0.92))
            D.label(("sub", fcx, 12.0), ("add", fcy, 18.0), 24.0, 12.0, cap, L["st_hp"], (0.88, 0.95, 1.0, 0.96))
            g.label(p + "_end")
        g.label("v3_fan_done")

        # ---- 7) Pill khoang cach (odist) ----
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
        g.ldloc(L["tmp"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "hdist_i2s")
        g.ldloc(L["tmp"]); g.ldc_i4(120); g.emit("Clt"); g.branch("Brfalse", "hdist_i2s")
        g.ldloc(L["m_strs"]); g.ldloc(L["tmp"]); g.emit("Ldelem_Ref"); g.stloc(L["lblname"])
        g.branch("Br", "hdist_draw")
        g.label("hdist_i2s")
        g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("m"); g.call(m_concat, 2); g.stloc(L["lblname"])
        g.label("hdist_draw")
        # offset pill: 62 khi fan bat, 20 khi fan tat
        g.ldc_r4(20.0); g.stloc(L["sk_y"])
        g.ldloc(L["ocd"]); g.branch("Brfalse", "hdist_off_ok")
        g.ldc_r4(62.0); g.stloc(L["sk_y"])
        g.label("hdist_off_ok")
        dy_p = ("add", sy, ("l", L["sk_y"]))
        draw_tex_static(f_tex_badge, ("sub", sx, 27.0), dy_p, 54.0, 17.0, (0.8, 1.0, 1.0, 0.95))
        draw_tex_static(f_tex_disc, ("sub", sx, 23.0), ("add", dy_p, 4.5), 8.0, 8.0, (0.47, 0.84, 1.0, 0.95))
        D.label_var(("sub", sx, 18.0), dy_p, 42.0, 17.0, L["lblname"], L["st_hp"], (0.8, 0.92, 1.0, 0.98))
        g.label("hero_nodist")

        g.label("hero_notag")

        g.ldloc(L["draw"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["draw"])

        # ---- Minimap enemy portrait (sau 3D ESP -> khong bao gio chan ESP) ----
        g.label("hero_mm_draw")
        g.ldloc(L["omm"]); g.branch("Brfalse", "hero_mm_done")
        emit_mm_coords("hero_mm")
        g.ldloc(L["mm_ok"]); g.branch("Brfalse", "hero_mm_done")
        ex_m = ("l", L["gx1"])
        ey_m = ("l", L["gy1"])
        g.ldloc(L["h_tex"]); g.branch("Brfalse", "hero_mm_notex")
        draw_tex_static(f_tex_disc, ("sub", ex_m, 15.0), ("sub", ey_m, 15.0), 30.0, 30.0, (0.02, 0.03, 0.05, 0.96))
        D.tex_coords(("sub", ex_m, 10.0), ("sub", ey_m, 10.0), 20.0, 20.0, L["h_tex"], L["h_uv"])
        draw_tex_static(f_tex_ring, ("sub", ex_m, 15.0), ("sub", ey_m, 15.0), 30.0, 30.0, (0.02, 0.03, 0.05, 0.98))
        draw_tex_static(f_tex_ring_thin, ("sub", ex_m, 15.0), ("sub", ey_m, 15.0), 30.0, 30.0, (0.95, 0.32, 0.34, 0.78))
        g.branch("Br", "hero_mm_done")
        g.label("hero_mm_notex")
        draw_tex_static(f_tex_disc, ("sub", ex_m, 5.0), ("sub", ey_m, 5.0), 10.0, 10.0, (1.0, 0.28, 0.30, 0.98))
        g.label("hero_mm_done")

        g.branch("Br", "hero_loop")
        g.label("hero_end")
        g.ldloc(L["enum"]); g.branch("Brfalse", "hero_disp_done")
        g.ldloc(L["enum"]); g.emit("Isinst", t_idisp); g.stloc(L["disp"])
        g.ldloc(L["disp"]); g.branch("Brfalse", "hero_disp_done")
        g.ldloc(L["disp"]); g.call(m_idisp_disp, 1)
        g.label("hero_disp_done")

    esp_loop()

    # ---- Monster ESP loop (hoat dong doc lap voi L["esp"]) ----
    def mon_loop() -> None:
        g.ldc_i4(0); g.emit("Stsfld", f_boss_cnt)
        g.ldloc(L["omon"]); g.branch("Brtrue", "mon_start")
        g.ldloc(L["ommm"]); g.branch("Brtrue", "mon_start")
        g.ldloc(L["ojtmr"]); g.branch("Brtrue", "mon_start")
        g.ldloc(L["osmite"]); g.branch("Brtrue", "mon_start")
        g.ldloc(L["omenu"]); g.branch("Brfalse", "mon_end")
        g.ldloc(L["tab"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brfalse", "mon_end")
        g.label("mon_start")
        g.ldloc(L["am"]); g.call(m_am_monsters, 1); g.stloc(L["mlist"])
        g.ldloc(L["mlist"]); g.branch("Brfalse", "mon_end")
        g.ldloc(L["mlist"]); g.call(m_ienum_getenum, 1); g.stloc(L["menum"])
        g.ldloc(L["menum"]); g.branch("Brfalse", "mon_end")
        g.ldc_i4(0); g.stloc(L["mcnt"])
        g.label("mon_loop")
        g.ldloc(L["mcnt"]); g.ldc_i4(63); g.emit("Cgt"); g.branch("Brtrue", "mon_end")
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

        # Luu toi da 6 boss/quai lon (hpt >= 4500) cho Tab Quai Rung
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

        # ---- Dem hoi sinh Rung & Bua (ojtmr): Buff 90s / Dragon 120s / Caesar 180s ----
        g.ldloc(L["ojtmr"]); g.branch("Brfalse", "mon_jt_rec_done")
        g.ldloc(L["hpt"]); g.ldc_r4(2500.0); g.emit("Clt"); g.branch("Brtrue", "mon_jt_rec_done")
        g.ldloc(L["actor"]); g.call(m_al_cfg, 1); g.stloc(L["cfg"])
        g.ldc_r4(0.0); g.stloc(L["jt_dur"])
        for jid in (7010, 7011, 547010, 547011, 34270010, 34270011, 34270030, 34270031):
            g.ldloc(L["cfg"]); g.ldc_i4(jid); g.emit("Ceq"); g.branch("Brfalse", f"jtb_{jid}")
            g.ldc_r4(90.0); g.stloc(L["jt_dur"]); g.branch("Br", "jt_dur_ok")
            g.label(f"jtb_{jid}")
        for jid in (123, 124, 7012, 7050, 70093, 70504, 34270012, 34270093):
            g.ldloc(L["cfg"]); g.ldc_i4(jid); g.emit("Ceq"); g.branch("Brfalse", f"jtd_{jid}")
            g.ldc_r4(120.0); g.stloc(L["jt_dur"]); g.branch("Br", "jt_dur_ok")
            g.label(f"jtd_{jid}")
        for jid in (7009, 7024, 7051, 70092, 70094, 70514, 34270009, 34270024, 34270092):
            g.ldloc(L["cfg"]); g.ldc_i4(jid); g.emit("Ceq"); g.branch("Brfalse", f"jtc_{jid}")
            g.ldc_r4(180.0); g.stloc(L["jt_dur"]); g.branch("Br", "jt_dur_ok")
            g.label(f"jtc_{jid}")
        g.branch("Br", "mon_jt_rec_done")
        g.label("jt_dur_ok")
        emit_actor_pos("jt")
        g.ldc_i4(-1); g.stloc(L["jt_idx"])
        for ji, (fjcfg, fjdur, fjx, fjz, fjseen, fjend) in enumerate(jt_slots):
            g.emit("Ldsfld", fjcfg); g.ldloc(L["cfg"]); g.emit("Ceq"); g.branch("Brfalse", f"jtm_n{ji}")
            g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x); g.emit("Ldsfld", fjx); g.emit("Sub"); g.stloc(L["tmpf"])
            g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brtrue", f"jtx_p{ji}")
            g.ldloc(L["tmpf"]); g.emit("Neg"); g.stloc(L["tmpf"])
            g.label(f"jtx_p{ji}")
            g.ldloc(L["tmpf"]); g.ldc_r4(12.0); g.emit("Cgt"); g.branch("Brtrue", f"jtm_n{ji}")
            g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z); g.emit("Ldsfld", fjz); g.emit("Sub"); g.stloc(L["tmpf"])
            g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brtrue", f"jtz_p{ji}")
            g.ldloc(L["tmpf"]); g.emit("Neg"); g.stloc(L["tmpf"])
            g.label(f"jtz_p{ji}")
            g.ldloc(L["tmpf"]); g.ldc_r4(12.0); g.emit("Cgt"); g.branch("Brtrue", f"jtm_n{ji}")
            g.ldloc(L["frame"]); g.emit("Stsfld", fjseen)
            g.ldc_r4(0.0); g.emit("Stsfld", fjend)
            g.branch("Br", "mon_jt_rec_done")
            g.label(f"jtm_n{ji}")
            g.ldloc(L["jt_idx"]); g.ldc_i4(0); g.branch("Bge", f"jtf_n{ji}")
            g.emit("Ldsfld", fjcfg); g.branch("Brtrue", f"jtf_n{ji}")
            g.ldc_i4(ji); g.stloc(L["jt_idx"])
            g.label(f"jtf_n{ji}")
        for ji, (fjcfg, fjdur, fjx, fjz, fjseen, fjend) in enumerate(jt_slots):
            g.ldloc(L["jt_idx"]); g.ldc_i4(ji); g.emit("Ceq"); g.branch("Brfalse", f"jta_n{ji}")
            g.ldloc(L["cfg"]); g.emit("Stsfld", fjcfg)
            g.ldloc(L["jt_dur"]); g.emit("Stsfld", fjdur)
            g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x); g.emit("Stsfld", fjx)
            g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z); g.emit("Stsfld", fjz)
            g.ldloc(L["frame"]); g.emit("Stsfld", fjseen)
            g.ldc_r4(0.0); g.emit("Stsfld", fjend)
            g.branch("Br", "mon_jt_rec_done")
            g.label(f"jta_n{ji}")
        g.label("mon_jt_rec_done")

        # ---- Auto Trung Tri (osmite): Buff/Dragon/Caesar trong 7.5m & HP <= 800 + (lvl-1)*140 ----
        g.ldloc(L["osmite"]); g.branch("Brfalse", "mon_smite_done")
        g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "mon_smite_done")
        g.emit("Ldsfld", f_host_actor); g.branch("Brfalse", "mon_smite_done")
        g.ldloc(L["now"]); g.emit("Ldsfld", f_smite_cd); g.emit("Clt"); g.branch("Brtrue", "mon_smite_done")
        g.ldloc(L["hpt"]); g.ldc_r4(2500.0); g.emit("Clt"); g.branch("Brtrue", "mon_smite_done")
        g.emit("Ldsfld", f_host_lvl); g.ldc_i4(1); g.emit("Sub"); g.ldc_i4(140); g.emit("Mul")
        g.ldc_i4(800); g.emit("Add"); g.emit("Conv_R4"); g.stloc(L["smite_dmg"])
        g.ldloc(L["hp"]); g.ldloc(L["smite_dmg"]); g.emit("Cgt"); g.branch("Brtrue", "mon_smite_done")
        emit_actor_pos("sm")
        g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x); g.emit("Ldsfld", f_hx); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Mul")
        g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z); g.emit("Ldsfld", f_hz); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Mul"); g.emit("Add")
        g.ldc_r4(56.25); g.emit("Cgt"); g.branch("Brtrue", "mon_smite_done")
        g.emit("Ldsfld", f_host_actor); g.emit("Ldfld", f_skctrl); g.stloc(L["skc"])
        g.ldloc(L["skc"]); g.branch("Brfalse", "mon_smite_done")
        g.ldloc(L["skc"]); g.emit("Ldfld", f_skarr); g.stloc(L["ska"])
        g.ldloc(L["ska"]); g.branch("Brfalse", "mon_smite_done")
        g.ldloc(L["ska"]); g.emit("Ldlen"); g.emit("Conv_I4"); g.ldc_i4(6); g.emit("Clt"); g.branch("Brtrue", "mon_smite_done")
        g.ldloc(L["ska"]); g.ldc_i4(5); g.emit("Ldelem_Ref"); g.stloc(L["sks"])
        g.ldloc(L["sks"]); g.branch("Brfalse", "mon_smite_done")
        g.ldloc(L["sks"]); g.call(m_slot_id, 1); g.stloc(L["sk_id"])
        for smid in (80104, 80116, 80117, 80118):
            g.ldloc(L["sk_id"]); g.ldc_i4(smid); g.emit("Ceq"); g.branch("Brtrue", "mon_smite_id_ok")
        g.branch("Br", "mon_smite_done")
        g.label("mon_smite_id_ok")
        g.ldloc(L["sks"]); g.call(m_slot_ready, 1); g.branch("Brfalse", "mon_smite_done")
        g.ldloc(L["skc"]); g.ldc_i4(5); g.call(m_sk_req, 2)
        g.ldloc(L["now"]); g.ldc_r4(1.0); g.emit("Add"); g.emit("Stsfld", f_smite_cd)
        g.label("mon_smite_done")

        # Doc lap voi L["esp"]: chi ve khi omon == 1 hoac ommm == 1
        g.ldloc(L["omon"]); g.branch("Brtrue", "mon_want_draw")
        g.ldloc(L["ommm"]); g.branch("Brfalse", "mon_loop")
        g.label("mon_want_draw")
        g.ldloc(L["omboss"]); g.branch("Brfalse", "mon_boss_ok")
        g.ldloc(L["hpt"]); g.ldc_r4(4500.0); g.emit("Clt"); g.branch("Brtrue", "mon_loop")
        g.label("mon_boss_ok")
        emit_actor_pos("mon")
        g.ldloc(L["ommm"]); g.branch("Brfalse", "mon_mm_done")
        g.ldloc(L["hpt"]); g.ldc_r4(2500.0); g.emit("Clt"); g.branch("Brtrue", "mon_mm_done")
        emit_mm_coords("mon_mm")
        g.ldloc(L["mm_ok"]); g.branch("Brfalse", "mon_mm_done")
        D.fill(("sub", ("l", L["gx1"]), 3.0), ("sub", ("l", L["gy1"]), 3.0), 6, 6, (0.98, 0.80, 0.20, 0.95))
        g.label("mon_mm_done")

        g.ldloc(L["omon"]); g.branch("Brfalse", "mon_loop")
        g.ldloc(L["cam_ok"]); g.branch("Brfalse", "mon_loop")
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
        # Highlight xanh la neu mau quai <= sat thuong Trung Tri
        g.emit("Ldsfld", f_host_lvl); g.ldc_i4(1); g.emit("Sub"); g.ldc_i4(140); g.emit("Mul")
        g.ldc_i4(800); g.emit("Add"); g.emit("Conv_R4"); g.stloc(L["smite_dmg"])
        g.ldloc(L["hp"]); g.ldloc(L["smite_dmg"]); g.emit("Cgt"); g.branch("Brtrue", "mon_box_norm")
        D.frame(("sub", ("l", L["sx"]), 18.0), ("sub", ("l", L["sy"]), 36.0), 36, 36, 1.5, (0.20, 0.96, 0.56, 0.96))
        g.branch("Br", "mon_box_done")
        g.label("mon_box_norm")
        D.frame(("sub", ("l", L["sx"]), 18.0), ("sub", ("l", L["sy"]), 36.0), 36, 36, 1.2, (0.98, 0.80, 0.20, 0.90))
        g.label("mon_box_done")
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
        g.ldloc(L["tmp"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", "mdist_i2s")
        g.ldloc(L["tmp"]); g.ldc_i4(120); g.emit("Clt"); g.branch("Brfalse", "mdist_i2s")
        g.ldloc(L["m_strs"]); g.ldloc(L["tmp"]); g.emit("Ldelem_Ref"); g.stloc(L["lblname"])
        g.branch("Br", "mdist_draw")
        g.label("mdist_i2s")
        g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("m"); g.call(m_concat, 2); g.stloc(L["lblname"])
        g.label("mdist_draw")
        D.label_var(("sub", ("l", L["sx"]), 30.0), ("add", ("l", L["sy"]), 2.0), 60, 14, L["lblname"], L["st_hp"], (0.98, 0.85, 0.35, 1.0))
        g.branch("Br", "mon_loop")
        g.label("mon_end")
        g.ldloc(L["menum"]); g.branch("Brfalse", "mon_disp_done")
        g.ldloc(L["menum"]); g.emit("Isinst", t_idisp); g.stloc(L["disp"])
        g.ldloc(L["disp"]); g.branch("Brfalse", "mon_disp_done")
        g.ldloc(L["disp"]); g.call(m_idisp_disp, 1)
        g.label("mon_disp_done")

    mon_loop()

    # ---- Ve Dem hoi sinh Rung tren Minimap (ojtmr) ----
    g.ldc_i4(0); g.emit("Stsfld", f_jtmr_cnt)
    g.ldloc(L["ojtmr"]); g.branch("Brfalse", "jtmr_draw_done")
    for ji, (fjcfg, fjdur, fjx, fjz, fjseen, fjend) in enumerate(jt_slots):
        g.emit("Ldsfld", fjcfg); g.branch("Brfalse", f"jtdr_next{ji}")
        g.emit("Ldsfld", fjseen); g.ldloc(L["frame"]); g.emit("Ceq"); g.branch("Brtrue", f"jtdr_next{ji}")
        g.emit("Ldsfld", fjend); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brtrue", f"jtdr_chk{ji}")
        g.ldloc(L["now"]); g.emit("Ldsfld", fjdur); g.emit("Add"); g.emit("Stsfld", fjend)
        g.label(f"jtdr_chk{ji}")
        g.emit("Ldsfld", fjend); g.ldloc(L["now"]); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldc_r4(0.5); g.emit("Cgt"); g.branch("Brtrue", f"jtdr_show{ji}")
        g.ldc_i4(0); g.emit("Stsfld", fjcfg)
        g.ldc_r4(0.0); g.emit("Stsfld", fjend)
        g.branch("Br", f"jtdr_next{ji}")
        g.label(f"jtdr_show{ji}")
        g.emit("Ldsfld", f_jtmr_cnt); g.ldc_i4(1); g.emit("Add"); g.emit("Stsfld", f_jtmr_cnt)
        g.ldloc(L["mmo"]); g.branch("Brfalse", f"jtdr_next{ji}")
        g.emit("Ldsfld", fjx); g.ldc_r4(0.0); g.emit("Ldsfld", fjz); g.newobj(m_v3_ctor, 3); g.stloc(L["vec3"])
        emit_mm_coords(f"jtmm{ji}")
        g.ldloc(L["mm_ok"]); g.branch("Brfalse", f"jtdr_next{ji}")
        g.ldloc(L["tmpf"]); g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4"); g.stloc(L["tmp"])
        g.ldloc(L["tmp"]); g.ldc_i4(0); g.emit("Clt"); g.branch("Brtrue", f"jtdr_next{ji}")
        g.ldloc(L["tmp"]); g.ldc_i4(200); g.emit("Clt"); g.branch("Brfalse", f"jtdr_next{ji}")
        g.emit("Ldsfld", f_cd_strs); g.ldloc(L["tmp"]); g.emit("Ldelem_Ref"); g.stloc(L["lblname"])
        draw_tex_static(f_tex_disc, ("sub", ("l", L["gx1"]), 10.0), ("sub", ("l", L["gy1"]), 10.0), 20.0, 20.0, (0.04, 0.06, 0.10, 0.86))
        D.label_var(("sub", ("l", L["gx1"]), 12.0), ("sub", ("l", L["gy1"]), 10.0), 24.0, 20.0, L["lblname"], L["st_hp"], (1.0, 0.90, 0.42, 1.0))
        g.label(f"jtdr_next{ji}")
    g.label("jtmr_draw_done")

    # ---- Banner Canh bao Chieu cuoi toan ban do (ogult) ----
    g.ldloc(L["ogult"]); g.branch("Brfalse", "gult_banner_done")
    g.emit("Ldsfld", f_gult_until); g.ldloc(L["now"]); g.emit("Cgt"); g.branch("Brfalse", "gult_banner_done")
    g.emit("Ldsfld", f_gult_name); g.branch("Brfalse", "gult_banner_done")
    g.ldstr("⚠ "); g.emit("Ldsfld", f_gult_name); g.ldstr(" vừa dùng Chiêu cuối!"); g.call(m_concat3, 3); g.stloc(L["lblname"])
    draw_tex_static(f_tex_badge, ("sub", ("mul", ("i", L["sw"]), 0.5), 145.0), 16.0, 290.0, 28.0, (0.85, 0.12, 0.20, 0.94))
    D.label_var(("sub", ("mul", ("i", L["sw"]), 0.5), 145.0), 16.0, 290.0, 28.0, L["lblname"], L["st_bold"], (1.0, 0.96, 0.88, 1.0))
    g.label("gult_banner_done")

    # ---- Canh bao Tam tru dich (otower) ----
    g.ldloc(L["otower"]); g.branch("Brfalse", "tower_done")
    g.ldloc(L["cam_ok"]); g.branch("Brfalse", "tower_done")
    g.ldloc(L["am"]); g.emit("Ldfld", f_am_towers); g.stloc(L["mlist"])
    g.ldloc(L["mlist"]); g.branch("Brfalse", "tower_done")
    g.ldloc(L["mlist"]); g.call(m_ienum_getenum, 1); g.stloc(L["menum"])
    g.ldloc(L["menum"]); g.branch("Brfalse", "tower_done")
    g.ldc_i4(0); g.stloc(L["mcnt"])
    g.ldc_i4(0); g.stloc(L["tmp"])
    g.label("tw_loop")
    g.ldloc(L["mcnt"]); g.ldc_i4(24); g.emit("Cgt"); g.branch("Brtrue", "tw_end")
    g.ldloc(L["menum"]); g.call(m_ienum_move, 1); g.branch("Brfalse", "tw_end")
    g.ldloc(L["mcnt"]); g.ldc_i4(1); g.emit("Add"); g.stloc(L["mcnt"])
    g.ldloc(L["menum"]); g.call(m_ienum_cur, 1); g.stloc(L["actor"])
    g.ldloc(L["actor"]); g.branch("Brfalse", "tw_loop")
    g.ldloc(L["actor"]); g.call(handle_ext, 1); g.stloc(L["actor"])
    g.ldloc(L["actor"]); g.branch("Brfalse", "tw_loop")
    g.ldloc(L["actor"]); g.call(m_al_ishost, 1); g.branch("Brtrue", "tw_loop")
    g.ldloc(L["actor"]); g.emit("Ldfld", f_vc); g.stloc(L["vc"])
    g.ldloc(L["vc"]); g.branch("Brfalse", "tw_loop")
    g.ldloc(L["vc"]); g.call(m_al_hp, 1); g.ldc_i4(0); g.emit("Cgt"); g.branch("Brfalse", "tw_loop")
    emit_actor_pos("tw")
    g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "tw_scr")
    g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3x); g.emit("Ldsfld", f_hx); g.emit("Sub"); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Mul")
    g.ldloc(L["vec3"]); g.emit("Ldfld", f_v3z); g.emit("Ldsfld", f_hz); g.emit("Sub"); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldloc(L["tmpf"]); g.emit("Mul"); g.emit("Add")
    g.ldc_r4(90.25); g.emit("Cgt"); g.branch("Brtrue", "tw_scr")
    g.ldc_i4(1); g.stloc(L["tmp"])
    g.label("tw_scr")
    g.ldloc(L["cam"]); g.ldloc(L["vec3"]); g.call(m_w2s, 2); g.stloc(L["sp"])
    g.ldloc(L["sp"]); g.emit("Ldfld", f_v3z); g.ldc_r4(0.0); g.emit("Cgt"); g.branch("Brfalse", "tw_loop")
    g.ldloc(L["sp"]); g.emit("Ldfld", f_v3x); g.stloc(L["sx"])
    g.ldloc(L["sh"]); g.emit("Conv_R4"); g.ldloc(L["sp"]); g.emit("Ldfld", f_v3y); g.emit("Sub"); g.stloc(L["sy"])
    g.ldloc(L["sx"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", "tw_loop")
    g.ldloc(L["sx"]); g.ldloc(L["sw"]); g.emit("Conv_R4"); g.emit("Cgt"); g.branch("Brtrue", "tw_loop")
    g.ldloc(L["sy"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", "tw_loop")
    g.ldloc(L["sy"]); g.ldloc(L["sh"]); g.emit("Conv_R4"); g.emit("Cgt"); g.branch("Brtrue", "tw_loop")
    draw_tex_static(f_tex_ring_thin, ("sub", ("l", L["sx"]), 28.0), ("sub", ("l", L["sy"]), 12.0), 56.0, 24.0, (1.0, 0.36, 0.24, 0.85))
    D.label(("sub", ("l", L["sx"]), 28.0), ("add", ("l", L["sy"]), 12.0), 56.0, 14.0, "TRỤ ĐỊCH", L["st_hp"], (1.0, 0.65, 0.45, 0.95))
    g.branch("Br", "tw_loop")
    g.label("tw_end")
    g.ldloc(L["menum"]); g.branch("Brfalse", "tw_disp_done")
    g.ldloc(L["menum"]); g.emit("Isinst", t_idisp); g.stloc(L["disp"])
    g.ldloc(L["disp"]); g.branch("Brfalse", "tw_disp_done")
    g.ldloc(L["disp"]); g.call(m_idisp_disp, 1)
    g.label("tw_disp_done")
    g.ldloc(L["tmp"]); g.branch("Brfalse", "tower_done")
    draw_tex_static(f_tex_badge, ("sub", ("mul", ("i", L["sw"]), 0.5), 95.0), 52.0, 190.0, 24.0, (0.92, 0.22, 0.16, 0.94))
    D.label(("sub", ("mul", ("i", L["sw"]), 0.5), 95.0), 52.0, 190.0, 24.0, "⚠ TRONG TẦM TRỤ!", L["st_bold"], (1.0, 0.96, 0.86, 1.0))
    g.label("tower_done")

    # ---- Ve nut noi Ban Doi Do tron (anh Giap Ho Menh 1337 that cua game, mo/ro) ----
    bx_qs = ("sub", ("i", L["sw"]), 58.0)
    g.ldloc(L["oqswap"]); g.branch("Brfalse", "qswap_draw_done")
    g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "qswap_draw_done")
    g.call(m_sbsys_has, 0); g.branch("Brfalse", "qswap_draw_done")
    g.call(m_sbsys_get, 0); g.stloc(L["sk_obj"])
    g.ldloc(L["sk_obj"]); g.branch("Brfalse", "qswap_draw_done")
    g.ldloc(L["sk_obj"]); g.call(m_bsys_eq, 1); g.stloc(L["eqsys"])
    g.ldloc(L["eqsys"]); g.branch("Brfalse", "qswap_draw_done")
    # Lazy-load icon Giap Ho Menh (1337) 1 lan/tran (GetEquipInfo la static 1 tham so!)
    g.emit("Ldsfld", f_ghm_tex); g.stloc(L["p_tex"])
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "ghm_ic_try")
    g.ldloc(L["p_tex"]); g.call(m_obj_bool, 1); g.branch("Brtrue", "ghm_ic_ok")
    g.label("ghm_ic_try")
    g.ldloc(L["now"]); g.emit("Ldsfld", f_fight_t0); g.emit("Sub"); g.ldc_r4(1.5); g.emit("Clt"); g.branch("Brtrue", "ghm_ic_ok")
    g.emit("Ldsfld", f_ghm_try); g.ldloc(L["frame"]); g.emit("Sub"); g.ldc_i4(0); g.emit("Clt"); g.branch("Brfalse", "ghm_ic_ok")
    g.ldloc(L["frame"]); g.ldc_i4(90); g.emit("Add"); g.emit("Stsfld", f_ghm_try)
    g.ldc_i4(1337); g.call(m_beq_info, 1); g.stloc(L["sk_obj"])
    g.ldloc(L["sk_obj"]); g.branch("Brfalse", "ghm_ic_ok")
    g.ldloc(L["sk_obj"]); g.emit("Ldfld", f_ceq_icon); g.stloc(L["sk_path"])
    g.ldloc(L["sk_path"]); g.branch("Brfalse", "ghm_ic_ok")
    g.ldloc(L["sk_path"]); g.ldc_i4(1); g.ldc_i4(0); g.call(m_cui_prefab, 3); g.stloc(L["p_pf"])
    g.ldloc(L["p_pf"]); g.branch("Brfalse", "ghm_ic_ok")
    g.ldloc(L["p_pf"]); g.call(m_cui_spr, 1); g.stloc(L["p_spr"])
    g.ldloc(L["p_spr"]); g.branch("Brfalse", "ghm_ic_ok")
    g.ldloc(L["p_spr"]); g.call(m_spr_tex, 1); g.stloc(L["p_tex"])
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "ghm_ic_ok")
    g.ldloc(L["p_tex"]); g.call(m_tex_w, 1); g.stloc(L["p_tw"])
    g.ldloc(L["p_tex"]); g.call(m_tex_h, 1); g.stloc(L["p_th"])
    g.ldloc(L["p_tw"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", "ghm_ic_ok")
    g.ldloc(L["p_th"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", "ghm_ic_ok")
    g.ldloc(L["p_spr"]); g.call(m_spr_trect, 1); g.stloc(L["p_rect"])
    emit_calc_uv()
    g.ldloc(L["p_tex"]); g.emit("Stsfld", f_ghm_tex)
    g.ldloc(L["p_uv"]); g.emit("Stsfld", f_ghm_uv)
    g.label("ghm_ic_ok")
    by_qs = ("add", ("mul", ("i", L["sh"]), 0.42), 4.0)
    g.ldloc(L["now"]); g.emit("Ldsfld", f_swap_cd); g.emit("Clt"); g.branch("Brtrue", "qsw_dim")
    draw_tex_static(f_tex_disc, bx_qs, by_qs, 44.0, 44.0, (0.02, 0.03, 0.05, 0.94))
    g.emit("Ldsfld", f_ghm_tex); g.stloc(L["p_tex"])
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "qsw_fb_on")
    g.ldloc(L["p_tex"]); g.call(m_obj_bool, 1); g.branch("Brfalse", "qsw_fb_on")
    g.emit("Ldsfld", f_ghm_uv); g.stloc(L["p_uv"])
    D.set_color((1.0, 1.0, 1.0, 1.0))
    D.tex_coords(("add", bx_qs, 5.0), ("add", by_qs, 5.0), 34.0, 34.0, L["p_tex"], L["p_uv"])
    g.branch("Br", "qsw_ring_on")
    g.label("qsw_fb_on")
    D.label(bx_qs, by_qs, 44.0, 44.0, "GHM", L["st_hp"], (1.0, 0.88, 0.56, 1.0))
    g.label("qsw_ring_on")
    draw_tex_static(f_tex_ring, bx_qs, by_qs, 44.0, 44.0, (0.02, 0.03, 0.05, 0.98))
    draw_tex_static(f_tex_ring_thin, bx_qs, by_qs, 44.0, 44.0, (1.0, 0.78, 0.36, 0.96))
    g.branch("Br", "qswap_draw_done")
    g.label("qsw_dim")
    draw_tex_static(f_tex_disc, bx_qs, by_qs, 44.0, 44.0, (0.02, 0.03, 0.05, 0.42))
    g.emit("Ldsfld", f_ghm_tex); g.stloc(L["p_tex"])
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "qsw_fb_dim")
    g.ldloc(L["p_tex"]); g.call(m_obj_bool, 1); g.branch("Brfalse", "qsw_fb_dim")
    g.emit("Ldsfld", f_ghm_uv); g.stloc(L["p_uv"])
    D.set_color((1.0, 1.0, 1.0, 0.38))
    D.tex_coords(("add", bx_qs, 5.0), ("add", by_qs, 5.0), 34.0, 34.0, L["p_tex"], L["p_uv"])
    g.branch("Br", "qsw_ring_dim")
    g.label("qsw_fb_dim")
    D.label(bx_qs, by_qs, 44.0, 44.0, "GHM", L["st_hp"], (1.0, 0.88, 0.56, 0.42))
    g.label("qsw_ring_dim")
    draw_tex_static(f_tex_ring, bx_qs, by_qs, 44.0, 44.0, (0.02, 0.03, 0.05, 0.45))
    draw_tex_static(f_tex_ring_thin, bx_qs, by_qs, 44.0, 44.0, (1.0, 0.78, 0.36, 0.38))
    g.label("qswap_draw_done")

    # ---- Ve nut noi Trung Tri tron (anh Trung Tri that cua game, bat=ro / tat=mo) ----
    g.emit("Ldsfld", f_has_host); g.branch("Brfalse", "sm_btn_done")
    g.ldloc(L["esp"]); g.branch("Brtrue", "sm_btn_chk")
    g.ldloc(L["osmite"]); g.branch("Brfalse", "sm_btn_done")
    g.label("sm_btn_chk")
    g.call(m_sbsys_has, 0); g.branch("Brfalse", "sm_btn_done")
    # Lazy-load icon Trung Tri (80104) 1 lan/tran
    g.emit("Ldsfld", f_smite_tex); g.stloc(L["p_tex"])
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "sm_ic_try")
    g.ldloc(L["p_tex"]); g.call(m_obj_bool, 1); g.branch("Brtrue", "sm_ic_ok")
    g.label("sm_ic_try")
    g.ldloc(L["now"]); g.emit("Ldsfld", f_fight_t0); g.emit("Sub"); g.ldc_r4(1.5); g.emit("Clt"); g.branch("Brtrue", "sm_ic_ok")
    g.emit("Ldsfld", f_smite_try); g.ldloc(L["frame"]); g.emit("Sub"); g.ldc_i4(0); g.emit("Clt"); g.branch("Brfalse", "sm_ic_ok")
    g.ldloc(L["frame"]); g.ldc_i4(90); g.emit("Add"); g.emit("Stsfld", f_smite_try)
    # Uu tien doc icon that tu SkillSlot[5] cua HostPlayer neu dang mang Trung Tri
    g.emit("Ldsfld", f_host_actor); g.branch("Brfalse", "sm_ic_fb80104")
    g.emit("Ldsfld", f_host_actor); g.emit("Ldfld", f_skctrl); g.stloc(L["skc"])
    g.ldloc(L["skc"]); g.branch("Brfalse", "sm_ic_fb80104")
    g.ldloc(L["skc"]); g.emit("Ldfld", f_skarr); g.stloc(L["ska"])
    g.ldloc(L["ska"]); g.branch("Brfalse", "sm_ic_fb80104")
    g.ldloc(L["ska"]); g.emit("Ldlen"); g.emit("Conv_I4"); g.ldc_i4(6); g.emit("Clt"); g.branch("Brtrue", "sm_ic_fb80104")
    g.ldloc(L["ska"]); g.ldc_i4(5); g.emit("Ldelem_Ref"); g.stloc(L["sks"])
    g.ldloc(L["sks"]); g.branch("Brfalse", "sm_ic_fb80104")
    g.ldloc(L["sks"]); g.call(m_slot_id, 1); g.stloc(L["sk_id"])
    for smid in (80104, 80116, 80117, 80118):
        g.ldloc(L["sk_id"]); g.ldc_i4(smid); g.emit("Ceq"); g.branch("Brtrue", "sm_ic_host_slot")
    g.branch("Br", "sm_ic_fb80104")
    g.label("sm_ic_host_slot")
    g.ldloc(L["sks"]); g.emit("Ldfld", f_slot_initcfg); g.stloc(L["sk_cfg"])
    g.ldloc(L["sk_cfg"]); g.branch("Brfalse", "sm_ic_fb80104")
    emit_load_skill_icon("smbtn", have_id=True)
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "sm_ic_fb80104")
    g.ldloc(L["p_tex"]); g.emit("Stsfld", f_smite_tex)
    g.ldloc(L["p_uv"]); g.emit("Stsfld", f_smite_uv)
    g.branch("Br", "sm_ic_ok")
    g.label("sm_ic_fb80104")
    g.emit("Ldsfld", f_cui_addeddir); g.ldstr("80104"); g.call(m_concat, 2); g.stloc(L["sk_path"])
    g.ldloc(L["sk_path"]); g.ldc_i4(1); g.ldc_i4(0); g.call(m_cui_prefab, 3); g.stloc(L["p_pf"])
    g.ldloc(L["p_pf"]); g.branch("Brtrue", "sm_ic_pf")
    g.ldstr("80104"); g.call(m_tc_icon, 1); g.stloc(L["sk_path"])
    g.ldloc(L["sk_path"]); g.branch("Brfalse", "sm_ic_ok")
    g.ldloc(L["sk_path"]); g.ldc_i4(1); g.ldc_i4(0); g.call(m_cui_prefab, 3); g.stloc(L["p_pf"])
    g.ldloc(L["p_pf"]); g.branch("Brfalse", "sm_ic_ok")
    g.label("sm_ic_pf")
    g.ldloc(L["p_pf"]); g.call(m_cui_spr, 1); g.stloc(L["p_spr"])
    g.ldloc(L["p_spr"]); g.branch("Brfalse", "sm_ic_ok")
    g.ldloc(L["p_spr"]); g.call(m_spr_tex, 1); g.stloc(L["p_tex"])
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "sm_ic_ok")
    g.ldloc(L["p_tex"]); g.call(m_tex_w, 1); g.stloc(L["p_tw"])
    g.ldloc(L["p_tex"]); g.call(m_tex_h, 1); g.stloc(L["p_th"])
    g.ldloc(L["p_tw"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", "sm_ic_ok")
    g.ldloc(L["p_th"]); g.ldc_i4(1); g.emit("Clt"); g.branch("Brtrue", "sm_ic_ok")
    g.ldloc(L["p_spr"]); g.call(m_spr_trect, 1); g.stloc(L["p_rect"])
    emit_calc_uv()
    g.ldloc(L["p_tex"]); g.emit("Stsfld", f_smite_tex)
    g.ldloc(L["p_uv"]); g.emit("Stsfld", f_smite_uv)
    g.label("sm_ic_ok")
    by_sm = ("sub", ("mul", ("i", L["sh"]), 0.42), 52.0)
    g.ldloc(L["osmite"]); g.branch("Brfalse", "sm_btn_off")
    draw_tex_static(f_tex_disc, bx_qs, by_sm, 44.0, 44.0, (0.02, 0.03, 0.05, 0.94))
    g.emit("Ldsfld", f_smite_tex); g.stloc(L["p_tex"])
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "sm_fb_on")
    g.ldloc(L["p_tex"]); g.call(m_obj_bool, 1); g.branch("Brfalse", "sm_fb_on")
    g.emit("Ldsfld", f_smite_uv); g.stloc(L["p_uv"])
    D.set_color((1.0, 1.0, 1.0, 1.0))
    D.tex_coords(("add", bx_qs, 5.0), ("add", by_sm, 5.0), 34.0, 34.0, L["p_tex"], L["p_uv"])
    g.branch("Br", "sm_ring_on")
    g.label("sm_fb_on")
    D.label(bx_qs, by_sm, 44.0, 44.0, "T.Trị", L["st_hp"], (0.76, 1.0, 0.86, 1.0))
    g.label("sm_ring_on")
    draw_tex_static(f_tex_ring, bx_qs, by_sm, 44.0, 44.0, (0.02, 0.03, 0.05, 0.98))
    draw_tex_static(f_tex_ring_thin, bx_qs, by_sm, 44.0, 44.0, (0.20, 0.92, 0.56, 0.96))
    g.branch("Br", "sm_btn_done")
    g.label("sm_btn_off")
    draw_tex_static(f_tex_disc, bx_qs, by_sm, 44.0, 44.0, (0.02, 0.03, 0.05, 0.42))
    g.emit("Ldsfld", f_smite_tex); g.stloc(L["p_tex"])
    g.ldloc(L["p_tex"]); g.branch("Brfalse", "sm_fb_off")
    g.ldloc(L["p_tex"]); g.call(m_obj_bool, 1); g.branch("Brfalse", "sm_fb_off")
    g.emit("Ldsfld", f_smite_uv); g.stloc(L["p_uv"])
    D.set_color((1.0, 1.0, 1.0, 0.36))
    D.tex_coords(("add", bx_qs, 5.0), ("add", by_sm, 5.0), 34.0, 34.0, L["p_tex"], L["p_uv"])
    g.branch("Br", "sm_ring_off")
    g.label("sm_fb_off")
    D.label(bx_qs, by_sm, 44.0, 44.0, "T.Trị", L["st_hp"], (0.82, 0.86, 0.92, 0.40))
    g.label("sm_ring_off")
    draw_tex_static(f_tex_ring, bx_qs, by_sm, 44.0, 44.0, (0.02, 0.03, 0.05, 0.45))
    draw_tex_static(f_tex_ring_thin, bx_qs, by_sm, 44.0, 44.0, (0.65, 0.72, 0.82, 0.36))
    g.label("sm_btn_done")

    g.label("esp_done")

    # =====================================================================
    # =====================================================================
    # 3) VE MENU — BENTO v8 (900x460, pure GUI.DrawTexture(2) + GUI.Label)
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

    def s_tex(vx, vy, vw, vh, tex_static, col=(1.0, 1.0, 1.0, 1.0)):
        D.set_color(col)
        for _v in (X(vx), Y(vy), S(vw), S(vh)):
            D.val(_v)
        g.newobj(m_rect_ctor, 4)
        g.emit("Ldsfld", tex_static)
        g.call(m_gui_drawtex, 2)

    def s_label(vx, vy, vw, vh, txt, st, col):
        D.label(X(vx), Y(vy), S(vw), S(vh), txt, st, col)

    def s_label_var(vx, vy, vw, vh, loc, st, col):
        D.label_var(X(vx), Y(vy), S(vw), S(vh), loc, st, col)

    g.ldloc(L["omenu"])
    g.branch("Brfalse", "menu_done")

    # ---- Lazy-load Bento v8 menu textures ONLY on first open (0 hitch in-match when menu closed) ----
    g.emit("Ldsfld", f_ui_tex_init)
    g.branch("Brtrue", "uitex_ok")
    for _b64_key, _fid_name in _TEX_FIELDS:
        if _b64_key == "badge_b64":
            continue
        _fid = globals()[_fid_name]
        g.ldc_i4(2); g.ldc_i4(2); g.ldc_i4(4); g.ldc_i4(0); g.newobj(m_tex2d_ctor, 4); g.stloc(L["ui_tex"])
        g.ldloc(L["ui_tex"])
        g.ldstr(_emb[_b64_key]); g.call(m_b64, 1)
        g.call(m_loadimg, 2); g.emit("Pop")
        g.ldloc(L["ui_tex"]); g.emit("Stsfld", _fid)
    g.ldc_i4(1); g.emit("Stsfld", f_ui_tex_init)
    g.label("uitex_ok")

    # palette
    C_TXT = (1.0, 0.957, 0.91, 1.0)
    C_TXT2 = (1.0, 0.949, 0.91, 1.0)
    C_SUB = (0.96, 0.75, 0.61, 0.68)
    C_DARK = (0.129, 0.024, 0.016, 1.0)
    C_ACC = (1.0, 0.835, 0.588, 1.0)
    C_ORG = (1.0, 0.722, 0.439, 0.95)
    C_OFFT = (0.86, 0.79, 0.75, 0.86)
    C_DIMT = (0.89, 0.76, 0.71, 0.74)
    C_LED = (1.0, 0.706, 0.329, 1.0)
    C_LEDG = (1.0, 0.706, 0.329, 0.24)
    C_LEDOFF = (1.0, 1.0, 1.0, 0.20)
    C_PILLTXT = (1.0, 0.886, 0.588, 1.0)
    C_CAPT = (0.92, 0.77, 0.70, 0.55)
    C_GREEN = (0.204, 0.827, 0.6, 1.0)

    # ---- 0) Dock tab pill: tinh target + lerp theo Time.unscaledDeltaTime ----
    g.ldloc(L["tab"]); g.branch("Brfalse", "tp_t0")
    g.ldc_r4(296.0); g.stloc(L["anim_f"]); g.ldc_r4(102.0); g.stloc(L["pp_t"])
    g.ldloc(L["tab"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brtrue", "tp_calc_done")
    g.ldc_r4(398.0); g.stloc(L["anim_f"]); g.ldc_r4(100.0); g.stloc(L["pp_t"])
    g.ldloc(L["tab"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brtrue", "tp_calc_done")
    g.ldc_r4(498.0); g.stloc(L["anim_f"]); g.ldc_r4(100.0); g.stloc(L["pp_t"])
    g.ldloc(L["tab"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brtrue", "tp_calc_done")
    g.ldc_r4(598.0); g.stloc(L["anim_f"]); g.ldc_r4(90.0); g.stloc(L["pp_t"])
    g.branch("Br", "tp_calc_done")
    g.label("tp_t0")
    g.ldc_r4(210.0); g.stloc(L["anim_f"]); g.ldc_r4(86.0); g.stloc(L["pp_t"])
    g.label("tp_calc_done")
    g.emit("Ldsfld", f_tab_ready); g.branch("Brtrue", "tp_anim")
    g.ldloc(L["anim_f"]); g.emit("Stsfld", f_tab_x)
    g.ldloc(L["pp_t"]); g.emit("Stsfld", f_tab_w)
    g.ldc_i4(1); g.emit("Stsfld", f_tab_ready)
    g.branch("Br", "tp_anim_done")
    g.label("tp_anim")
    g.call(m_unscaled_dt, 0); g.ldc_r4(13.0); g.emit("Mul"); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldc_r4(1.0); g.emit("Cgt"); g.branch("Brfalse", "tp_k_ok")
    g.ldc_r4(1.0); g.stloc(L["tmpf"])
    g.label("tp_k_ok")
    g.emit("Ldsfld", f_tab_x); g.ldloc(L["anim_f"]); g.emit("Ldsfld", f_tab_x); g.emit("Sub")
    g.ldloc(L["tmpf"]); g.emit("Mul"); g.emit("Add"); g.emit("Stsfld", f_tab_x)
    g.emit("Ldsfld", f_tab_w); g.ldloc(L["pp_t"]); g.emit("Ldsfld", f_tab_w); g.emit("Sub")
    g.ldloc(L["tmpf"]); g.emit("Mul"); g.emit("Add"); g.emit("Stsfld", f_tab_w)
    g.label("tp_anim_done")

    # ---- 1) Floating Command Dock (y 4..54) ----
    s_tex(0, 4, 900, 50, f_tex_dock)
    s_tex(10, 11, 36, 36, f_tex_orb)
    s_label(52, 4, 140, 50, "Koi Cheat", L["st_brand"], (1.0, 0.965, 0.925, 1.0))
    s_tex(210, 12, 486, 34, f_tex_nav)
    s_tex(("sf", f_tab_x), 15, ("sf", f_tab_w), 28, f_tex_pill)

    TABS = (
        ("Chính", 86, f_ico_eye, 210),
        ("Trang phục", 102, f_ico_skin, 296),
        ("Quái rừng", 100, f_ico_shield, 398),
        ("Mở rộng", 100, f_ico_plus, 498),
        ("Cài đặt", 90, f_ico_gear, 598),
    )
    for i, (ntxt, nw, nico, nx) in enumerate(TABS):
        g.ldloc(L["tab"]); g.ldc_i4(i); g.emit("Ceq"); g.branch("Brfalse", f"nt{i}_ina")
        s_tex(nx + 11, 22, 14, 14, nico, C_DARK)
        s_label(nx + 29, 12, nw - 33, 34, ntxt, L["st_tabl"], C_DARK)
        g.branch("Br", f"nt{i}_dn")
        g.label(f"nt{i}_ina")
        icol = (1.0, 0.808, 0.588, 0.82) if i == 3 else (0.949, 0.831, 0.776, 0.88)
        s_tex(nx + 11, 22, 14, 14, nico, icol)
        s_label(nx + 29, 12, nw - 33, 34, ntxt, L["st_tabl"], icol)
        g.label(f"nt{i}_dn")

    s_tex(763, 16, 88, 26, f_tex_fps)
    s_tex(771, 25, 8, 8, f_tex_disc, C_GREEN)
    s_label(782, 16, 66, 26, "120 FPS", L["st_fps"], (1.0, 0.89, 0.722, 1.0))
    s_tex(858, 12, 34, 34, f_tex_close)
    s_label(858, 12, 34, 34, "×", L["st_x"], (1.0, 0.847, 0.824, 1.0))

    # ---- 2) Totem trai (x 0..236, y 66..456) ----
    s_tex(0, 66, 236, 390, f_tex_totem)
    g.ldloc(L["esp"]); g.branch("Brtrue", "totem_art_ok")
    s_fill(0, 66, 236, 390, (0.024, 0.010, 0.012, 0.38))
    g.label("totem_art_ok")
    s_tex(14, 80, 58, 22, f_tex_badge)
    s_label(14, 80, 58, 22, "1.64.1", L["st_badge"], C_PILLTXT)

    g.ldloc(L["esp"]); g.branch("Brfalse", "totem_master_off")
    s_tex(14, 331, 208, 56, f_tex_master_on)
    s_label(27, 335, 150, 22, "Vẽ ESP Tổng", L["st_master"], C_DARK)
    s_label(27, 355, 150, 16, "Hiển thị toàn bản đồ", L["st_masters"], (0.129, 0.024, 0.016, 0.84))
    s_tex(169, 349, 40, 20, f_tex_pill_dark)
    s_label(169, 349, 40, 20, "BẬT", L["st_tinyt"], C_PILLTXT)
    g.branch("Br", "totem_master_done")
    g.label("totem_master_off")
    s_tex(14, 331, 208, 56, f_tex_master_off)
    s_label(27, 335, 150, 22, "Vẽ ESP Tổng", L["st_master"], (0.973, 0.898, 0.855, 1.0))
    s_label(27, 355, 150, 16, "Đã tạm tắt ESP", L["st_masters"], (0.80, 0.72, 0.68, 0.9))
    s_tex(169, 349, 40, 20, f_tex_pill_dark)
    s_label(169, 349, 40, 20, "TẮT", L["st_tinyt"], (0.76, 0.69, 0.65, 0.92))
    g.label("totem_master_done")

    # Mini 1: Minimap (x 14..114, y 396..442)
    g.ldloc(L["omm"]); g.branch("Brfalse", "mini_mm_off")
    s_tex(14, 396, 100, 46, f_tex_mini_on)
    s_label(24, 400, 74, 18, "Minimap", L["st_smallb"], C_TXT2)
    s_tex(93, 402, 14, 14, f_tex_disc, C_LEDG)
    s_tex(96, 405, 8, 8, f_tex_disc, C_LED)
    s_label(24, 419, 80, 14, "Đang bật", L["st_masters"], C_ORG)
    g.branch("Br", "mini_mm_done")
    g.label("mini_mm_off")
    s_tex(14, 396, 100, 46, f_tex_mini_off)
    s_label(24, 400, 74, 18, "Minimap", L["st_smallb"], (0.85, 0.78, 0.74, 0.85))
    s_tex(96, 405, 8, 8, f_tex_disc, C_LEDOFF)
    s_label(24, 419, 80, 14, "Đã tắt", L["st_masters"], (0.72, 0.62, 0.58, 0.85))
    g.label("mini_mm_done")

    # Mini 2: Icon Tron (x 122..222, y 396..442)
    g.ldloc(L["oicon"]); g.branch("Brfalse", "mini_ic_off")
    s_tex(122, 396, 100, 46, f_tex_mini_on)
    s_label(132, 400, 74, 18, "Icon Tròn", L["st_smallb"], C_TXT2)
    s_tex(201, 402, 14, 14, f_tex_disc, C_LEDG)
    s_tex(204, 405, 8, 8, f_tex_disc, C_LED)
    s_label(132, 419, 80, 14, "Viền mảnh", L["st_masters"], C_ORG)
    g.branch("Br", "mini_ic_done")
    g.label("mini_ic_off")
    s_tex(122, 396, 100, 46, f_tex_mini_off)
    s_label(132, 400, 74, 18, "Icon Tròn", L["st_smallb"], (0.85, 0.78, 0.74, 0.85))
    s_tex(204, 405, 8, 8, f_tex_disc, C_LEDOFF)
    s_label(132, 419, 80, 14, "Kiểu vuông", L["st_masters"], (0.72, 0.62, 0.58, 0.85))
    g.label("mini_ic_done")

    # ---- tile helper (130x86) ----
    def emit_tile(pfx, tx, ty, on_loc, name, sub, ico):
        if on_loc is None:
            s_tex(tx, ty, 130, 86, f_tex_tile_off)
            s_tex(tx + 12, ty + 12, 26, 26, f_tex_icobox)
            s_tex(tx + 17, ty + 17, 16, 16, ico, (0.92, 0.76, 0.70, 0.48))
            s_tex(tx + 110, ty + 21, 8, 8, f_tex_disc, C_LEDOFF)
            s_label(tx + 12, ty + 46, 108, 18, name, L["st_tile"], (0.82, 0.76, 0.72, 0.72))
            s_label(tx + 12, ty + 63, 112, 14, sub, L["st_sub"], (0.86, 0.70, 0.62, 0.50))
            return
        g.ldloc(L[on_loc]); g.branch("Brfalse", pfx + "_off")
        s_tex(tx, ty, 130, 86, f_tex_tile_on)
        s_tex(tx + 12, ty + 12, 26, 26, f_tex_icobox)
        s_tex(tx + 17, ty + 17, 16, 16, ico, (1.0, 0.827, 0.533, 1.0))
        s_tex(tx + 108, ty + 19, 12, 12, f_tex_disc, C_LEDG)
        s_tex(tx + 110, ty + 21, 8, 8, f_tex_disc, C_LED)
        s_label(tx + 12, ty + 46, 108, 18, name, L["st_tile"], (1.0, 0.953, 0.91, 1.0))
        s_label(tx + 12, ty + 63, 112, 14, sub, L["st_sub"], C_SUB)
        g.branch("Br", pfx + "_dn")
        g.label(pfx + "_off")
        s_tex(tx, ty, 130, 86, f_tex_tile_off)
        s_tex(tx + 12, ty + 12, 26, 26, f_tex_icobox)
        s_tex(tx + 17, ty + 17, 16, 16, ico, (0.95, 0.80, 0.72, 0.58))
        s_tex(tx + 110, ty + 21, 8, 8, f_tex_disc, C_LEDOFF)
        s_label(tx + 12, ty + 46, 108, 18, name, L["st_tile"], C_OFFT)
        s_label(tx + 12, ty + 63, 112, 14, sub, L["st_sub"], (0.90, 0.72, 0.60, 0.56))
        g.label(pfx + "_dn")

    def tile_x(idx):
        return 262 + (idx % 3) * 140

    def tile_y(idx):
        return 112 + (idx // 3) * 96

    # ---- switch row helper (174x40 right, 412x40 settings wide) ----
    def emit_sw_row(pfx, rx, ry, rw, on_loc, label_txt, wide=False):
        swx = rx + rw - 11 - 34
        tex_on = f_tex_roww_on if wide else f_tex_row_on
        tex_off = f_tex_roww_off if wide else f_tex_row_off
        g.ldloc(L[on_loc]); g.branch("Brfalse", pfx + "_off")
        s_tex(rx, ry, rw, 40, tex_on)
        s_label(rx + 12, ry, rw - 64, 40, label_txt, L["st_bold"], (1.0, 0.949, 0.91, 1.0))
        s_tex(swx, ry + 10, 34, 19, f_tex_sw_on)
        s_tex(swx + 17, ry + 12, 15, 15, f_tex_disc, (1.0, 0.98, 0.94, 1.0))
        g.branch("Br", pfx + "_dn")
        g.label(pfx + "_off")
        s_tex(rx, ry, rw, 40, tex_off)
        s_label(rx + 12, ry, rw - 64, 40, label_txt, L["st_lbl"], C_DIMT)
        s_tex(swx, ry + 10, 34, 19, f_tex_sw_off)
        s_tex(swx + 2, ry + 12, 15, 15, f_tex_disc, (0.48, 0.43, 0.43, 0.92))
        g.label(pfx + "_dn")

    # =====================================================================
    # TAB 0: Chinh
    # =====================================================================
    g.ldloc(L["tab"]); g.branch("Brtrue", "m_not_tab0")

    # Combat card (x 246..690, y 66..312)
    s_tex(246, 66, 444, 246, f_tex_combat)
    s_label(262, 76, 220, 24, "Hiển thị chiến đấu", L["st_colhdr"], C_TXT)
    # pagination pill
    s_tex(544, 76, 130, 26, f_tex_pill_dark)
    s_tex(547, 78, 22, 22, f_tex_navcirc)
    s_label(547, 78, 22, 22, "‹", L["st_camstep"], (1.0, 0.835, 0.588, 0.45))
    g.ldc_r4(0.45); g.stloc(L["press_a"])
    g.emit("Ldsfld", f_page); g.ldc_i4(1); g.emit("Cgt"); g.branch("Brfalse", "pg_l_vis")
    s_label(547, 78, 22, 22, "‹", L["st_camstep"], C_ACC)
    g.label("pg_l_vis")
    g.emit("Ldsfld", f_page); g.ldc_i4(1); g.emit("Cgt"); g.branch("Brtrue", "pg_txt2")
    s_label(571, 76, 76, 26, "Trang 1 / 2", L["st_tinyt"], (1.0, 0.89, 0.722, 1.0))
    g.branch("Br", "pg_txt_done")
    g.label("pg_txt2")
    s_label(571, 76, 76, 26, "Trang 2 / 2", L["st_tinyt"], (1.0, 0.89, 0.722, 1.0))
    g.label("pg_txt_done")
    s_tex(649, 78, 22, 22, f_tex_navcirc)
    s_label(649, 78, 22, 22, "›", L["st_camstep"], (1.0, 0.835, 0.588, 0.45))
    g.emit("Ldsfld", f_page); g.ldc_i4(2); g.emit("Clt"); g.branch("Brfalse", "pg_r_vis")
    s_label(649, 78, 22, 22, "›", L["st_camstep"], C_ACC)
    g.label("pg_r_vis")

    g.emit("Ldsfld", f_page); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "page2_draw")
    CT_S = (
        ("obox", "Hộp 4 góc", "Khung L mảnh", f_ico_box),
        ("ohp", "Thanh máu", "Cảnh báo thấp", f_ico_hp),
        ("oring", "Vòng 3D", "Chân tường mượt", f_ico_ring),
        ("ocd", "Hồi chiêu", "S1 · S2 · S3", f_ico_cd),
        ("osum", "Bổ trợ HUD", "Dải giữa trên", f_ico_sum),
        ("owarn", "Cảnh báo", "Địch ngoài màn", f_ico_warn),
    )
    for idx, (locn, tname, tsub, tico) in enumerate(CT_S):
        emit_tile(f"ct{idx}", tile_x(idx), tile_y(idx), locn, tname, tsub, tico)
    g.branch("Br", "page_draw_done")
    g.label("page2_draw")
    CT_P2 = (
        ("otower", "Tầm trụ", "Cảnh báo trụ địch", f_ico_shield),
        ("ojtmr", "Đếm bùa", "90s · 120s · 180s", f_ico_cd),
        ("oline", "Đường kẻ gank", "Nối chân tới địch", f_ico_warn),
        ("orecall", "Biến về 8s", "Thanh đếm về nhà", f_ico_box),
        ("oequip", "Đồ bảo mệnh", "GHM · BS · LĐM · TNT", f_ico_sum),
        ("ogult", "Cảnh báo Ulti", "Chiêu cuối toàn map", f_ico_extra),
    )
    for idx, (locn, tname, tsub, tico) in enumerate(CT_P2):
        emit_tile(f"ctp{idx}", tile_x(idx), tile_y(idx), locn, tname, tsub, tico)
    g.label("page_draw_done")

    # Camera card (x 246..690, y 322..450)
    s_tex(246, 322, 444, 128, f_tex_cam)
    s_label(262, 332, 112, 22, "Tầm nhìn Camera", L["st_tothdr"], (1.0, 0.95, 0.90, 1.0))
    for idx, zv in enumerate((1.0, 1.4, 1.6, 1.8)):
        sx = 376 + idx * 39
        # |zoom - zv| < 0.04
        g.ldloc(L["cam_zoom"]); g.ldc_r4(zv); g.emit("Sub"); g.stloc(L["tmpf"])
        g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", f"stp{idx}_abs")
        g.ldloc(L["tmpf"]); g.emit("Neg"); g.stloc(L["tmpf"])
        g.label(f"stp{idx}_abs")
        g.ldloc(L["tmpf"]); g.ldc_r4(0.04); g.emit("Clt"); g.branch("Brfalse", f"stp{idx}_off")
        s_tex(sx, 333, 34, 22, f_tex_step_on)
        s_label(sx, 333, 34, 22, f"{zv:.1f}x", L["st_camstep"], (1.0, 0.90, 0.72, 1.0))
        g.branch("Br", f"stp{idx}_dn")
        g.label(f"stp{idx}_off")
        s_tex(sx, 333, 34, 22, f_tex_step_off)
        s_label(sx, 333, 34, 22, f"{zv:.1f}x", L["st_camstep"], (0.91, 0.77, 0.70, 0.86))
        g.label(f"stp{idx}_dn")
    # Cache zoom_str ("1.60x") only when cam_zoom changes (0 per-frame GC alloc)
    g.emit("Ldsfld", f_zoom_str); g.branch("Brfalse", "zstr_build")
    g.ldloc(L["cam_zoom"]); g.emit("Ldsfld", f_prev_zoom); g.emit("Ceq"); g.branch("Brtrue", "zstr_ok")
    g.label("zstr_build")
    g.ldloc(L["cam_zoom"]); g.emit("Stsfld", f_prev_zoom)
    g.ldloc(L["cam_zoom"]); g.ldc_r4(100.0); g.emit("Mul"); g.ldc_r4(0.5); g.emit("Add"); g.emit("Conv_I4"); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(100); g.emit("Div"); g.call(m_i2s, 1); g.ldstr("."); g.call(m_concat, 2); g.stloc(L["zoom_str"])
    g.ldloc(L["tmp"]); g.ldc_i4(100); g.emit("Rem"); g.stloc(L["tmp"])
    g.ldloc(L["tmp"]); g.ldc_i4(10); g.emit("Clt"); g.branch("Brfalse", "zstr_pad_ok")
    g.ldloc(L["zoom_str"]); g.ldstr("0"); g.call(m_concat, 2); g.stloc(L["zoom_str"])
    g.label("zstr_pad_ok")
    g.ldloc(L["zoom_str"]); g.ldloc(L["tmp"]); g.call(m_i2s, 1); g.ldstr("x"); g.call(m_concat3, 3)
    g.emit("Stsfld", f_zoom_str)
    g.label("zstr_ok")
    g.emit("Ldsfld", f_zoom_str); g.stloc(L["zoom_str"])
    s_tex(610, 331, 64, 24, f_tex_campill)
    s_label_var(610, 331, 64, 24, L["zoom_str"], L["st_campill"], C_DARK)
    # slider
    s_fill(262, 383, 412, 6, (0.20, 0.10, 0.12, 0.90))
    g.ldloc(L["cam_zoom"]); g.ldc_r4(1.0); g.emit("Sub"); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brfalse", "cam_sl_lo")
    g.ldc_r4(0.0); g.stloc(L["tmpf"])
    g.label("cam_sl_lo")
    g.ldloc(L["tmpf"]); g.ldc_r4(1.0); g.emit("Cgt"); g.branch("Brfalse", "cam_sl_hi")
    g.ldc_r4(1.0); g.stloc(L["tmpf"])
    g.label("cam_sl_hi")
    s_tex(262, 383, ("mul", ("l", L["tmpf"]), 412.0), 6, f_tex_gradh, (1.0, 1.0, 1.0, 1.0))
    g.ldc_r4(262.0); g.ldloc(L["tmpf"]); g.ldc_r4(412.0); g.emit("Mul"); g.emit("Add"); g.stloc(L["xx"])
    cx_s = ("l", L["xx"])
    s_tex(("sub", cx_s, 9.0), 377.0, 18.0, 18.0, f_tex_disc, (1.0, 0.55, 0.22, 0.32))
    s_tex(("sub", cx_s, 7.0), 379.0, 14.0, 14.0, f_tex_disc, (1.0, 0.55, 0.22, 1.0))
    s_tex(("sub", cx_s, 4.0), 382.0, 8.0, 8.0, f_tex_disc, (1.0, 0.97, 0.92, 1.0))
    s_label(262, 414, 100, 14, "Gốc 1.0x", L["st_captl"], C_CAPT)
    s_label(374, 414, 200, 14, "Khuyên dùng 1.6x", L["st_captc"], C_CAPT)
    s_label(574, 414, 100, 14, "Tối đa 2.0x", L["st_captr"], C_CAPT)

    # Right panel "Bo sung" (x 702..900, y 66..456)
    s_tex(702, 66, 198, 390, f_tex_right)
    s_label(714, 78, 100, 22, "Bổ sung", L["st_colhdr"], C_TXT)
    s_label(814, 78, 74, 22, "4 mục", L["st_secr"], (1.0, 0.76, 0.51, 0.74))
    emit_sw_row("aux0", 714, 110, 174, "oname", "Tên tướng")
    emit_sw_row("aux1", 714, 159, 174, "odist", "Khoảng cách")
    emit_sw_row("aux2", 714, 208, 174, "onovis", "Ẩn khi thấy")
    emit_sw_row("aux3", 714, 257, 174, "oline", "Đường kẻ gank")
    g.branch("Br", "tab_content_done")

    # =====================================================================
    # TAB 1: Trang phuc — chi 1 dong "Unlock Full Skin"
    # =====================================================================
    g.label("m_not_tab0")
    g.ldloc(L["tab"]); g.ldc_i4(1); g.emit("Ceq"); g.branch("Brfalse", "m_not_tab1")
    s_tex(246, 66, 444, 390, f_tex_tall)
    s_tex(262, 239, 412, 44, f_tex_wide)
    s_tex(396, 252, 18, 18, f_ico_skin, C_DARK)
    s_label(422, 239, 170, 44, "Unlock Full Skin", L["st_btnl"], C_DARK)
    g.branch("Br", "tab_content_done")

    # =====================================================================
    # TAB 2: Quai rung
    # =====================================================================
    g.label("m_not_tab1")
    g.ldloc(L["tab"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brfalse", "m_not_tab2")
    s_tex(246, 66, 444, 390, f_tex_tall)
    s_label(262, 78, 240, 24, "Quái rừng & Mục tiêu", L["st_colhdr"], C_TXT)
    s_label(458, 78, 216, 22, "Đã xoá Máu Quái", L["st_secr"], (1.0, 0.835, 0.533, 0.85))
    BOSS_S = (
        ("omon", "ESP Quái rừng", "Khung quái lớn", f_ico_shield),
        ("ommm", "Minimap Quái", "Chấm vàng bản đồ", f_ico_ring),
        ("omnovis", "Ẩn khi thấy", "Chỉ vẽ trong sương", f_ico_box),
        ("omdist", "Khoảng cách", "Tính theo mét", f_ico_cd),
        ("omboss", "Chỉ quái lớn", "Rồng · Caesar · Bùa", f_ico_warn),
    )
    for idx, (locn, tname, tsub, tico) in enumerate(BOSS_S):
        emit_tile(f"bs{idx}", tile_x(idx), tile_y(idx), locn, tname, tsub, tico)
    emit_tile("bs5", tile_x(5), tile_y(5), "ojtmr", "Đếm hồi sinh", "90s · 120s · 180s", f_ico_extra)

    s_tex(702, 66, 198, 390, f_tex_right)
    s_label(714, 78, 150, 22, "Mục tiêu lớn", L["st_colhdr"], C_TXT)
    s_tex(714, 108, 174, 56, f_tex_row_on)
    s_label(726, 114, 150, 18, "Boss đang sống", L["st_bold"], (1.0, 0.886, 0.62, 1.0))
    g.emit("Ldsfld", f_boss_cnt); g.branch("Brfalse", "boss_ui_none")
    s_label(726, 134, 150, 16, "Đã xuất hiện · Trong rừng", L["st_tinyt"], C_GREEN)
    g.branch("Br", "boss_ui_done")
    g.label("boss_ui_none")
    s_label(726, 134, 150, 16, "Chưa phát hiện mục tiêu", L["st_tinyt"], C_ORG)
    g.label("boss_ui_done")
    s_tex(714, 174, 174, 56, f_tex_row_off)
    s_label(726, 180, 150, 18, "Đếm hồi sinh", L["st_bold"], C_TXT)
    g.emit("Ldsfld", f_jtmr_cnt); g.branch("Brfalse", "jtmr_ui_none")
    s_label(726, 200, 150, 16, "Đang đếm ngược trên Map", L["st_tinyt"], C_GREEN)
    g.branch("Br", "jtmr_ui_done")
    g.label("jtmr_ui_none")
    s_label(726, 200, 150, 16, "Chưa có bãi rừng chờ", L["st_tinyt"], C_ORG)
    g.label("jtmr_ui_done")
    g.branch("Br", "tab_content_done")

    # =====================================================================
    # TAB 3: Mo rong (Tuy chinh Co / Mau ESP + Cac chuc nang nang cao)
    # =====================================================================
    g.label("m_not_tab2")
    g.ldloc(L["tab"]); g.ldc_i4(3); g.emit("Ceq"); g.branch("Brfalse", "m_not_tab3")
    s_tex(246, 66, 444, 390, f_tex_tall)
    s_label(262, 78, 280, 24, "Mở rộng & Tuỳ chỉnh ESP", L["st_colhdr"], C_TXT)

    # Row 1: Co khung & chu ESP (0=0.85x, 1=1.0x, 2=1.2x)
    s_tex(262, 110, 412, 40, f_tex_roww_on)
    s_label(274, 110, 220, 40, "Cỡ khung & chữ ESP", L["st_bold"], C_TXT)
    g.ldloc(L["oesp_sc"]); g.branch("Brtrue", "t3_sc_n0")
    s_label(510, 110, 152, 40, "Nhỏ · 0.85x", L["st_secr"], C_ORG); g.branch("Br", "t3_sc_dn")
    g.label("t3_sc_n0")
    g.ldloc(L["oesp_sc"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brtrue", "t3_sc_2")
    s_label(510, 110, 152, 40, "Chuẩn · 1.0x", L["st_secr"], C_ACC); g.branch("Br", "t3_sc_dn")
    g.label("t3_sc_2")
    s_label(510, 110, 152, 40, "Lớn · 1.20x", L["st_secr"], C_GREEN)
    g.label("t3_sc_dn")

    # Row 2: Bang mau ESP (0=Xanh Bang, 1=Hoa Nguyet, 2=Tim Neon)
    s_tex(262, 159, 412, 40, f_tex_roww_on)
    s_label(274, 159, 220, 40, "Bảng màu ESP", L["st_bold"], C_TXT)
    g.ldloc(L["oesp_th"]); g.branch("Brtrue", "t3_th_n0")
    s_label(510, 159, 152, 40, "Xanh Băng", L["st_secr"], C_ACC); g.branch("Br", "t3_th_dn")
    g.label("t3_th_n0")
    g.ldloc(L["oesp_th"]); g.ldc_i4(2); g.emit("Ceq"); g.branch("Brtrue", "t3_th_2")
    s_label(510, 159, 152, 40, "Hỏa Nguyệt", L["st_secr"], C_ORG); g.branch("Br", "t3_th_dn")
    g.label("t3_th_2")
    s_label(510, 159, 152, 40, "Tím Neon", L["st_secr"], (0.78, 0.56, 1.0, 1.0))
    g.label("t3_th_dn")

    # 6 quick switch rows (2x3) cho cac chuc nang moi
    emit_sw_row("t3q0", 262, 218, 201, "ojtmr", "Đếm hồi sinh")
    emit_sw_row("t3q1", 473, 218, 201, "oequip", "Đồ bảo mệnh")
    emit_sw_row("t3q2", 262, 267, 201, "orecall", "Biến về 8s")
    emit_sw_row("t3q3", 473, 267, 201, "ogult", "Cảnh báo Ulti")
    emit_sw_row("t3q4", 262, 316, 201, "otower", "Tầm trụ địch")
    emit_sw_row("t3q5", 473, 316, 201, "oline", "Đường kẻ gank")
    emit_sw_row("t3q6", 262, 365, 201, "osmite", "Auto Trừng trị")
    emit_sw_row("t3q7", 473, 365, 201, "oqswap", "Bán đổi đồ")

    s_tex(702, 66, 198, 390, f_tex_right)
    s_label(714, 78, 150, 22, "Tính năng mới", L["st_colhdr"], C_TXT)
    s_label(714, 108, 174, 20, "• Đường kẻ gank & [HẠ!]", L["st_lbl"], (0.96, 0.84, 0.78, 0.86))
    s_label(714, 132, 174, 20, "• Đếm bùa/Rồng/Caesar", L["st_lbl"], (0.96, 0.84, 0.78, 0.86))
    s_label(714, 156, 174, 20, "• Biến về 8s & Global Ulti", L["st_lbl"], (0.96, 0.84, 0.78, 0.86))
    s_label(714, 180, 174, 20, "• GHM / BS / LĐM / TNT", L["st_lbl"], (0.96, 0.84, 0.78, 0.86))
    s_label(714, 204, 174, 20, "• Cảnh báo tầm trụ địch", L["st_lbl"], (0.96, 0.84, 0.78, 0.86))
    g.branch("Br", "tab_content_done")

    # =====================================================================
    # TAB 4: Cai dat
    # =====================================================================
    g.label("m_not_tab3")
    s_tex(246, 66, 444, 390, f_tex_tall)
    s_label(262, 78, 240, 24, "Cài đặt menu", L["st_colhdr"], C_TXT)
    # row 1: Vi tri menu (opos)
    s_tex(262, 110, 412, 40, f_tex_roww_off)
    g.ldloc(L["opos"]); g.branch("Brfalse", "cfg_pos_off")
    s_tex(262, 110, 412, 40, f_tex_roww_on)
    s_label(274, 110, 330, 40, "Vị trí menu (Lệch phải)", L["st_bold"], (1.0, 0.949, 0.91, 1.0))
    s_tex(629, 120, 34, 19, f_tex_sw_on)
    s_tex(646, 122, 15, 15, f_tex_disc, (1.0, 0.98, 0.94, 1.0))
    g.branch("Br", "cfg_pos_done")
    g.label("cfg_pos_off")
    s_label(274, 110, 330, 40, "Vị trí menu (Căn giữa)", L["st_lbl"], C_DIMT)
    s_tex(629, 120, 34, 19, f_tex_sw_off)
    s_tex(631, 122, 15, 15, f_tex_disc, (0.48, 0.43, 0.43, 0.92))
    g.label("cfg_pos_done")
    # row 2: An menu noi
    s_tex(262, 159, 412, 40, f_tex_roww_off)
    s_label(274, 159, 260, 40, "Ẩn menu nổi", L["st_lbl"], (0.93, 0.87, 0.83, 0.92))
    s_label(594, 159, 68, 40, "Bấm để ẩn", L["st_secr"], C_ORG)

    s_tex(702, 66, 198, 390, f_tex_right)
    s_label(714, 78, 150, 22, "Thông tin", L["st_colhdr"], C_TXT)
    s_label(714, 108, 174, 20, "Phiên bản game: 1.64.1", L["st_lbl"], (0.96, 0.84, 0.78, 0.76))
    s_label(714, 132, 174, 20, "Tần số quét: 120 FPS", L["st_lbl"], (0.96, 0.84, 0.78, 0.76))
    s_label(714, 156, 174, 20, "Bố cục: Bento v8", L["st_lbl"], (0.96, 0.84, 0.78, 0.76))

    g.label("tab_content_done")

    # ---- ha sang khoi chuc nang khi Vẽ ESP Tổng = TẮT ----
    g.ldloc(L["esp"]); g.branch("Brtrue", "dim_done")
    s_fill(246, 66, 654, 390, (0.020, 0.008, 0.012, 0.55))
    g.label("dim_done")

    # ---- hieu ung song sang tai diem nhan (shockwave ring) ----
    g.emit("Ldsfld", f_press_on); g.branch("Brfalse", "press_draw_done")
    g.call(m_unscaled_time, 0); g.emit("Ldsfld", f_press_t); g.emit("Sub"); g.stloc(L["tmpf"])
    g.ldloc(L["tmpf"]); g.ldc_r4(0.0); g.emit("Clt"); g.branch("Brtrue", "press_draw_done")
    g.ldloc(L["tmpf"]); g.ldc_r4(0.46); g.emit("Cgt"); g.branch("Brtrue", "press_draw_done")
    g.ldloc(L["tmpf"]); g.ldc_r4(0.46); g.emit("Div"); g.stloc(L["anim_f"])
    g.ldc_r4(10.0); g.ldloc(L["anim_f"]); g.ldc_r4(42.0); g.emit("Mul"); g.emit("Add"); g.stloc(L["p_r"])
    g.ldc_r4(1.0); g.ldloc(L["anim_f"]); g.emit("Sub"); g.ldc_r4(0.8); g.emit("Mul"); g.stloc(L["press_a"])
    s_tex(("sub", ("sf", f_press_x), ("l", L["p_r"])), ("sub", ("sf", f_press_y), ("l", L["p_r"])),
          ("mul", ("l", L["p_r"]), 2.0), ("mul", ("l", L["p_r"]), 2.0), f_tex_ring,
          (1.0, 0.86, 0.57, ("l", L["press_a"])))
    g.label("press_draw_done")

    g.label("menu_done")

    g.label("ongui_ret")
    g.emit("Ret", 0)
    mid_ongui = g.add_method()
    kh.add_fix(b, LOG, "OnGUI", [], mid_ongui)


def build_standalone(tag: str = "esp21") -> None:
    b = ic.parse(PLAIN.read_bytes())
    add_koi_menu(b, tag)
    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    assert len(b2.extern_methods) == len(b.extern_methods)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods),
          "plain", len(plain), "wrapped", len(blob), "->", out)


if __name__ == "__main__":
    build_standalone(sys.argv[1] if len(sys.argv) > 1 else "esp21")
