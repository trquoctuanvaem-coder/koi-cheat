#!/usr/bin/env python3
"""Xem thread UnityMain đang quay ở đâu: module, range, bytes, backtrace (nếu có thể)."""
from __future__ import annotations

import argparse
import time

import frida

JS = r"""
(function () {
  rpc.exports = {
    probe: function (tid) {
      var ths = Process.enumerateThreads();
      var t = null;
      for (var i = 0; i < ths.length; i++) { if (ths[i].id === tid) t = ths[i]; }
      if (!t) return {error: 'thread not found'};
      var pc = t.context.pc;
      var range = Process.findRangeByAddress(pc);
      var mods = Process.enumerateModules();
      var owner = null;
      for (var j = 0; j < mods.length; j++) {
        var m = mods[j];
        if (pc.compare(m.base) >= 0 && pc.compare(m.base.add(m.size)) < 0) {
          owner = {name: m.name, path: m.path, base: m.base.toString(), size: m.size, offset: pc.sub(m.base).toString()};
          break;
        }
      }
      var bytes = null;
      try { bytes = hexdump(pc.sub(16), {length: 64, header: false, ansi: false}); } catch (e) { bytes = String(e); }
      var bt = null;
      try { bt = Thread.backtrace(t.context, Backtracer.FUZZY).slice(0, 12).map(function (a) {
        var m = null;
        for (var k = 0; k < mods.length; k++) {
          var mm = mods[k];
          if (a.compare(mm.base) >= 0 && a.compare(mm.base.add(mm.size)) < 0) { m = mm; break; }
        }
        return a.toString() + (m ? ' ' + m.name + '+0x' + a.sub(m.base).toString(16) : '');
      }); } catch (e) { bt = String(e); }
      return {tid: tid, state: t.state, pc: pc.toString(), range: range ? {base: range.base.toString(), size: range.size, protection: range.protection, file: range.file ? range.file.path : null} : null, owner: owner, bytes: bytes, bt: bt};
    }
  };
})();
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, required=True)
    ap.add_argument("--tid", type=int, default=0)
    args = ap.parse_args()
    dev = frida.get_device_manager().add_remote_device(args.host)
    session = dev.attach(args.pid)
    script = session.create_script(JS)
    script.load()
    if not args.tid:
        # tìm thread state running
        ths = script.exports_sync.probe(0)
        print("need --tid; running thread unknown", ths)
        session.detach()
        return 1
    for _ in range(3):
        r = script.exports_sync.probe(args.tid)
        print(r)
        time.sleep(0.2)
    session.detach()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
