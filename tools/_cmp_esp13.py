import sys
from pathlib import Path
sys.path.insert(0, 'tools')
import heroskin_codec as hc, ifix_codec as ic, ifix_asm
for tag in ('esp12e', 'esp13p'):
    p = Path(f'dist/HeroSkin_1.{tag}.bytes')
    b = ic.parse(hc.decrypt(p.read_bytes(), 'HeroSkin_1'))
    print('==', tag, 'fixes', len(b.fix_infos), 'methods', len(b.methods), 'externs', len(b.extern_methods), 'fields', len(b.fields))
    for f in b.fix_infos[-4:]:
        print('  ', f.sig.decl_type, f.sig.name, f.method_id)
    ongui = [f for f in b.fix_infos if f.sig.name == 'OnGUI'][0]
    lines = ifix_asm.disasm_method(b, ongui.method_id, max_insns=80)
    print('  ongui len', len(lines))
    print('\n'.join('   ' + l for l in lines[:45]))
