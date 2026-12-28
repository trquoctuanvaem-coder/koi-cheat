#!/usr/bin/env python3
"""Frida: liet ke thread cua game + sample PC vai lan de tim thread dang quay 100% CPU."""
from __future__ import annotations

import argparse
import json
import time

import frida

JS = r"""
(function () {
  function snap() {
    var out = [];
    var ths = Process.enumerateThreads();
    for (var i = 0; i < ths.length; i++) {
      var t = ths[i];
      var pc = '-';
      if (t.context && t.context.pc) {
        try { pc = t.context.pc.toString(); } catch (e) { pc = 'err'; }
      }
      out.push({id: t.id, name: t.name, state: t.state, pc: pc});
    }
    return out;
  }
  var samples = [];
  samples.push(snap());
  // sample lai 2 lan sau 300ms bang setInterval khong ho tro? dung rpc export
  rpc.exports = {
    snap: function () { return snap(); },
    threads: function () { return Process.enumerateThreads().map(function (t) {
      var pc = '-';
      if (t.context && t.context.pc) { try { pc = t.context.pc.toString(); } catch (e) {} }
      return {id: t.id, name: t.name, state: t.state, pc: pc};
    }); }
  };
  send({ok: true, samples: samples});
})();
"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1:27042")
    ap.add_argument("--pid", type=int, required=True)
    args = ap.parse_args()
    dev = frida.get_device_manager().add_remote_device(args.host)
    session = dev.attach(args.pid)
    msgs: list[dict] = []
    script = session.create_script(JS)
    script.on("message", lambda m, d: msgs.append(m))
    script.load()
    for _ in range(30):
        if msgs:
            break
        time.sleep(0.05)
    snaps = []
    for _ in range(4):
        snaps.append(script.exports_sync.snap())
        time.sleep(0.25)
    session.detach()
    # in gon: các thread xuất hiện trong >1 snapshot, kèm PC từng snapshot
    first = {t["id"]: t for t in snaps[0]}
    print("threads:", len(first))
    for t in snaps[0]:
        pcs = []
        for s in snaps:
            m = next((x for x in s if x["id"] == t["id"]), None)
            pcs.append(m["pc"] if m else "-")
        # rút gọn địa chỉ: offset trong libil2cpp nếu pc bắt đầu 4000
        short = []
        for pc in pcs:
            try:
                v = int(pc, 16)
                base = 0x400024800000
                if 0x400000000000 <= v < 0x410000000000:
                    short.append("il2cpp+0x%x" % (v - 0x400024800000))
                else:
                    short.append(pc)
            except Exception:
                short.append(pc)
        print(f"tid={t['id']} name={t['name']!r} state={t['state']} pcs={short}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
