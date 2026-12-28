#!/usr/bin/env python3
"""Batch probe cac OnGUI/Update debug trong lobby de tim callback song + OnGUI context."""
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
VER = "Project_d, Version=0.0.0.0, Culture=neutral, PublicKeyToken=null"

TARGETS = [
    ("Assets.Scripts.GameLogic.LobbyLogic", "LateUpdate", "koi_sent_lt"),
    ("com.tencent.pandora.LogConsole", "OnGUI", "koi_hit_logconsole"),
    ("com.tencent.pandora.ShowErrorPanel", "OnGUI", "koi_hit_showerr"),
    ("Moba.DQG.DQGDebugHud", "OnGUI", "koi_hit_dqggui"),
    ("Moba.DQG.DQGDebugHud", "Update", "koi_hit_dqgupd"),
    ("CheckMeshAndMateriaToolGUI", "OnGUI", "koi_hit_checkmesh"),
    ("CheckTextureToolGUI", "OnGUI", "koi_hit_checktex"),
    ("Kyrios.FowTexutrePrinter", "OnGUI", "koi_hit_fow"),
    ("BattleDistortionDebug", "Update", "koi_hit_distort"),
    ("Assets.Scripts.CheckDistanceTool", "OnGUI", "koi_hit_distgui"),
    ("Assets.Scripts.CheckDistanceTool", "Update", "koi_hit_distupd"),
]


def main() -> int:
    tag = sys.argv[1] if len(sys.argv) > 1 else "batch1"
    sel = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else list(range(len(TARGETS)))
    b = ic.parse(PLAIN.read_bytes())
    for i in sel:
        cls, meth, key = TARGETS[i]
        kh.add_probe(b, f"{cls}, {VER}", meth, key, 1)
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
