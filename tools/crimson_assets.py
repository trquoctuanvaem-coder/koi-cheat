#!/usr/bin/env python3
"""Generate compact embedded base64 textures for the Bento v8 in-game menu.

Every texture is pre-baked (rounded corners, glass gradients, borders) so the
in-game UI only needs plain GUI.DrawTexture / DrawTextureWithTexCoords calls
(0 GUI.DrawTexture/8, 0 per-frame pixel work). Loaded once in OnGUI via static
flags -> no per-frame allocations.
"""
from __future__ import annotations

import base64
import io
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

REPO = Path(__file__).resolve().parent.parent
ART_BLOOD = REPO / "ui-demo" / "art_blood_moon.jpg"
ART_AVATAR = REPO / "ui-demo" / "art_flame_avatar.jpg"


def _grad_v(size: tuple[int, int], top: tuple[int, int, int, int], bottom: tuple[int, int, int, int]) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", size)
    px = im.load()
    for y in range(h):
        t = y / float(max(1, h - 1))
        r = int(top[0] + (bottom[0] - top[0]) * t)
        g = int(top[1] + (bottom[1] - top[1]) * t)
        b = int(top[2] + (bottom[2] - top[2]) * t)
        a = int(top[3] + (bottom[3] - top[3]) * t)
        for x in range(w):
            px[x, y] = (r, g, b, a)
    return im


def _grad_diag(size: tuple[int, int], stops: list[tuple[float, tuple[int, int, int, int]]]) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", size)
    px = im.load()
    denom = float(max(1, w + h - 2))
    for y in range(h):
        for x in range(w):
            t = (x + y) / denom
            c0, c1, u = stops[0][1], stops[-1][1], 0.0
            for i in range(len(stops) - 1):
                if stops[i][0] <= t <= stops[i + 1][0]:
                    span = max(1e-6, stops[i + 1][0] - stops[i][0])
                    u = (t - stops[i][0]) / span
                    c0, c1 = stops[i][1], stops[i + 1][1]
                    break
            px[x, y] = tuple(int(c0[k] + (c1[k] - c0[k]) * u) for k in range(4))
    return im


def _round_mask(size: tuple[int, int], radius: int, ss: int = 3) -> Image.Image:
    w, h = size
    big = Image.new("L", (w * ss, h * ss), 0)
    d = ImageDraw.Draw(big)
    d.rounded_rectangle((0, 0, w * ss - 1, h * ss - 1), radius * ss, fill=255)
    return big.resize((w, h), Image.Resampling.LANCZOS)


def _rounded_card(size, radius, fill, border=None, border_w=1.2, glow=None):
    """fill: Image RGBA or (top_color, bottom_color) / stops."""
    w, h = size
    if isinstance(fill, tuple) and len(fill) == 2 and isinstance(fill[0], tuple):
        base = _grad_v(size, fill[0], fill[1])
    elif isinstance(fill, list):
        base = _grad_diag(size, fill)
    else:
        base = fill
    mask = _round_mask(size, radius)
    out = Image.new("RGBA", size, (0, 0, 0, 0))
    out.paste(base, (0, 0), mask)
    if border is not None:
        big = Image.new("RGBA", (w * 3, h * 3), (0, 0, 0, 0))
        d = ImageDraw.Draw(big)
        d.rounded_rectangle((1, 1, w * 3 - 2, h * 3 - 2), radius * 3, outline=border, width=int(round(border_w * 3)))
        line = big.resize((w, h), Image.Resampling.LANCZOS)
        out = Image.alpha_composite(out, line)
    return out


def _png_bytes(im: Image.Image, optimize: bool = True) -> bytes:
    buf = io.BytesIO()
    im.save(buf, format="PNG", optimize=optimize, compress_level=9)
    return buf.getvalue()


def _jpg_bytes(im: Image.Image, quality: int = 86) -> bytes:
    buf = io.BytesIO()
    im.convert("RGB").save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue()


# --------------------------------------------------------------------------
# Component textures (logical 900x460 virtual canvas)
# --------------------------------------------------------------------------

def tex_dock() -> Image.Image:
    size = (612, 34)
    im = _rounded_card(
        size, 17,
        [(0.0, (28, 10, 14, 232)), (0.55, (18, 7, 10, 240)), (1.0, (13, 5, 8, 246))],
        (255, 184, 98, 110), 1.1,
    )
    # inner top highlight
    hl = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(hl)
    d.rounded_rectangle((6, 2, size[0] - 7, 5), 3, fill=(255, 228, 168, 36))
    return Image.alpha_composite(im, hl)


def tex_nav_track() -> Image.Image:
    size = (314, 22)
    return _rounded_card(size, 11, (10, 3, 6, 205), (255, 158, 86, 46), 1.0)


def tex_pill_on(w: int = 124, h: int = 28) -> Image.Image:
    size = (w, h)
    im = _rounded_card(size, h // 2, [
        (0.0, (255, 226, 140, 255)),
        (0.5, (255, 138, 56, 255)),
        (1.0, (220, 50, 36, 255)),
    ], (255, 246, 206, 190), 1.2)
    hl = Image.new("RGBA", size, (0, 0, 0, 0))
    d = ImageDraw.Draw(hl)
    d.rounded_rectangle((10, 3, w - 11, 7), 2, fill=(255, 255, 255, 90))
    return Image.alpha_composite(im, hl)


def tex_fps_pill() -> Image.Image:
    size = (88, 26)
    return _rounded_card(size, 13, (12, 4, 7, 220), (255, 168, 92, 62), 1.0)


def tex_close_orb() -> Image.Image:
    size = (34, 34)
    return _rounded_card(size, 17, (190, 34, 34, 120), (255, 122, 102, 150), 1.2)


def tex_avatar_orb(size: int = 36) -> Image.Image:
    # circular gradient ring + art fill
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    ring = _grad_diag((size, size), [
        (0.0, (255, 226, 122, 255)),
        (0.52, (255, 122, 41, 255)),
        (1.0, (220, 38, 38, 255)),
    ])
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    im.paste(ring, (0, 0), m)
    pad = 2
    inner = size - pad * 2
    art = Image.open(ART_AVATAR).convert("RGB")
    s = max(inner / art.width, inner / art.height)
    art = art.resize((int(art.width * s) + 1, int(art.height * s) + 1), Image.Resampling.LANCZOS)
    cx, cy = (art.width - inner) // 2, (art.height - inner) // 2
    art = art.crop((cx, cy, cx + inner, cy + inner)).convert("RGBA")
    m2 = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(m2).ellipse((0, 0, inner - 1, inner - 1), fill=255)
    im.paste(art, (pad, pad), m2)
    return im


def tex_totem(w: int = 236, h: int = 390) -> Image.Image:
    art = Image.open(ART_BLOOD).convert("RGB")
    s = max(w / art.width, h / art.height)
    art = art.resize((int(art.width * s) + 1, int(art.height * s) + 1), Image.Resampling.LANCZOS)
    # position center 12% height like CSS background-position: center 12%
    cx = (art.width - w) // 2
    cy = int((art.height - h) * 0.12)
    art = art.crop((cx, cy, cx + w, cy + h))
    art = ImageEnhance.Color(art).enhance(1.05)
    base = art.convert("RGBA")
    # scrim gradient bottom dark (CSS)
    scrim = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = scrim.load()
    stops = ((0.00, 51), (0.36, 20), (0.64, 199), (1.0, 245))
    for y in range(h):
        t = y / float(h - 1)
        a = 51
        for i in range(len(stops) - 1):
            if stops[i][0] <= t <= stops[i + 1][0]:
                u = (t - stops[i][0]) / max(1e-6, stops[i + 1][0] - stops[i][0])
                a = int(stops[i][1] + (stops[i + 1][1] - stops[i][1]) * u)
                break
        for x in range(w):
            px[x, y] = (12, 4, 6, a)
    base = Image.alpha_composite(base, scrim)
    # rounded mask + border composited over dark obsidian so JPEG encoding stays sharp & ~7x smaller
    mask = _round_mask((w, h), 22)
    out = Image.new("RGBA", (w, h), (16, 6, 9, 255))
    out.paste(base, (0, 0), mask)
    big = Image.new("RGBA", (w * 3, h * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    d.rounded_rectangle((2, 2, w * 3 - 3, h * 3 - 3), 22 * 3, outline=(255, 192, 102, 150), width=4)
    out = Image.alpha_composite(out, big.resize((w, h), Image.Resampling.LANCZOS))
    return out


def tex_glass(w: int, h: int, radius: int = 22) -> Image.Image:
    sw = max(16, int(round(w * 0.75)))
    sh = max(16, int(round(h * 0.75)))
    sr = max(4, int(round(radius * 0.75)))
    return _rounded_card(
        (sw, sh), sr,
        [(0.0, (27, 9, 13, 232)), (1.0, (14, 5, 8, 240))],
        (255, 168, 92, 74), 1.0,
    )


def tex_tile(on: bool) -> Image.Image:
    size = (104, 69)
    if on:
        im = _rounded_card(
            size, 12,
            [(0.0, (66, 21, 22, 230)), (1.0, (30, 10, 14, 236))],
            (255, 174, 92, 112), 1.0,
        )
        hl = Image.new("RGBA", size, (0, 0, 0, 0))
        d = ImageDraw.Draw(hl)
        for x in range(13, size[0] - 13):
            u = 1.0 - abs((x - size[0] * 0.5) / (size[0] * 0.5 - 13))
            u = max(0.0, min(1.0, u))
            c = (255, int(213 * (0.6 + 0.4 * u)), int(120 * (0.5 + 0.5 * u)), int(230 * u))
            d.point((x, 0), fill=c)
            d.point((x, 1), fill=c)
        im = Image.alpha_composite(im, hl)
        return im
    return _rounded_card(size, 12, (34, 12, 16, 170), (255, 162, 92, 44), 1.0)


def tex_row(on: bool) -> Image.Image:
    size = (130, 30)
    if on:
        return _rounded_card(size, 10, (56, 18, 22, 205), (255, 172, 92, 92), 1.0)
    return _rounded_card(size, 10, (34, 12, 16, 162), (255, 158, 88, 38), 1.0)


def tex_row_wide(on: bool) -> Image.Image:
    size = (309, 30)
    if on:
        return _rounded_card(size, 10, (56, 18, 22, 205), (255, 172, 92, 92), 1.0)
    return _rounded_card(size, 10, (34, 12, 16, 162), (255, 158, 88, 38), 1.0)


def tex_mini(on: bool) -> Image.Image:
    size = (100, 46)
    if on:
        return _rounded_card(size, 13, (22, 8, 11, 226), (255, 178, 96, 92), 1.1)
    return _rounded_card(size, 13, (14, 5, 8, 200), (255, 178, 96, 36), 1.0)


def tex_master(on: bool) -> Image.Image:
    size = (208, 56)
    if on:
        im = _rounded_card(size, 15, [
            (0.0, (255, 226, 138, 255)),
            (0.52, (255, 130, 52, 255)),
            (1.0, (217, 45, 32, 255)),
        ], (255, 246, 206, 190), 1.2)
        hl = Image.new("RGBA", size, (0, 0, 0, 0))
        ImageDraw.Draw(hl).rounded_rectangle((10, 3, size[0] - 11, 9), 3, fill=(255, 255, 255, 100))
        return Image.alpha_composite(im, hl)
    return _rounded_card(size, 15, (20, 7, 10, 226), (255, 168, 92, 74), 1.1)


def tex_wide_btn(w: int = 309, h: int = 33) -> Image.Image:
    im = _rounded_card((w, h), 11, [
        (0.0, (255, 226, 138, 255)),
        (0.52, (255, 130, 52, 255)),
        (1.0, (217, 45, 32, 255)),
    ], (255, 246, 206, 180), 1.1)
    hl = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(hl).rounded_rectangle((9, 2, w - 10, 6), 2, fill=(255, 255, 255, 95))
    return Image.alpha_composite(im, hl)


def tex_dash_box() -> Image.Image:
    w, h = (174, 54)
    im = Image.new("RGBA", (w * 3, h * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # dashed rounded rectangle approximated by short dashes on perimeter
    rad = 13 * 3
    W, H = w * 3, h * 3
    col = (255, 172, 92, 62)
    step = 9 * 3
    dash = 5 * 3
    # straight edges
    for x in range(rad, W - rad, step):
        d.line((x, 2, min(x + dash, W - rad), 2), fill=col, width=3)
        d.line((x, H - 3, min(x + dash, W - rad), H - 3), fill=col, width=3)
    for y in range(rad, H - rad, step):
        d.line((2, y, 2, min(y + dash, H - rad)), fill=col, width=3)
        d.line((W - 3, y, W - 3, min(y + dash, H - rad)), fill=col, width=3)
    # corners arcs
    d.arc((2, 2, rad * 2, rad * 2), 180, 270, fill=col, width=3)
    d.arc((W - rad * 2, 2, W - 3, rad * 2), 270, 360, fill=col, width=3)
    d.arc((2, H - rad * 2, rad * 2, H - 3), 90, 180, fill=col, width=3)
    d.arc((W - rad * 2, H - rad * 2, W - 3, H - 3), 0, 90, fill=col, width=3)
    im = im.resize((w, h), Image.Resampling.LANCZOS)
    fill = Image.new("RGBA", (w, h), (18, 6, 9, 90))
    mask = _round_mask((w, h), 13)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    out.paste(fill, (0, 0), mask)
    return Image.alpha_composite(out, im)


def tex_pill_dark(w: int = 96, h: int = 26) -> Image.Image:
    return _rounded_card((w, h), h // 2, (12, 4, 7, 205), (255, 168, 92, 62), 1.0)


def tex_sw(on: bool) -> Image.Image:
    w, h = 34, 19
    if on:
        return _rounded_card((w, h), 9, [
            (0.0, (255, 215, 120, 255)),
            (0.58, (255, 126, 51, 255)),
            (1.0, (224, 60, 40, 255)),
        ], (255, 240, 192, 175), 1.0)
    return _rounded_card((w, h), 9, (12, 4, 7, 236), (255, 156, 92, 62), 1.0)


def tex_step(on: bool) -> Image.Image:
    w, h = 34, 22
    if on:
        return _rounded_card((w, h), 7, (255, 142, 58, 68), (255, 194, 106, 176), 1.0)
    return _rounded_card((w, h), 7, (14, 5, 8, 200), (255, 158, 88, 46), 1.0)


def tex_nav_circle() -> Image.Image:
    return _rounded_card((22, 22), 11, (48, 16, 20, 220), (255, 174, 96, 64), 1.0)


def tex_cam_pill() -> Image.Image:
    im = _rounded_card((64, 24), 12, [
        (0.0, (255, 224, 132, 255)),
        (0.6, (255, 130, 52, 255)),
        (1.0, (224, 58, 38, 255)),
    ], (255, 246, 206, 170), 1.0)
    return im


def tex_badge() -> Image.Image:
    return _rounded_card((54, 22), 11, (16, 5, 8, 190), (255, 206, 118, 128), 1.0)


def tex_ico_box() -> Image.Image:
    return _rounded_card((26, 26), 8, (255, 152, 72, 40), (255, 178, 98, 80), 1.0)


def tex_grad_h(w: int = 64, h: int = 8) -> Image.Image:
    im = Image.new("RGBA", (w, h))
    px = im.load()
    stops = [(0.0, (220, 38, 38)), (0.55, (255, 122, 46)), (1.0, (255, 224, 124))]
    for x in range(w):
        t = x / float(max(1, w - 1))
        c0, c1, u = stops[0][1], stops[-1][1], 0.0
        for i in range(len(stops) - 1):
            if stops[i][0] <= t <= stops[i + 1][0]:
                u = (t - stops[i][0]) / max(1e-6, stops[i + 1][0] - stops[i][0])
                c0, c1 = stops[i][1], stops[i + 1][1]
                break
        for y in range(h):
            px[x, y] = tuple(int(c0[k] + (c1[k] - c0[k]) * u) for k in range(3)) + (255,)
    return im


def _ico_canvas(size: int = 24) -> tuple[Image.Image, ImageDraw.ImageDraw]:
    im = Image.new("RGBA", (size * 3, size * 3), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    return im, d


def _ico_finish(im: Image.Image) -> Image.Image:
    return im.resize((24, 24), Image.Resampling.LANCZOS)


def ico_box() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    w = 2 * s
    # corner brackets (viewBox 24)
    for (x0, y0, dx, dy) in ((4, 8, 0, -1), (4, 4, 1, 0), (20, 8, 0, -1), (20, 4, -1, 0),
                             (4, 16, 0, 1), (4, 20, 1, 0), (20, 16, 0, 1), (20, 20, -1, 0)):
        d.line((x0 * s, y0 * s, (x0 + dx * 4) * s, (y0 + dy * 4) * s), fill=col, width=w)
    return _ico_finish(im)


def ico_hp() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    d.rounded_rectangle((3 * s, 9 * s, 21 * s, 15 * s), radius=s, outline=col, width=2 * s)
    d.line((8 * s, 9 * s, 8 * s, 15 * s), fill=col, width=2 * s)
    return _ico_finish(im)


def ico_ring() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    d.ellipse((4 * s, 8 * s, 20 * s, 18 * s), outline=(255, 255, 255, 255), width=2 * s)
    return _ico_finish(im)


def ico_cd() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    d.ellipse((4 * s, 4 * s, 20 * s, 20 * s), outline=col, width=2 * s)
    d.line((12 * s, 7 * s, 12 * s, 12 * s, 15 * s, 15 * s), fill=col, width=2 * s, joint="curve")
    return _ico_finish(im)


def ico_sum() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    pts = [(13 * s, 2 * s), (4 * s, 14 * s), (11 * s, 14 * s), (10 * s, 22 * s),
           (20 * s, 10 * s), (13 * s, 10 * s)]
    d.polygon(pts, outline=(255, 255, 255, 255), fill=None)
    d.line(pts + [pts[0]], fill=(255, 255, 255, 255), width=2 * s, joint="curve")
    return _ico_finish(im)


def ico_warn() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    pts = [(12 * s, 3 * s), (22 * s, 20 * s), (2 * s, 20 * s), (12 * s, 3 * s)]
    d.line(pts, fill=col, width=2 * s, joint="curve")
    d.line((12 * s, 9 * s, 12 * s, 14 * s), fill=col, width=2 * s)
    d.line((12 * s, 17 * s, 12 * s, 18 * s), fill=col, width=2 * s)
    return _ico_finish(im)


def ico_extra() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    d.ellipse((4 * s, 4 * s, 20 * s, 20 * s), outline=col, width=2 * s)
    d.line((12 * s, 8 * s, 12 * s, 16 * s), fill=col, width=2 * s)
    d.line((8 * s, 12 * s, 16 * s, 12 * s), fill=col, width=2 * s)
    return _ico_finish(im)


def ico_shield() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    pts = [(12 * s, 2 * s), (20 * s, 5 * s), (20 * s, 12 * s), (12 * s, 22 * s),
           (4 * s, 12 * s), (4 * s, 5 * s), (12 * s, 2 * s)]
    d.line(pts, fill=col, width=2 * s, joint="curve")
    return _ico_finish(im)


def ico_skin() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    pts = [(8 * s, 3 * s), (4 * s, 5 * s), (2 * s, 9 * s), (6 * s, 11 * s), (6 * s, 21 * s),
           (18 * s, 21 * s), (18 * s, 11 * s), (22 * s, 9 * s), (20 * s, 5 * s), (16 * s, 3 * s),
           (12 * s, 7 * s), (8 * s, 3 * s)]
    d.line(pts, fill=col, width=2 * s, joint="curve")
    return _ico_finish(im)


def ico_eye() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    d.ellipse((2 * s, 7 * s, 22 * s, 17 * s), outline=col, width=2 * s)
    d.ellipse((9 * s, 9 * s, 15 * s, 15 * s), outline=col, width=2 * s)
    return _ico_finish(im)


def ico_plus() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    d.line((12 * s, 5 * s, 12 * s, 19 * s), fill=col, width=2 * s)
    d.line((5 * s, 12 * s, 19 * s, 12 * s), fill=col, width=2 * s)
    return _ico_finish(im)


def ico_gear() -> Image.Image:
    im, d = _ico_canvas()
    s = 3
    col = (255, 255, 255, 255)
    d.ellipse((4 * s, 4 * s, 20 * s, 20 * s), outline=col, width=2 * s)
    d.ellipse((9 * s, 9 * s, 15 * s, 15 * s), outline=col, width=2 * s)
    import math as _m
    for k in range(8):
        ang = k * _m.pi / 4.0
        x0 = 12 + 8 * _m.cos(ang)
        y0 = 12 + 8 * _m.sin(ang)
        x1 = 12 + 10.5 * _m.cos(ang)
        y1 = 12 + 10.5 * _m.sin(ang)
        d.line((x0 * s, y0 * s, x1 * s, y1 * s), fill=col, width=2 * s)
    return _ico_finish(im)


def get_embedded_assets() -> dict[str, str]:
    # Deduplicate identical textures & encode photographic totem as JPEG q=82 (~210 KB saved)
    items: dict[str, Image.Image] = {
        "tall_b64": tex_glass(444, 390, 22),
        "ico_box_b64": ico_box(),
        "ico_hp_b64": ico_hp(),
        "ico_ring_b64": ico_ring(),
        "ico_cd_b64": ico_cd(),
        "ico_sum_b64": ico_sum(),
        "ico_warn_b64": ico_warn(),
        "ico_extra_b64": ico_extra(),
        "ico_shield_b64": ico_shield(),
        "ico_skin_b64": ico_skin(),
        "ico_eye_b64": ico_eye(),
        "ico_plus_b64": ico_plus(),
        "ico_gear_b64": ico_gear(),
        "dock_b64": tex_dock(),
        "nav_b64": tex_nav_track(),
        "pill_on_b64": tex_pill_on(),
        "fps_b64": tex_fps_pill(),
        "close_b64": tex_close_orb(),
        "orb_b64": tex_avatar_orb(36),
        "totem_b64": tex_totem(),
        "combat_b64": tex_glass(444, 246, 22),
        "cam_b64": tex_glass(444, 128, 20),
        "right_b64": tex_glass(198, 384, 22),
        "tile_off_b64": tex_tile(False),
        "tile_on_b64": tex_tile(True),
        "row_off_b64": tex_row(False),
        "row_on_b64": tex_row(True),
        "roww_off_b64": tex_row_wide(False),
        "roww_on_b64": tex_row_wide(True),
        "mini_off_b64": tex_mini(False),
        "mini_on_b64": tex_mini(True),
        "master_off_b64": tex_master(False),
        "master_on_b64": tex_master(True),
        "wide_btn_b64": tex_wide_btn(),
        "dash_b64": tex_dash_box(),
        "pill_dark_b64": tex_pill_dark(),
        "sw_off_b64": tex_sw(False),
        "sw_on_b64": tex_sw(True),
        "step_off_b64": tex_step(False),
        "step_on_b64": tex_step(True),
        "navcircle_b64": tex_nav_circle(),
        "campill_b64": tex_cam_pill(),
        "badge_b64": tex_badge(),
        "icobox_b64": tex_ico_box(),
        "grad_b64": tex_grad_h(),
    }
    encoded: dict[str, str] = {}
    for k, v in items.items():
        raw = _jpg_bytes(v, quality=82) if k == "totem_b64" else _png_bytes(v)
        encoded[k] = base64.b64encode(raw).decode("ascii")
    encoded["wide_b64"] = encoded["right_b64"]
    encoded["logo_b64"] = encoded["orb_b64"]
    encoded["bg_b64"] = encoded["combat_b64"]
    return encoded


if __name__ == "__main__":
    assets = get_embedded_assets()
    total = 0
    for k, v in assets.items():
        n = len(base64.b64decode(v))
        total += n
        print(f"{k}: {len(v)} chars ({n} bytes)")
    print("TOTAL raw bytes", total)
    out_dir = Path(r"C:\Users\TUF FX607\AppData\Local\Temp\opencode\bento_prev")
    out_dir.mkdir(parents=True, exist_ok=True)
    for k, v in assets.items():
        ext = ".jpg" if k == "totem_b64" else ".png"
        (out_dir / (k.replace("_b64", ext))).write_bytes(base64.b64decode(v))
    print("Saved previews to", out_dir)
