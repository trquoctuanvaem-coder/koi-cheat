#!/usr/bin/env python3
"""Xác minh Frida đọc được libil2cpp.so đã nạp trong tiến trình (bản dịch arm64 trên MuMu x64).

Đọc ELF header tại base trong /proc/self/maps, so 4KB đầu với file trên đĩa.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time

import frida

JS = r"""
(function () {
  try {
    var lines = File.readAllText('/proc/self/maps').split('\n');
    var found = [];
    for (var i = 0; i < lines.length; i++) {
      if (lines[i].indexOf('libil2cpp.so') >= 0) found.push(lines[i]);
    }
    var base = null;
    for (var j = 0; j < found.length; j++) {
      var m = /^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+([0-9a-f]+)/.exec(found[j]);
      if (m && parseInt(m[4], 16) === 0) { base = m[1]; break; }
    }
    var out = {base: base, mapLines: found};
    if (base) {
      var p = ptr('0x' + base);
      var bytes = new Uint8Array(p.readByteArray(4096));
      out.headHex = Array.prototype.map.call(bytes.slice(0, 64), function (b) {
        return ('0' + b.toString(16)).slice(-2);
      }).join('');
      out.headSha256 = null; // computed on host from headHex
      out.fullHeadSha256 = null;
      var h = [];
      for (var k = 0; k < 4096; k++) h.push(bytes[k]);
      out.headBytes = h;
      var mod = Process.findModuleByAddress(p);
      out.findModuleByAddress = mod ? {name: mod.name, base: mod.base.toString(), size: mod.size} : null;
      var range = Process.findRangeByAddress(p);
      out.findRangeByAddress = range ? {base: range.base.toString(), size: range.size, protection: range.protection} : null;
    }
    send(out);
  } catch (e) {
    send({error: String(e), stack: e.stack ? String(e.stack) : ''});
  }
})();
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, default=2304)
    ap.add_argument("--disk", default=r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_android\libil2cpp.so")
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

    if not msgs or "payload" not in msgs[0]:
        print("NO MESSAGE:", msgs)
        return 2
    p = msgs[0]["payload"]
    if "error" in p:
        print("SCRIPT ERROR:", p["error"], p.get("stack", ""))
        return 2

    print("base:", p.get("base"))
    print("maps lines:", len(p.get("mapLines", [])))
    print("findModuleByAddress:", p.get("findModuleByAddress"))
    print("findRangeByAddress:", p.get("findRangeByAddress"))
    head = bytes(p.get("headBytes", []))
    if head:
        print("head64:", head[:64].hex())
        disk = open(args.disk, "rb").read(4096)
        print("disk64:", disk[:64].hex())
        print("head4096 == disk[:4096]:", head == disk)
        print("magic ELF:", head[:4] == b"\x7fELF")
        print("sha256 mem:", hashlib.sha256(head).hexdigest()[:32])
        print("sha256 disk:", hashlib.sha256(disk).hexdigest()[:32])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
