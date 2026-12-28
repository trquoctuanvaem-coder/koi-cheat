#!/usr/bin/env python3
"""Doc bang IDMAP cua InjectFix tu global-metadata (v29) + doi chieu method/status.

IFix.IDMAP0/1... trong tung assembly chua cac field static literal:
    ten field = <TypeFullName thay '.'/'+' bang '-'>-<MethodName><overrideId>
    gia tri   = slot trong wrapper array (cung la 'methodId' ma proxy getPatch(id) dung)

Module nay parse fieldDefaultValues (v29) de lay gia tri int32 cua tung field,
tu do xac dinh phuong thuc nao co the bi hook qua fix_infos.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import metadata_parser as mp  # noqa: E402

DEFAULT_META = mp.DEFAULT_META

# Il2CppFieldDefaultValue v29: fieldIndex, typeIndex, dataIndex (3 x i32)
FDV_SIZE = 12
# typeIndex -> kich thuoc data trong fieldAndParameterDefaultValueData
TYPE_SIZES = {
    "System.Boolean": 1, "System.Byte": 1, "System.SByte": 1,
    "System.Int16": 2, "System.UInt16": 2, "System.Char": 2,
    "System.Int32": 4, "System.UInt32": 4, "System.Single": 4,
    "System.Int64": 8, "System.UInt64": 8, "System.Double": 8,
}


class IdmapTable:
    def __init__(self, md: mp.Metadata):
        self.md = md
        self._type_names = {t.index: t.fullname for t in md.types}
        self.defaults = self._parse_defaults()
        self.entries = self._parse_idmaps()

    def _parse_defaults(self) -> dict[int, tuple[int, int]]:
        """fieldIndex -> (typeIndex, dataIndex)."""
        f = self.md.fields
        off, size = f["fieldDefaultValuesOffset"], f["fieldDefaultValuesSize"]
        out: dict[int, tuple[int, int]] = {}
        for i in range(size // FDV_SIZE):
            fi, ti, di = struct.unpack_from("<iii", self.md.data, off + i * FDV_SIZE)
            out[fi] = (ti, di)
        return out

    def default_bytes(self, field_index: int) -> bytes | None:
        d = self.defaults.get(field_index)
        if d is None:
            return None
        ti, di = d
        tname = self._type_names.get(ti, "")
        n = TYPE_SIZES.get(tname, 4)
        base = self.md.fields["fieldAndParameterDefaultValueDataOffset"]
        if base + di + n > len(self.md.data) or base + di < 0:
            return None
        return self.md.data[base + di:base + di + n]

    def default_int(self, field_index: int) -> int | None:
        b = self.default_bytes(field_index)
        if b is None:
            return None
        if len(b) == 4:
            return struct.unpack("<i", b)[0]
        if len(b) == 1:
            return struct.unpack("<b", b)[0]
        if len(b) == 2:
            return struct.unpack("<h", b)[0]
        return int.from_bytes(b, "little", signed=True)

    def _parse_idmaps(self) -> list[dict]:
        entries = []
        for t in self.md.types:
            if not t.fullname.startswith("IFix.IDMAP"):
                continue
            for fi, fname, ftype, ftok in self.md.fields_of(t):
                if fname == "value__":
                    continue
                val = self.default_int(fi)
                entries.append({
                    "field": fi,
                    "idmap": t.fullname,
                    "assembly": self.md.type_image(t),
                    "name": fname,
                    "slot": val,
                    "field_type": ftype,
                })
        entries.sort(key=lambda e: e["field"])
        return entries

    def lookup(self, type_fullname: str, method_name: str, override_id: int = 0) -> dict | None:
        key = type_fullname.replace(".", "-").replace("+", "-") + "-" + method_name + str(override_id)
        for e in self.entries:
            if e["name"] == key:
                return e
        return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--meta", default=DEFAULT_META)
    ap.add_argument("--stats", action="store_true")
    ap.add_argument("--grep", default=None, help="loc theo ten field IDMAP")
    ap.add_argument("--limit", type=int, default=40)
    ap.add_argument("--dump", default=None, help="ghi toan bo ra json")
    args = ap.parse_args()
    md = mp.Metadata(args.meta)
    tab = IdmapTable(md)
    if args.stats:
        from collections import Counter
        c = Counter((e["assembly"], e["idmap"]) for e in tab.entries)
        for k, v in c.items():
            print(k, v)
        vals = [e["slot"] for e in tab.entries if e["slot"] is not None]
        print("entries", len(tab.entries), "with default", len(vals),
              "min", min(vals) if vals else None, "max", max(vals) if vals else None)
        # show raw type + bytes for first few
        for e in tab.entries[:8]:
            print(e["name"], e["field"], e["slot"],
                  (tab.default_bytes(e["field"]) or b"").hex())
    if args.grep:
        g = args.grep.lower()
        n = 0
        for e in tab.entries:
            if g in e["name"].lower():
                print(f"slot={e['slot']} field={e['field']} {e['assembly']} {e['name']}")
                n += 1
                if n >= args.limit:
                    break
        print("--", n, "shown --")
    if args.dump:
        Path(args.dump).write_text(json.dumps(tab.entries, ensure_ascii=False, indent=0))
        print("wrote", args.dump)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
