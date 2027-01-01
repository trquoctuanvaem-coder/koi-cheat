"""Portable black-box IFix bytecode & regression verification for koicheat.koi.

Reads only repository-local artifacts (`ios/KoiCheat/Resources/koicheat.koi` and
`tools/opcodes_game.json`) so it runs identically on Windows and macOS CI.
"""
from __future__ import annotations

import json
import struct
import sys
import unittest
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
KOI_PATH = REPO_ROOT / "ios" / "KoiCheat" / "Resources" / "koicheat.koi"
OPCODES_PATH = TOOLS_DIR / "opcodes_game.json"

if str(TOOLS_DIR) not in sys.path:
    sys.path.insert(0, str(TOOLS_DIR))

import heroskin_codec  # noqa: E402
import ifix_codec  # noqa: E402
import koipkg  # noqa: E402

EXPECTED_FILES = (
    "Documents/Resources/1.64.1/Thanos/HeroSkin_1.bytes",
    "Documents/Resources/1.64.1/Thanos/HeroSkin_2.bytes",
)

INJECTED_HOOKS: dict[str, list[tuple[str, str]]] = {
    "HeroSkin_1": [
        ("com.tencent.pandora.LogConsole", "OnGUI"),
        ("Assets.Scripts.GameLogic.LobbyLogic", "LateUpdate"),
        ("Assets.Scripts.GameSystem.HeroSelectNormalWindow", "OnClickSelectHeroSkin"),
        ("Assets.Scripts.GameSystem.HeroSelectBanPickWindow", "HeroSelect_OnSkinSelect"),
    ],
    "HeroSkin_2": [
        ("NucleusDrive.Logic.LHeroWrapper", "BuildComSyncData"),
    ],
}

# Stack effect categories matching IFix.Core.VirtualMachine.Execute.
_PUSH1 = {
    "Ldarg", "Ldarga", "Ldloc", "Ldloca", "Ldnull", "Ldc_I4", "Ldc_I8",
    "Ldc_R4", "Ldc_R8", "Ldstr", "Ldsfld", "Ldsflda", "Ldtype", "Ldtoken",
    "Ldftn", "Sizeof", "Arglist", "Dup",
}
_POP0_PUSH0 = {
    "Nop", "Break", "Volatile", "Readonly", "Unaligned", "Tail", "No",
    "Constrained", "StackSpace",
}
_POP1_PUSH1 = {
    "Neg", "Not", "Conv_I1", "Conv_I2", "Conv_I4", "Conv_I8", "Conv_R4",
    "Conv_R8", "Conv_U1", "Conv_U2", "Conv_U4", "Conv_U8", "Conv_I", "Conv_U",
    "Conv_R_Un", "Conv_Ovf_I1", "Conv_Ovf_I2", "Conv_Ovf_I4", "Conv_Ovf_I8",
    "Conv_Ovf_U1", "Conv_Ovf_U2", "Conv_Ovf_U4", "Conv_Ovf_U8", "Conv_Ovf_I",
    "Conv_Ovf_U", "Conv_Ovf_I1_Un", "Conv_Ovf_I2_Un", "Conv_Ovf_I4_Un",
    "Conv_Ovf_I8_Un", "Conv_Ovf_U1_Un", "Conv_Ovf_U2_Un", "Conv_Ovf_U4_Un",
    "Conv_Ovf_U8_Un", "Conv_Ovf_I_Un", "Conv_Ovf_U_Un", "Ckfinite",
    "Ldind_I1", "Ldind_U1", "Ldind_I2", "Ldind_U2", "Ldind_I4", "Ldind_U4",
    "Ldind_I8", "Ldind_I", "Ldind_R4", "Ldind_R8", "Ldind_Ref", "Ldobj",
    "Ldfld", "Ldflda", "Castclass", "Isinst", "Box", "Unbox", "Unbox_Any",
    "Newarr", "Ldlen", "Ldvirtftn", "Localloc", "Refanytype", "Refanyval",
}
_POP1_PUSH0 = {"Pop", "Stloc", "Starg", "Stsfld", "Initobj"}
_POP2_PUSH1 = {
    "Add", "Sub", "Mul", "Div", "Div_Un", "Rem", "Rem_Un", "And", "Or",
    "Xor", "Shl", "Shr", "Shr_Un", "Add_Ovf", "Add_Ovf_Un", "Sub_Ovf",
    "Sub_Ovf_Un", "Mul_Ovf", "Mul_Ovf_Un", "Ceq", "Cgt", "Cgt_Un", "Clt",
    "Clt_Un", "Ldelema", "Ldelem_I1", "Ldelem_U1", "Ldelem_I2", "Ldelem_U2",
    "Ldelem_I4", "Ldelem_U4", "Ldelem_I8", "Ldelem_I", "Ldelem_R4",
    "Ldelem_R8", "Ldelem_Ref", "Ldelem_Any", "Ldvirtftn2", "Mkrefany",
}
_POP2_PUSH0 = {
    "Stfld", "Stind_Ref", "Stind_I1", "Stind_I2", "Stind_I4", "Stind_I8",
    "Stind_R4", "Stind_R8", "Stind_I", "Stobj", "Cpobj",
}
_POP3_PUSH0 = {
    "Stelem_I", "Stelem_I1", "Stelem_I2", "Stelem_I4", "Stelem_I8",
    "Stelem_R4", "Stelem_R8", "Stelem_Ref", "Stelem_Any", "Cpblk", "Initblk",
}
_BR_UNCOND = {"Br"}
_BR_1ARG = {"Brfalse", "Brtrue"}
_BR_2ARG = {
    "Beq", "Bne_Un", "Bge", "Bge_Un", "Bgt", "Bgt_Un", "Ble", "Ble_Un",
    "Blt", "Blt_Un",
}
_ALL_BRANCHES = _BR_UNCOND | _BR_1ARG | _BR_2ARG

# Known void-returning extern methods used across injected hooks (besides set_*).
_VOID_EXTERNS: dict[str, set[str]] = {
    "UnityEngine.PlayerPrefs": {
        "SetInt", "SetFloat", "SetString", "Save", "DeleteKey", "DeleteAll",
    },
    "UnityEngine.Object": {"DontDestroyOnLoad", "Destroy", "DestroyImmediate"},
    "UnityEngine.GUI": {
        "DrawTexture", "DrawTextureWithTexCoords", "Label", "Box",
        "BeginGroup", "EndGroup",
    },
    "UnityEngine.Graphics": {"Blit"},
    "UnityEngine.RenderTexture": {"ReleaseTemporary"},
    "UnityEngine.Texture2D": {"Apply", "ReadPixels", "SetPixel", "SetPixels", "SetPixels32"},
    "UnityEngine.Event": {"Use"},
    "UnityEngine.Debug": {"Log", "LogWarning", "LogError"},
    "CameraSystem": {"OnCameraHeightChanged"},
    "Assets.Scripts.GameSystem.HeroSelectNormalWindow": {
        "RefreshHeroPanel", "RefreshSkinPanel",
    },
    "Assets.Scripts.GameSystem.HeroSelectBanPickWindow": {"RefreshCenter"},
    "NucleusDrive.Logic.LGameActorMgr": {
        "<>iFixBaseProxy_PostUpdateFrame", "GMChangeHero",
    },
    "NucleusDrive.Logic.LHeroWrapper": {
        "<>iFixBaseProxy_BuildComSyncData", "FillActorData",
    },
    "NucleusDrive.Logic.SkillSlot": {
        "RefreshToClient",
    },
    "Assets.Scripts.GameLogic.SkillComponent": {
        "RequestUseSkillSlot",
    },
    "Assets.Scripts.GameSystem.CBattleEquipSystem": {
        "SendSellEquipFrameCommand", "SendBuyEquipFrameCommand",
    },
    "System.Array": {"Clear", "Copy", "Sort", "Reverse"},
    "System.Collections.IEnumerator": {"Reset"},
    "System.IDisposable": {"Dispose"},
}


def _short_type(aqn: str) -> str:
    return aqn.split(",", 1)[0].strip()


def _is_void_extern(binary: ifix_codec.IFixBinary, sig: ifix_codec.ExternMethodSig) -> bool:
    if sig.name.startswith("set_"):
        return True
    decl = _short_type(binary.type_name(sig.decl_type))
    return sig.name in _VOID_EXTERNS.get(decl, ())


def _load_opcodes() -> list[str]:
    data = json.loads(OPCODES_PATH.read_text(encoding="utf-8"))
    if not isinstance(data, list) or not all(isinstance(x, str) for x in data):
        raise AssertionError(f"invalid opcode table: {OPCODES_PATH}")
    return data


def _load_koicheat_binaries() -> tuple[dict[str, Any], dict[str, ifix_codec.IFixBinary]]:
    raw = KOI_PATH.read_bytes()
    manifest, blobs = koipkg.parse_package(raw)
    by_path = {
        entry["path"]: blob
        for entry, blob in zip(manifest["files"], blobs)
    }
    binaries: dict[str, ifix_codec.IFixBinary] = {}
    for relpath in EXPECTED_FILES:
        if relpath not in by_path:
            raise AssertionError(f"missing {relpath} in {KOI_PATH}")
        stem = Path(relpath).stem
        plain = heroskin_codec.decrypt(by_path[relpath], stem)
        binaries[stem] = ifix_codec.parse(plain)
    return manifest, binaries


def _iter_instructions(
    insns: list[tuple[int, int]], opcodes: list[str],
) -> tuple[dict[int, tuple[str, int]], int]:
    """Decode instruction stream boundaries while skipping inline data slots."""
    decoded: dict[int, tuple[str, int]] = {}
    pc = 0
    n = len(insns)
    while pc < n:
        code, arg = insns[pc]
        if not (0 <= code < len(opcodes)):
            raise AssertionError(f"unknown opcode {code} at pc={pc}")
        name = opcodes[code]
        decoded[pc] = (name, arg)
        if name in ("Ldc_I8", "Ldc_R8"):
            if pc + 2 > n:
                raise AssertionError(f"truncated {name} inline constant at pc={pc}")
            pc += 2
        elif name == "Switch":
            if arg < 0:
                raise AssertionError(f"negative Switch count {arg} at pc={pc}")
            slots = (arg + 1) >> 1
            if pc + 1 + slots > n:
                raise AssertionError(f"truncated Switch table ({arg} cases) at pc={pc}")
            pc += 1 + slots
        else:
            pc += 1
    return decoded, n


def _check_method_structural(
    stem: str,
    mid: int,
    binary: ifix_codec.IFixBinary,
    opcodes: list[str],
) -> None:
    md = binary.methods[mid]
    insns = md.insns
    if not insns:
        raise AssertionError(f"{stem} m#{mid}: empty instruction stream")

    first_code, stack_spec = insns[0]
    if not (0 <= first_code < len(opcodes)) or opcodes[first_code] != "StackSpace":
        raise AssertionError(f"{stem} m#{mid}: insn[0] must be StackSpace")
    locals_count = (stack_spec >> 16) & 0xFFFF
    max_stack = stack_spec & 0xFFFF
    if max_stack == 0 and len(insns) > 2:
        raise AssertionError(f"{stem} m#{mid}: StackSpace max_stack=0 for {len(insns)} insns")

    decoded, n_insns = _iter_instructions(insns, opcodes)
    valid_pcs = set(decoded.keys())

    for eh in md.ehs:
        _htype, _ctype, try_s, try_e, h_s, h_e = eh
        if not (0 <= try_s <= try_e <= n_insns):
            raise AssertionError(f"{stem} m#{mid}: invalid EH try range [{try_s}, {try_e}) / {n_insns}")
        if not (0 <= h_s <= h_e <= n_insns):
            raise AssertionError(f"{stem} m#{mid}: invalid EH handler range [{h_s}, {h_e}) / {n_insns}")

    for pc, (name, arg) in decoded.items():
        if name in _ALL_BRANCHES:
            tgt = pc + arg
            if tgt not in valid_pcs or tgt == 0:
                raise AssertionError(
                    f"{stem} m#{mid} pc={pc}: {name} target {tgt} out of bounds"
                )
        elif name == "Switch":
            slots = (arg + 1) >> 1
            fallthrough = pc + 1 + slots
            if fallthrough not in valid_pcs:
                raise AssertionError(
                    f"{stem} m#{mid} pc={pc}: Switch fallthrough {fallthrough} invalid"
                )
            raw_targets: list[int] = []
            for k in range(slots):
                c1, a1 = insns[pc + 1 + k]
                raw_targets.append(c1)
                raw_targets.append(a1)
            for j in range(arg):
                tgt = pc + raw_targets[j]
                if tgt not in valid_pcs or tgt == 0:
                    raise AssertionError(
                        f"{stem} m#{mid} pc={pc}: Switch[{j}] target {tgt} invalid"
                    )
        elif name == "Leave":
            if arg != 0 and (arg not in valid_pcs or arg == 0):
                raise AssertionError(
                    f"{stem} m#{mid} pc={pc}: Leave target {arg} invalid"
                )
        elif name in ("Ldloc", "Stloc", "Ldloca"):
            if not (0 <= arg < locals_count):
                raise AssertionError(
                    f"{stem} m#{mid} pc={pc}: {name} local {arg} >= locals_count {locals_count}"
                )
        elif name in ("Ldarg", "Starg", "Ldarga"):
            if arg < 0:
                raise AssertionError(f"{stem} m#{mid} pc={pc}: negative {name} arg {arg}")
        elif name == "Ldstr":
            if not (0 <= arg < len(binary.intern_strings)):
                raise AssertionError(
                    f"{stem} m#{mid} pc={pc}: Ldstr index {arg} out of bounds"
                )
        elif name in ("Call", "Callvirt"):
            callee = arg & 0xFFFF
            if not (0 <= callee < len(binary.methods)):
                raise AssertionError(
                    f"{stem} m#{mid} pc={pc}: {name} method#{callee} out of bounds"
                )
        elif name in ("CallExtern", "Newobj"):
            ext = arg & 0xFFFF
            if not (0 <= ext < len(binary.extern_methods)):
                raise AssertionError(
                    f"{stem} m#{mid} pc={pc}: {name} ext#{ext} out of bounds"
                )


def _method_return_arity(binary: ifix_codec.IFixBinary, mid: int, opcodes: list[str]) -> int:
    decoded, _ = _iter_instructions(binary.methods[mid].insns, opcodes)
    for name, arg in decoded.values():
        if name == "Ret":
            return 1 if arg != 0 else 0
    return 0


def _simulate_cfg_stack(
    stem: str,
    label: str,
    mid: int,
    binary: ifix_codec.IFixBinary,
    opcodes: list[str],
) -> tuple[int, int, int]:
    """Run full CFG & stack-balance verification on an injected/hooked method."""
    md = binary.methods[mid]
    if md.ehs:
        raise AssertionError(f"{stem} {label} (m#{mid}): unexpected exception handlers in hook")

    decoded, _ = _iter_instructions(md.insns, opcodes)
    _, stack_spec = decoded[0]
    max_stack = stack_spec & 0xFFFF

    depths: dict[int, int] = {1: 0}
    work: list[int] = [1]
    peak = 0

    while work:
        pc = work.pop()
        if pc not in decoded:
            raise AssertionError(f"{stem} {label} (m#{mid}): non-instruction pc={pc}")
        depth = depths[pc]
        name, arg = decoded[pc]

        if name in _PUSH1:
            pop_n, push_n = 0, 1
        elif name in _POP0_PUSH0:
            pop_n, push_n = 0, 0
        elif name in _POP1_PUSH1:
            pop_n, push_n = 1, 1
        elif name in _POP1_PUSH0:
            pop_n, push_n = 1, 0
        elif name in _POP2_PUSH1:
            pop_n, push_n = 2, 1
        elif name in _POP2_PUSH0:
            pop_n, push_n = 2, 0
        elif name in _POP3_PUSH0:
            pop_n, push_n = 3, 0
        elif name in _BR_1ARG:
            pop_n, push_n = 1, 0
        elif name in _BR_2ARG:
            pop_n, push_n = 2, 0
        elif name in _BR_UNCOND:
            pop_n, push_n = 0, 0
        elif name == "Newobj":
            pop_n, push_n = (arg >> 16) & 0xFFFF, 1
        elif name == "Newanon":
            anon = binary.anonymous_store[arg]
            pop_n, push_n = int(anon["ctor_pnum"]), 1
        elif name in ("Call", "Callvirt"):
            narg = (arg >> 16) & 0xFFFF
            callee = arg & 0xFFFF
            pop_n = narg
            push_n = _method_return_arity(binary, callee, opcodes)
        elif name == "CallExtern":
            narg = (arg >> 16) & 0xFFFF
            ext = arg & 0xFFFF
            sig = binary.extern_methods[ext]
            pop_n = narg
            push_n = 0 if _is_void_extern(binary, sig) else 1
        elif name == "Ret":
            want = 1 if arg != 0 else 0
            if depth != want:
                raise AssertionError(
                    f"{stem} {label} (m#{mid}) pc={pc}: Ret(arg={arg}) depth={depth} != {want}"
                )
            continue
        elif name in ("Throw", "Rethrow"):
            if name == "Throw" and depth < 1:
                raise AssertionError(f"{stem} {label} (m#{mid}) pc={pc}: Throw underflow")
            continue
        else:
            raise AssertionError(f"{stem} {label} (m#{mid}) pc={pc}: unhandled opcode {name}")

        if depth < pop_n:
            raise AssertionError(
                f"{stem} {label} (m#{mid}) pc={pc}: {name} stack underflow (depth={depth} < pop={pop_n})"
            )
        new_depth = depth - pop_n + push_n
        if new_depth > max_stack:
            raise AssertionError(
                f"{stem} {label} (m#{mid}) pc={pc}: {name} stack overflow ({new_depth} > max_stack={max_stack})"
            )
        if new_depth > peak:
            peak = new_depth

        if name == "Br":
            succs = [pc + arg]
        elif name in _BR_1ARG or name in _BR_2ARG:
            succs = [pc + 1, pc + arg]
        elif name in ("Ldc_I8", "Ldc_R8"):
            succs = [pc + 2]
        else:
            succs = [pc + 1]

        for succ in succs:
            if succ in depths:
                if depths[succ] != new_depth:
                    raise AssertionError(
                        f"{stem} {label} (m#{mid}) pc={succ}: stack merge mismatch "
                        f"({depths[succ]} vs {new_depth} from pc={pc} {name})"
                    )
            else:
                depths[succ] = new_depth
                work.append(succ)

    return len(depths), peak, max_stack


def _find_fix_method_id(
    binary: ifix_codec.IFixBinary,
    decl_prefix: str,
    method_name: str,
) -> int:
    for fi in binary.fix_infos:
        if _short_type(binary.type_name(fi.sig.decl_type)) == decl_prefix and fi.sig.name == method_name:
            return fi.method_id
    raise AssertionError(f"missing fix_info for {decl_prefix}::{method_name}")


def _called_extern_sigs(
    binary: ifix_codec.IFixBinary,
    mid: int,
    opcodes: list[str],
) -> list[tuple[int, str, str, int, int]]:
    """Return [(pc, short_decl_type, method_name, sig_nparams, call_narg), ...]."""
    decoded, _ = _iter_instructions(binary.methods[mid].insns, opcodes)
    out: list[tuple[int, str, str, int, int]] = []
    for pc, (name, arg) in sorted(decoded.items()):
        if name == "CallExtern":
            narg = (arg >> 16) & 0xFFFF
            ext = arg & 0xFFFF
            sig = binary.extern_methods[ext]
            out.append((pc, _short_type(binary.type_name(sig.decl_type)), sig.name, len(sig.params), narg))
    return out


class IFixPackageVerifyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.opcodes = _load_opcodes()
        cls.manifest, cls.binaries = _load_koicheat_binaries()

    def test_package_decrypts_and_parses_cleanly(self) -> None:
        paths = [f["path"] for f in self.manifest["files"]]
        for relpath in EXPECTED_FILES:
            self.assertIn(relpath, paths)
        for stem in ("HeroSkin_1", "HeroSkin_2"):
            b = self.binaries[stem]
            self.assertGreater(len(b.methods), 0)
            self.assertGreater(len(b.fix_infos), 0)

    def test_all_methods_structural_validity(self) -> None:
        for stem in ("HeroSkin_1", "HeroSkin_2"):
            b = self.binaries[stem]
            for mid in range(len(b.methods)):
                _check_method_structural(stem, mid, b, self.opcodes)

    def test_injected_methods_cfg_and_stack_balance(self) -> None:
        for stem, hooks in INJECTED_HOOKS.items():
            b = self.binaries[stem]
            for decl_type, method_name in hooks:
                with self.subTest(stem=stem, hook=f"{decl_type}::{method_name}"):
                    mid = _find_fix_method_id(b, decl_type, method_name)
                    visited, peak, max_stack = _simulate_cfg_stack(
                        stem, f"{decl_type}::{method_name}", mid, b, self.opcodes
                    )
                    self.assertGreater(visited, 0)
                    self.assertLessEqual(peak, max_stack)

    def test_no_drawtexture_8arg_in_heroskin1(self) -> None:
        b1 = self.binaries["HeroSkin_1"]
        bad_calls: list[tuple[int, int, int, int]] = []
        for mid in range(len(b1.methods)):
            for pc, decl, name, nparams, narg in _called_extern_sigs(b1, mid, self.opcodes):
                if decl == "UnityEngine.GUI" and name == "DrawTexture" and (nparams == 8 or narg == 8):
                    bad_calls.append((mid, pc, nparams, narg))
        self.assertEqual(
            len(bad_calls), 0,
            f"unexpected GUI.DrawTexture/8 calls ({len(bad_calls)}): {bad_calls[:10]}",
        )

    def test_no_readpixels_or_setpixel_in_ongui(self) -> None:
        b1 = self.binaries["HeroSkin_1"]
        ongui_mid = _find_fix_method_id(b1, "com.tencent.pandora.LogConsole", "OnGUI")
        calls = _called_extern_sigs(b1, ongui_mid, self.opcodes)
        readpixels = [c for c in calls if c[1] == "UnityEngine.Texture2D" and c[2] == "ReadPixels"]
        setpixel = [c for c in calls if c[1] == "UnityEngine.Texture2D" and c[2] == "SetPixel"]
        self.assertEqual(len(readpixels), 0, f"Texture2D.ReadPixels found in OnGUI: {readpixels[:10]}")
        self.assertEqual(len(setpixel), 0, f"Texture2D.SetPixel found in OnGUI: {setpixel[:10]}")

    def test_no_hard_vision_gate_in_ongui(self) -> None:
        b1 = self.binaries["HeroSkin_1"]
        ongui_mid = _find_fix_method_id(b1, "com.tencent.pandora.LogConsole", "OnGUI")
        calls = _called_extern_sigs(b1, ongui_mid, self.opcodes)
        visfor = [c for c in calls if c[1] == "Kyrios.Actor.ActorLinker" and c[2] == "IsVisibleFor"]
        self.assertEqual(
            len(visfor), 0,
            f"ActorLinker.IsVisibleFor must not be called in LogConsole.OnGUI (breaks fog-of-war ESP/CD): {visfor}",
        )

    def test_koi_package_size_budget(self) -> None:
        size_bytes = KOI_PATH.stat().st_size
        self.assertLess(
            size_bytes,
            640 * 1024,
            f"koicheat.koi exceeds 640 KB budget: {size_bytes} B",
        )

    def test_required_features_strings_and_externs_present(self) -> None:
        b1 = self.binaries["HeroSkin_1"]
        b2 = self.binaries["HeroSkin_2"]

        # Required strings in HeroSkin_1
        s1 = set(b1.intern_strings)
        for key in (
            "koi_skin_", "koi_o_box", "koi_o_icon", "koi_apply", "koi_cfg_v8", "koi_cfg_v9",
            "koi_o_line", "koi_o_jtmr", "koi_o_gult", "koi_o_recall", "koi_o_equip",
            "koi_o_tower", "koi_esp_scale", "koi_esp_theme", "koi_o_smite", "koi_o_qswap",
        ):
            self.assertTrue(key in s1, f"{key!r} missing from HeroSkin_1 intern_strings")
        for key in ("koi_o_m_hp",):
            self.assertNotIn(key, s1, f"{key!r} must be removed from HeroSkin_1 intern_strings")

        # Required strings in HeroSkin_2
        s2 = set(b2.intern_strings)
        for key in ("koi_cd_v1", "koi_skin_", "koi_apply"):
            self.assertTrue(key in s2, f"{key!r} missing from HeroSkin_2 intern_strings")

        # LGameActorMgr.PostUpdateFrame MUST NOT be hooked (breaks lockstep/skill+/HP/movement);
        # instead verify ActorServerDataProvider.ConvertServerHeroInfo, PlayerBase.IsAtMyTeam,
        # and LHeroWrapper.BuildComSyncData (enemy skill CD sync) are hooked.
        b2_fixed = {(b2.extern_types[fi.sig.decl_type].split(",")[0].split(".")[-1], fi.sig.name) for fi in b2.fix_infos}
        self.assertNotIn(("LGameActorMgr", "PostUpdateFrame"), b2_fixed, "PostUpdateFrame must not be hooked in HeroSkin_2")
        self.assertIn(("ActorServerDataProvider", "ConvertServerHeroInfo"), b2_fixed)
        self.assertIn(("PlayerBase", "IsAtMyTeam"), b2_fixed)
        self.assertIn(("LHeroWrapper", "BuildComSyncData"), b2_fixed)
        b2_cd_mid = _find_fix_method_id(b2, "NucleusDrive.Logic.LHeroWrapper", "BuildComSyncData")
        b2_cd_calls = _called_extern_sigs(b2, b2_cd_mid, self.opcodes)
        self.assertTrue(
            any(c[1] == "NucleusDrive.Logic.LHeroWrapper" and c[2] == "<>iFixBaseProxy_BuildComSyncData" for c in b2_cd_calls),
            "BuildComSyncData hook must call <>iFixBaseProxy_BuildComSyncData",
        )
        self.assertTrue(
            any(c[1] == "NucleusDrive.Logic.LHeroWrapper" and c[2] == "FillActorData" for c in b2_cd_calls),
            "BuildComSyncData hook must preserve FillActorData",
        )
        self.assertTrue(
            any(c[1] == "NucleusDrive.Logic.SkillSlot" and c[2] == "RefreshToClient" for c in b2_cd_calls),
            "BuildComSyncData hook must call Logic.SkillSlot.RefreshToClient for enemy CD sync",
        )

        # UnityEngine.Object.op_Implicit, HeroWrapperData CD getters & real minimap projection in LogConsole.OnGUI
        ongui_mid = _find_fix_method_id(b1, "com.tencent.pandora.LogConsole", "OnGUI")
        ongui_calls = _called_extern_sigs(b1, ongui_mid, self.opcodes)
        op_impl_calls = [c for c in ongui_calls if c[1] == "UnityEngine.Object" and c[2] == "op_Implicit"]
        self.assertGreater(len(op_impl_calls), 0, "UnityEngine.Object.op_Implicit not called in LogConsole.OnGUI")
        hw_calls = [c for c in ongui_calls if c[1] == "Kyrios.Actor.HeroWrapperData"]
        self.assertTrue(
            any(c[2] == "get_SkillSlot3CD" for c in hw_calls)
            and any(c[2] == "get_SkillSlot5CD" for c in hw_calls),
            f"HeroWrapperData CD getters missing in LogConsole.OnGUI: {hw_calls}",
        )
        mm_calls = [
            c for c in ongui_calls
            if c[1] == "Assets.Scripts.GameSystem.MiniMapSysUT"
            and c[2] == "Set3DUIWorldPos_ByScreenPoint"
        ]
        self.assertGreater(len(mm_calls), 0, "MiniMapSysUT.Set3DUIWorldPos_ByScreenPoint not called in LogConsole.OnGUI")
        evt_type_calls = [c for c in ongui_calls if c[1] == "UnityEngine.Event" and c[2] == "get_type"]
        self.assertGreater(len(evt_type_calls), 0, "Event.get_type early-exit missing in LogConsole.OnGUI")


if __name__ == "__main__":
    unittest.main()
