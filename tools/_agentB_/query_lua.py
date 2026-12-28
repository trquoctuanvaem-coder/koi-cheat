#!/usr/bin/env python3
"""Query decoded Lua string index. Modes:
  verbs               -> skin-related verb+skin identifiers
  entry <substr>      -> dump all strings of entries whose path matches
  grep <regex>        -> unique strings matching regex with locations
"""
import collections
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
IDX = json.loads((HERE / 'out' / 'lua_pkg_strings.json').read_text(encoding='utf-8'))


def locs_of(s):
    out = set()
    for pk, es in IDX.items():
        for n, e in es.items():
            if s in e['strings']:
                out.add(pk + '!' + n.split('/')[-1].replace('_lua.bytes', ''))
    return out


def main():
    mode = sys.argv[1]
    if mode == 'entry':
        sub = sys.argv[2].lower()
        for pk, es in IDX.items():
            for n, e in es.items():
                if sub in n.lower():
                    print('===', pk, n, e['raw_len'], len(e['strings']))
                    seen = set()
                    for s in e['strings']:
                        if s not in seen:
                            seen.add(s)
                            print('   ', s[:160])
    elif mode == 'grep':
        rx = re.compile(sys.argv[2], re.I)
        cnt = collections.Counter()
        where = collections.defaultdict(set)
        for pk, es in IDX.items():
            for n, e in es.items():
                for s in set(e['strings']):
                    if len(s) <= 120 and rx.search(s):
                        cnt[s] += 1
                        where[s].add(pk + '!' + n.split('/')[-1].replace('_lua.bytes', ''))
        for s, c in cnt.most_common(int(sys.argv[3]) if len(sys.argv) > 3 else 120):
            print(c, s, '::', ', '.join(sorted(where[s])[:4]))
    elif mode == 'verbs':
        pat = re.compile(r'(?i)(change|set|use|wear|equip|select|switch|choose|show|play|buy|own|have|free|trial|unlock|check|active|lock).{0,20}skin|skin.{0,20}(change|set|use|wear|equip|select|switch|choose|show|play|buy|own|have|free|trial|unlock|check|active|lock)')
        ok = re.compile(r'^[A-Za-z_$][A-Za-z0-9_$.:() ]*$')
        cnt = collections.Counter()
        where = collections.defaultdict(set)
        for pk, es in IDX.items():
            for n, e in es.items():
                for s in set(e['strings']):
                    if len(s) <= 70 and pat.search(s) and ok.match(s):
                        cnt[s] += 1
                        where[s].add(pk + '!' + n.split('/')[-1].replace('_lua.bytes', ''))
        for s, c in cnt.most_common(int(sys.argv[2]) if len(sys.argv) > 2 else 150):
            print(c, s, '::', ', '.join(sorted(where[s])[:3]))


if __name__ == '__main__':
    main()
