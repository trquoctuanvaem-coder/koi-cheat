import sys, frida, subprocess

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
out = subprocess.run([ADB, "-s", "127.0.0.1:16384", "shell", "pidof com.garena.game.kgvn"], capture_output=True, text=True).stdout.strip()
pid = int(out.split()[0])
print("pid", pid)
base = 0x400024800000

js = r"""
var base = ptr('%d');
function fn(rva, ret, args) {
  return new NativeFunction(base.add(rva), ret, args);
}
rpc.exports = {
  probe: function() {
    var out = {};
    var get_hl = fn(0x093a7090, 'pointer', []);
    var get_pc = fn(0x093a6fe0, 'pointer', []);
    var hostid = fn(0x093a117c, 'uint32', ['pointer']);
    var hostplayer = fn(0x093a116c, 'pointer', ['pointer']);
    var pc_getplayer = fn(0x06975f34, 'pointer', ['pointer','uint32']);
    var pc_first = fn(0x069773dc, 'pointer', ['pointer']);
    var pc_num = fn(0x06977378, 'int', ['pointer']);
    var pc_byidx = fn(0x0697647c, 'pointer', ['pointer','int']);
    try {
      var hl = get_hl();
      out.hostLogic = hl.toString();
      var hid = hostid(hl);
      out.hostId = hid;
      var hp = hostplayer(hl);
      out.hostPlayerView = hp.toString();
      var pc = get_pc();
      out.playerCenter = pc.toString();
      out.num = pc_num(pc);
      var p = pc_getplayer(pc, hid);
      out.getPlayer = p.toString();
      var f = pc_first(pc);
      out.firstPlayer = f.toString();
      for (var i=0;i<4;i++) {
        var q = pc_byidx(pc, i);
        out['byIdx'+i] = q.toString();
      }
    } catch (e) {
      out.err = e.toString() + ' ' + e.stack;
    }
    return out;
  }
};
""" % base

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)
script = session.create_script(js)
script.load()
print(script.exports_sync.probe())
session.detach()
