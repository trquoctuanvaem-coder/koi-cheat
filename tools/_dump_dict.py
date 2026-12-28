import frida, sys, time, struct
pid = int(sys.argv[1]); addr = int(sys.argv[2], 16); outpath = sys.argv[3]
maxlen = int(sys.argv[4], 16) if len(sys.argv) > 4 else 0x40000
dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
s = dev.attach(pid)
js = """
var a = ptr("0x%x");
var r = {};
var chunks = [];
var off = 0;
var maxlen = %d;
while (off < maxlen) {
  try {
    var n = Math.min(0x1000, maxlen - off);
    var buf = a.add(off).readByteArray(n);
    chunks.push(Array.prototype.slice.call(new Uint8Array(buf)));
    off += n;
  } catch (e) { r.err = String(e); r.errOff = off; break; }
}
r.data = chunks;
send(r);
""" % (addr, maxlen)
out = []
sc = s.create_script(js)
sc.on('message', lambda m, d: out.append(m))
sc.load()
t = time.time()
while not out and time.time() - t < 20:
    time.sleep(0.05)
s.detach()
p = out[0].get('payload', out[0])
data = bytearray()
for c in p.get('data', []):
    data.extend(bytes(c))
print('read', len(data), 'err', p.get('err'), p.get('errOff'))
open(outpath, 'wb').write(data)
print('head', data[:32].hex(), 'tail', data[-32:].hex())
