#!/usr/bin/env python3
"""AgentA offline metadata query tool (type-index resolution via ELF relocations).

Usage:
  python tools/_agentA_meta.py cls <FullTypeName>
  python tools/_agentA_meta.py q <regex> [limit]          # search types
  python tools/_agentA_meta.py m <regex> [limit]          # search methods across types
  python tools/_agentA_meta.py cm <ClassRegex> <MethodRegex> [limit]
  python tools/_agentA_meta.py idm <regex> [limit]        # idmap-instrumented type::method
  python tools/_agentA_meta.py fields <regex> [limit]
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import metadata_parser as mp  # noqa: E402
import _agentA_typeres as tr  # noqa: E402

ROOT = HERE.parent
META = mp.DEFAULT_META


def load_idmap():
    raw = json.loads((ROOT / "data" / "idmap.json").read_text(encoding="utf-8"))
    rx = re.compile(r"^(.*)-([A-Za-z_][A-Za-z0-9_]*?)(\d+)$")
    tbl: dict[str, dict[str, list[int]]] = {}
    for e in raw:
        m = rx.match(e["name"])
        if not m:
            continue
        cls, meth, ov = m.groups()
        tbl.setdefault(cls, {}).setdefault(meth, []).append(int(ov))
    return tbl, raw


def mangle(s: str) -> str:
    return s.replace(".", "-").replace("+", "-").replace("`", "").replace("<", "-").replace(">", "-")


def main() -> int:
    md = mp.Metadata(META)
    T = tr.get()
    idtbl, _ = load_idmap()
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        return 0
    cmd = args[0]
    if cmd == "q":
        pat = re.compile(args[1], re.I)
        lim = int(args[2]) if len(args) > 2 else 80
        n = 0
        for t in md.types:
            if pat.search(t.fullname):
                print(f"[{t.index:5d}] {md.type_image(t):30s} {t.fullname} fields={t.field_count} methods={t.method_count}")
                n += 1
                if n >= lim:
                    break
    elif cmd == "cls":
        name = args[1]
        hits = [t for t in md.types if t.fullname == name or t.name == name]
        if not hits:
            print("not found; candidates:")
            for t in md.types:
                if name.lower() in t.fullname.lower():
                    print(f"  [{t.index}] {t.fullname}")
            return 0
        for t in hits[:4]:
            print(f"=== [{t.index}] {t.fullname} image={md.type_image(t)} parent={t.parent} flags=0x{t.flags:x} fields={t.field_count} methods={t.method_count}")
            ids = idtbl.get(mangle(t.fullname), {})
            print("FIELDS:")
            for fi, fn, ft, tok in md.fields_of(t):
                print(f"  f[{fi}] {fn}: {T.resolve(ft)}  (tidx={ft})")
            print("METHODS:")
            for m in md.methods_of(t):
                ps = []
                for _, pn, pti in md.params_of(m):
                    ps.append(f"{T.resolve(pti)} {pn}")
                ret = T.resolve(m.return_type)
                ovs = ids.get(m.name, [])
                print(f"  m[{m.index}] {m.name}({', '.join(ps)}) -> {ret}  idmap={ovs} flags=0x{m.flags:x}")
    elif cmd == "m":
        pat = re.compile(args[1], re.I)
        lim = int(args[2]) if len(args) > 2 else 80
        n = 0
        for t in md.types:
            for m in md.methods_of(t):
                if pat.search(m.name):
                    ps = [f"{T.resolve(pti)} {pn}" for _, pn, pti in md.params_of(m)]
                    ret = T.resolve(m.return_type)
                    ovs = idtbl.get(mangle(t.fullname), {}).get(m.name, [])
                    print(f"[{t.index}] {t.fullname}::m[{m.index}] {m.name}({', '.join(ps)}) -> {ret} idmap={ovs[:4]} n_ov={len(ovs)} flags=0x{m.flags:x}")
                    n += 1
                    if n >= lim:
                        return 0
    elif cmd == "cm":
        cpat = re.compile(args[1], re.I)
        mpat = re.compile(args[2], re.I)
        lim = int(args[3]) if len(args) > 3 else 80
        n = 0
        for t in md.types:
            if not cpat.search(t.fullname):
                continue
            for m in md.methods_of(t):
                if mpat.search(m.name):
                    ps = [f"{T.resolve(pti)} {pn}" for _, pn, pti in md.params_of(m)]
                    ret = T.resolve(m.return_type)
                    ovs = idtbl.get(mangle(t.fullname), {}).get(m.name, [])
                    print(f"[{t.index}] {t.fullname}::m[{m.index}] {m.name}({', '.join(ps)}) -> {ret} idmap={ovs[:4]} n_ov={len(ovs)} flags=0x{m.flags:x}")
                    n += 1
                    if n >= lim:
                        return 0
    elif cmd == "idm":
        pat = re.compile(args[1], re.I)
        lim = int(args[2]) if len(args) > 2 else 100
        n = 0
        for t in md.types:
            ids = idtbl.get(mangle(t.fullname), {})
            if not ids:
                continue
            for mn, ovs in ids.items():
                if pat.search(mn) or pat.search(t.fullname):
                    print(f"{t.fullname}::{mn} ov={ovs}")
                    n += 1
                    if n >= lim:
                        return 0
    elif cmd == "fields":
        pat = re.compile(args[1], re.I)
        lim = int(args[2]) if len(args) > 2 else 100
        n = 0
        for t in md.types:
            for fi, fn, ft, tok in md.fields_of(t):
                if pat.search(fn):
                    print(f"{t.fullname}.{fn}: {T.resolve(ft)}")
                    n += 1
                    if n >= lim:
                        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
