#!/usr/bin/env python3
"""Full attempts to parse ResHeroSkin rows after the feature block."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import dump_row
import scan_prefix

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


def parse_after(pl, o):
    out = {}
    for name, ty in FIELDS:
        if ty == 's':
            if o + 4 > len(pl):
                out[name] = '<EOF>'
                break
            n = struct.unpack_from('<I', pl, o)[0]
            if n > 4096 or o + 4 + n > len(pl):
                out[name] = f'<BADLEN {n} at {o}>'
                return out, o
            raw = pl[o + 4:o + 4 + n]
            o += 4 + n
            if n and raw.endswith(b'\0'):
                raw = raw[:-1]
            out[name] = raw.decode('utf-8', 'replace')
        elif ty == 'b':
            out[name] = pl[o] if o < len(pl) else None
            o += 1
        else:
            out[name] = struct.unpack_from('<i', pl, o)[0] if o + 4 <= len(pl) else None
            o += 4
    return out, o


if __name__ == '__main__':
    info, rmap, order = dump_row.rows('tools/_agentB_/tmp/heroSkin.bytes')
    for key in [int(x) for x in sys.argv[1:]] or [10500, 10510]:
        idx, pl = rmap[key]
        r = scan_prefix.parse(pl)
        out, end = parse_after(pl, r['after_pat'])
        print('===', key, 'len', len(pl), 'end', end, 'remaining', len(pl) - end)
        for k, v in out.items():
            if v not in (0, '', 'None'):
                print('  ', k, '=', repr(v)[:140])
        print('  tail_bytes', pl[end:end + 40].hex(' '))
