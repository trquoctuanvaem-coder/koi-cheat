import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
import ifix_codec as ic, ifix_asm, heroskin_codec as hc

REV = {v: k for k, v in ifix_asm.OPINDEX.items()}
old = ic.parse(Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_1.plain").read_bytes())
new = ic.parse(hc.decrypt(Path(r"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.skin10.bytes").read_bytes(), "HeroSkin_1"))

def resolve(b, op, arg):
    if op in ("CallExtern", "Callvirt"):
        narg = arg >> 16; ext = arg & 0xffff
        if ext < len(b.extern_methods):
            em = b.extern_methods[ext]
            return f"EXT:{b.extern_types[em.decl_type].split(',')[0]}::{em.name}"
        return f"EXT?{ext}"
    if op == "Call":
        return f"VM:{arg & 0xffff}"
    if op in ("Ldfld", "Stfld", "Ldflda", "Ldsfld", "Stsfld"):
        if arg < len(b.fields):
            f = b.fields[arg]
            return f"FLD:{b.extern_types[f.decl_type].split(',')[0]}::{f.name}"
        return f"FLD?{arg}"
    if op == "Ldstr":
        if arg < len(b.intern_strings):
            return f"STR:{b.intern_strings[arg]!r}"
    if op in ("Newobj", "Initobj", "Newarr", "Box", "Castclass", "Isinst", "Ldftn", "Ldvirtftn"):
        if arg < len(b.extern_types):
            return f"TYP:{b.extern_types[arg][:40]}"
    return str(arg)

def norm(b, mid):
    out = []
    for code, arg in b.methods[mid].insns:
        op = REV.get(code, f"?{code}")
        if op == "StackSpace":
            continue
        out.append((op, resolve(b, op, arg) if op in ("CallExtern","Callvirt","Call","Ldfld","Stfld","Ldflda","Ldsfld","Stsfld","Ldstr","Newobj","Initobj","Newarr","Box","Castclass","Isinst","Ldftn","Ldvirtftn") else str(arg)))
    return out

oldmap = {}
for i, fi in enumerate(old.fix_infos):
    oldmap.setdefault(fi.sig.name, []).append(fi)

names = ["GetHeroWearSkinId","GetSkinCfgId","IsHaveHeroSkin","GetSkinOwnState","IsCanUseSkin","GetHeroSkinCount","GetHeroSkinWakeData","GetAwakeSkinData","GetAwakeSkinUnlockFeatures","GetUnlockHighestLobbyMoviePath","GetUnlockHighestLobbyShowNodePath","GetUnlockHighestLobbyCameraPath","GetUnlockHighestLobbyBGAndTablePath","GetHeroSkinLabelPic","GetHeroSkinPicFeature","InitMasterAwakeSkin","IsSkinAwakenLobbyResourceReady"]
for i, fi in enumerate(new.fix_infos):
    if fi.sig.name not in names or i < 32: continue
    cnt = len(fi.sig.params)
    cands = [x for x in oldmap.get(fi.sig.name, []) if len(x.sig.params) == cnt]
    if not cands:
        print("NO OLD", fi.sig.name); continue
    ofi = cands[0]
    a = norm(old, ofi.method_id); b = norm(new, fi.method_id)
    # map old VM call ids to method names? keep simple
    if a != b:
        print(f"DIFF {fi.sig.name}/{cnt}: old len {len(a)} new len {len(b)}")
        for k in range(max(len(a), len(b))):
            x = a[k] if k < len(a) else None
            y = b[k] if k < len(b) else None
            if x != y:
                print("  ", k, "old", x, "| new", y)
                if k > 0 and sum(1 for _ in range(0)) == 0:
                    pass
        # print full normalized side by side if short
        if len(a) <= 40:
            print("  OLD:", a)
            print("  NEW:", b)
    else:
        print("SAME", fi.sig.name, cnt)
