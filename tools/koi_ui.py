#!/usr/bin/env python3
"""Helper ve IMGUI qua IFix VM: Texture2D 1x1 + GUI.DrawTexture + GUIStyle."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE))


class Draw:
    def __init__(self, g, tex_local, m_rect_ctor, m_color_ctor, m_setcolor, m_drawtex,
                 m_label_style, m_i2s, m_concat, color_map=None, m_drawtex8=None, m_drawtc=None):
        self.g = g
        self.tex = tex_local
        self.m_rect_ctor = m_rect_ctor
        self.m_color_ctor = m_color_ctor
        self.m_setcolor = m_setcolor
        self.m_drawtex = m_drawtex
        self.m_drawtex8 = m_drawtex8
        self.m_drawtc = m_drawtc
        self.m_label_style = m_label_style
        self.m_i2s = m_i2s
        self.m_concat = m_concat
        # map (r,g,b,a) -> static Color field id de tai su dung, khong new Color moi lan ve
        self.color_map = color_map or {}

    # ---- bieu thuc float ----
    def val(self, v) -> None:
        g = self.g
        if isinstance(v, (int, float)):
            g.ldc_r4(float(v))
        elif isinstance(v, tuple):
            k = v[0]
            if k == "l":
                g.ldloc(v[1])
            elif k == "sf":
                g.emit("Ldsfld", v[1])
            elif k == "i":
                g.ldloc(v[1])
                g.emit("Conv_R4")
            elif k == "sub":
                self.val(v[1])
                self.val(v[2])
                g.emit("Sub")
            elif k == "add":
                self.val(v[1])
                self.val(v[2])
                g.emit("Add")
            elif k == "mul":
                self.val(v[1])
                self.val(v[2])
                g.emit("Mul")
            elif k == "div":
                self.val(v[1])
                self.val(v[2])
                g.emit("Div")
            elif k == "neg":
                self.val(v[1])
                g.emit("Neg")
            else:
                raise ValueError(f"expr {v!r}")
        else:
            raise TypeError(v)

    def color(self, c) -> None:
        for x in c:
            self.g.ldc_r4(float(x))
        # c cho phep bieu thuc float (vd thanh HP)
        raise RuntimeError("unused")

    def set_color(self, c) -> None:
        g = self.g
        if isinstance(c, tuple) and len(c) == 4 and self.color_map:
            try:
                key = tuple(float(x) for x in c)
            except (TypeError, ValueError):
                key = None
            if key is not None and key in self.color_map:
                g.emit("Ldsfld", self.color_map[key])
                g.call(self.m_setcolor, 1)
                return
        for x in c:
            if isinstance(x, tuple):
                self.val(x)
            else:
                g.ldc_r4(float(x))
        g.newobj(self.m_color_ctor, 4)
        g.call(self.m_setcolor, 1)

    def fill_raw(self, x, y, w, h) -> None:
        """Ve rect bang mau hien tai (khong goi set_color)."""
        g = self.g
        for v in (x, y, w, h):
            self.val(v)
        g.newobj(self.m_rect_ctor, 4)
        g.ldloc(self.tex)
        g.call(self.m_drawtex, 2)

    def fill(self, x, y, w, h, c) -> None:
        self.set_color(c)
        self.fill_raw(x, y, w, h)

    def frame(self, x, y, w, h, t, c) -> None:
        # set mau 1 lan, ve 4 canh
        self.set_color(c)
        self.fill_raw(x, y, w, t)
        self.fill_raw(x, ("sub", ("add", y, h), t), w, t)
        self.fill_raw(x, y, t, h)
        self.fill_raw(("sub", ("add", x, w), t), y, t, h)

    def push_color(self, c) -> None:
        """Push a UnityEngine.Color value onto the VM eval stack (using static cache when available)."""
        g = self.g
        if isinstance(c, tuple) and len(c) == 4 and self.color_map:
            try:
                key = tuple(float(x) for x in c)
            except (TypeError, ValueError):
                key = None
            if key is not None and key in self.color_map:
                g.emit("Ldsfld", self.color_map[key])
                return
        for x in c:
            if isinstance(x, tuple):
                self.val(x)
            else:
                g.ldc_r4(float(x))
        g.newobj(self.m_color_ctor, 4)

    def draw_round(self, x, y, w, h, c, border_w, radius, tex_local=None, tex_static=None) -> None:
        """GPU rounded rect fill (border_w=0) or border (border_w>0) via GUI.DrawTexture 8-arg."""
        g = self.g
        # Ensure GUI.color is pure white so DrawTexture8 color isn't double-tinted by prior labels
        self.set_color((1.0, 1.0, 1.0, 1.0))
        for v in (x, y, w, h):
            self.val(v)
        g.newobj(self.m_rect_ctor, 4)
        if tex_static is not None:
            g.emit("Ldsfld", tex_static)
        elif tex_local is not None:
            g.ldloc(tex_local)
        else:
            g.ldloc(self.tex)
        g.ldc_i4(0)          # ScaleMode.StretchToFill
        g.ldc_i4(1)          # alphaBlend = true
        g.ldc_r4(0.0)        # imageAspect = 0
        self.push_color(c)
        self.val(border_w)
        self.val(radius)
        g.call(self.m_drawtex8, 8)

    def label(self, x, y, w, h, text: str, style_local: int, c=(1, 1, 1, 1)) -> None:
        g = self.g
        self.set_color(c)
        for v in (x, y, w, h):
            self.val(v)
        g.newobj(self.m_rect_ctor, 4)
        g.ldstr(text)
        g.ldloc(style_local)
        g.call(self.m_label_style, 3)

    def label_var(self, x, y, w, h, text_local: int, style_local: int, c=(1, 1, 1, 1)) -> None:
        g = self.g
        self.set_color(c)
        for v in (x, y, w, h):
            self.val(v)
        g.newobj(self.m_rect_ctor, 4)
        g.ldloc(text_local)
        g.ldloc(style_local)
        g.call(self.m_label_style, 3)

    def tex_coords(self, x, y, w, h, tex_local: int, uv_local: int, c=(1.0, 1.0, 1.0, 1.0)) -> None:
        g = self.g
        self.set_color(c)
        for v in (x, y, w, h):
            self.val(v)
        g.newobj(self.m_rect_ctor, 4)
        g.ldloc(tex_local)
        g.ldloc(uv_local)
        g.call(self.m_drawtc, 3)

    # ---- chuoi dong ----
    def cat(self, parts) -> None:
        """Tao chuoi tu cac phan: str literal, ('int', local) -> de string. Ket qua o stack."""
        g = self.g
        first = True
        for p in parts:
            if isinstance(p, str):
                g.ldstr(p)
            elif isinstance(p, tuple) and p[0] == "int":
                g.ldloc(p[1])
                g.call(self.m_i2s, 1)
            elif isinstance(p, tuple) and p[0] == "f2i":
                g.ldloc(p[1])
                g.emit("Conv_I4")
                g.call(self.m_i2s, 1)
            elif isinstance(p, tuple) and p[0] == "loc":
                g.ldloc(p[1])
            else:
                raise TypeError(p)
            if not first:
                g.call(self.m_concat, 2)
            first = False
