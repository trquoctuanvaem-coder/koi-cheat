import sys, time, frida, subprocess

ADB = r"C:\Program Files\Netease\MuMuPlayer\nx_main\adb.exe"
PKG = "com.garena.game.kgvn"

def sh(cmd):
    return subprocess.run([ADB, "-s", "127.0.0.1:16384", "shell", cmd], capture_output=True, text=True).stdout

pid = int(sh("pidof " + PKG).split()[0])
maps = sh(f"cat /proc/{pid}/maps")
base = None
for line in maps.splitlines():
    if "libil2cpp.so" in line and line.split()[2] == "00000000":
        base = int(line.split("-")[0], 16)
        break
assert base, "no libil2cpp base"
print("pid", pid, "base", hex(base))

RVA = {
    "BL_UpdateLogic": 0x7383900,
    "get_hostLogic": 0x93a7090,
    "get_playerCenter": 0x93a6fe0,
    "get_HostPlayerId": 0x93a117c,
    "get_hostPlayer": 0x93a116c,
    "pc_GetPlayerNum": 0x6977378,
    "pc_GetFirstPlayer": 0x69773dc,
    "pc_GetPlayerByIndex": 0x697647c,
    "pc_GetPlayer": 0x6975f34,
    "GMChangeHero": 0x71f38e4,
    "get_actorManager": 0x93a6d20,
    "BL_get_gameActorMgr": 0x7385f44,
    "BL_get_lGamePlayerCenter": 0x7385f64,
    "BL_get_HostPlayer": 0x73863e4,
    "BL_get_HostPlayerId": 0x738380c,
    "LHP_get_battleLogic": 0x69e629c,
}

JS = r"""
const BASE = ptr('%BASE%');
const R = %RVA%;
function fn(name, ret, args) {
  return new NativeFunction(BASE.add(R[name]), ret, args);
}
const get_hostLogic = fn('get_hostLogic', 'pointer', []);
const get_playerCenter = fn('get_playerCenter', 'pointer', []);
const get_HostPlayerId = fn('get_HostPlayerId', 'uint32', ['pointer']);
const pc_GetPlayerNum = fn('pc_GetPlayerNum', 'int32', ['pointer']);
const pc_GetFirstPlayer = fn('pc_GetFirstPlayer', 'pointer', ['pointer']);
const pc_GetPlayerByIndex = fn('pc_GetPlayerByIndex', 'pointer', ['pointer', 'int32']);
const pc_GetPlayer = fn('pc_GetPlayer', 'pointer', ['pointer', 'uint32']);
const gmChange = fn('GMChangeHero', 'void', ['pointer', 'uint32', 'uint32', 'uint32', 'uint32', 'int32']);
const BL_get_gameActorMgr = fn('BL_get_gameActorMgr', 'pointer', ['pointer']);
const BL_get_lGamePlayerCenter = fn('BL_get_lGamePlayerCenter', 'pointer', ['pointer']);
const BL_get_HostPlayer = fn('BL_get_HostPlayer', 'pointer', ['pointer']);
const BL_get_HostPlayerId = fn('BL_get_HostPlayerId', 'uint32', ['pointer']);
const LHP_get_battleLogic = fn('LHP_get_battleLogic', 'pointer', ['pointer']);

let pending = [];
let blPtr = null;

rpc.exports = {
  probe: function() { pending.push({op: 'probe'}); return 'queued'; },
  change: function(hero, skin, force) { pending.push({op: 'change', hero: hero, skin: skin, force: force}); return 'queued'; },
  status: function() { return {bl: blPtr ? blPtr.toString() : null}; },
  ptrs: function() { return ptrsOut; }
};
let ptrsOut = {};

Interceptor.attach(BASE.add(R['BL_UpdateLogic']), {
  onEnter(args) {
    blPtr = args[0];
    if (pending.length === 0) return;
    const ops = pending; pending = [];
    for (const op of ops) {
      try {
        const bl = args[0];
        const hl = get_hostLogic();
        const rid = hl.isNull() ? 0 : get_HostPlayerId(hl);
        const blRid = BL_get_HostPlayerId(bl);
        const gam = BL_get_gameActorMgr(bl);
        const hp = BL_get_HostPlayer(bl);
        const hpBl = hp.isNull() ? ptr(0) : LHP_get_battleLogic(hp);
        const lpc = BL_get_lGamePlayerCenter(bl);
        const kpc = get_playerCenter();
        let info = {};
        for (const [k, pc] of [['kpc', kpc], ['lpc', lpc]]) {
          if (pc.isNull()) { info[k] = null; continue; }
          const num = pc_GetPlayerNum(pc);
          const first = pc_GetFirstPlayer(pc);
          const by0 = pc_GetPlayerByIndex(pc, 0);
          const gp = rid ? pc_GetPlayer(pc, rid) : ptr(0);
          info[k] = {pc: pc.toString(), num: num, first: first.toString(), by0: by0.toString(), gp: gp.toString()};
        }
        send({t: 'probe', bl: bl.toString(), hl: hl.toString(), rid: rid, blRid: blRid, gam: gam.toString(),
              hp: hp.toString(), hpBl: hpBl.toString(), info: info});
        if (op.op === 'change') {
          send({t: 'change', gam: gam.toString(), rid: rid, hero: op.hero, skin: op.skin, force: op.force});
          gmChange(gam, rid, op.hero, op.skin, 0, op.force ? 1 : 0);
          send({t: 'change-done'});
        }
      } catch (e) {
        send({t: 'err', msg: String(e), stack: e.stack});
      }
    }
  }
});
send({t: 'loaded', base: BASE.toString()});
"""

js = JS.replace("%BASE%", hex(base)).replace("%RVA%", repr(RVA).replace("'", '"'))

dev = frida.get_device_manager().add_remote_device("127.0.0.1:27042")
session = dev.attach(pid)
script = session.create_script(js)
def on_msg(msg, data):
    print("MSG:", msg, flush=True)
script.on("message", on_msg)
script.load()
time.sleep(0.5)
print("probe ->", script.exports_sync.probe())
time.sleep(2.0)
mode = sys.argv[1] if len(sys.argv) > 1 else "probe"
if mode == "change":
    skin = int(sys.argv[2]) if len(sys.argv) > 2 else 15
    hero = int(sys.argv[3]) if len(sys.argv) > 3 else 150
    print("change ->", script.exports_sync.change(hero, skin, False))
    time.sleep(2.5)
print("status", script.exports_sync.status())
session.detach()
