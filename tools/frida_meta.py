#!/usr/bin/env python3
"""Đọc thử metadata mà game map trong bộ nhớ (vùng r--s global-metadata.dat) qua Frida."""
from __future__ import annotations

import argparse
import hashlib
import json
import time

import frida

JS = r"""
(function () {
  var out = {};
  try {
    var lines = File.readAllText('/proc/self/maps').split('\n');
    var hit = null;
    for (var i = 0; i < lines.length; i++) {
      if (lines[i].indexOf('global-metadata.dat') >= 0) { hit = lines[i]; break; }
    }
    out.mapLine = hit;
    if (hit) {
      var m = /^([0-9a-f]+)-([0-9a-f]+)/.exec(hit);
      var base = ptr('0x' + m[1]);
      var bytes = new Uint8Array(base.readByteArray(64));
      out.head64 = Array.prototype.map.call(bytes, function (b) { return ('0' + b.toString(16)).slice(-2); }).join('');
      var all = new Uint8Array(base.readByteArray(0x400));
      out.head1024 = Array.prototype.map.call(all, function (b) { return b; });
    }
  } catch (e) { out.error = String(e); out.stack = e.stack ? String(e.stack) : ''; }
  send(out);
})();
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, default=2304)
    ap.add_argument("--disk", default=r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\android_global_metadata.dat")
    args = ap.parse_args()

    dev = frida.get_device_manager().add_remote_device(args.host)
    session = dev.attach(args.pid)
    msgs: list[dict] = []
    script = session.create_script(JS)
    script.on("message", lambda m, d: msgs.append(m))
    script.load()
    for _ in range(100):
        if msgs:
            break
        time.sleep(0.1)
    session.detach()

    p = msgs[0].get("payload", {}) if msgs else {}
    print("mapLine:", p.get("mapLine"))
    if "error" in p:
        print("ERR:", p["error"])
        return 2
    mem = bytes(p.get("head1024", []))
    disk = open(args.disk, "rb").read(1024)
    print("mem64 :", mem[:64].hex())
    print("disk64:", disk[:64].hex())
    print("mem == disk[:1024]:", mem == disk)
    print("sha256 mem :", hashlib.sha256(mem).hexdigest())
    print("sha256 disk:", hashlib.sha256(disk).hexdigest())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
