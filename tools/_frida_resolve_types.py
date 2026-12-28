import sys, struct, frida, subprocess

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
out = subprocess.run([ADB, "-s", "127.0.0.1:16384", "shell", "pidof com.garena.game.kgvn"], capture_output=True, text=True).stdout.strip()
pid = int(out.split()[0])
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
def cstr(addr, n=200):
    try:
        b = rb(addr, n)
    except Exception:
        return None
    z = b.find(b"\x00")
    if z >= 0: b = b[:z]
    try: return b.decode("utf-8", "replace")
    except Exception: return None
q = struct.unpack("<16Q", rb(meta_va, 128))
types_count, types_ptr = q[6], q[7]
ptrs = struct.unpack("<%dQ" % types_count, rb(types_ptr, types_count * 8))
def show(idx):
    p = ptrs[idx]
    b = rb(p, 16)
    data = struct.unpack_from("<Q", b, 0)[0]
    w = struct.unpack_from("<I", b, 8)[0]
    ty = (w >> 16) & 0xff
    name = None
    if data > 0x10000:
        try:
            np = struct.unpack("<Q", rb(data + 0x10, 8))[0]
            name = cstr(np)
        except Exception as ex:
            name = "ERR " + str(ex)
    print(idx, "ty", ty, "data", hex(data), "name", name)
for idx in (46454, 62741, 62742, 62757, 63965, 29649, 46737, 63425, 26978, 42847, 42848, 71246, 53963, 46455, 42890, 42858, 46744):
    try: show(idx)
    except Exception as ex: print(idx, "ERR", ex)
session.detach()
