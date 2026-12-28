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
    if os.environ.get("KOI_LIVE_SKIN") == "1":
        add_live_skin_hook(dst)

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
