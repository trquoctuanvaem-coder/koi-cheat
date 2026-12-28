import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
import ifix_codec as ic

orig = ic.parse(Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin").read_bytes())
old = ic.parse(Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_1.plain").read_bytes())

print("orig generic types:")
for i, t in enumerate(orig.extern_types):
    if "`" in t:
        print(" ", i, t[:160])
print("old generic types:")
for i, t in enumerate(old.extern_types):
    if "`" in t:
        print(" ", i, t[:200])
print("old wake fields:")
for i, f in enumerate(old.fields):
    if any(k in f.name for k in ("HeroSkinWake", "dwWakeSkinID", "m_skinEntry", "heroId", "m_eventParams", "m_heroEntry", "m_awakeLevel")):
        print(" ", i, f, old.extern_types[f.decl_type][:90])
print("old em relevant:")
for i, m in enumerate(old.extern_methods):
    dt = old.extern_types[m.decl_type]
    if any(k in m.name for k in ("get_Item", "get_Count", ".ctor", "IsOwnHero", "GetMasterRoleInfo", "GetHeroSkinCnt", "ToString", "Concat", "HasKey", "DeleteKey", "GetHeroSkinID", "GetHeroSkin", "IsAwakeSkin", "GetWearSkinIgnoreState", "GetAwakeSkinData")):
        if any(k in dt for k in ("List", "COMDT", "CRoleInfo", "String", "UInt32", "PlayerPrefs", "CSkinInfo", "AwakeSkin")):
            print(" ", i, dt[:110], "::", m.name, [old.extern_types[p][:45] for p in m.params], "gen", m.is_generic, m.gen_args)
