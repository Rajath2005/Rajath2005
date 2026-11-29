"""Engineering-drawing sheet builder. One Sheet = one project card SVG.

Anatomy (see CLAUDE.md): square sheet with 1 px border and a faint dot grid,
thin-line boxes and arrows, mono annotations, figures in the accent colour, and
a title block. No text elements: everything is outlines.

Motion: moving parts are separate overlay elements that are invisible by default.
Their animations live in a single @media (prefers-reduced-motion: no-preference)
block, so with reduced motion the static drawing is the whole picture.
"""
from __future__ import annotations

from collections import defaultdict
from html import escape

from svgtext import glyph_runs
from tokens import MODES, WIDTH


def _n(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def axes_for(font: str, size: float, weight: int = 400) -> dict:
    if font == "inter":
        return {"wght": weight, "opsz": 14 if size <= 20 else 32}
    if font in ("kannada", "devanagari"):
        return {"wght": weight, "wdth": 100}
    return {"wght": weight}


class Sheet:
    def __init__(self, mode: str, height: int, title: str, desc: str):
        self.c = MODES[mode]
        self.h = height
        self.title, self.desc = title, desc
        self.fills = defaultdict(list)      # colour key -> <use> elements for text
        self.defs: dict[str, str] = {}      # glyph id -> outline (font units)
        self.boxes: list[str] = []          # filled with sheet colour, ink stroke
        self.ink: list[str] = []            # ink strokes (arrows, icons)
        self.grey: list[str] = []           # graphite strokes (leaders, dimensions)
        self.hair: list[str] = []           # rule-colour strokes (title block dividers)
        self.tiles = defaultdict(list)      # opacity -> small filled rects
        self.images: list[str] = []         # embedded raster images (data URIs)
        self.overlays: list[str] = []       # moving parts, drawn last, hidden by default
        self.base_css: list[str] = []       # default (static) states of overlays
        self.motion_css: list[str] = []     # only applied when motion is allowed

    # ---- text -------------------------------------------------------------
    def runs(self, parts, x, y, size, color="ink", anchor="l", weight=400, tracking=0.0):
        """Text from several fonts. parts = [(text, font), ...]. Returns total width."""
        widths = [glyph_runs(t, f, axes_for(f, size, weight), size, 0, 0, tracking)[1] for t, f in parts]
        total = sum(widths)
        cx = x - (total if anchor == "r" else total / 2 if anchor == "m" else 0)
        for (t, f), w in zip(parts, widths):
            rs, _ = glyph_runs(t, f, axes_for(f, size, weight), size, cx, y, tracking)
            for gid, d, tx, ty, sc in rs:
                self.defs[gid] = d
                self.fills[color].append(
                    f'<use href="#{gid}" transform="matrix({sc:.5f} 0 0 {-sc:.5f} {_n(tx)} {_n(ty)})"/>')
            cx += w
        return total

    def text(self, s, x, y, size, color="ink", font="inter", weight=400, anchor="l", tracking=0.0):
        return self.runs([(s, font)], x, y, size, color, anchor, weight, tracking)

    def width_of(self, s, size, font="inter", weight=400):
        return glyph_runs(s, font, axes_for(font, size, weight), size, 0, 0)[1]

    def runs_width(self, parts, size, weight=400):
        return sum(glyph_runs(t, f, axes_for(f, size, weight), size, 0, 0)[1] for t, f in parts)

    # ---- shapes -----------------------------------------------------------
    def box(self, x, y, w, h):
        self.boxes.append(f"M{_n(x)} {_n(y)}h{_n(w)}v{_n(h)}h{_n(-w)}z")

    def arrow(self, x1, y1, x2, y2):
        """Axis-aligned arrow with an open chevron head."""
        d = f"M{_n(x1)} {_n(y1)}L{_n(x2)} {_n(y2)}"
        if y1 == y2:
            s = 1 if x2 > x1 else -1
            d += f"M{_n(x2 - 5 * s)} {_n(y2 - 3)}L{_n(x2)} {_n(y2)}L{_n(x2 - 5 * s)} {_n(y2 + 3)}"
        else:
            s = 1 if y2 > y1 else -1
            d += f"M{_n(x2 - 3)} {_n(y2 - 5 * s)}L{_n(x2)} {_n(y2)}L{_n(x2 + 3)} {_n(y2 - 5 * s)}"
        self.ink.append(d)

    def leader(self, x1, y1, x2, y2):
        self.grey.append(f"M{_n(x1)} {_n(y1)}L{_n(x2)} {_n(y2)}")

    def dimension(self, x1, x2, y, tick=4):
        """Dimension line with end ticks (engineering style)."""
        self.grey.append(f"M{_n(x1)} {_n(y - tick)}V{_n(y + tick)}M{_n(x2)} {_n(y - tick)}V{_n(y + tick)}M{_n(x1)} {_n(y)}H{_n(x2)}")

    def tile(self, x, y, w, h, opacity):
        self.tiles[opacity].append(f"M{_n(x)} {_n(y)}h{_n(w)}v{_n(h)}h{_n(-w)}z")

    def icon(self, d: str):
        self.ink.append(d)

    def title_block(self, x, y, w, rows, label_w=64, row_h=22, tag=None):
        """rows: [(label, value)]. Outlined table, labels graphite mono, values ink.
        tag=(row_index, text) puts a right-aligned mono note in that row (sheet number)."""
        h = row_h * len(rows)
        self.boxes.append(f"M{_n(x)} {_n(y)}h{_n(w)}v{_n(h)}h{_n(-w)}z")
        divs = [f"M{_n(x + label_w)} {_n(y)}v{_n(h)}"]
        for i, (lab, val) in enumerate(rows):
            if i:
                divs.append(f"M{_n(x)} {_n(y + i * row_h)}h{_n(w)}")
            base = y + i * row_h + 15
            self.text(lab, x + 8, base, 12, "graphite", font="mono")
            self.text(val, x + label_w + 8, base, 13, "ink")
        if tag:
            self.text(tag[1], x + w - 8, y + tag[0] * row_h + 15, 12, "graphite", font="mono", anchor="r")
        self.hair.append("".join(divs))
        return h

    def image(self, x, y, w, h, data_uri: str):
        self.images.append(f'<image x="{_n(x)}" y="{_n(y)}" width="{_n(w)}" height="{_n(h)}" preserveAspectRatio="xMidYMid slice" href="{data_uri}"/>')

    # ---- motion -------------------------------------------------------------
    def overlay(self, svg: str):
        self.overlays.append(svg)

    # ---- output -----------------------------------------------------------
    def svg(self) -> str:
        c, w, h = self.c, WIDTH, self.h
        out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="t d">',
               f"<title id=\"t\">{escape(self.title)}</title>", f"<desc id=\"d\">{escape(self.desc)}</desc>",
               f'<defs><pattern id="g" width="16" height="16" patternUnits="userSpaceOnUse"><rect width="1.2" height="1.2" x="7.4" y="7.4" fill="{c["ink"]}" fill-opacity=".07"/></pattern></defs>',
               f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" fill="{c["sheet"]}" stroke="{c["rule"]}"/>',
               f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" fill="url(#g)"/>']
        if self.boxes:
            out.append(f'<path d="{"".join(self.boxes)}" fill="{c["sheet"]}" stroke="{c["ink"]}" stroke-width="1"/>')
        for op, ds in sorted(self.tiles.items()):
            out.append(f'<path d="{"".join(ds)}" fill="{c["ink"]}" fill-opacity="{op}"/>')
        out.extend(self.images)
        if self.hair:
            out.append(f'<path d="{"".join(self.hair)}" stroke="{c["rule"]}" stroke-width="1" fill="none"/>')
        if self.grey:
            out.append(f'<path d="{"".join(self.grey)}" stroke="{c["graphite"]}" stroke-width="1" fill="none"/>')
        if self.ink:
            out.append(f'<path d="{"".join(self.ink)}" stroke="{c["ink"]}" stroke-width="1" stroke-linecap="round" stroke-linejoin="round" fill="none"/>')
        for key, uses in self.fills.items():
            out.append(f'<g fill="{c[key]}">' + "".join(uses) + "</g>")
        out.extend(self.overlays)
        glyphs = "".join(f'<path id="{gid}" d="{d}"/>' for gid, d in self.defs.items())
        out.insert(3, f"<defs>{glyphs}</defs>")
        if self.base_css or self.motion_css:
            css = "".join(self.base_css)
            if self.motion_css:
                css += "@media (prefers-reduced-motion: no-preference){" + "".join(self.motion_css) + "}"
            out.insert(4, f"<style>{css}</style>")
        out.append("</svg>\n")
        return "\n".join(out)
