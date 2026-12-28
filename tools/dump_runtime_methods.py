#!/usr/bin/env python3
"""Dump toÃ n bá»™ method pointer cá»§a IL2CPP runtime (LiÃªn QuÃ¢n trÃªn MuMu) qua Frida.

VÃ¬ file libil2cpp.so trÃªn Ä‘Ä©a bá»‹ relocate/protect (cÃ¡c con trá» trong .data = 0),
ta Ä‘á»c CodeRegistration + MetadataRegistration + 88 CodeGenModule tá»« bá»™ nhá»› runtime
(Ä‘Ã£ relocate, ABSOLUTE pointer) rá»“i dá»±ng báº£ng:

    method_pointers[method_definition_index] = absolute_addr

Ghi ra:
    data/method_ptrs.bin   (uint64 little-endian Ã— 268741)
    data/runtime_info.json (base, code_registration, modules, rgctx...)

DÃ¹ng lÃ m ná»n cho tools/method_lookup.py Ä‘á»ƒ láº¥y Ä‘á»‹a chá»‰ code cá»§a báº¥t ká»³ method nÃ o.
"""
from __future__ import annotations

import argparse
import json
import struct
import sys
from pathlib import Path

import frida

sys.path.insert(0, str(Path(__file__).resolve().parent))
from metadata_parser import Metadata  # noqa: E402

DEFAULT_META = r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\global_metadata_decoded.dat"
DEFAULT_OUT_DIR = Path(__file__).resolve().parent.parent / "data"
DEFAULT_BASE = 0x400024800000
CODE_REG_VA = 0x0A0A2CA0
META_REG_VA = 0x0A2F1970

JS = r"""
rpc.exports = {
  readu64: function(addr) { return ptr(addr).readU64().toString(); },
  readu32: function(addr) { return ptr(addr).readU32(); },
  readbytes: function(addr, n) {
    var b = ptr(addr).readByteArray(n);
    if (b === null) return null;
    var u = new Uint8Array(b), s = '';
    var CH = 0x8000;
    for (var i = 0; i < u.length; i += CH) {
      s += String.fromCharCode.apply(null, u.subarray(i, i + CH));
    }
    return s;
  },
  listmods: function(listAddr, n) {
    var base = ptr(listAddr), out = [];
    for (var i = 0; i < n; i++) {
      var m = base.add(i * 8).readPointer();
      var q = [];
      for (var j = 0; j < 17; j++) q.push(m.add(j * 8).readU64().toString());
      out.push(q);
    }
    return out;
  },
  readstr: function(addr) {
    try { return ptr(addr).readCString(); } catch (e) { return null; }
  }
};
"""


def readbytes(exports, addr: int, size: int) -> bytes:
    chunks = []
    pos = 0
    step = 4 * 1024 * 1024
    while pos < size:
        n = min(step, size - pos)
        s = exports.readbytes(addr + pos, n)
        if s is None:
            raise RuntimeError(f"cannot read 0x{addr + pos:x}+{n}")
        b = s.encode("latin-1") if isinstance(s, str) else bytes(s)
        if len(b) != n:
            raise RuntimeError(f"short read at 0x{addr + pos:x}: got {len(b)} want {n}")
        chunks.append(b)
        pos += n
    return b"".join(chunks)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--device", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, default=2304)
    ap.add_argument("--base", type=lambda x: int(x, 0), default=DEFAULT_BASE)
    ap.add_argument("--meta", default=DEFAULT_META)
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT_DIR))
    args = ap.parse_args()

    md = Metadata(args.meta)
    base = args.base
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    dev = frida.get_device_manager().add_remote_device(args.device)
    session = dev.attach(args.pid)
    script = session.create_script(JS)
    script.load()
    e = script.exports_sync

    cr_addr = base + CODE_REG_VA
    code_reg = [int(e.readu64(cr_addr + 8 * i)) for i in range(17)]
    cg_count = code_reg[15]
    cg_ptr = code_reg[16]
    print(f"CodeRegistration @0x{cr_addr:x}: codeGenModulesCount={cg_count} ptr=0x{cg_ptr:x}")
    assert 0 < cg_count < 512, f"unexpected codeGenModulesCount {cg_count}"

    meta_reg = [int(e.readu64(base + META_REG_VA + 8 * i)) for i in range(16)]
    print(f"MetadataRegistration: typesCount={meta_reg[6]} fieldOffsetsCount={meta_reg[10]} "
          f"metadataUsagesCount={meta_reg[14]}")

    raw_mods = e.listmods(cg_ptr, cg_count)
    modules = []
    for q in raw_mods:
        q = [int(x) for x in q]
        name = e.readstr(q[0])
        modules.append({
            "name": name,
            "raw_ptr": q[0],
            "method_count": q[1],
            "method_pointers_addr": q[2],
            "adjustor_thunk_count": q[3],
            "adjustor_thunks_addr": q[4],
            "invoker_indices_addr": q[5],
            "rgctx_ranges_count": q[8],
            "rgctx_ranges_addr": q[9],
            "rgctxs_count": q[10],
            "rgctxs_addr": q[11],
        })

    image_by_name = {im["name"]: im for im in md.images()}
    image_method_start: dict[int, int] = {}
    cur = 0
    for im in md.images():
        image_method_start[im["index"]] = cur
        cur += sum(md.types[t].method_count
                   for t in range(im["type_start"], im["type_start"] + im["type_count"]))
    assert cur == len(md.methods), (cur, len(md.methods))

    flat = [0] * len(md.methods)
    covered = [False] * len(md.methods)
    total_ptrs = 0
    for mod in modules:
        name = mod["name"]
        if name not in image_by_name:
            print("WARN: module without metadata image:", name)
            continue
        im = image_by_name[name]
        start = image_method_start[im["index"]]
        cnt = mod["method_count"]
        expected = sum(md.types[t].method_count
                       for t in range(im["type_start"], im["type_start"] + im["type_count"]))
        if cnt != expected:
            print(f"WARN: {name}: pointer count {cnt} != metadata {expected}")
        raw = readbytes(e, mod["method_pointers_addr"], cnt * 8)
        ptrs = struct.unpack(f"<{cnt}Q", raw)
        for k, p in enumerate(ptrs):
            flat[start + k] = p
            covered[start + k] = True
        mod["metadata_method_start"] = start
        total_ptrs += cnt

    missing = covered.count(False)
    nonzero = sum(1 for p in flat if p)
    print(f"modules={len(modules)} total_ptrs={total_ptrs} flat={len(flat)} missing={missing} nonzero={nonzero}")

    bin_path = out_dir / "method_ptrs.bin"
    with open(bin_path, "wb") as f:
        f.write(struct.pack(f"<{len(flat)}Q", *flat))
    info = {
        "pid": args.pid,
        "base": base,
        "code_registration_va": CODE_REG_VA,
        "metadata_registration_va": META_REG_VA,
        "code_registration_qwords": code_reg,
        "metadata_registration_qwords": meta_reg,
        "modules": modules,
        "method_count": len(flat),
        "missing": missing,
        "nonzero": nonzero,
    }
    info_path = out_dir / "runtime_info.json"
    info_path.write_text(json.dumps(info, ensure_ascii=False, indent=1), encoding="utf-8")
    print("wrote", bin_path, bin_path.stat().st_size, "bytes")
    print("wrote", info_path)
    session.detach()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

