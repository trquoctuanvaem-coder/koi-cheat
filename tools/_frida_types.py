import sys, threading, frida, struct

pid = int(sys.argv[1])
base = 0x400024800000
meta_va = base + 0x0A2F1970
js = r"""
rpc.exports = {
  readbytes: function(addr, n) {
    var b = ptr(addr).readByteArray(n);
    if (b === null) return null;
    var u = new Uint8Array(b), s = '';
    for (var i = 0; i < u.length; i++) s += String.fromCharCode(u[i]);
    return s;
  }
};
"""
dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)
script = session.create_script(js)
script.load()
e = script.exports_sync
raw = bytes(ord(c) for c in e.readbytes(meta_va, 16 * 8))
q = struct.unpack("<16Q", raw)
for i, v in enumerate(q):
    print(i, hex(v))
types_count = q[6]
types_ptr = q[7]
print("types_count", types_count, "types_ptr", hex(types_ptr))
raw = bytes(ord(c) for c in e.readbytes(types_ptr, min(types_count, 70000) * 8))
ptrs = struct.unpack("<%dQ" % (len(raw) // 8), raw)
def show(idx):
    p = ptrs[idx]
    b = bytes(ord(c) for c in e.readbytes(p, 16))
    data = struct.unpack_from("<Q", b, 0)[0]
    w = struct.unpack_from("<I", b, 8)[0]
    attrs = w & 0xffff
    ty = (w >> 16) & 0xff
    num_mods = (w >> 24) & 0x3f
    byref = (w >> 30) & 1
    pinned = (w >> 31) & 1
    print("type", idx, "ptr", hex(p), "data", hex(data), "attrs", hex(attrs), "type", hex(ty), "mods", num_mods, "byref", byref, "pinned", pinned)
for idx in (42847, 42848, 29626, 29627, 29649, 29650, 62741, 62742, 62757, 62758, 63965, 63966):
    show(idx)
session.detach()
