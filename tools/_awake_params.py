import sys
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
import metadata_parser as mp
from _agentA_typeres import get

md = mp.Metadata(mp.DEFAULT_META)
T = get()
want = {"AwakeSkinHelper", "CharacterModelParam", "CharacterCustomizationUtils", "CSkinInfo"}
for t in md.types:
    if t.name in want:
        for m in md.methods_of(t):
            s = mp.parse_method_sig(md, m)
            nm = s.split("(")[0].split("::")[-1].split(" ")[-1]
            if any(k in s for k in ("GetUnlockHighest", "GetHeroSkinPicFeature", "GetHeroSkinLabelPic", "GetAwakeSkin", "GetHeroSkinPicFeature", "GetAwakenFeatureList", "GetHighestAwakenFeatureContent", "IsSkinAwakenLobbyResourceReady", "InitMasterAwakeSkin", "IsAwakeSkin", "GetSkinCfgId", "GetHeroSkinID")):
                print(t.name, m.index, s)
                # try param names
                try:
                    pn = m.param_names if hasattr(m, "param_names") else None
                except Exception:
                    pn = None
