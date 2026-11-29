"""Text -> SVG path data. Shapes with HarfBuzz (kerning, Kannada conjuncts/virama)
and emits outlines, so SVGs carry no <text> and need no fonts at view time."""
from __future__ import annotations

from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer

from tokens import FONTS

FONT_DIR = Path(__file__).parent / "fonts"
_fonts: dict[str, tuple] = {}


def _ntos(v: float) -> str:
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def static_font(key: str, axes: dict) -> Path:
    """Pin a variable font to fixed axes, cache the result on disk."""
    meta = FONTS[key]
    tag = "-".join(f"{k}{int(v)}" for k, v in sorted(axes.items()))
    out = FONT_DIR / f"{meta['stem']}-{tag}.ttf"
    if not out.exists():
        font = TTFont(FONT_DIR / meta["file"])
        instancer.instantiateVariableFont(font, axes, inplace=True)
        font.save(out)
    return out


def _load(path: Path):
    k = str(path)
    if k not in _fonts:
        blob = hb.Blob.from_file_path(k)
        face = hb.Face(blob)
        _fonts[k] = (TTFont(k), hb.Font(face), face.upem)
    return _fonts[k]


_fids: dict[str, str] = {}
_gcache: dict[tuple, str] = {}


def glyph_runs(text: str, key: str, axes: dict, size: float, x: float, y: float,
               tracking: float = 0.0):
    """Like text_path, but returns [(glyph_id, outline_d_in_font_units, tx, ty, scale)]
    so a sheet can define each glyph once and <use> it. Outlines are y-up."""
    fpath = static_font(key, axes)
    tt, hbfont, upem = _load(fpath)
    fid = _fids.setdefault(str(fpath), f"f{len(_fids)}")
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})
    order = tt.getGlyphOrder()
    gs = tt.getGlyphSet()
    s = size / upem
    runs, cx = [], 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        ck = (fid, name)
        if ck not in _gcache:
            pen = SVGPathPen(gs, ntos=_ntos)
            gs[name].draw(pen)
            _gcache[ck] = pen.getCommands()
        if _gcache[ck]:
            runs.append((f"{fid}-{info.codepoint}", _gcache[ck],
                         x + cx * s + pos.x_offset * s, y - pos.y_offset * s, s))
        cx += pos.x_advance + tracking * upem
    return runs, cx * s


def text_path(text: str, key: str, axes: dict, size: float, x: float, y: float,
              tracking: float = 0.0) -> tuple[str, float]:
    """Return (path d, advance width) for `text` with baseline at (x, y).
    tracking is in em (e.g. -0.01)."""
    tt, hbfont, upem = _load(static_font(key, axes))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hbfont, buf, {"kern": True, "liga": True})
    order = tt.getGlyphOrder()
    gs = tt.getGlyphSet()
    s = size / upem
    pen = SVGPathPen(gs, ntos=_ntos)
    cx = 0.0
    for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
        name = order[info.codepoint]
        ox = x + cx * s + pos.x_offset * s
        oy = y - pos.y_offset * s
        gs[name].draw(TransformPen(pen, (s, 0, 0, -s, ox, oy)))
        cx += pos.x_advance + tracking * upem
    return pen.getCommands(), cx * s
