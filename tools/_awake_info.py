import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
import ifix_codec as ic
import metadata_parser as mp

old = ic.parse(Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_1.plain").read_bytes())
for idx in [632, 636, 671, 697, 698, 699, 700, 701, 702]:
    m = old.extern_methods[idx]
    print(idx, old.extern_types[m.decl_type].split(",")[0], "::", m.name, "params=", [old.extern_types[p].split(",")[0] for p in m.params])

for i in range(53, 62):
    fi = old.fix_infos[i]
    print(i, fi.sig.name, [old.extern_types[p].split(",")[0] for p in fi.sig.params], "mid", fi.method_id)

md = mp.Metadata(mp.DEFAULT_META)
for t in md.types:
    if t.name in ("RES_SKIN_WAKE_FEATURE_CONTENT",):
        print("TYPE", t.fullname)
        for f in md.fields_of(t):
            print("  ", f[1], f[2])
