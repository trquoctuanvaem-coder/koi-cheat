#!/usr/bin/env python3
"""Complete ResHeroSkin MSES row parser (v2: fixed 40-string feature array)."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dump_row

FIELDS = [
    ('szSkinBgAndTable', 's'), ('szVideoWeb', 's'), ('szVideoCover', 's'), ('szLoadingProjectBox', 's'),
    ('dwCoinMultiple', 'i'), ('dwCoinMultipleLimit', 'i'),
    ('szHeroSelectBuySkinBgColor', 's'), ('szHeroLabel', 's'), ('szHeroLabelColor', 's'), ('szHeroLabelDesc', 's'),
    ('bHideUI', 'b'), ('bDisableRot', 'b'), ('bDisableBloom', 'b'), ('bDisableDirLight', 'b'), ('bScaleCamera', 'b'),
    ('dwIsRecommendAIUsed', 'i'), ('bEnableComponentLight', 'b'), ('iPresentSkinMotion', 'i'), ('bIsDLC', 'b'),
    ('bIsInAB', 'b'), ('dwDLCWeight', 'i'), ('dwRatity', 'i'), ('dwLevel', 'i'), ('dwSeries', 'i'),
    ('szSkinPicCDNPath', 's'), ('szSkinHeadCDNPath', 's'), ('szTalePageCDNPath', 's'), ('bSkinDynamicPath', 'b'),
    ('bIsHeroSkinShareTextOnRight', 'b'), ('szHeroVoiceActor', 's'), ('bUseDefaultBackground', 'b'),
    ('iSkinThemeID', 'i'), ('szSkinThemeName', 's'), ('szHomePageSkinBgAndTable', 's'), ('szImprintAge', 's'),
    ('szReturnExtarJson', 's'), ('iPlayFromEndSec', 'i'), ('iCamZoomInType', 'i'), ('iDeskAllPicOffSet', 'i'),
    ('iHighLightPicOffSet', 'i'), ('iLiteSoundPlayPos', 'i'),
]


def u32(b, o):
    return struct.unpack_from('<I', b, o)[0]


def read_str(pl, o):
    if o + 4 > len(pl):
        raise ValueError(f'str len eof at {o}')
    n = u32(pl, o)
    if n > 4096 or o + 4 + n > len(pl):
        raise ValueError(f'bad str len {n} at {o}')
    raw = pl[o + 4:o + 4 + n]
    o += 4 + n
    if raw.endswith(b'\0'):
        raw = raw[:-1]
    return raw.decode('utf-8', 'replace'), o


def parse(pl):
    o = 0
    hero = u32(pl, o); o += 4
    hero_key, o = read_str(pl, o)
    skin_idx = u32(pl, o); o += 4
    skin_key, o = read_str(pl, o)
    pic_id, o = read_str(pl, o)
    prefix = pl[o:o + 125]; o += 125
    shares = []
    for _ in range(4):
        s, o = read_str(pl, o)
        shares.append(s)
    word = u32(pl, o); o += 4
    slots = []
    for _ in range(40):
        s, o = read_str(pl, o)
        slots.append(s)
    feats = []
    for i in range(0, 40, 2):
        if slots[i] or slots[i + 1]:
            feats.append((slots[i], slots[i + 1]))
    out = {}
    for name, ty in FIELDS:
        if ty == 's':
            out[name], o = read_str(pl, o)
        elif ty == 'b':
            out[name] = pl[o]; o += 1
        else:
            out[name] = u32(pl, o); o += 4
    return dict(hero=hero, hero_key=hero_key, skin_idx=skin_idx, skin_key=skin_key,
                pic_id=pic_id, prefix=prefix, shares=shares, feature_word=word,
                slots=slots, feats=feats, out=out, end=o, total=len(pl))


if __name__ == '__main__':
    info, rmap, order = dump_row.rows('tools/_agentB_/tmp/heroSkin.bytes')
    ok = 0
    fails = []
    recs = {}
    for key in order:
        idx, pl = rmap[key]
        try:
            r = parse(pl)
            if r['end'] == r['total']:
                ok += 1
                recs[key] = r
            else:
                fails.append((key, r['end'], r['total'], 'rem'))
        except Exception as e:
            fails.append((key, 0, len(pl), repr(e)))
    print('ok', ok, 'fail', len(fails))
    for f in fails[:15]:
        print('FAIL', f)
