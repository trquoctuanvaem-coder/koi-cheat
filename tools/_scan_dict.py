import frida, sys, time
pid = int(sys.argv[1])
dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)
js = r"""
var pat = "37 a4 30 ec e7 55 43 0b";
var res = [];
var ranges = Process.enumerateRanges('r--');
for (var i = 0; i < ranges.length; i++) {
  var r = ranges[i];
  if (r.size > 512*1024*1024) continue;
  try {
    var m = Memory.scanSync(r.base, r.size, pat);
    for (var j = 0; j < m.length; j++) res.push({addr: m[j].address.toString(), base: r.base.toString(), off: m[j].address.sub(r.base).toString(), size: r.size, file: r.file ? r.file.path : null});
  } catch (e) {}
}
send({ranges: ranges.length, hits: res});
"""
done=[]
s = session.create_script(js)
s.on('message', lambda m, d: done.append(m))
t=time.time(); s.load()
while not done and time.time()-t<60: time.sleep(0.2)
print(done[:3])
session.detach()
