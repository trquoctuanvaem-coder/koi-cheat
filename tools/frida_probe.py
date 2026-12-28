#!/usr/bin/env python3
"""Kiểm tra sâu hơn sau khi attach: Java bridge, đọc chuỗi trong libil2cpp, metadata mapping, thread."""
from __future__ import annotations

import argparse
import json
import time

import frida

JS = r"""
(function () {
  var out = {};
  try { out.javaAvailable = (typeof Java !== 'undefined') ? Java.available : 'no-Java-global'; } catch (e) { out.javaAvailable = 'ERR ' + e; }
  try { out.arch = Process.arch; out.ptrSize = Process.pointerSize; } catch (e) {}
  try {
    var p = ptr('0x400024800000').add(0x16a514f);
    out.ifixString = p.readCString();
  } catch (e) { out.ifixString = 'ERR ' + e; }
  try {
    var lines = File.readAllText('/proc/self/maps').split('\n');
    out.metaMaps = lines.filter(function (l) { return l.toLowerCase().indexOf('metadata') >= 0; });
    out.heapAnonCount = lines.length;
  } catch (e) { out.mapsErr = String(e); }
  try { out.threads = Process.enumerateThreads().length; } catch (e) { out.threadsErr = String(e); }
  try {
    var mods = Process.enumerateModules();
    var names = {};
    for (var i = 0; i < mods.length; i++) names[mods[i].name] = (names[mods[i].name] || 0) + 1;
    out.sample = mods.slice(0, 12).map(function (m) { return m.name; });
    out.hasLibhoudini = !!names['libhoudini.so'];
    out.modulesWithArm = mods.filter(function (m) { return /arm|houdini|ndk|translation/i.test(m.name); }).map(function (m) { return m.name + '@' + m.base; });
  } catch (e) { out.modsErr = String(e); }
  send(out);
})();
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, default=2304)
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
    print(json.dumps(msgs, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
