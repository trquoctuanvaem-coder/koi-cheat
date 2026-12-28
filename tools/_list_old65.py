import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
import ifix_codec as ic
old = ic.parse(Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\yangjiii\old_HeroSkin_1.plain").read_bytes())
for i, fi in enumerate(old.fix_infos):
    dt = old.extern_types[fi.sig.decl_type].split(",")[0]
    ps = ",".join(old.extern_types[p].split(",")[0].split(".")[-1] for p in fi.sig.params)
    m = old.methods[fi.method_id]
    print(f"{i:2d} vm{fi.method_id:3d} ins{len(m.insns):3d} {dt.split('.')[-1]}::{fi.sig.name}({ps})")
