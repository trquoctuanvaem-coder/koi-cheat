import sys, frida, struct

pid = int(sys.argv[1])
idxs = [int(x) for x in sys.argv[2:]]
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
def rb(addr, n): return bytes(ord(c) for c in e.readbytes(addr, n))
q = struct.unpack("<16Q", rb(meta_va, 128))
types_ptr = q[7]
ptrs = struct.unpack("<%dQ" % len(idxs), rb(types_ptr + min(idxs) * 8, 0)) if False else None
for idx in idxs:
    p = struct.unpack("<Q", rb(types_ptr + idx * 8, 8))[0]
    b = rb(p, 16)
    data = struct.unpack_from("<Q", b, 0)[0]
    w = struct.unpack_from("<I", b, 8)[0]
    ty = (w >> 16) & 0xff
    info = {"idx": idx, "ptr": hex(p), "data": hex(data), "type": hex(ty)}
    if ty in (0x11, 0x12):  # VALUETYPE / CLASS
        # try treat data as Il2CppClass* and read name ptr candidates
        try:
            b2 = rb(data, 0x80)
            info["u64"] = [hex(x) for x in struct.unpack_from("<16Q", b2, 0)]
        except Exception as ex:
            info["err"] = str(ex)
        # maybe data is typedef index small
    print(info)
session.detach()
