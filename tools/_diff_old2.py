import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
import ifix_codec as ic, ifix_asm, heroskin_codec as hc

REV = {v: k for k, v in ifix_asm.OPINDEX.items()}
old = ic.parse(Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_1.plain").read_bytes())
new = ic.parse(hc.decrypt(Path(sys.argv[1] if len(sys.argv) > 1 else r"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.skin10.bytes").read_bytes(), "HeroSkin_1"))

def tname(b, i):
    if not isinstance(i, int) or i < 0 or i >= len(b.extern_types):
        return f"?{i}"
    return b.extern_types[i].split(",")[0].strip()

def fix_method_name(b, mid):
    for fi in b.fix_infos:
        if fi.method_id == mid:
            return f"{tname(b, fi.sig.decl_type).split('.')[-1]}::{fi.sig.name}/{len(fi.sig.params)}"
    return f"method#{mid}"

def norm(b, mid):
    out = []
    for code, arg in b.methods[mid].insns:
        op = REV.get(code, f"?{code}")
        if op == "StackSpace":
            continue
        if op == "CallExtern":
            ext = arg & 0xffff
            if ext < len(b.extern_methods):
                em = b.extern_methods[ext]
                a = f"{tname(b, em.decl_type)}::{em.name}({','.join(tname(b,p) for p in em.params)})"
            else:
                a = f"EXT?{ext}"
            out.append((op, f"{arg>>16}|{a}"))
        elif op == "Call":
            out.append((op, fix_method_name(b, arg & 0xffff)))
        elif op in ("Ldfld", "Stfld", "Ldflda", "Ldsfld", "Stsfld"):
            f = b.fields[arg] if arg < len(b.fields) else None
            out.append((op, f"{tname(b, f.decl_type)}::{f.name}" if f else f"FLD?{arg}"))
        elif op == "Ldstr":
            out.append((op, b.intern_strings[arg]))
        elif op in ("Newobj", "Initobj", "Newarr", "Box", "Castclass", "Isinst", "Ldftn", "Ldvirtftn"):
            out.append((op, tname(b, arg)))
        elif op in ("Ldc_R4", "Ldc_R8"):
            out.append((op, str(arg)))
        else:
            out.append((op, str(arg)))
    return out

def sigkey(b, fi):
    return (tname(b, fi.sig.decl_type), fi.sig.name, tuple(tname(b, p) for p in fi.sig.params))

oldmap = {}
for fi in old.fix_infos:
    oldmap[sigkey(old, fi)] = fi

only_new_extra = []
for idx, fi in enumerate(new.fix_infos):
    k = sigkey(new, fi)
    SKIN_TYPES = ("AwakeSkinHelper","CRoleInfo","CSkinInfo","HeroSelectNormalWindow","HeroSelectBanPickWindow","CharacterModelParam","CharacterCustomizationUtils","TriggerParticle")
    if tname(new, fi.sig.decl_type).split('.')[-1] not in SKIN_TYPES:
        continue
    if k in oldmap:
        ofi = oldmap[k]
        a = norm(old, ofi.method_id)
        c = norm(new, fi.method_id)
        # ignore StackSpace already; ignore leading Ldc_I4 hotfix style
        if a == c:
            print(f"SAME {idx:2d} {k[0].split('.')[-1]}.{k[1]}/{len(k[2])}")
        else:
            print(f"DIFF {idx:2d} {k[0].split('.')[-1]}.{k[1]}/{len(k[2])} old={len(a)} new={len(c)}")
            n = max(len(a), len(c))
            shown = 0
            for j in range(n):
                x = a[j] if j < len(a) else None
                y = c[j] if j < len(c) else None
                if x != y:
                    print(f"   {j:3d} old {x} | new {y}")
                    shown += 1
                    if shown >= 18:
                        print("   ...")
                        break
    else:
        only_new_extra.append((idx, k))
print("--- extra in new (not in old):")
for idx, k in only_new_extra:
    print(idx, k[0].split('.')[-1] + "." + k[1] + "/" + str(len(k[2])))
print("--- old not matched:")
newkeys = {sigkey(new, fi) for fi in new.fix_infos}
for fi in old.fix_infos:
    k = sigkey(old, fi)
    if k not in newkeys and tname(old, fi.sig.decl_type).split('.')[-1] in ("AwakeSkinHelper","CRoleInfo","CSkinInfo","HeroSelectNormalWindow","HeroSelectBanPickWindow","CharacterModelParam","CharacterCustomizationUtils","TriggerParticle"):
        print(k[0].split('.')[-1] + "." + k[1] + "/" + str(len(k[2])))
