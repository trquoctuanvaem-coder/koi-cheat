#!/usr/bin/env python3
"""Probe cac method per-frame / render callback active trong battle (training)."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import heroskin_codec as hc  # noqa: E402
import ifix_codec as ic  # noqa: E402
import ifix_writer  # noqa: E402
import koi_hooklib as kh  # noqa: E402

PLAIN = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\thanos_plain\HeroSkin_1.bin")
P = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
COLOR = f"UnityEngine.Color, UnityEngine.CoreModule, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"
BOOL = "System.Boolean, mscorlib, Version=4.0.0.0, Culture=neutral, PublicKeyToken=b77a5c561934e089"

TARGETS = [
    ("HokDistortionNotifyer", "Update", None, "koi_b_hok"),
    ("CameraProjectionTranslater", "OnPostRender", None, "koi_b_camproj"),
    ("PyramidBloomRenderer", "OnPreRender", None, "koi_b_bloom"),
    ("NewbieWeakGuideControl", "Update", None, "koi_b_weakguide"),
    ("ShadowMappingCamera", "OnPreRender", None, "koi_b_shadpre"),
    ("ShadowMappingCamera", "OnPostRender", None, "koi_b_shadpost"),
    ("Assets.Scripts.UI.CUITimelineScript", "Update", None, "koi_b_timeline"),
    ("Assets.Scripts.GameSystem.CUIButtonArea", "OnGUI", [COLOR, BOOL], "koi_b_btnarea"),
    ("Assets.Scripts.GameSystem.CUICircleArea", "OnGUI", [COLOR, BOOL], "koi_b_circlearea"),
    ("Assets.Scripts.GameSystem.CUIRectangleArea", "OnGUI", [COLOR, BOOL], "koi_b_rectarea"),
    ("Assets.Scripts.GameSystem.HeroInfoSideItem", "LateUpdate", None, "koi_b_sideitem"),
]


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "battle2"
    sel = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else list(range(len(TARGETS)))
    b = ic.parse(PLAIN.read_bytes())
    for i in sel:
        cls, meth, params, key = TARGETS[i]
        kh.add_probe(b, f"{cls}, {P}", meth, key, 1, param_types=params)
        print("hooked", cls, meth, key)
    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\Users\TUF FX607\Downloads\koi cheat\dist\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods), "plain", len(plain), "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
