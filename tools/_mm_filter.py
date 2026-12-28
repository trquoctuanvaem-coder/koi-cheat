import sys
sys.path.insert(0, 'tools')
import metadata_parser as mp
m = mp.Metadata(mp.DEFAULT_META)
for idx in (7061, 7062, 6927):
    t = m.types[idx]
    print('==', idx, t.namespace + '.' + t.name)
    kws = ('scale', 'world', 'factor', 'size', 'map', 'offset', 'rect', 'pos', 'width', 'height', 'center', 'bound', 'range')
    for fi, fname, ftype, ftok in m.fields_of(t):
        if any(k in fname.lower() for k in kws):
            print('  F', fname, 'type', ftype)
    for md in m.methods_of(t):
        nm = md.name.lower()
        if any(k in nm for k in ('cvt', 'world', 'screen', 'factor', 'minimap', 'get_mm', 'set3dui', 'map', 'check', 'refresh')):
            ps = ', '.join(f'{p[1]}' for p in m.params_of(md))
            print('  M', md.index, md.name + '(' + ps + ')', 'ret', md.return_type, 'flags', hex(md.flags))
