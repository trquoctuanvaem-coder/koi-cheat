import sys
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
import ifix_codec as ic, ifix_writer, heroskin_codec as hc

src = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.skin10.bytes").read_bytes()
plain = hc.decrypt(src, "HeroSkin_1")
b = ic.parse(plain)
tag = sys.argv[1]
drop = set(sys.argv[2:])

def key(fi):
    return f"{fi.sig.name}"

kept = []
for i, fi in enumerate(b.fix_infos):
    if i >= 32 and (str(i) in drop or fi.sig.name in drop):
        continue
    kept.append(fi)
# Also drop param count specific not supported
b.fix_infos = kept
out_plain = ifix_writer.serialize(b)
out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
out.write_bytes(hc.encrypt(out_plain, "HeroSkin_1"))
print("kept", len(kept), "->", out)
for i, fi in enumerate(kept):
    if i >= 32:
        print(i, fi.sig.name, len(fi.sig.params))
