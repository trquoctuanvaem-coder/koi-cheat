#!/usr/bin/env python3
"""Xem backtrace vài thread trong tiến trình game để biết code arm64 (libil2cpp) có lộ trong call stack không."""
from __future__ import annotations

import json
import time

import frida

JS = r"""
(function () {
  var out = {threads: []};
  try {
    var ts = Process.enumerateThreads();
    var limit = Math.min(ts.length, 25);
    for (var i = 0; i < limit; i++) {
      var t = ts[i];
      var rec = {id: t.id, name: t.name || '', frames: []};
      try {
        var bt = Thread.backtrace(t.context, Backtracer.FUZZY);
        for (var j = 0; j < Math.min(bt.length, 12); j++) {
          rec.frames.push(bt[j].toString());
        }
      } catch (e) { rec.err = String(e); }
      out.threads.push(rec);
    }
  } catch (e) { out.error = String(e); }
  send(out);
})();
"""


def main() -> int:
    dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
    session = dev.attach(2304)
    msgs: list[dict] = []
    script = session.create_script(JS)
    script.on("message", lambda m, d: msgs.append(m))
    script.load()
    for _ in range(100):
        if msgs:
            break
        time.sleep(0.1)
    session.detach()
    data = msgs[0]["payload"] if msgs else {}
    for t in data.get("threads", []):
        print("tid", t["id"], t.get("name"), "err=" + t["err"] if "err" in t else "", "\n  " + "\n  ".join(t["frames"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
