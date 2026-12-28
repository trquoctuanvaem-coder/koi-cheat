import sys, time, frida, subprocess

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
def sh(cmd):
    return subprocess.run([ADB, "-s", "127.0.0.1:16384", "shell", cmd], capture_output=True, text=True).stdout
pid = int(sh("pidof com.garena.game.kgvn").split()[0])
maps = sh(f"cat /proc/{pid}/maps")
base = None
for line in maps.splitlines():
    if "libil2cpp.so" in line and line.split()[2] == "00000000":
        base = int(line.split("-")[0], 16); break
print("pid", pid, "base", hex(base))

JS = r"""
const BASE = ptr('%BASE%');
function dump(name, rva) {
  try {
    const b = BASE.add(rva).readByteArray(16);
    const u = new Uint8Array(b);
    let s = '';
    for (let i = 0; i < u.length; i++) s += u[i].toString(16).padStart(2, '0') + ' ';
    send({t: 'bytes', name: name, rva: rva.toString(16), hex: s});
  } catch (e) { send({t: 'baderr', name: name, msg: String(e)}); }
}
const targets = {
  get_actorManager: 0x93a6d20,
  BL_get_gameActorMgr: 0x7385f44,
  BL_UpdateLogic: 0x7383900,
  GAM_UpdateLogic: 0x71ee9d4,
  GAM_OnEnterBattleField: 0x71f57b0,
  BL_get_HostPlayerId: 0x738380c,
  get_hostLogic: 0x93a7090,
  get_playerCenter: 0x93a6fe0,
};
for (const k in targets) { dump(k, targets[k]); }
for (const k in targets) {
  try {
    Interceptor.attach(BASE.add(targets[k]), {
      onEnter(args) { send({t: 'hit', name: k, x0: args[0].toString()}); }
    });
  } catch (e) { send({t: 'attacherr', name: k, msg: String(e)}); }
}
send({t: 'ready'});
"""
js = JS.replace("%BASE%", hex(base))
dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)
script = session.create_script(js)
hits = {}
def on_msg(msg, data):
    if msg.get("type") == "send":
        p = msg["payload"]
        if p.get("t") == "hit":
            n = p["name"]
            hits[n] = hits.get(n, 0) + 1
            if hits[n] <= 2:
                print("HIT", p, flush=True)
        elif p.get("t") == "bytes":
            print("BYTES", p["name"], p["hex"], flush=True)
        else:
            print("MSG", p, flush=True)
    else:
        print("ERRMSG", msg, flush=True)
script.on("message", on_msg)
script.load()
time.sleep(3)
print("hits:", hits)
session.detach()
