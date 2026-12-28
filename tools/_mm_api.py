import sys
sys.path.insert(0, 'tools')
import metadata_parser as mp
m = mp.Metadata(mp.DEFAULT_META)
want = sys.argv[1] if len(sys.argv) > 1 else 'MinimapSys'
for t in m.types:
    if t.name == want or (want.startswith('*') and want[1:].lower() in t.fullname.lower()):
        print('TYPE', t.index, t.fullname, 'fields', t.field_count, 'methods', t.method_count)
        print('  FIELDS:')
        for fi, fname, ftype, ftok in m.fields_of(t):
            print(f'    {fi} {fname} type={ftype}')
        print('  METHODS:')
        for md in m.methods_of(t):
            ps = ', '.join(f'{p[1]}' for p in m.params_of(md))
            print(f'    {md.index} {md.name}({ps}) ret={md.return_type} flags=0x{md.flags:x}')
        break
