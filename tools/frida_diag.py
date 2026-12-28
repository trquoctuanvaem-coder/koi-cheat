#!/usr/bin/env python3
"""Bắt Frida vào tiến trình game và soi nhanh: PID, kiến trúc, module, vùng nhớ, header libil2cpp."""
from __future__ import annotations

import argparse
import json
import time

import frida


JS = r"""
(function () {
  try {
    var mods = Process.enumerateModules();
    var wanted = [];
    var filters = ['il2cpp', 'unity', 'xlua', 'resources', 'zstd', 'lua', 'anogs', 'tersafe', 'tdm', 'xguard'];
    for (var i = 0; i < mods.length; i++) {
      var m = mods[i];
      var low = (m.name + ' ' + m.path).toLowerCase();
      for (var j = 0; j < filters.length; j++) {
        if (low.indexOf(filters[j]) >= 0) {
          wanted.push({name: m.name, base: m.base.toString(), size: m.size, path: m.path});
          break;
        }
      }
    }
    var maps = [];
    try {
      var txt = File.readAllText('/proc/self/maps');
      var lines = txt.split('\n');
      for (var k = 0; k < lines.length; k++) {
        var l = lines[k];
        var low = l.toLowerCase();
        if (low.indexOf('libil2cpp') >= 0 || low.indexOf('libunity') >= 0 || low.indexOf('libxlua') >= 0 || low.indexOf('libresources') >= 0) {
          maps.push(l);
        }
      }
    } catch (e) { maps.push('MAP-ERR ' + e); }
    send({ok: true, arch: Process.arch, ptrSize: Process.pointerSize, moduleCount: mods.length, wanted: wanted, maps: maps});
  } catch (e) {
    send({ok: false, error: String(e), stack: e.stack ? String(e.stack) : ''});
  }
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
    errors: list[dict] = []
    script = session.create_script(JS)
    script.on("message", lambda m, d: msgs.append(m))
    script.on("destroyed", lambda: errors.append({"destroyed": True}))
    script.load()
    for _ in range(100):
        if msgs:
            break
        time.sleep(0.1)
    session.detach()

    print(json.dumps(msgs, ensure_ascii=False, indent=2))
    return 0 if msgs and msgs[0].get("payload", {}).get("ok") else 2


if __name__ == "__main__":
    raise SystemExit(main())
