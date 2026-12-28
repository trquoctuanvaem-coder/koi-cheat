#!/usr/bin/env python3
"""Build variant cua HeroSkin_1.skin8 voi so fix_infos gioi han (de bisect loi load)."""
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc
import ifix_codec as ic
import ifix_writer
import build_skin1

def build(tag: str, keep_fixes: int) -> None:
    b = ic.parse(build_skin1.PLAIN.read_bytes())
    build_skin1.add_skin_hooks(b)
    b.fix_infos = b.fix_infos[:keep_fixes]
    plain = ifix_writer.serialize(b)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print(tag, "fixes", len(b.fix_infos), "methods", len(b.methods), "plain", len(plain))

if __name__ == "__main__":
    build(sys.argv[1], int(sys.argv[2]))
