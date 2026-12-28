from pathlib import Path
s = Path('tools/_make_esp13_probe.py').read_text(encoding='utf-8')
s = s.replace("src = Path('tools/test_esp12.py').read_text(encoding='utf-8')",
              "src = Path('tools/test_esp14.py').read_text(encoding='utf-8')")
s = s.replace("Path('tools/test_esp13.py').write_text(s, encoding='utf-8')",
              "Path('tools/test_esp14p.py').write_text(s, encoding='utf-8')")
Path('tools/_make_esp14p_probe.py').write_text(s, encoding='utf-8')
print('ok')
