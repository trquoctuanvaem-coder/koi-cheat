#!/usr/bin/env python3
"""Read-only probe: dump selected Il2CppType entries from live process."""
from __future__ import annotations

import struct
import sys

import frida

JS = r"""
rpc.exports = {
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

BASE = 0x400024800000
TYPES_PTR = 0x40002eb66780


def main() -> int:
    pid = int(sys.argv[1])
    idxs = [int(x) for x in sys.argv[2:]]
    dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
    session = dev.attach(pid)
    sc = session.create_script(JS)
    sc.load()
    e = sc.exports_sync

    def rd(addr, n):
        b = e.readbytes(addr, n)
        b = b.encode("latin-1") if isinstance(b, str) else bytes(b)
        return b

    for i in idxs:
        p = struct.unpack("<Q", rd(TYPES_PTR + i * 8, 8))[0]
        d = rd(p, 16)
        print(i, "ptr", hex(p), "raw", d.hex(), "u64", hex(struct.unpack_from("<Q", d, 0)[0]), "u32@8", hex(struct.unpack_from("<I", d, 8)[0]))
    session.detach()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
