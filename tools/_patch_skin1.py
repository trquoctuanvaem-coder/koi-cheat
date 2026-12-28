from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\build_skin1.py")
ls = p.read_text(encoding="utf-8").splitlines(True)
head = ls[:298]      # lines 1..298
mid = ls[509:547]    # lines 510..547 (HeroSelect hooks)
tail = ls[600:]      # lines 601..end (empty + def main)
block = '''    # ---- Port 1:1 oldmod fixes 52..64 (AwakeSkinHelper, InitMasterAwakeSkin,
    #      IsSkinAwakenLobbyResourceReady, CameraSystem.GetZoomRate, TriggerParticle) ----
    old_plain = Path(r"C:\\Users\\TUF FX607\\AppData\\Local\\Temp\\opencode\\yangjiii\\old_HeroSkin_1.plain")
    old = ic.parse(old_plain.read_bytes())
    port_fixes(
        b, old, [52, 53, 54, 55, 56, 57, 58, 59, 60, 61, 62, 63, 64],
        s_remaps={213: "koi_camera_zoom", 139: "koi_skin_"},
        ldc_remaps={(62, 29): 0},
    )

'''
out = ''.join(head) + block + ''.join(mid) + '\n' + ''.join(tail)
if 'from port_old_fixes import port_fixes' not in out:
    out = out.replace(
        'import koi_hooklib as kh  # noqa: E402',
        'import koi_hooklib as kh  # noqa: E402\nfrom port_old_fixes import port_fixes  # noqa: E402',
    )
p.write_text(out, encoding="utf-8")
print('lines', len(out.splitlines()))
