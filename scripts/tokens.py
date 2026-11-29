"""Design tokens for the profile README. Single source of truth; see CLAUDE.md."""

WIDTH = 830  # GitHub README content column, in px. All drawings are designed at this width.

# Two modes, one accent hue. Text/line colours are chosen for GitHub's own page
# backgrounds (#0d1117 dark, #ffffff light); SVGs are transparent unless a card
# carries its own sheet fill.
MODES = {
    "dark": {
        "ink": "#FAFAFA",      # primary type and lines
        "graphite": "#8A8A8A", # secondary type, annotations
        "rule": "#2A2A2A",     # hairlines, ticks, sheet borders
        "accent": "#8C82D8",   # waveform and result figures only
        "sheet": "#0A0A0A",    # card sheet fill
    },
    "light": {
        "ink": "#0A0A0A",
        "graphite": "#6B6B6B",
        "rule": "#DCDCDC",
        "accent": "#6B5FC4",
        "sheet": "#FAFAFA",
    },
}

# Type scale (px at 830 wide). Weights 400 and 600 only.
SCALE = {"annot": 13, "body": 14, "title": 18, "section": 24, "name": 48}

FONTS = {
    "inter": {"file": "Inter-var.ttf", "stem": "Inter"},
    "mono": {"file": "JetBrainsMono-var.ttf", "stem": "JetBrainsMono"},
    "kannada": {"file": "NotoSansKannada-var.ttf", "stem": "NotoSansKannada"},
    "devanagari": {"file": "NotoSansDevanagari-var.ttf", "stem": "NotoSansDevanagari"},
}

GRID = 8
