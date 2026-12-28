#!/usr/bin/env python3
"""Test hook B: chi doi string log cua method 0 HeroSkin_1 (khong them extern type/method).

Method 0 (GetHOKDeviceDefaultLevel) co:
  Ldsfld bqlog.SGameLog
  Ldstr 0 ('GetHOKDeviceDefaultLevel Fix')
  CallExtern bq.log.info(string, string)
Doi operand cua Ldstr thanh index cua string moi them vao cuoi intern_strings.
"""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
import ifix_asm  # noqa: E402
import ifix_codec as ic  # noqa: E402
import ifix_writer  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "b1"
    out = sys.argv[2] if len(sys.argv) > 2 else r"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.b.bytes"
    b = ic.parse(PLAIN.read_bytes())
    b.intern_strings.append(f"KOI_STR_OK:{tag}")
    new_idx = len(b.intern_strings) - 1
    m = b.methods[0]
    changed = 0
    for i, (code, operand) in enumerate(m.insns):
        if ifix_asm.OPCODES[code] == "Ldstr" and operand == 0:
            m.insns[i] = (code, new_idx)
            changed += 1
    print("changed Ldstr count:", changed, "new idx", new_idx)
    plain = ifix_writer.serialize(b)
    blob = hc.encrypt(plain, "HeroSkin_1")
    Path(out).write_bytes(blob)
    print("plain", len(plain), "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
