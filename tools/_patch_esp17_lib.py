from pathlib import Path

p = Path(r"C:\Users\TUF FX607\Downloads\koi cheat\tools\test_esp17.py")
t = p.read_text(encoding="utf-8")
old_head = 'def main() -> int:\n    tag = sys.argv[1] if len(sys.argv) > 1 else "esp3"\n    b = ic.parse(PLAIN.read_bytes())\n'
new_head = 'def add_koi_menu(b: ic.IFixBinary, tag: str = "esp21") -> None:\n'
assert old_head in t
t = t.replace(old_head, new_head, 1)
old_tail = '''    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    assert len(b2.extern_methods) == len(b.extern_methods)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\\Users\\TUF FX607\\Downloads\\koi cheat\\dist\\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods),
          "plain", len(plain), "wrapped", len(blob), "->", out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
'''
new_tail = '''    return None


def build_standalone(tag: str = "esp21") -> None:
    b = ic.parse(PLAIN.read_bytes())
    add_koi_menu(b, tag)
    plain = ifix_writer.serialize(b)
    b2 = ic.parse(plain)
    assert len(b2.fix_infos) == len(b.fix_infos)
    assert len(b2.extern_methods) == len(b.extern_methods)
    blob = hc.encrypt(plain, "HeroSkin_1")
    out = Path(rf"C:\\Users\\TUF FX607\\Downloads\\koi cheat\\dist\\HeroSkin_1.{tag}.bytes")
    out.write_bytes(blob)
    print("fix_infos", len(b.fix_infos), "methods", len(b.methods),
          "plain", len(plain), "wrapped", len(blob), "->", out)


if __name__ == "__main__":
    build_standalone(sys.argv[1] if len(sys.argv) > 1 else "esp21")
'''
assert old_tail in t
t = t.replace(old_tail, new_tail, 1)
p.write_text(t, encoding="utf-8")
print("ok")
