import sys, threading, frida

pid = int(sys.argv[1]) if len(sys.argv) > 1 else 21155
js = r"""
(function() {
  var mods = Process.enumerateModules();
  var names = mods.map(function(m) { return m.name + ":" + m.base + ":" + m.size; });
  send({n: names.length, names: names.filter(function(x) { return x.indexOf("cpp") >= 0 || x.indexOf("unity") >= 0 || x.indexOf("game") >= 0 || x.indexOf("kgvn") >= 0; })});
  names.slice(0, 40).forEach(function(x) { send({mod: x}); });
})();
"""
dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)
ev = threading.Event()
msgs = []
script = session.create_script(js)
script.on("message", lambda m, d: (msgs.append(m), ev.set()))
script.load()
ev.wait(8)
for m in msgs[:60]:
    print(m)
session.detach()
