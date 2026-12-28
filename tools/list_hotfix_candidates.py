#!/usr/bin/env python3
"""Liet ke cac method co IDMAP (IFix instrumented) phu hop de hook per-frame / OnGUI.

In: data/idmap.json + metadata decoded.
Out: candidate method + declaring type + params (tu metadata).
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import ifix_idmap  # noqa: E402
import metadata_parser as mp  # noqa: E402

META = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\global_metadata_decoded.dat"
IDMAP = HERE.parent / "data" / "idmap.json"


def mangle(s: str) -> str:
    return s.replace(".", "-").replace("+", "-").replace("`", "").replace("<", "-").replace(">", "-")


def main() -> int:
    want = sys.argv[1] if len(sys.argv) > 1 else "OnGUI|OnPostRender|OnPreRender|OnWillRenderObject|OnDrawGizmos"
    rx = re.compile(r"^(.*)-([A-Za-z_][A-Za-z0-9_]*?)(\d+)$")
    entries = json.loads(IDMAP.read_text(encoding="utf-8"))
    md = mp.Metadata(META)
    by_mangled = {}
    for t in md.types:
        by_mangled.setdefault(mangle(t.fullname), t)
    # method sigs lookup by (type index, name, param count)
    out = []
    for e in entries:
        m = rx.match(e["name"])
        if not m:
            continue
        cls, meth, ov = m.groups()
        if not re.fullmatch(want, meth):
            continue
        t = by_mangled.get(cls)
        if t is None:
            continue
        sigs = []
        for mm in md.methods_of(t):
            if mm.name == meth:
                sigs.append(mp.parse_method_sig(md, mm))
        out.append((t.fullname, meth, ov, e["assembly"], e["idmap"], e["field"], sigs))
    for full, meth, ov, asm, idmap, field, sigs in out:
        print(f"{meth}[{ov}] {full}  ({asm}, {idmap}, field={field})")
        for s in sigs:
            print("      ", s)
    print("total", len(out))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
