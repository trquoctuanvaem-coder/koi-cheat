#!/usr/bin/env python3
"""Test toi thieu: chi them 1 intern string KHONG dung toi, giu nguyen moi thu khac.

Muc dich: phan biet (a) game tu choi moi thay doi HeroSkin_1.bytes (integrity check)
voi (b) loi do sua bytecode/extern.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
import ifix_codec as ic  # noqa: E402
import ifix_writer  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "min1"
    b = ic.parse(PLAIN.read_bytes())
    n_str0 = len(b.intern_strings)
    b.intern_strings.append(f"KOI_PAD_{tag}")
    plain = ifix_writer.serialize(b)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("strings", n_str0, "->", len(b.intern_strings), "plain", len(PLAIN.read_bytes()), "->", len(plain), "wrapped", len(blob))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
