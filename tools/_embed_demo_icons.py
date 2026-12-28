import base64
from pathlib import Path

root = Path(__file__).resolve().parent.parent
icons = root / "docs" / "demo" / "icons"
names = ["charlotte", "sinestra", "wukong", "tulen", "slimz", "raz", "violet", "zuka"]
lines = ["// Auto-generated: icon tướng chuẩn từ lienquan.garena.vn (nhúng data URI để demo tải tức thì, không phụ thuộc mạng).", "window.KOI_ICONS = {"]
for n in names:
    p = icons / f"{n}.jpg"
    if not p.is_file():
        continue
    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
    lines.append(f"  {n}: 'data:image/jpeg;base64,{b64}',")
lines.append("};")
out = root / "docs" / "demo" / "icons_data.js"
out.write_text("\n".join(lines) + "\n", encoding="utf-8")
print("wrote", out, out.stat().st_size)
