#!/usr/bin/env python3
"""Read-only probe: dump Il2CppType table from live Lien Quan process via frida.

Resolves metadata parameter/field typeIndex -> type name.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import frida

META_REG_RVA = 0xA2F1970

JS = r"""
rpc.exports = {
  modules: function() {
    return Process.enumerateModules().map(function(m) {
      return {name: m.name, base: m.base.toString(), size: m.size, path: m.path};
    });
  },
  readbytes: function(addr, n) {
    var b = ptr(addr).readByteArray(n);
    if (b === null) return null;
    var u = new Uint8Array(b), s = '';
    var CH = 0x8000;
    for (var i = 0; i < u.length; i += CH) {
      s += String.fromCharCode.apply(null, u.subarray(i, i + CH));
    }
    return s;
  }
};
"""


def main() -> int:
    dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
    if len(sys.argv) > 1:
        pid = int(sys.argv[1])
    else:
        procs = [p for p in dev.enumerate_processes() if "kgvn" in p.name or "Mobile" in p.name]
        print("procs", procs)
        if not procs:
            return 1
        pid = procs[0].pid
    session = dev.attach(pid)
    sc = session.create_script(JS)
    sc.load()
    e = sc.exports_sync
    base = 0x400024800000
    raw = e.readbytes(base + META_REG_RVA, 16 * 8)
    raw = raw.encode("latin-1") if isinstance(raw, str) else bytes(raw)
    q = struct.unpack("<16Q", raw)
    print("meta reg qwords:", [hex(x) for x in q])
    types_count = q[6]
    types_ptr = q[7]
    print("typesCount", types_count, "typesPtr", hex(types_ptr))
    # read first 64 pointers
    arr = e.readbytes(types_ptr, 128 * 8)
    arr = arr.encode("latin-1") if isinstance(arr, str) else bytes(arr)
    ptrs = struct.unpack("<128Q", arr)
    for i in range(0, 128):
        if ptrs[i] == 0:
            print(i, "NULL")
            continue
        d = e.readbytes(ptrs[i], 16)
        d = d.encode("latin-1") if isinstance(d, str) else bytes(d)
        u, bits = struct.unpack("<QI", d[:12])
        attrs = bits & 0xffff
        typ = (bits >> 16) & 0xff
        num_mods = (bits >> 24) & 0x3f
        byref = (bits >> 30) & 1
        pinned = (bits >> 31) & 1
        print(i, hex(ptrs[i]), "u=", hex(u), "attrs=", attrs, "type=", typ, "mods=", num_mods, "byref=", byref)
    session.detach()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
