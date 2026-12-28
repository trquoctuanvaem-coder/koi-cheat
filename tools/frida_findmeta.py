#!/usr/bin/env python3
"""Tìm bản metadata đã giải mã (hoặc header chuẩn) trong bộ nhớ game qua Frida."""
from __future__ import annotations

import json
import time

import frida

JS = r"""
(function () {
  var out = {patterns: {}};
  try {
    var maps = File.readAllText('/proc/self/maps').split('\n');
    var ranges = [];
    for (var i = 0; i < maps.length; i++) {
      var l = maps[i];
      if (!l) continue;
      var m = /^([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+([0-9a-f]+)\s+\S+\s+\d+\s*(.*)$/.exec(l);
      if (!m) continue;
      var start = ptr('0x' + m[1]);
      var end = ptr('0x' + m[2]);
      var sz = end.sub(start).toInt32();
      var perms = m[3];
      var path = m[5] || '';
      if (perms.charAt(0) === 'r' && sz >= 1024 * 1024 && (path === '' || path.indexOf('anon') >= 0 || path.indexOf('dalvik') >= 0 || path.indexOf('global-metadata') >= 0)) {
        ranges.push({start: start, size: sz, perms: perms, path: path});
      }
    }
    out.bigRanges = ranges.map(function (r) { return {start: r.start.toString(), size: r.size, perms: r.perms, path: r.path}; });

    function scanRange(range, patHex, label, maxHits) {
      var hits = [];
      try {
        var pat = patHex.split(' ').map(function (x) { return parseInt(x, 16); });
        Memory.scanSync(range.start, range.size, patHex.replace(/ /g, ' '), {
          onMatch: function (addr, size) { hits.push(addr.toString()); },
          onComplete: function () {}
        });
      } catch (e) { hits.push('ERR ' + e); }
      return hits.slice(0, maxHits);
    }
    // Frida Memory.scanSync signature: scanSync(address, size, pattern) returns array of {address,size} in newer versions
    function scan(range, patHex, maxHits) {
      var res = [];
      try {
        var found = Memory.scanSync(range.start, range.size, patHex);
        for (var k = 0; k < found.length && res.length < maxHits; k++) res.push(found[k].address.toString());
      } catch (e) { res.push('ERR ' + e); }
      return res;
    }
    var pats = {'plain_magic': 'af 1b b1 fa', 'obf_magic': 'af 1b b1 ea', 'mscorlib': '6d 73 63 6f 72 6c 69 62 2e 64 6c 6c'};
    for (var pname in pats) {
      out.patterns[pname] = [];
      for (var r = 0; r < ranges.length; r++) {
        var h = scan(ranges[r], pats[pname], 8);
        for (var j = 0; j < h.length; j++) {
          out.patterns[pname].push({addr: h[j], range: ranges[r].start.toString(), size: ranges[r].size, path: ranges[r].path});
        }
        if (out.patterns[pname].length >= 24) break;
      }
    }
    send(out);
  } catch (e) { send({error: String(e), stack: e.stack ? String(e.stack) : ''}); }
})();
"""


def main() -> int:
    dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
    session = dev.attach(2304)
    msgs = []
    script = session.create_script(JS)
    script.on("message", lambda m, d: msgs.append(m))
    script.load()
    for _ in range(300):
        if msgs:
            break
        time.sleep(0.1)
    session.detach()
    if not msgs:
        print("NO MESSAGE")
        return 2
    p = msgs[0].get("payload", {})
    if "error" in p:
        print("ERR", p["error"], p.get("stack", ""))
        return 2
    print("big ranges:", len(p.get("bigRanges", [])))
    for r in p.get("bigRanges", [])[:30]:
        print("  ", r)
    for name, hits in p.get("patterns", {}).items():
        print("PATTERN", name, "hits", len(hits))
        for h in hits[:24]:
            print("   ", h)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
