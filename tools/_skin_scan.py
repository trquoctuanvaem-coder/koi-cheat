#!/usr/bin/env python3
import json, re, sys
from pathlib import Path
HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))
import metadata_parser as mp

md = mp.Metadata(mp.DEFAULT_META)
ID = json.loads((HERE.parent / 'data' / 'idmap.json').read_text(encoding='utf-8'))
# map (typecanon, methodname, overrideid) -> entry
by_prefix = {}
for e in ID:
    n = e['name']
    # strip trailing override digits
    m = re.match(r'^(.*)-([A-Za-z_][A-Za-z0-9_]*?)(\d+)$', n)
    if not m:
        continue
    by_prefix.setdefault(m.group(1), []).append((m.group(2), int(m.group(3)), e['slot']))

def mangle(s):
    return s.replace('.', '-').replace('+', '-').replace('`', '').replace('<', '-').replace('>', '-')

def main():
    pat = re.compile(sys.argv[1], re.I)
    mode = sys.argv[2] if len(sys.argv) > 2 else 'types'
    if mode == 'type':
        name = sys.argv[3]
    maxn = int(sys.argv[4]) if len(sys.argv) > 4 else 80
    if mode == 'types':
        ts = [t for t in md.types if pat.search(t.fullname)]
        print('types', len(ts))
        for t in ts[:maxn]:
            key = mangle(t.fullname)
            ids = by_prefix.get(key, [])
            print(f'[{t.index}] {t.fullname} parent={t.parent} methods={t.method_count} fields={t.field_count} idmap={len(ids)}')
    elif mode == 'methods':
        ts = [t for t in md.types if pat.search(t.fullname)]
        n = 0
        for t in ts:
            key = mangle(t.fullname)
            ids = {}
            for nm, ov, slot in by_prefix.get(key, []):
                ids.setdefault(nm, []).append(ov)
            ms = md.methods_of(t)
            hit = [m for m in ms if pat.search(m.name) or pat.search(t.fullname)]
            if not hit and not ids:
                continue
            print(f'=== [{t.index}] {t.fullname} parent={t.parent} fields={t.field_count} idmap={len(ids)}')
            for m in ms:
                if pat.search(m.name) or ids:
                    ovs = ids.get(m.name, [])
                    print(f'  m[{m.index:6d}] {m.name} params={m.parameter_count} ret={m.return_type} flags=0x{m.flags:x} idmap={ovs}')
                    n += 1
                    if n >= maxn:
                        return
    elif mode == 'type':
        name = sys.argv[3]
        pat = re.compile(name)
        for t in md.types:
            if t.fullname == name or t.name == name:
                key = mangle(t.fullname)
                ids = {}
                for nm, ov, slot in by_prefix.get(key, []):
                    ids.setdefault(nm, []).append((ov, slot))
                print(f'=== [{t.index}] {t.fullname} image={md.type_image(t)} parent={t.parent} flags=0x{t.flags:x}')
                print('FIELDS:')
                for fi, fn, ft, tok in md.fields_of(t):
                    print(f'  f[{fi}] {fn} type={ft}')
                print('METHODS:')
                for m in md.methods_of(t):
                    print(f'  m[{m.index}] {m.name} params={m.parameter_count} ret={m.return_type} flags=0x{m.flags:x} idmap={ids.get(m.name, [])}')

if __name__ == '__main__':
    main()
