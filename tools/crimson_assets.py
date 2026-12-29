#!/usr/bin/env python3
"""Generate compact embedded base64 textures for the 2-column Kính Lửa in-game menu.

Outputs base64 PNG/JPEG payloads loaded once at runtime via:
  Convert.FromBase64String + ImageConversion.LoadImage(Texture2D, byte[])
"""
from __future__ import annotations

import base64
import io
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

REPO = Path(__file__).resolve().parent.parent
_IN_REPO_FLOWER = REPO / "ios" / "KoiCheat" / "Resources" / "Assets.xcassets" / "FlowerHero.imageset" / "FlowerHero.jpg"
FLOWER_SRC = _IN_REPO_FLOWER if _IN_REPO_FLOWER.is_file() else Path(r"C:\Users\TUF FX607\Downloads\2aa6d38a504a4561e86f79c0656b0a2f.jpg")
DEMO_INGAME = REPO / "ui-demo" / "demo_ingame_crimson.png"


def make_bg_panel_jpg(w: int = 450, h: int = 230) -> bytes:
    """Create 2-column dark crimson glass window background with subtle Hỏa Hoa bloom."""
    # Base deep obsidian-crimson glass
    canvas = Image.new("RGB", (w, h), (19, 8, 10))
    px = canvas.load()

    div_x = int(round(w * (205.0 / 900.0)))  # ~102

    # Load and fit Hỏa Hoa flower softly into the right panel
    if FLOWER_SRC.is_file():
        fl = Image.open(FLOWER_SRC).convert("RGB")
        rw = w - div_x
        # Aspect-fill right panel with slight zoom on the luminous blossoms
        scale = max(rw / fl.width, h / fl.height) * 1.08
        nw, nh = int(fl.width * scale), int(fl.height * scale)
        fl = fl.resize((nw, nh), Image.Resampling.LANCZOS)
        # Center-crop slightly higher so the fiery flowers bloom across the top/center
        cx = (nw - rw) // 2
        cy = max(0, (nh - h) // 2 - int(h * 0.06))
        fl = fl.crop((cx, cy, cx + rw, cy + h))
        fl = fl.filter(ImageFilter.GaussianBlur(radius=1.2))
        fl = ImageEnhance.Color(fl).enhance(1.15)
        fpx = fl.load()
    else:
        fpx = None

    for y in range(h):
        ny = y / float(max(1, h - 1))
        for x in range(w):
            if x < div_x:
                # Left sidebar: dark obsidian-crimson with warm ember edge near divider & top
                nx = x / float(max(1, div_x - 1))
                top_glow = max(0.0, 1.0 - ny * 2.2) * (0.25 + 0.75 * nx)
                r = 18 + int(22 * top_glow)
                g = 9 + int(8 * top_glow)
                b = 11 + int(3 * top_glow)
                px[x, y] = (min(255, r), min(255, g), min(255, b))
            else:
                # Right panel: dark glass + soft Hỏa Hoa blend (stronger at top, dimmer at bottom)
                rx = x - div_x
                nrx = rx / float(max(1, (w - div_x) - 1))
                # Gentle fiery top shimmer + flower glow centered around upper-middle
                flower_weight = 0.24 * (1.0 - 0.58 * ny) * (0.78 + 0.22 * (1.0 - abs(nrx - 0.42)))
                top_ember = max(0.0, 1.0 - ny * 3.8)
                base_r = 22 + int(28 * top_ember)
                base_g = 9 + int(9 * top_ember)
                base_b = 11 + int(2 * top_ember)
                if fpx is not None:
                    fr, fg, fb = fpx[rx, y]
                    r = int(base_r * (1.0 - flower_weight) + fr * flower_weight)
                    g = int(base_g * (1.0 - flower_weight) + fg * flower_weight)
                    b = int(base_b * (1.0 - flower_weight) + fb * flower_weight)
                else:
                    r, g, b = base_r, base_g, base_b
                px[x, y] = (min(255, r), min(255, g), min(255, b))

    buf = io.BytesIO()
    canvas.save(buf, format="JPEG", quality=82, optimize=True)
    return buf.getvalue()


def make_dragon_logo_png(size: tuple[int, int] = (48, 48)) -> bytes:
    """Extract the golden Koi/Dragon emblem from demo_ingame_crimson.png with clean alpha."""
    im = Image.open(DEMO_INGAME).convert("RGB")
    # Rel to (190, 125): golden dragon head sits cleanly in x=19..54, y=19..56 (before 'Koi' text at x>=60)
    crop = im.crop((190 + 19, 125 + 19, 190 + 55, 125 + 56))
    rgba = Image.new("RGBA", crop.size)
    spx = crop.load()
    dpx = rgba.load()
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b = spx[x, y]
            # Background inside sidebar is around rgb(24..36, 10..15, 11..15)
            # Dragon pixels are vibrant gold/amber (r > 55 and g > 25)
            lum = max(r - 40, 0) + max(g - 22, 0)
            if lum <= 10:
                dpx[x, y] = (0, 0, 0, 0)
            else:
                alpha = min(255, int(lum * 2.2))
                dpx[x, y] = (min(255, int(r * 1.06)), min(255, int(g * 1.04)), b, alpha)
    rgba = rgba.resize(size, Image.Resampling.LANCZOS)
    buf = io.BytesIO()
    rgba.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def make_fire_grad_png(w: int = 64, h: int = 4) -> bytes:
    """Horizontal crimson -> flame orange -> amber gold gradient texture."""
    im = Image.new("RGBA", (w, h))
    px = im.load()
    stops = [
        (0.0, (206, 36, 32)),   # #CE2420 crimson
        (0.55, (232, 79, 20)),  # #E84F14 flame orange
        (1.0, (245, 146, 36)),  # #F59224 golden amber
    ]
    for x in range(w):
        t = x / float(max(1, w - 1))
        if t <= 0.55:
            u = t / 0.55
            c0, c1 = stops[0][1], stops[1][1]
        else:
            u = (t - 0.55) / 0.45
            c0, c1 = stops[1][1], stops[2][1]
        r = int(c0[0] + (c1[0] - c0[0]) * u)
        g = int(c0[1] + (c1[1] - c0[1]) * u)
        b = int(c0[2] + (c1[2] - c0[2]) * u)
        for y in range(h):
            px[x, y] = (r, g, b, 255)
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=True)
    return buf.getvalue()


def get_embedded_assets() -> dict[str, str]:
    bg = make_bg_panel_jpg()
    logo = make_dragon_logo_png()
    grad = make_fire_grad_png()
    return {
        "bg_b64": base64.b64encode(bg).decode("ascii"),
        "logo_b64": base64.b64encode(logo).decode("ascii"),
        "grad_b64": base64.b64encode(grad).decode("ascii"),
    }


if __name__ == "__main__":
    assets = get_embedded_assets()
    for k, v in assets.items():
        print(f"{k}: {len(v)} chars ({len(base64.b64decode(v))} bytes)")
    # Save visual sanity previews to scratch dir
    out_dir = Path(r"C:\Users\TUF FX607\.gemini\antigravity\brain\f3065e7d-7bfd-4fe5-bf74-6277fafcbfe3\scratch")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "bg_preview.jpg").write_bytes(base64.b64decode(assets["bg_b64"]))
    (out_dir / "logo_preview.png").write_bytes(base64.b64decode(assets["logo_b64"]))
    (out_dir / "grad_preview.png").write_bytes(base64.b64decode(assets["grad_b64"]))
    print("Saved previews to", out_dir)
