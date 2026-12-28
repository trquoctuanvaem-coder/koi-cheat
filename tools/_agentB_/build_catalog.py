#!/usr/bin/env python3
"""Build full hero/skin catalog from decrypted heroSkin.raw + language maps."""
import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import mses
import heroskin_parse2 as hp

TMP = HERE / 'tmp'
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)


def load_lang():
    d = {}
    files = ['languageMap.txt.plain', 'lanMapIncremental.txt.plain', 'languageMap_Xls.txt.plain']
    for fn in files:
        p = TMP / fn
        if not p.exists():
            continue
        txt = p.read_text(encoding='utf-8', errors='replace')
        for line in txt.splitlines():
            if ' = ' in line:
                k, v = line.split(' = ', 1)
                d.setdefault(k.strip(), v)
            elif '=' in line:
                k, v = line.split('=', 1)
                d.setdefault(k.strip(), v)
    return d


def main():
    raw = (TMP / 'heroSkin.raw').read_bytes()
    info = mses.parse_mses(raw)
    off = 140
    lang = load_lang()
    rows = []
    for i in range(info['count']):
        size, key = __import__('struct').unpack_from('<II', raw, off)
        end = off + 4 + size
        pl = raw[off + 8:end]
        off = end
        r = hp.parse(pl)
        o = r['out']
        rows.append(dict(
            skin_id=key, hero_id=r['hero'], skin_index=r['skin_idx'], pic_id=r['pic_id'],
            hero_name_key=r['hero_key'], skin_name_key=r['skin_key'],
            hero_name=lang.get(r['hero_key'], ''), skin_name=lang.get(r['skin_key'], ''),
            shares=r['shares'], feature_word=r['feature_word'],
            features=[dict(icon=n, text_key=v, text=lang.get(v, '')) for n, v in r['feats']],
            bg_table=o['szSkinBgAndTable'], video_web=o['szVideoWeb'], video_cover=o['szVideoCover'],
            loading_box=o['szLoadingProjectBox'], coin_multiple=o['dwCoinMultiple'],
            hero_label=lang.get(o['szHeroLabel'], o['szHeroLabel']) if o['szHeroLabel'] else '',
            hero_label_key=o['szHeroLabel'], hero_label_color=o['szHeroLabelColor'],
            hide_ui=o['bHideUI'], disable_rot=o['bDisableRot'], disable_bloom=o['bDisableBloom'],
            scale_camera=o['bScaleCamera'], present_motion=o['iPresentSkinMotion'],
            is_dlc=o['bIsDLC'], in_ab=o['bIsInAB'], dlc_weight=o['dwDLCWeight'],
            rarity=o['dwRatity'], level=o['dwLevel'], series=o['dwSeries'],
            pic_cdn=o['szSkinPicCDNPath'], head_cdn=o['szSkinHeadCDNPath'], tale_page=o['szTalePageCDNPath'],
            skin_dynamic_path=o['bSkinDynamicPath'], voice_actor=o['szHeroVoiceActor'],
            theme_id=o['iSkinThemeID'], theme_name=lang.get(o['szSkinThemeName'], o['szSkinThemeName']) if o['szSkinThemeName'] else '',
            extra_json=o['szReturnExtarJson'], play_from_end=o['iPlayFromEndSec'],
            cam_zoom=o['iCamZoomInType'], desk_offset=o['iDeskAllPicOffSet'],
            highlight_offset=o['iHighLightPicOffSet'], lite_sound_pos=o['iLiteSoundPlayPos'],
            prefix=r['prefix'].hex(),
        ))
    (OUT / 'heroskin_catalog.json').write_text(json.dumps(rows, ensure_ascii=False, indent=1), encoding='utf-8')
    with (OUT / 'heroskin_catalog.csv').open('w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f)
        w.writerow(['skin_id', 'hero_id', 'skin_index', 'pic_id', 'hero_name', 'skin_name', 'rarity', 'level',
                    'series', 'theme_id', 'theme_name', 'label', 'bg_table', 'pic_cdn', 'head_cdn', 'tale_page',
                    'video_web', 'features', 'extra_json'])
        for r in rows:
            w.writerow([r['skin_id'], r['hero_id'], r['skin_index'], r['pic_id'], r['hero_name'], r['skin_name'],
                        r['rarity'], r['level'], r['series'], r['theme_id'], r['theme_name'], r['hero_label'],
                        r['bg_table'], r['pic_cdn'], r['head_cdn'], r['tale_page'], r['video_web'],
                        '; '.join(f"{x['icon']}={x['text_key']}:{x['text']}" for x in r['features']),
                        r['extra_json']])
    heroes = {}
    for r in rows:
        heroes.setdefault(r['hero_id'], set()).add(r['hero_name'])
    print('rows', len(rows), 'heroes', len(heroes))
    print('missing names', sum(1 for r in rows if not r['skin_name']), 'missing hero names', sum(1 for r in rows if not r['hero_name']))
    for r in rows:
        if 'violet' in r['hero_name'].lower() or 'violet' in r['skin_name'].lower() or 'tím' in r['skin_name'].lower() or 'violet' in r['hero_name_key'].lower():
            print('VIOLET', r['skin_id'], r['hero_id'], r['skin_index'], r['hero_name'], '|', r['skin_name'], '|', r['pic_id'], r['pic_cdn'], r['tale_page'], r['bg_table'])
    # hero list
    print('--- heroes')
    seen = set()
    for r in rows:
        if r['hero_id'] not in seen:
            seen.add(r['hero_id'])
            n = sum(1 for x in rows if x['hero_id'] == r['hero_id'])
            print(r['hero_id'], r['hero_name'], 'skins', n)


if __name__ == '__main__':
    main()
