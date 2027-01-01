#!/usr/bin/env python3
"""Koi Skin engine - phan HeroSkin_2 (Project.Plugins_d).

Port hook ActorServerDataProvider.ConvertServerHeroInfo tu ban tham chieu
(oldmod HeroSkin_2) sang binary goc cua game, doi khoa pref sang koi_skin_<heroId>:
- doc skin da chon tu PlayerPrefs koi_skin_<heroId> (plain int, khong XOR)
- validate bang CSkinInfo.GetHeroSkin
- ghi de stCommonInfo.wSkinID / bSkinWakeLevel / ullSkinWakeFeatureMask / bSkinNeedCheckFlag
- chay nguyen ban ConvertServerHeroInfo (da duoc port day du) de tinh dung
  ActorServerData cho ca hero-select showcase lan battle.

Sinh: dist/HeroSkin_2.<tag>.bytes
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
import ifix_codec as ic  # noqa: E402
import ifix_writer  # noqa: E402
import ifix_asm  # noqa: E402
import koi_hooklib as kh  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_2.bin")
REF = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_2.plain")

OP = ifix_asm.OPINDEX
XOR_KEY = 1597463007  # oldmod XOR mask; port bo XOR (Ldc 0) vi koi pref luu plain


class Translator:
    def __init__(self, src: ic.IFixBinary, dst: ic.IFixBinary) -> None:
        self.src = src
        self.dst = dst
        self.type_map: dict[int, int] = {}
        self.field_map: dict[int, int] = {}
        self.str_map: dict[int, int] = {}
        self.em_map: dict[int, int] = {}

    def type_idx(self, old_i: int) -> int:
        if old_i not in self.type_map:
            self.type_map[old_i] = kh.ensure_type(self.dst, self.src.extern_types[old_i])
        return self.type_map[old_i]

    def field_idx(self, old_i: int) -> int:
        if old_i in self.field_map:
            return self.field_map[old_i]
        f = self.src.fields[old_i]
        decl = self.type_idx(f.decl_type)
        ftype = self.type_idx(f.field_type) if f.field_type is not None else None
        name = f.name
        for i, df in enumerate(self.dst.fields):
            if df.decl_type == decl and df.name == name and df.field_type == ftype:
                self.field_map[old_i] = i
                return i
        self.dst.fields.append(ic.FieldDef(f.is_new, decl, name, ftype, None))
        idx = len(self.dst.fields) - 1
        self.field_map[old_i] = idx
        return idx

    def str_idx(self, old_i: int) -> int:
        if old_i not in self.str_map:
            s = self.src.intern_strings[old_i]
            if s == "iFix.SelectedSkin.v1.":
                s = "koi_skin_"
            elif s == "iFix.SoldierSkin":
                s = "koi_soldier_skin"
            try:
                idx = self.dst.intern_strings.index(s)
            except ValueError:
                self.dst.intern_strings.append(s)
                idx = len(self.dst.intern_strings) - 1
            self.str_map[old_i] = idx
        return self.str_map[old_i]

    def em_idx(self, old_i: int) -> int:
        if old_i in self.em_map:
            return self.em_map[old_i]
        m = self.src.extern_methods[old_i]
        decl = self.type_idx(m.decl_type)
        gen = []
        for g in m.gen_args:
            gen.append(self.type_idx(g) if isinstance(g, int) else g)
        params = []
        for p in m.params:
            params.append(self.type_idx(p) if isinstance(p, int) else p)
        for i, dm in enumerate(self.dst.extern_methods):
            if (dm.is_generic == m.is_generic and dm.decl_type == decl and dm.name == m.name
                    and list(dm.gen_args) == gen and list(dm.params) == params):
                self.em_map[old_i] = i
                return i
        self.dst.extern_methods.append(
            ic.ExternMethodSig(m.is_generic, decl, m.name, gen, params))
        idx = len(self.dst.extern_methods) - 1
        self.em_map[old_i] = idx
        return idx

    def translate_method(self, old_mid: int) -> ic.MethodDef:
        src_m = self.src.methods[old_mid]
        out: list[tuple[int, int]] = []
        for k, (code, arg) in enumerate(src_m.insns):
            op = ifix_asm.OPINDEX_REV[code] if hasattr(ifix_asm, "OPINDEX_REV") else None
            if op is None:
                # build reverse map lazily
                op = _REV[code]
            if op == "StackSpace":
                out.append((code, arg))
            elif op in ("CallExtern", "Callvirt"):
                narg = arg >> 16
                ext = arg & 0xFFFF
                out.append((code, (narg << 16) | self.em_idx(ext)))
            elif op in ("Call", "Callvirt"):
                raise SystemExit("unexpected VM Call in ported method")
            elif op in ("Ldfld", "Stfld", "Ldflda", "Ldsfld", "Stsfld"):
                out.append((code, self.field_idx(arg)))
            elif op == "Ldstr":
                out.append((code, self.str_idx(arg)))
            elif op in ("Newobj", "Initobj", "Newarr", "Box", "Castclass", "Isinst",
                        "Ldftn", "Ldvirtftn"):
                out.append((code, self.type_idx(arg)))
            elif op == "Ldc_I4" and arg == XOR_KEY:
                # neutralize XOR 1597463007 (pref now plain koi_skin_<heroId>)
                out.append((code, 0))
            else:
                out.append((code, arg))
        return ic.MethodDef(out, list(src_m.ehs))


def _make_rev() -> dict[int, str]:
    return {v: k for k, v in OP.items()}


_REV = _make_rev()


def add_test_hook2(dst: ic.IFixBinary) -> None:
    """Hook LGameActorMgr.PostUpdateFrame trong dung assembly Project.Plugins_d."""
    import os
    from koi_vm import Asm
    mode = os.environ.get("KOI_HOOK2", "")
    if not mode:
        return
    PP = "UnityEngine.PlayerPrefs, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
    SG = "System.Single, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    IN = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    ST = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    BO = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    LGAM = "NucleusDrive.Logic.LGameActorMgr, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    t_pp = kh.ensure_type(dst, PP)
    t_int = kh.ensure_type(dst, IN)
    t_str = kh.ensure_type(dst, ST)
    t_bool = kh.ensure_type(dst, BO)
    t_gam = kh.ensure_type(dst, LGAM)

    def em(decl, name, params):
        dst.extern_methods.append(ic.ExternMethodSig(False, decl, name, [], params))
        return len(dst.extern_methods) - 1

    m_get = em(t_pp, "GetInt", [t_str, t_int])
    m_set = em(t_pp, "SetInt", [t_str, t_int])
    m_save = em(t_pp, "Save", [])
    m_proxy = em(t_gam, "<>iFixBaseProxy_PostUpdateFrame", [t_bool])

    a = Asm(dst, locals_count=2, max_stack=8)
    if mode == "prefonly":
        a.ldstr("koi_b2"); a.ldc_i4(1); a.call(m_set, 2); a.call(m_save, 0)
        a.emit("Ret", 0)
        mid = a.add_method()
        dst.fix_infos.append(ic.FixInfo(ic.ExternMethodSig(False, t_gam, "PostUpdateFrame", [], [t_bool]), mid))
        print("  + hook2 prefonly -> vm", mid)
        return
    a.ldarg(0); a.stloc(0)
    a.ldarg(1); a.stloc(1)
    if mode == "proxyonly":
        a.ldloc(0); a.ldloc(1); a.call(m_proxy, 2)
        a.emit("Ret", 0)
        mid = a.add_method()
        dst.fix_infos.append(ic.FixInfo(ic.ExternMethodSig(False, t_gam, "PostUpdateFrame", [], [t_bool]), mid))
        print("  + hook2 proxyonly -> vm", mid)
        return
    a.ldstr("koi_b2"); a.ldc_i4(0); a.call(m_get, 2)
    a.branch("Brtrue", "skip")
    a.ldstr("koi_b2"); a.ldc_i4(1); a.call(m_set, 2)
    a.call(m_save, 0)
    a.label("skip")
    if mode == "2":
        # kiem tra gia tri bool: ghi 2 neu true
        a.ldloc(1)
        a.branch("Brfalse", "f")
        a.ldstr("koi_b2b"); a.ldc_i4(1); a.call(m_set, 2); a.call(m_save, 0)
        a.label("f")
    a.ldloc(0); a.ldloc(1); a.call(m_proxy, 2)
    a.emit("Ret", 0)
    mid = a.add_method()
    dst.fix_infos.append(ic.FixInfo(ic.ExternMethodSig(False, t_gam, "PostUpdateFrame", [], [t_bool]), mid))
    print("  + hook2 LGameActorMgr.PostUpdateFrame -> vm", mid)


def add_live_skin_hook(dst: ic.IFixBinary) -> None:
    """Hook LGameActorMgr.PostUpdateFrame trong Project.Plugins_d de doi skin live qua GMChangeHero."""
    import os
    from koi_vm import Asm
    if os.environ.get("KOI_HOOK2", "") or os.environ.get("KOI_NO_LIVE", "") == "1":
        return
    PP = "UnityEngine.PlayerPrefs, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
    IN = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    ST = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    BO = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    UI = "System.UInt32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    LGAM = "NucleusDrive.Logic.LGameActorMgr, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    BOB = "NucleusDrive.Logic.BattleObjectBase, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LBL = "NucleusDrive.Logic.LBattleLogic, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"

    t_pp = kh.ensure_type(dst, PP)
    t_int = kh.ensure_type(dst, IN)
    t_str = kh.ensure_type(dst, ST)
    t_bool = kh.ensure_type(dst, BO)
    t_uint = kh.ensure_type(dst, UI)
    t_gam = kh.ensure_type(dst, LGAM)
    t_bob = kh.ensure_type(dst, BOB)
    t_bl = kh.ensure_type(dst, LBL)

    def em(decl, name, params):
        for i, dm in enumerate(dst.extern_methods):
            if not dm.is_generic and dm.decl_type == decl and dm.name == name and list(dm.params) == params:
                return i
        dst.extern_methods.append(ic.ExternMethodSig(False, decl, name, [], params))
        return len(dst.extern_methods) - 1

    m_get = em(t_pp, "GetInt", [t_str, t_int])
    m_set = em(t_pp, "SetInt", [t_str, t_int])
    m_save = em(t_pp, "Save", [])
    m_get_bl = em(t_bob, "get_battleLogic", [])
    m_host_id = em(t_bl, "get_HostPlayerId", [])
    m_gmchange = em(t_gam, "GMChangeHero", [t_uint, t_uint, t_uint, t_uint, t_bool])
    m_proxy = em(t_gam, "<>iFixBaseProxy_PostUpdateFrame", [t_bool])

    use_full_skin = os.environ.get("KOI_FULL_SKINID", "") == "1"

    # locals: 0=this, 1=bFullSync, 2=heroId, 3=skinId, 4=pid, 5=bl
    a = Asm(dst, locals_count=6, max_stack=8)
    a.ldarg(0); a.stloc(0)
    a.ldarg(1); a.stloc(1)

    a.ldstr("koi_apply"); a.ldc_i4(0); a.call(m_get, 2)
    a.branch("Brfalse", "skip")

    # xoa co ngay de chi chay 1 lan
    a.ldstr("koi_apply"); a.ldc_i4(0); a.call(m_set, 2)
    a.call(m_save, 0)

    a.ldstr("koi_apply_hero"); a.ldc_i4(0); a.call(m_get, 2); a.stloc(2)
    a.ldloc(2); a.ldc_i4(0); a.branch("Ble", "skip")

    a.ldstr("koi_apply_skin"); a.ldc_i4(0); a.call(m_get, 2); a.stloc(3)
    if use_full_skin:
        # skinID = heroId * 100 + skinIdx
        a.ldloc(2); a.ldc_i4(100); a.emit("Mul"); a.ldloc(3); a.emit("Add"); a.stloc(3)

    # lay HostPlayerId qua BattleObjectBase.get_battleLogic().get_HostPlayerId()
    a.ldc_i4(1); a.stloc(4)
    a.ldloc(0); a.call(m_get_bl, 1); a.stloc(5)
    a.ldloc(5); a.branch("Brfalse", "have_pid")
    a.ldloc(5); a.call(m_host_id, 1); a.stloc(4)
    a.ldloc(4); a.branch("Brtrue", "have_pid")
    a.ldc_i4(1); a.stloc(4)

    a.label("have_pid")
    # GMChangeHero(playerID, heroID, skinID, summonerSkillID=0, forceChange=true)
    a.ldloc(0)
    a.ldloc(4)
    a.ldloc(2)
    a.ldloc(3)
    a.ldc_i4(0)
    a.ldc_i4(1)
    a.call(m_gmchange, 6)

    a.label("skip")
    a.ldloc(0); a.ldloc(1); a.call(m_proxy, 2)
    a.emit("Ret", 0)
    mid = a.add_method()
    dst.fix_infos.append(ic.FixInfo(ic.ExternMethodSig(False, t_gam, "PostUpdateFrame", [], [t_bool]), mid))
    print("  + live_skin LGameActorMgr.PostUpdateFrame -> vm", mid, "(full_skin=" + str(use_full_skin) + ")")


def add_cd_bridge_hook(dst: ic.IFixBinary) -> None:
    """Hook LGameActorMgr.PostUpdateFrame: live skin (GMChangeHero) + throttled cooldown sync (koi_cd_v1)."""
    from koi_vm import Asm
    if os.environ.get("KOI_HOOK2", ""):
        return
    live_skin = os.environ.get("KOI_NO_LIVE", "") != "1"
    # cd_sync in PostUpdateFrame disabled by default (caused FrameSynchr/Skill/HP lockstep issues on iOS);
    # OnGUI reads SkillSlot directly on ActorLinker. Keep "koi_cd_v1" in intern_strings for schema compat.
    cd_sync = os.environ.get("KOI_CD_BRIDGE", "") == "1"
    if "koi_cd_v1" not in dst.intern_strings:
        dst.intern_strings.append("koi_cd_v1")
    if not live_skin and not cd_sync:
        return

    PP = "UnityEngine.PlayerPrefs, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
    IN = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    ST = "System.String, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    BO = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    UI = "System.UInt32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    SB = "System.Text.StringBuilder, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    IENUM = "System.Collections.IEnumerable, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    IENUMERATOR = "System.Collections.IEnumerator, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    IDISP = "System.IDisposable, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    LGAM = "NucleusDrive.Logic.LGameActorMgr, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    BOB = "NucleusDrive.Logic.BattleObjectBase, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LBL = "NucleusDrive.Logic.LBattleLogic, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LAR = "NucleusDrive.Logic.LActorRoot, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    POH_LAR = "PoolObjHandle`1[[NucleusDrive.Logic.LActorRoot, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null]], CoreLib, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
    LSC = "NucleusDrive.Logic.LSkillComponent, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LSS = "NucleusDrive.Logic.SkillSlot, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LSS_ARR = "NucleusDrive.Logic.SkillSlot[], Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    CRYPTIC = "CrypticInt32, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"

    t_pp = kh.ensure_type(dst, PP)
    t_int = kh.ensure_type(dst, IN)
    t_str = kh.ensure_type(dst, ST)
    t_bool = kh.ensure_type(dst, BO)
    t_uint = kh.ensure_type(dst, UI)
    t_sb = kh.ensure_type(dst, SB)
    t_ienum = kh.ensure_type(dst, IENUM)
    t_ienumerator = kh.ensure_type(dst, IENUMERATOR)
    t_idisp = kh.ensure_type(dst, IDISP)
    t_gam = kh.ensure_type(dst, LGAM)
    t_bob = kh.ensure_type(dst, BOB)
    t_bl = kh.ensure_type(dst, LBL)
    t_lar = kh.ensure_type(dst, LAR)
    t_poh_lar = kh.ensure_type(dst, POH_LAR)
    t_lsc = kh.ensure_type(dst, LSC)
    t_lss = kh.ensure_type(dst, LSS)
    t_lss_arr = kh.ensure_type(dst, LSS_ARR)
    t_cryptic = kh.ensure_type(dst, CRYPTIC)

    def em(decl, name, params):
        for i, dm in enumerate(dst.extern_methods):
            if not dm.is_generic and dm.decl_type == decl and dm.name == name and list(dm.params) == params:
                return i
        dst.extern_methods.append(ic.ExternMethodSig(False, decl, name, [], params))
        return len(dst.extern_methods) - 1

    m_get = em(t_pp, "GetInt", [t_str, t_int])
    m_set = em(t_pp, "SetInt", [t_str, t_int])
    m_save = em(t_pp, "Save", [])
    m_pp_setstr = em(t_pp, "SetString", [t_str, t_str])
    m_get_bl = em(t_bob, "get_battleLogic", [])
    m_host_id = em(t_bl, "get_HostPlayerId", [])
    m_gmchange = em(t_gam, "GMChangeHero", [t_uint, t_uint, t_uint, t_uint, t_bool])
    m_proxy = em(t_gam, "<>iFixBaseProxy_PostUpdateFrame", [t_bool])

    m_all_heros = em(t_gam, "GetAllHeros", [])
    m_get_enum = em(t_ienum, "GetEnumerator", [])
    m_move_next = em(t_ienumerator, "MoveNext", [])
    m_cur = em(t_ienumerator, "get_Current", [])
    m_dispose = em(t_idisp, "Dispose", [])
    m_poh_handle = em(t_poh_lar, "get_handle", [])
    m_lar_objid = em(t_lar, "get_ObjID", [])
    m_lss_ready = em(t_lss, "get_IsCDReady", [])
    m_lss_cd = em(t_lss, "get_CurSkillCD", [])
    m_cryptic = em(t_cryptic, "op_Implicit", [t_cryptic])
    m_sb_ctor = em(t_sb, ".ctor", [t_int])
    m_sb_set_len = em(t_sb, "set_Length", [t_int])
    m_sb_app_s = em(t_sb, "Append", [t_str])
    m_sb_app_i = em(t_sb, "Append", [t_int])
    m_sb_tostr = em(t_sb, "ToString", [])
    m_str_neq = em(t_str, "op_Inequality", [t_str, t_str])

    f_lar_skctrl = len(dst.fields)
    dst.fields.append(ic.FieldDef(False, t_lar, "SkillControl"))
    f_lsc_arr = len(dst.fields)
    dst.fields.append(ic.FieldDef(False, t_lsc, "SkillSlotArray"))

    f_cd_tick = len(dst.fields)
    dst.fields.append(ic.FieldDef(True, t_gam, "koi_cd_tick", t_int, -1))
    f_cd_en = len(dst.fields)
    dst.fields.append(ic.FieldDef(True, t_gam, "koi_cd_en", t_int, -1))
    f_cd_sb = len(dst.fields)
    dst.fields.append(ic.FieldDef(True, t_gam, "koi_cd_sb", t_sb, -1))
    f_last_cd_str = len(dst.fields)
    dst.fields.append(ic.FieldDef(True, t_gam, "koi_last_cd_str", t_str, -1))

    use_full_skin = os.environ.get("KOI_FULL_SKINID", "") == "1"

    # locals:
    # 0=this, 1=bFullSync, 2=heroId, 3=skinId, 4=pid, 5=bl,
    # 6=list, 7=enum, 8=cnt, 9=poh/actor, 10=objId, 11=skc, 12=ska, 13=sklen,
    # 14=slot, 15=r, 16=cd, 17=sb, 18=str, 19=disp, 20=tick, 21=prev_en, 22=new_en
    a = Asm(dst, locals_count=23, max_stack=10)
    a.ldarg(0); a.stloc(0)
    a.ldarg(1); a.stloc(1)

    # Always run original PostUpdateFrame FIRST so movement/lockstep can never be blocked
    a.ldloc(0); a.ldloc(1); a.call(m_proxy, 2)

    # Advance shared tick counter once per PostUpdateFrame
    a.emit("Ldsfld", f_cd_tick); a.ldc_i4(1); a.emit("Add"); a.ldc_i4(0x7FFFFFFF); a.emit("And"); a.stloc(20)
    a.ldloc(20); a.emit("Stsfld", f_cd_tick)

    if live_skin:
        # Poll koi_apply only every 15 ticks (~0.5s) to avoid NSUserDefaults lock every frame
        a.ldloc(20); a.ldc_i4(15); a.emit("Rem"); a.branch("Brtrue", "skip_live")
        a.ldstr("koi_apply"); a.ldc_i4(0); a.call(m_get, 2)
        a.branch("Brfalse", "skip_live")
        a.ldstr("koi_apply"); a.ldc_i4(0); a.call(m_set, 2)
        a.call(m_save, 0)
        a.ldstr("koi_apply_hero"); a.ldc_i4(0); a.call(m_get, 2); a.stloc(2)
        a.ldloc(2); a.ldc_i4(0); a.branch("Ble", "skip_live")
        a.ldstr("koi_apply_skin"); a.ldc_i4(0); a.call(m_get, 2); a.stloc(3)
        if use_full_skin:
            a.ldloc(2); a.ldc_i4(100); a.emit("Mul"); a.ldloc(3); a.emit("Add"); a.stloc(3)
        a.ldc_i4(1); a.stloc(4)
        a.ldloc(0); a.call(m_get_bl, 1); a.stloc(5)
        a.ldloc(5); a.branch("Brfalse", "have_pid")
        a.ldloc(5); a.call(m_host_id, 1); a.stloc(4)
        a.ldloc(4); a.branch("Brtrue", "have_pid")
        a.ldc_i4(1); a.stloc(4)
        a.label("have_pid")
        a.ldloc(0); a.ldloc(4); a.ldloc(2); a.ldloc(3); a.ldc_i4(0); a.ldc_i4(1)
        a.call(m_gmchange, 6)
        a.label("skip_live")

    if cd_sync:
        # Gate 1: feature check every 30 ticks (tick 30, 60, ...)
        a.ldloc(20); a.ldc_i4(30); a.emit("Rem"); a.branch("Brtrue", "gate1_done")

        a.emit("Ldsfld", f_cd_en); a.stloc(21)
        a.ldc_i4(0); a.stloc(22)
        a.ldstr("koi_esp"); a.ldc_i4(0); a.call(m_get, 2)
        a.branch("Brfalse", "gate1_store")
        a.ldstr("koi_o_cd"); a.ldc_i4(0); a.call(m_get, 2)
        a.ldstr("koi_o_sum"); a.ldc_i4(0); a.call(m_get, 2)
        a.emit("Or")
        a.branch("Brfalse", "gate1_store")
        a.ldc_i4(1); a.stloc(22)

        a.label("gate1_store")
        a.ldloc(22); a.emit("Stsfld", f_cd_en)
        # Transition 1 -> 0: clear stale CD once and jump to proxy
        a.ldloc(21); a.branch("Brfalse", "gate1_done")
        a.ldloc(22); a.branch("Brtrue", "gate1_done")
        a.branch("Br", "clear_cd_once")

        a.label("gate1_done")
        # Gate 2: run CD scan only when (koi_cd_tick % 15) == 0 (~0.5s)
        a.emit("Ldsfld", f_cd_en); a.branch("Brfalse", "proxy_ret")
        a.ldloc(20); a.ldc_i4(15); a.emit("Rem"); a.branch("Brtrue", "proxy_ret")

        a.ldloc(0); a.call(m_all_heros, 1); a.stloc(6)
        a.ldloc(6); a.branch("Brfalse", "clear_cd_once")
        a.ldloc(6); a.call(m_get_enum, 1); a.stloc(7)
        a.ldloc(7); a.branch("Brfalse", "clear_cd_once")

        # Reuse static StringBuilder koi_cd_sb
        a.emit("Ldsfld", f_cd_sb); a.stloc(17)
        a.ldloc(17); a.branch("Brtrue", "sb_reuse")
        a.ldc_i4(256); a.newobj(m_sb_ctor, 1); a.stloc(17)
        a.ldloc(17); a.emit("Stsfld", f_cd_sb)
        a.branch("Br", "sb_ready")
        a.label("sb_reuse")
        a.ldloc(17); a.ldc_i4(0); a.call(m_sb_set_len, 2)
        a.label("sb_ready")

        a.ldc_i4(0); a.stloc(8)

        a.label("cd_loop")
        a.ldloc(8); a.ldc_i4(12); a.emit("Clt"); a.branch("Brfalse", "cd_done")
        a.ldloc(7); a.call(m_move_next, 1); a.branch("Brfalse", "cd_done")
        a.ldloc(8); a.ldc_i4(1); a.emit("Add"); a.stloc(8)
        a.ldloc(7); a.call(m_cur, 1); a.stloc(9)
        a.ldloc(9); a.branch("Brfalse", "cd_loop")
        a.ldloc(9); a.call(m_poh_handle, 1); a.stloc(9)
        a.ldloc(9); a.branch("Brfalse", "cd_loop")

        a.ldloc(9); a.call(m_lar_objid, 1); a.emit("Conv_I4"); a.stloc(10)
        a.ldloc(9); a.emit("Ldfld", f_lar_skctrl); a.stloc(11)
        a.ldloc(11); a.branch("Brfalse", "cd_loop")
        a.ldloc(11); a.emit("Ldfld", f_lsc_arr); a.stloc(12)
        a.ldloc(12); a.branch("Brfalse", "cd_loop")
        a.ldloc(12); a.emit("Ldlen"); a.emit("Conv_I4"); a.stloc(13)

        a.ldloc(17); a.ldloc(10); a.call(m_sb_app_i, 2); a.emit("Pop")
        for sidx in (1, 2, 3, 5):
            a.ldc_i4(1); a.stloc(15)
            a.ldc_i4(0); a.stloc(16)
            a.ldloc(13); a.ldc_i4(sidx + 1); a.emit("Clt"); a.branch("Brtrue", f"s{sidx}_emit")
            a.ldloc(12); a.ldc_i4(sidx); a.emit("Ldelem_Ref"); a.stloc(14)
            a.ldloc(14); a.branch("Brfalse", f"s{sidx}_emit")
            a.ldloc(14); a.call(m_lss_ready, 1); a.stloc(15)
            a.ldloc(15); a.branch("Brtrue", f"s{sidx}_emit")
            a.ldloc(14); a.call(m_lss_cd, 1); a.call(m_cryptic, 1)
            a.ldc_i4(999); a.emit("Add"); a.ldc_i4(1000); a.emit("Div"); a.stloc(16)
            a.ldloc(16); a.ldc_i4(0); a.branch("Bge", f"s{sidx}_emit")
            a.ldc_i4(0); a.stloc(16)
            a.label(f"s{sidx}_emit")
            a.ldloc(17); a.ldstr(","); a.call(m_sb_app_s, 2); a.emit("Pop")
            a.ldloc(17); a.ldloc(15); a.call(m_sb_app_i, 2); a.emit("Pop")
            a.ldloc(17); a.ldstr(","); a.call(m_sb_app_s, 2); a.emit("Pop")
            a.ldloc(17); a.ldloc(16); a.call(m_sb_app_i, 2); a.emit("Pop")

        a.ldloc(17); a.ldstr(";"); a.call(m_sb_app_s, 2); a.emit("Pop")
        a.branch("Br", "cd_loop")

        a.label("cd_done")
        # Dispose enumerator if IDisposable
        a.ldloc(7); a.emit("Isinst", t_idisp); a.stloc(19)
        a.ldloc(19); a.branch("Brfalse", "after_disp")
        a.ldloc(19); a.call(m_dispose, 1)
        a.label("after_disp")

        a.ldloc(8); a.branch("Brfalse", "clear_cd_once")

        a.ldloc(17); a.call(m_sb_tostr, 1); a.stloc(18)
        a.ldloc(18); a.emit("Ldsfld", f_last_cd_str); a.call(m_str_neq, 2)
        a.branch("Brfalse", "proxy_ret")
        a.ldloc(18); a.emit("Stsfld", f_last_cd_str)
        a.ldstr("koi_cd_v1"); a.ldloc(18); a.call(m_pp_setstr, 2)
        a.branch("Br", "proxy_ret")

        a.label("clear_cd_once")
        a.emit("Ldsfld", f_last_cd_str); a.ldstr(""); a.call(m_str_neq, 2)
        a.branch("Brfalse", "proxy_ret")
        a.ldstr(""); a.emit("Stsfld", f_last_cd_str)
        a.ldstr("koi_cd_v1"); a.ldstr(""); a.call(m_pp_setstr, 2)

    a.label("proxy_ret")
    a.emit("Ret", 0)
    mid = a.add_method()
    dst.fix_infos.append(ic.FixInfo(ic.ExternMethodSig(False, t_gam, "PostUpdateFrame", [], [t_bool]), mid))
    print("  + cd_bridge LGameActorMgr.PostUpdateFrame -> vm", mid,
          "(live_skin=" + str(live_skin) + ", cd_sync=" + str(cd_sync) + ", full_skin=" + str(use_full_skin) + ")")


def add_enemy_cd_sync_hook(dst: ic.IFixBinary) -> None:
    """Hook LHeroWrapper.BuildComSyncData(FrameDataSource) to push enemy skill CDs to View.SkillSlot.

    Preserves 100% of original BuildComSyncData:
      1. this.<>iFixBaseProxy_BuildComSyncData(OutStatus)  (LObjWrapper.BuildComSyncData)
      2. this.FillActorData(OutStatus)                     (LHeroWrapper.FillActorData)
    Then, throttled every 4 logic frames (~3.75Hz), for non-host heroes only, calls
    Logic.SkillSlot.RefreshToClient() on slots 1..6 (when InitSkillObj != null).
    RefreshToClient() has built-in diffing via FillSkillInfoNtf/CompareWith(lastSyncData)
    and releases the pooled notify if unchanged. On View side, SkillSlot.Handle copies
    curSkillCD into _skillInfoData and returns immediately for non-host actors.
    """
    from koi_vm import Asm

    IN = "System.Int32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    UI = "System.UInt32, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"
    LHW = "NucleusDrive.Logic.LHeroWrapper, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LAC = "NucleusDrive.Logic.LActorComponent, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LBPO = "NucleusDrive.Logic.LBattlePooledClassObject, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LBL = "NucleusDrive.Logic.LBattleLogic, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LAR = "NucleusDrive.Logic.LActorRoot, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    AMETA = "ActorMeta, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LSC = "NucleusDrive.Logic.LSkillComponent, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    LSS = "NucleusDrive.Logic.SkillSlot, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"
    FDS = "NucleusDrive.Share.FrameDataSource, Project.Plugins_d, Version=1.0.0.0, Culture=neutral, PublicKeyToken=null"

    t_uint = kh.ensure_type(dst, UI)
    t_lhw = kh.ensure_type(dst, LHW)
    t_lac = kh.ensure_type(dst, LAC)
    t_lbpo = kh.ensure_type(dst, LBPO)
    t_lbl = kh.ensure_type(dst, LBL)
    t_lar = kh.ensure_type(dst, LAR)
    t_ameta = kh.ensure_type(dst, AMETA)
    t_lsc = kh.ensure_type(dst, LSC)
    t_lss = kh.ensure_type(dst, LSS)
    t_fds = kh.ensure_type(dst, FDS)

    def em(decl: int, name: str, params: list[int]) -> int:
        for i, dm in enumerate(dst.extern_methods):
            if not dm.is_generic and dm.decl_type == decl and dm.name == name and list(dm.params) == params:
                return i
        dst.extern_methods.append(ic.ExternMethodSig(False, decl, name, [], list(params)))
        return len(dst.extern_methods) - 1

    def fld(decl: int, name: str) -> int:
        for i, df in enumerate(dst.fields):
            if not df.is_new and df.decl_type == decl and df.name == name:
                return i
        dst.fields.append(ic.FieldDef(False, decl, name))
        return len(dst.fields) - 1

    m_proxy_build = em(t_lhw, "<>iFixBaseProxy_BuildComSyncData", [t_fds])
    m_fill_actor = em(t_lhw, "FillActorData", [t_fds])
    m_get_bl = em(t_lbpo, "get_battleLogic", [])
    m_cur_frame = em(t_lbl, "get_CurFrameNum", [])
    m_is_host = em(t_lbl, "IsHostPlayer", [t_uint])
    m_refresh = em(t_lss, "RefreshToClient", [])

    f_lac_actor = fld(t_lac, "actor")
    f_lar_meta = fld(t_lar, "TheActorMeta")
    f_meta_pid = fld(t_ameta, "PlayerId")
    f_lar_skctrl = fld(t_lar, "SkillControl")
    f_lsc_arr = fld(t_lsc, "SkillSlotArray")
    f_lss_initobj = fld(t_lss, "InitSkillObj")

    # locals: 0=this, 1=OutStatus, 2=bl, 3=actor, 4=skc, 5=ska, 6=sklen, 7=slot
    a = Asm(dst, locals_count=8, max_stack=6)
    a.ldarg(0); a.stloc(0)
    a.ldarg(1); a.stloc(1)

    # 1) Exact original LHeroWrapper.BuildComSyncData(FrameDataSource) body
    a.ldloc(0); a.ldloc(1); a.call(m_proxy_build, 2)
    a.ldloc(0); a.ldloc(1); a.call(m_fill_actor, 2)

    # 2) Throttle to every 4th logic frame (~3.75Hz) using battleLogic.CurFrameNum
    a.ldloc(0); a.call(m_get_bl, 1); a.stloc(2)
    a.ldloc(2); a.branch("Brfalse", "done")
    a.ldloc(2); a.call(m_cur_frame, 1); a.ldc_i4(3); a.emit("And")
    a.branch("Brtrue", "done")

    # 3) Skip HostPlayer (host already syncs SkillSlot via BuildHostSyncData)
    a.ldloc(0); a.emit("Ldfld", f_lac_actor); a.stloc(3)
    a.ldloc(3); a.branch("Brfalse", "done")
    a.ldloc(2)
    a.ldloc(3); a.emit("Ldflda", f_lar_meta); a.emit("Ldfld", f_meta_pid)
    a.call(m_is_host, 2)
    a.branch("Brtrue", "done")

    # 4) Sync enemy SkillSlots 1..6 (S1, S2, S3, extra, Summoner) to View via built-in diffed notify
    a.ldloc(3); a.emit("Ldfld", f_lar_skctrl); a.stloc(4)
    a.ldloc(4); a.branch("Brfalse", "done")
    a.ldloc(4); a.emit("Ldfld", f_lsc_arr); a.stloc(5)
    a.ldloc(5); a.branch("Brfalse", "done")
    a.ldloc(5); a.emit("Ldlen"); a.emit("Conv_I4"); a.stloc(6)

    for sidx in (1, 2, 3, 4, 5, 6):
        a.ldloc(6); a.ldc_i4(sidx + 1); a.emit("Clt"); a.branch("Brtrue", f"s{sidx}_skip")
        a.ldloc(5); a.ldc_i4(sidx); a.emit("Ldelem_Ref"); a.stloc(7)
        a.ldloc(7); a.branch("Brfalse", f"s{sidx}_skip")
        a.ldloc(7); a.emit("Ldfld", f_lss_initobj); a.branch("Brfalse", f"s{sidx}_skip")
        a.ldloc(7); a.call(m_refresh, 1)
        a.label(f"s{sidx}_skip")

    a.label("done")
    a.emit("Ret", 0)
    mid = a.add_method()
    dst.fix_infos.append(ic.FixInfo(ic.ExternMethodSig(False, t_lhw, "BuildComSyncData", [], [t_fds]), mid))
    print("  + enemy_cd_sync LHeroWrapper.BuildComSyncData(FrameDataSource) -> vm", mid)


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "skin8"
    dst = ic.parse(PLAIN.read_bytes())
    src = ic.parse(REF.read_bytes())

    # Port tu ban tham chieu:
    #  - ActorServerDataProvider.ConvertServerHeroInfo (chon skin + tinh ActorServerData day du)
    #  - PlayerBase.IsAtMyTeam (giu logic team de PersonalButton nap icon don danh cua skin)
    want = [
        ("ActorServerDataProvider", "ConvertServerHeroInfo"),
        ("PlayerBase", "IsAtMyTeam"),
    ]
    tr = Translator(src, dst)
    ported = []
    for tname, mname in want:
        old_fix = None
        for fi in src.fix_infos:
            t = src.extern_types[fi.sig.decl_type].split(",")[0].split(".")[-1]
            if t == tname and fi.sig.name == mname:
                old_fix = fi
                break
        if old_fix is None:
            raise SystemExit(f"{tname}.{mname} fix not found in reference")
        mdef = tr.translate_method(old_fix.method_id)
        mid = len(dst.methods)
        dst.methods.append(mdef)
        decl = kh.ensure_type(dst, src.extern_types[old_fix.sig.decl_type])
        gen = []
        for g in old_fix.sig.gen_args:
            gen.append(tr.type_idx(g) if isinstance(g, int) else g)
        params = []
        for p in old_fix.sig.params:
            params.append(tr.type_idx(p) if isinstance(p, int) else p)
        dst.fix_infos.append(ic.FixInfo(
            ic.ExternMethodSig(old_fix.sig.is_generic, decl, mname, gen, params), mid))
        ported.append((tname + "." + mname, len(mdef.insns), len(mdef.ehs)))

    add_test_hook2(dst)
    # Sync enemy skill CDs (S1/S2/S3/Summoner) safely via LHeroWrapper.BuildComSyncData(FrameDataSource)
    # without touching LGameActorMgr.PostUpdateFrame (which breaks lockstep/HP/movement).
    if os.environ.get("KOI_NO_CD", "") != "1":
        add_enemy_cd_sync_hook(dst)
    for _k in ("koi_cd_v1", "koi_skin_", "koi_apply"):
        if _k not in dst.intern_strings:
            dst.intern_strings.append(_k)
    if os.environ.get("KOI_CD_BRIDGE", "") == "1":
        add_cd_bridge_hook(dst)

    plain = ifix_writer.serialize(dst)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(dst.fix_infos)
    blob = hc.encrypt(plain, "HeroSkin_2")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_2.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(dst.fix_infos), "methods", len(dst.methods),
          "ported", ported,
          "plain", len(plain), "wrapped", len(blob), "->", out)
    for i, fi in enumerate(dst.fix_infos):
        d = dst.extern_types[fi.sig.decl_type].split(",")[0].split(".")[-1]
        print(" ", i, d + "." + fi.sig.name, "-> vm", fi.method_id, "len", len(dst.methods[fi.method_id].insns))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
