import sys, struct, json, frida, subprocess
from pathlib import Path
sys.path.insert(0, r"C:\Users\TUF FX607\Downloads\koi cheat\tools")
from metadata_parser import Metadata, DEFAULT_META

ROOT = Path(r"C:\Users\TUF FX607\Downloads\koi cheat")
OUT = ROOT / "data" / "type_names.json"
ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
pid = int(subprocess.run([ADB, "-s", "127.0.0.1:16384", "shell", "pidof com.garena.game.kgvn"], capture_output=True, text=True).stdout.split()[0])
base = 0x400024800000
meta_va = base + 0x0A2F1970

m = Metadata(DEFAULT_META)
need = set()
for t in m.types:
    for _, _, ti, _ in m.fields_of(t):
        need.add(ti)
    for me in m.methods_of(t):
        need.add(me.return_type)
        for _, _, ti in m.params_of(me):
            need.add(ti)
need = sorted(x for x in need if x < 100000)
print("need", len(need))

js = r"""
var meta = ptr('%d');
var need = %s;
rpc.exports = {
  resolve: function() {
    var types_count = meta.add(6*8).readU64().toNumber();
    var types_ptr = meta.add(7*8).readPointer();
    var out = [];
    for (var i = 0; i < need.length; i++) {
      var idx = need[i];
      if (idx >= types_count) { out.push([idx, -1, -1, 0]); continue; }
      try {
        var p = types_ptr.add(idx*8).readPointer();
        var data = p.readPointer();
        var w = p.add(8).readU32();
        var ty = (w >>> 16) & 0xff;
        var ni = data.readU32();
        var nsi = data.add(4).readU32();
        out.push([idx, ni, nsi, ty]);
      } catch (e) { out.push([idx, -2, -2, 0]); }
    }
    return out;
  }
};
""" % (meta_va, json.dumps(need))

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)
script = session.create_script(js)
script.load()
res = script.exports_sync.resolve()
session.detach()

names = {}
for idx, ni, nsi, ty in res:
    if ni < 0:
        names[str(idx)] = None
        continue
    nm = m.string(ni)
    ns = m.string(nsi) if nsi else ""
    names[str(idx)] = (ns + "." + nm) if ns else nm
OUT.write_text(json.dumps(names, ensure_ascii=False), encoding="utf-8")
for idx in (46454, 62741, 62742, 62757, 63965, 29649, 46737, 63425, 26978, 42847, 42848, 71246, 53963, 46455, 42890, 42858, 46744, 42924, 42925, 47140, 46717, 46443):
    print(idx, names.get(str(idx)))
