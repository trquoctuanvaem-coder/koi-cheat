#!/usr/bin/env python3
"""Decode all Lua *.pkg.bytes in tools/_agentB_/pkgs, extract printable strings per entry,
index JSON and keyword hits for skin APIs."""
import json
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import dec

PKGS = HERE / 'pkgs'
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)

STR_RE = re.compile(rb'[ -~]{4,}')
KEY_RE = re.compile(r'(?i)(skin|wears|dress|costume|fashion|extra|unlock|trial|recall|killnotify|killsound|voices?|model|mesh|effect|appear|show|switch|change|select|heroinfo|hero_data)')


def decode_pkg(p):
    z = zipfile.ZipFile(p)
    entries = {}
    for n in z.namelist():
        d = z.read(n)
        stem = Path(n).stem
        try:
            plain = dec.decode(d, stem)
            status = 'ok'
        except Exception as e:
            plain = b''
            status = f'ERR {e}'
        ss = []
        for m in STR_RE.finditer(plain):
            try:
                s = m.group().decode('ascii')
            except Exception:
                continue
            ss.append(s)
        entries[n] = dict(status=status, raw_len=len(plain), strings=ss)
    return entries


def main():
    allidx = {}
    hits = []
    entries_total = 0
    for p in sorted(PKGS.glob('*.pkg.bytes')):
        entries = decode_pkg(p)
        allidx[p.name] = entries
        for n, e in entries.items():
            entries_total += 1
            if e['status'] != 'ok':
                print('ERR', p.name, n, e['status'])
                continue
            for s in e['strings']:
                if any(k in s.lower() for k in ('skin', 'wear', 'dress', 'costume', 'fashion', 'unlock', 'trial', 'recall', 'killnotify', 'killsound', 'changeskin', 'switchskin', 'selectskin', 'appear')):
                    hits.append((p.name, n, s))
    (OUT / 'lua_pkg_strings.json').write_text(json.dumps(allidx, ensure_ascii=False), encoding='utf-8')
    with (OUT / 'lua_skin_string_hits.txt').open('w', encoding='utf-8') as f:
        for pk, n, s in hits:
            f.write(f'{pk}\t{n}\t{s}\n')
    print('entries', entries_total, 'packages', len(allidx), 'hits', len(hits))
    # aggregate unique hit strings by entry summary
    by_entry = {}
    for pk, n, s in hits:
        by_entry.setdefault((pk, n), []).append(s)
    print('entries with hits', len(by_entry))
    for (pk, n), ss in sorted(by_entry.items())[:60]:
        print('==', pk, n, len(ss))
        for s in ss[:12]:
            print('   ', s[:120])


if __name__ == '__main__':
    main()
