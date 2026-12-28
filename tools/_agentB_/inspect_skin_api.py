#!/usr/bin/env python3
"""Dump metadata signatures for key skin-related C# classes/methods."""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import metadata_parser as mp

md = mp.Metadata(mp.DEFAULT_META)

WANT_TYPES = [
    'Assets.Scripts.Framework.GameDataMgr',
    'Assets.Scripts.GameLogic.SkinResourceHelper',
    'Assets.Scripts.GameLogic.CActorInfo',
    'Assets.Scripts.GameLogic.SkinElement',
    'ActorMeta',
    'Assets.Scripts.GameSystem.CRoleInfo',
    'Assets.Scripts.GameSystem.CSkinInfo',
    'Assets.Scripts.GameSystem.CHeroInfo',
    'Assets.Scripts.GameLogic.LobbyMsgHandler',
    'Assets.Scripts.GameSystem.CHeroSelectNormalSystem',
    'Assets.Scripts.GameSystem.CHeroSelectBaseSystem',
    'Assets.Scripts.GameSystem.AwakeSkinHelper',
    'ResData.ResHeroSkin',
    'ResData.ResSkinSeniorLabelCfg',
    'ResCore.DLC.DLCDownloaderMgrImp',
]
WANT_RE = re.compile(r'(?i)(skin|wear|dress|dlc|heros?skin|actorinfo|get_skin|fullskin|showskin|resource)')
LIMIT = 80


def main():
    for tn in WANT_TYPES:
        t = None
        for x in md.types:
            if x.fullname == tn or x.name == tn:
                t = x
                break
        if t is None:
            print('### NOT FOUND', tn)
            continue
        print(f'### [{t.index}] {t.fullname} fields={t.field_count} methods={t.method_count}')
        fields = md.fields_of(t)
        for fi, fn, ft, tok in fields:
            if tn in ('ResData.ResHeroSkin', 'ResData.ResSkinSeniorLabelCfg') or WANT_RE.search(fn):
                print(f'  F {fn} typeRaw={ft}')
        n = 0
        for m in md.methods_of(t):
            if tn in ('ResData.ResHeroSkin', 'ResData.ResSkinSeniorLabelCfg') or WANT_RE.search(m.name):
                try:
                    sig = mp.parse_method_sig(md, m)
                except Exception as e:
                    sig = f'{m.name}(? {e})'
                print(f'  M m[{m.index}] {sig} flags=0x{m.flags:x}')
                n += 1
                if n >= LIMIT:
                    print('  ...limit')
                    break
        print()


if __name__ == '__main__':
    main()
