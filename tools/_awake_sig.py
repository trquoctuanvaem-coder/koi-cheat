import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
import ifix_codec as ic
old = ic.parse(Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_1.plain").read_bytes())
for i in [53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64]:
    fi = old.fix_infos[i]
    print("FIX", i, old.extern_types[fi.sig.decl_type].split(",")[0], "::", fi.sig.name)
    for p in fi.sig.params:
        print("   ", repr(old.extern_types[p]))
print("--- externs")
for idx in [632, 636, 671, 697, 698, 699, 700, 701, 702]:
    m = old.extern_methods[idx]
    print(idx, old.extern_types[m.decl_type].split(",")[0], "::", m.name)
    for p in m.params:
        print("   ", repr(old.extern_types[p]))
