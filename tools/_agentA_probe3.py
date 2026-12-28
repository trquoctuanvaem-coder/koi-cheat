#!/usr/bin/env python3
"""Read-only probe: read memory from live process at hex addresses."""
from __future__ import annotations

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


def main() -> int:
    pid = int(sys.argv[1])
    dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
    session = dev.attach(pid)
    sc = session.create_script(JS)
    sc.load()
    e = sc.exports_sync

    def rd(addr, n):
        b = e.readbytes(addr, n)
        return b.encode("latin-1") if isinstance(b, str) else bytes(b)

    for arg in sys.argv[2:]:
        addr, n = (arg.split(":") + ["64"])[:2]
        a = int(addr, 16)
        d = rd(a, int(n))
        print(hex(a), len(d), d.hex())
        print("  ascii:", "".join(chr(c) if 32 <= c < 127 else "." for c in d))
    session.detach()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
