# Profile README design system

This repo is the GitHub profile README for Rajath Kiran A. The README is Markdown; all visual design lives in generated SVGs. Edit the generators, not the SVGs.

## Regenerate

```
pip install uharfbuzz fonttools numpy scipy
python scripts/build_header.py    # assets/header-{dark,light}.svg  (needs assets/source/breath.wav)
python scripts/build_cards.py     # assets/card-<name>-{dark,light}.svg
```

Fonts (Inter, JetBrains Mono, Noto Sans Kannada, all OFL) are variable TTFs in `scripts/fonts/` (git-ignored). Fetch them from `github.com/google/fonts/tree/main/ofl` and name them `Inter-var.ttf`, `JetBrainsMono-var.ttf`, `NotoSansKannada-var.ttf`. All text is converted to outlines, so the SVGs carry no `<text>` and no font dependency.

## Principles

Editorial minimalism, Swiss typography, generous whitespace, left-aligned everything. Every visual device carries information: a tick, a dimension line or a title-block row exists because it says something true. One memorable element (the breath line); everything else stays quiet. One animation on the whole page (the signature draws once), and it respects `prefers-reduced-motion`.

## Tokens (`scripts/tokens.py`)

| Role | Dark | Light |
|---|---|---|
| Ink (type, lines) | `#FAFAFA` | `#0A0A0A` |
| Graphite (secondary type) | `#8A8A8A` | `#6B6B6B` |
| Rule (hairlines, borders) | `#2A2A2A` | `#DCDCDC` |
| Accent | `#8C82D8` | `#6B5FC4` |
| Sheet fill (cards only) | `#0A0A0A` | `#FAFAFA` |

One accent hue, used only for the header breath line and the figures at the top right of a card. Dark mode uses a lighter step of the same hue because `#6B5FC4` is about 3.8:1 on black. SVGs are transparent unless a card carries its sheet fill; GitHub's own backgrounds are `#0d1117` (dark) and `#ffffff` (light).

**Type.** Inter 400 and 600 for everything. JetBrains Mono 400 for annotations and title-block labels. Noto Sans Kannada only for the glyphs of ರಜತ್. Scale at 830 px: 12 annotation, 13 to 14 body, 18 title, 24 section, 28 card title, 32 figures, 48 name. Nothing below 12 px (hard floor 11). No all-caps, no tracked eyebrows.

**Space.** 8 px grid. Drawing margin 24 px inside the 830 px sheet. 830 px is GitHub's README content width.

## Card anatomy ("sheet")

1. Square 830 px sheet, 1 px Rule border, faint dot grid at 7% opacity, no shadow, no radius.
2. Title 28 px / 600 with a 14 px graphite subtitle, top left.
3. Figures in the accent, top right: a measured result with its label, or (when there is none) a plain fact such as "3 languages". Never a made-up metric.
4. Pipeline: exactly five thin-line boxes, an icon, a 14 px label and a 12 px graphite sub-label. Arrows between. Parameters go in mono annotations with a leader line above the gap they belong to.
5. One band under the pipeline: a dimension line (a span), or a feedback loop.
6. One full-width title block, at most four rows: Stack, Data or Built for, Team, Rev. (Rev. is the last-commit date).
7. A Markdown caption under the image carries the sentence, the result and the links. Links never live inside an SVG.

Why the caption matters: an SVG shown as an image scales as a whole, so on a phone 12 px text renders at about 5 px. The drawing is the illustration; the caption is the content.

## Header

`assets/header-*.svg` holds only the name, ರಜತ್ and the breath line. The line is the band-limited (100 to 1000 Hz) smoothed energy of one real COPD lung-sound recording with its wheeze detail layered on as small spikes (`scripts/waveform.py`). It is a simplified trace, not raw samples. The sentence and the detail line are Markdown beneath it.

## Rules for content

- Never invent a number, a result or a claim. Everything on a card traces to a repo, the portfolio or the owner's confirmed project report. See `RESEARCH.md`.
- Never use the word "severity" for the COPD work; the measured models do not grade severity.
- COPD-EFF is a team project (fork of `Sanath00007/COPD-EFF`): credit the team.
- Do not say Shramik-Nyay has a WhatsApp channel; it is a simulator.
- Recognition lines were confirmed by the owner without links; keep them as written.

## Banned

Neon, cyberpunk, gradients, glow, glitch, typing animations, emoji headers, shields.io badge walls, view/star/streak/follower counters, contribution snake, 3D calendar, quote widgets, wave dividers, generic taglines ("passionate developer"), more than one accent, third-party widget services, any effect not tied to real work or life.

## Checks before committing SVG changes

Each SVG under 150 KB; no `<text>`, `filter`, `gradient` or external references; renders correctly in dark and light; screenshot at 830 px and 390 px.

## Layout of the repo

`README.md` (the profile), `recruiter.md` (one-page summary), `assets/` (generated SVGs), `assets/source/` (raw inputs: breath.wav, which is git-ignored, portfolio-{dark,light}.webp screenshots of rajathkiran.me embedded in the portfolio card, later signature.jpg), `assets/legacy/` (previous design, kept for reference), `scripts/` (generators), `RESEARCH.md` (sourced facts and the portfolio fix list), `DESIGN-PLAN.md` (the approved plan). `.agents/` and `skills-lock.json` are unrelated to the design and are ignored here. `googlea36e3a90d6a5f545.html` is the Google site verification file; leave it in the root.
