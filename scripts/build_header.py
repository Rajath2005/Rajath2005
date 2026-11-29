"""Build assets/header-dark.svg and assets/header-light.svg.

    python scripts/build_header.py

The SVG holds only the name, the Kannada form and the breath trace. The detail
line (coordinates, recording note) is Markdown in README.md so it stays
readable on phones.
"""
from __future__ import annotations

from pathlib import Path

import waveform
from svgtext import text_path
from tokens import MODES, SCALE, WIDTH

ROOT = Path(__file__).resolve().parent.parent
WAV = ROOT / "assets" / "source" / "breath.wav"
OUT = ROOT / "assets"

# Trim chosen by eye so the line ends in a trough, not mid-rise.
START, END = 0.0, 10.4

NAME_BASE = 46        # baseline of "Rajath"
WAVE_BASE = 140       # zero line of the breath trace
WAVE_H = 56           # tallest smoothed peak above the zero line
WHEEZE_PX = 11        # tallest wheeze spike riding on the trace
HEIGHT = 154


def build(mode: str) -> str:
    c = MODES[mode]
    wave_d, dur, xs, ys = waveform.build(str(WAV), WIDTH, WAVE_H, WAVE_BASE, START, END,
                                         wheeze_px=WHEEZE_PX)

    name_d, name_w = text_path("Rajath", "inter", {"wght": 600, "opsz": 32},
                               SCALE["name"], 0, NAME_BASE, tracking=-0.01)
    kn_d, _ = text_path("ರಜತ್", "kannada", {"wght": 400, "wdth": 100},
                        24, name_w + 14, NAME_BASE)

    # one tiny tick at each end of the recording
    ticks = f"M0.5 {WAVE_BASE + 3}v5M{WIDTH - 0.5} {WAVE_BASE + 3}v5"

    # playhead: a small accent dot travels the trace in real time (dur seconds), then loops.
    # Keyframes are sampled from the same points as the path; linear timing, so x is time.
    idx = list(range(0, len(xs), 4)) + [len(xs) - 1]
    kf = []
    for i in idx:
        pct = i / (len(xs) - 1) * 100
        extra = ""
        if i == idx[0]:
            extra = ";opacity:0"
        elif pct >= 1.5 and not kf[-1].count("opacity"):
            extra = ";opacity:1" if len(kf) < 8 and pct < 4 else ""
        kf.append(f"{pct:.2f}%{{transform:translate({xs[i]:.1f}px,{ys[i]:.1f}px){extra}}}")
    kf.append(f"98.5%{{transform:translate({xs[-2]:.1f}px,{ys[-2]:.1f}px);opacity:1}}")
    kf = sorted(set(kf), key=lambda k: float(k.split("%")[0]))
    kf[-1] = kf[-1].replace("}", ";opacity:0}")
    style = (".dot{opacity:0}@media (prefers-reduced-motion: no-preference){"
             f"@keyframes play{{{''.join(kf)}}}.dot{{opacity:1;animation:play {dur:.1f}s linear infinite}}}}")

    title = "Rajath — ರಜತ್"
    desc = (f"A line traced from a {dur:.1f}-second recording of lung sound from a "
            "COPD patient. The smooth swells are breaths; the small spikes are wheeze. "
            "A small dot travels along the line in time with the recording.")
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-labelledby="t d">
<title id="t">{title}</title>
<desc id="d">{desc}</desc>
<style>{style}</style>
<path d="{name_d}" fill="{c['ink']}"/>
<path d="{kn_d}" fill="{c['graphite']}"/>
<path d="M0 {WAVE_BASE}H{WIDTH}" stroke="{c['rule']}" stroke-width="1" fill="none"/>
<path d="{ticks}" stroke="{c['graphite']}" stroke-width="1" fill="none"/>
<path d="{wave_d}" stroke="{c['accent']}" stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round" fill="none"/>
<circle class="dot" r="3.2" cx="0" cy="0" fill="{c['accent']}"/>
</svg>
"""


if __name__ == "__main__":
    for mode in MODES:
        out = OUT / f"header-{mode}.svg"
        out.write_text(build(mode), encoding="utf-8")
        print(f"{out.relative_to(ROOT)}  {out.stat().st_size / 1024:.1f} KB")
