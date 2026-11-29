"""Build the Selected-work cards: assets/card-<name>-{dark,light}.svg

    python scripts/build_cards.py

One layout, three specs. Every label and number below comes from the repos or
from the owner's confirmed project report (see CLAUDE.md). Do not add figures
that are not sourced there. Minimum text size is 11 px at 830 px width.

Motion ("a signal flowing"): one accent pulse travels box to box along the
arrows on a 6 s loop; each box outline brightens as it passes. Card-specific:
Shramik-Nyay's read-back loop has slowly flowing dashes, AyuDost's check mark
draws itself when the pulse arrives. Everything moving sits in overlay elements
that are invisible by default and animated only under
prefers-reduced-motion: no-preference.
"""
from __future__ import annotations

import base64
from pathlib import Path

from sheet import Sheet
from spectro import log_mel_grid
from tokens import MODES

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
WAV = ROOT / "assets" / "source" / "breath.wav"

LEFT, RIGHT = 24, 806            # drawing margins inside the 830 px sheet
BW, BH, BY = 136, 112, 132       # pipeline box width, height, top
K = 1.3                          # icon scale
LOOP_S = 6.0                     # one pulse cycle, seconds


# ---- thin-line icons: drawn on a 36 x 28 grid, scaled by K, at (ox, oy) -----
class P:
    def __init__(self, ox, oy, k=K):
        self.ox, self.oy, self.k, self.d = ox, oy, k, []

    def _p(self, x, y):
        return f"{self.ox + x * self.k:.1f} {self.oy + y * self.k:.1f}"

    def M(self, x, y): self.d.append("M" + self._p(x, y)); return self
    def L(self, x, y): self.d.append("L" + self._p(x, y)); return self
    def C(self, a, b, c, d, e, f): self.d.append("C" + " ".join(self._p(x, y) for x, y in ((a, b), (c, d), (e, f)))); return self
    def Z(self): self.d.append("Z"); return self

    def poly(self, pts, close=False):
        self.M(*pts[0])
        for x, y in pts[1:]:
            self.L(x, y)
        return self.Z() if close else self

    def circle(self, cx, cy, r):
        k = self.k
        self.d.append(f"M{self._p(cx - r, cy)}a{r * k:.1f} {r * k:.1f} 0 1 0 {2 * r * k:.1f} 0a{r * k:.1f} {r * k:.1f} 0 1 0 {-2 * r * k:.1f} 0")
        return self

    def cyl(self, x, y, w, h, ry=2.5):
        k = self.k
        rx = w / 2 * k
        self.d.append(f"M{self._p(x, y)}a{rx:.1f} {ry * k:.1f} 0 1 0 {2 * rx:.1f} 0a{rx:.1f} {ry * k:.1f} 0 1 0 {-2 * rx:.1f} 0"
                      f"v{h * k:.1f}a{rx:.1f} {ry * k:.1f} 0 0 0 {2 * rx:.1f} 0v{-h * k:.1f}")
        return self

    def out(self): return "".join(self.d)


def ic_wave(o, y):
    return P(o, y).poly([(0, 14), (4, 14), (7, 6), (10, 21), (13, 9), (16, 14), (19, 14), (22, 3), (25, 24), (28, 10), (31, 14), (36, 14)]).out()


def ic_stack(o, y):
    p = P(o, y)
    for i, w in enumerate((34, 28, 22, 16)):
        x = (36 - w) / 2
        p.poly([(x, 2 + i * 7), (x + w, 2 + i * 7), (x + w, 7 + i * 7), (x, 7 + i * 7)], close=True)
    return p.out()


def ic_bilstm(o, y):
    return (P(o, y).poly([(2, 8), (34, 8)]).poly([(29, 5), (34, 8), (29, 11)])
            .poly([(34, 20), (2, 20)]).poly([(7, 17), (2, 20), (7, 23)]).out())


def ic_sigmoid(o, y):
    return P(o, y).M(2, 24).C(16, 24, 20, 4, 34, 4).out()


def ic_mic(o, y):
    p = P(o, y)
    p.M(14, 14).L(14, 6).C(14, -1, 22, -1, 22, 6).L(22, 14).C(22, 21, 14, 21, 14, 14)
    p.M(9, 13).C(9, 25, 27, 25, 27, 13).M(18, 22).L(18, 27).M(13, 27).L(23, 27)
    return p.out()


def ic_stt(o, y):
    p = P(o, y).poly([(0, 14), (3, 14), (5, 8), (8, 20), (11, 11), (13, 14), (15, 14)])
    p.poly([(19, 14), (24, 14)]).poly([(22, 11), (24, 14), (22, 17)])
    for i in range(3):
        p.poly([(27, 7 + i * 7), (36 if i != 2 else 32, 7 + i * 7)])
    return p.out()


def ic_bubble(o, y):
    return P(o, y).poly([(3, 3), (33, 3), (33, 20), (17, 20), (10, 27), (10, 20), (3, 20)], close=True).poly([(9, 9), (27, 9)]).poly([(9, 14), (21, 14)]).out()


def ic_checks(o, y):
    p = P(o, y)
    for i in range(3):
        yy = 3 + i * 9
        p.poly([(2, yy), (9, yy), (9, yy + 6), (2, yy + 6)], close=True).poly([(14, yy + 3), (34, yy + 3)])
        if i < 2:
            p.poly([(3.5, yy + 3), (5, yy + 4.6), (8, yy + 1.4)])
    return p.out()


def ic_doc(o, y):
    p = P(o, y).poly([(8, 1), (23, 1), (30, 8), (30, 27), (8, 27)], close=True).poly([(23, 1), (23, 8), (30, 8)])
    for i in range(3):
        p.poly([(12, 13 + i * 4.5), (26, 13 + i * 4.5)])
    return p.out()


def ic_funnel(o, y):
    return P(o, y).poly([(2, 3), (34, 3), (22, 15), (22, 25), (14, 22), (14, 15)], close=True).out()


def ic_lines(o, y):
    return P(o, y).poly([(2, 6), (34, 6)]).poly([(2, 14), (22, 14)]).poly([(2, 22), (29, 22)]).poly([(30, 11), (30, 18)]).out()


def ic_dual(o, y):
    return P(o, y).cyl(3, 6, 12, 14).cyl(21, 6, 12, 14).out()


def ic_spark(o, y):
    return P(o, y).M(18, 1).C(18, 10, 22, 14, 33, 14).C(22, 14, 18, 18, 18, 27).C(18, 18, 14, 14, 3, 14).C(14, 14, 18, 10, 18, 1).Z().out()


def ic_verify(o, y):
    """The circle only. The check mark is its own element so it can draw itself."""
    return P(o, y).circle(18, 14, 11).out()


def tick_d(o, y):
    return P(o, y).poly([(12, 14), (16.5, 18.5), (24.5, 9.5)]).out()


def mel_tiles(s: Sheet, ox, oy, cols=22, rows=9):
    """Real tiny log-Mel of the breath recording: 22 x 9 cells, 6 grey levels."""
    grid = log_mel_grid(str(WAV), cols, rows, 0.0, 10.4)
    for r in range(rows):
        for c in range(cols):
            q = round(float(grid[r, c]) * 5) / 5
            s.tile(ox + c * 2, oy + (rows - 1 - r) * 4, 1.7, 3.6, round(0.08 + 0.92 * q, 2))


# ---- motion ---------------------------------------------------------------
def add_motion(s: Sheet, xs, ay, delay, loop_d=None, tick=None):
    acc, ink = s.c["accent"], s.c["ink"]
    cxs = [x + BW / 2 for x in xs]
    stops = [12, 31, 50, 69, 88]                      # % of the loop when the pulse is at each box
    d_total = cxs[4] - cxs[0]
    s.overlay(f'<circle class="pulse" cx="{cxs[0]:.1f}" cy="{ay}" r="3.2" fill="{acc}"/>')
    kf = "0%{opacity:0;transform:translateX(0)}6%{opacity:1;transform:translateX(0)}"
    kf += "".join(f"{t}%{{opacity:1;transform:translateX({cxs[i] - cxs[0]:.1f}px)}}" for i, t in enumerate(stops))
    kf += f"96%{{opacity:0;transform:translateX({d_total:.1f}px)}}100%{{opacity:0;transform:translateX({d_total:.1f}px)}}"
    s.base_css.append(".pulse,.lit{opacity:0}")
    s.motion_css.append(f"@keyframes pulse{{{kf}}}.pulse{{animation:pulse {LOOP_S}s ease-in-out -{delay}s infinite}}")
    for i, (x, t) in enumerate(zip(xs, stops)):
        s.overlay(f'<path class="lit l{i}" d="M{x:.1f} {BY}h{BW}v{BH}h{-BW}z" fill="none" stroke="{acc}" stroke-width="1.5"/>')
        s.motion_css.append(
            f"@keyframes l{i}{{0%,{t - 9}%{{opacity:0}}{t}%{{opacity:1}}{t + 9}%,100%{{opacity:0}}}}"
            f".l{i}{{animation:l{i} {LOOP_S}s ease-in-out -{delay}s infinite}}")
    if loop_d:                                        # slowly flowing dashes on the read-back loop
        s.overlay(f'<path class="flow" d="{loop_d}" fill="none" stroke="{acc}" stroke-width="1.5" stroke-dasharray="4 8"/>')
        s.base_css.append(".flow{opacity:0}")
        s.motion_css.append("@keyframes flow{to{stroke-dashoffset:-12}}.flow{opacity:1;animation:flow 4s linear infinite}")
    if tick:                                          # the check mark draws itself when the pulse arrives
        s.overlay(f'<path class="tick" d="{tick}" pathLength="1" fill="none" stroke="{ink}" stroke-width="1" stroke-linecap="round" stroke-linejoin="round"/>')
        s.base_css.append(".tick{stroke-dasharray:1 2}")
        s.motion_css.append(
            f"@keyframes tick{{0%,82%{{stroke-dashoffset:1.05;stroke:{ink};opacity:1}}"
            f"90%{{stroke-dashoffset:0;stroke:{acc};opacity:1}}97%{{stroke-dashoffset:0;stroke:{ink};opacity:1}}"
            f"99.5%{{stroke-dashoffset:0;stroke:{ink};opacity:0}}100%{{stroke-dashoffset:1.05;opacity:0}}}}"
            f".tick{{animation:tick {LOOP_S}s linear -{delay}s infinite}}")


# ---- the shared layout --------------------------------------------------------
PANEL_Y = 320
LANG_LINE = [("हिन्दी", "devanagari"), (" · ", "inter"), ("ಕನ್ನಡ", "kannada"), (" · ", "inter"), ("English", "inter")]


def pipeline_sheet(mode: str, spec: dict) -> Sheet:
    s = Sheet(mode, 432, spec["title"], spec["desc"])
    s.text(spec["title"], LEFT, 50, 28, weight=600, tracking=-0.01)
    s.text(spec["subtitle"], LEFT, 74, 14, "graphite")

    # top-right figures in the accent colour: measured results, or plain facts
    x = RIGHT
    for fig, label in spec["figures"]:
        w = s.width_of(fig, 32, weight=600)
        parts = label if isinstance(label, list) else [(label, "mono")]
        size = 13 if isinstance(label, list) else 12
        lw = s.runs_width(parts, size)
        s.text(fig, x, 52, 32, "accent", weight=600, anchor="r")
        if lw > w:   # a long label hangs from the right edge so it never leaves the margin
            s.runs(parts, x, 72, size, "graphite", anchor="r")
        else:
            s.runs(parts, x - w, 72, size, "graphite")
        x -= max(w, lw) + 40
    if spec.get("figures_note"):
        s.text(spec["figures_note"], x + 40, 90, 12, "graphite", font="mono")

    # five boxes
    gap = ((RIGHT - LEFT) - 5 * BW) / 4
    xs = [LEFT + i * (BW + gap) for i in range(5)]
    ay = BY + BH / 2
    for i, (x0, (l1, l2, icon)) in enumerate(zip(xs, spec["boxes"])):
        s.box(x0, BY, BW, BH)
        cx = x0 + BW / 2
        if icon == "mel":
            mel_tiles(s, cx - 22, BY + 12)
        else:
            s.icon(icon(cx - 18 * K, BY + 12))
        s.text(l1, cx, BY + 80, 14, anchor="m")
        s.text(l2, cx, BY + 98, 12, "graphite", anchor="m")
        if i < 4:
            s.arrow(x0 + BW + 3, ay, xs[i + 1] - 3, ay)
            note = spec["gap_notes"][i]
            if note:
                gx = x0 + BW + gap / 2
                s.text(note, gx, BY - 14, 12, "graphite", font="mono", anchor="m")
                s.leader(gx, BY - 9, gx, ay - 6)

    # band under the pipeline
    by2 = BY + BH
    band = spec["band"]
    loop_d = None
    if band["kind"] == "span":           # dimension across boxes a..b
        a, b = band["span"]
        s.dimension(xs[a], xs[b] + BW, by2 + 22)
        s.text(band["text"], (xs[a] + xs[b] + BW) / 2, by2 + 44, 12, "graphite", font="mono", anchor="m")
    elif band["kind"] == "loop":         # feedback from box b back to box a
        a, b = band["span"]
        ya = by2 + 22
        ca, cb = xs[a] + BW / 2, xs[b] + BW / 2
        loop_d = f"M{cb:.1f} {by2 + 2}V{ya}H{ca:.1f}V{by2 + 8}"
        s.ink.append(loop_d)
        s.ink.append(f"M{ca - 3:.1f} {by2 + 13}L{ca:.1f} {by2 + 6}L{ca + 3:.1f} {by2 + 13}")
        s.text(band["text"], (ca + cb) / 2, by2 + 44, 12, "graphite", font="mono", anchor="m")
    if spec.get("node"):                 # small downstream node under the last box
        ox = xs[4] + BW / 2
        nw, nh, ny = 200, 36, by2 + 36
        s.arrow(ox, by2 + 3, ox, ny - 3)
        s.text(spec["node_arrow"], ox - 10, by2 + 26, 12, "graphite", font="mono", anchor="r")
        s.box(RIGHT - nw, ny, nw, nh)
        s.text(spec["node"], RIGHT - nw / 2, ny + 23, 14, weight=600, anchor="m")

    # one full-width panel, four rows; the sheet number sits in the last row
    s.title_block(LEFT, PANEL_Y, RIGHT - LEFT, spec["rows"], label_w=88, tag=(3, f"SHEET {spec['sheet']} / 04"))

    tick = tick_d(xs[4] + BW / 2 - 18 * K, BY + 12) if spec.get("tick") else None
    add_motion(s, xs, ay, spec["delay"], loop_d=loop_d, tick=tick)
    return s


COPD = dict(
    sheet="01", delay=0,
    title="COPD-EFF + SHWASA", subtitle="Lung-sound COPD screening",
    desc=("Drawing of the COPD-EFF pipeline: a lung-sound recording is resampled to 16 kHz and cut to a 5 second clip, "
          "turned into a 128 by 157 log-Mel spectrogram, passed through a frozen EfficientNetB0, a bidirectional LSTM with "
          "4-head attention, and scored as a COPD probability that the SHWASA research interface displays through an "
          "Express API. Held-out patients: 87.73 percent accuracy, ROC-AUC 0.9313. In motion, a pulse travels along the "
          "pipeline from box to box."),
    figures=[("0.9313", "ROC-AUC"), ("87.73%", "accuracy")], figures_note="on held-out patients",
    boxes=[("Lung sound", "WAV", ic_wave), ("Log-Mel", "spectrogram", "mel"), ("EfficientNetB0", "frozen", ic_stack),
           ("BiLSTM +", "4-head attention", ic_bilstm), ("COPD", "probability", ic_sigmoid)],
    gap_notes=["16 kHz, 5 s", "128 × 157", "7 × 8960", None],
    band=dict(kind="span", span=(0, 1), text="patient-level split 70 / 15 / 15"),
    node="SHWASA research UI", node_arrow="Express API",
    rows=[("Stack", "TensorFlow, Express, React, Next.js 16"),
          ("Data", "ICBHI 2017, COPD vs non-COPD"),
          ("Team", "Sanath K (lead), Rithesh, Sheethal D Rai, Rajath Kiran A; guide Prof. Pramod Kumar PM"),
          ("Rev.", "SHWASA 2026-09-29, model 2026-08-09")],
)

SHRAMIK = dict(
    sheet="02", delay=2,
    title="Shramik-Nyay", subtitle="Voice-first wage-claim assistant",
    desc=("Drawing of the Shramik-Nyay flow: a worker speaks a wage complaint in Hindi, Kannada or English; speech to text "
          "(Gnani Prisma) transcribes it; the app collects the claim one question at a time; statutory wage rules are checked; "
          "a section 45 Form A claim is produced as a PDF and a JSON draft. A summary is read back to the worker "
          "(Gnani Timbre). In motion, a pulse travels along the flow and dashes drift along the read-back loop."),
    figures=[("3 languages", LANG_LINE)], figures_note=None,
    boxes=[("Worker's voice", "hi, kn, en", ic_mic), ("Speech to text", "Gnani Prisma", ic_stt),
           ("Claim intake", "question by question", ic_bubble), ("Rule checks", "statutory wages", ic_checks),
           ("Form A", "PDF + JSON draft", ic_doc)],
    gap_notes=[None, None, None, None],
    band=dict(kind="loop", span=(0, 3), text="summary read back aloud, Gnani Timbre"),
    rows=[("Stack", "FastAPI, WebSockets, React, Vite; Gnani Prisma and Timbre; Evon reasoning (optional)"),
          ("Built for", "Gnani AI Great Indian AI Internship Challenge"),
          ("Team", "Rajath Kiran A"),
          ("Rev.", "2026-11-26")],
)

AYUDOST = dict(
    sheet="03", delay=4, tick=True,
    title="AyuDost", subtitle="Ayurvedic AI wellness companion",
    desc=("Drawing of AyuDost's retrieval pipeline in its Gyaan mode: a domain check refuses off-topic questions; the query is "
          "rewritten and embedded; Pinecone vector search and MongoDB keyword search run together; Gemini 2.5 answers from the "
          "ranked context; a hallucination check and a final polish produce the reply. Ten steps in all. In motion, a pulse "
          "travels along the pipeline and the check mark draws itself when it reaches the last step."),
    figures=[("10-step", "retrieval pipeline")], figures_note=None,
    boxes=[("Domain check", "Ayurveda only", ic_funnel), ("Query prep", "rewrite, embed", ic_lines),
           ("Dual search", "Pinecone + MongoDB", ic_dual), ("Gemini 2.5", "ranked context", ic_spark),
           ("Verify", "hallucination check", ic_verify)],
    gap_notes=[None, None, None, None],
    band=dict(kind="span", span=(0, 4), text="10 steps, Gyaan mode"),
    rows=[("Stack", "React, TypeScript, Express, Firebase Auth, Gemini 2.5 Flash and Pro"),
          ("Data", "Pinecone vectors, MongoDB keyword index, PostgreSQL via Drizzle"),
          ("Team", "Rajath Kiran A"),
          ("Rev.", "2026-07-19")],
)

# ---- the portfolio card: a browser frame holding a real screenshot, no motion ----
PORTFOLIO = dict(
    sheet="04", title="rajathkiran.me", subtitle="Cloud Engineer (GCP) · AI / ML Builder · Full-Stack",
    desc=("Drawing of the portfolio rajathkiran.me in a thin-line browser frame: a screenshot of its About page, "
          "with a profile, a short biography and links to the resume, projects and write-ups."),
    figures=[("5 sections", "About, Resume, Projects, Blog, Contact")],
    rows=[("Stack", "HTML, CSS, JavaScript; hosted on Netlify"),
          ("Contains", "projects · write-ups · resume"),
          ("Team", "Rajath Kiran A"),
          ("Rev.", "2026-11-29")],
)


def portfolio_sheet(mode: str, spec: dict) -> Sheet:
    fy, bar = 104, 28                    # frame top, address strip height
    fw = RIGHT - LEFT
    ih = round((fw - 2) * 715 / 1100)    # screenshot height at frame width
    fh = bar + ih + 1
    py = fy + fh + 24
    s = Sheet(mode, py + 4 * 22 + 24, spec["title"], spec["desc"])
    s.text(spec["title"], LEFT, 50, 28, weight=600, tracking=-0.01)
    s.text(spec["subtitle"], LEFT, 74, 14, "graphite")
    fig, label = spec["figures"][0]
    s.text(fig, RIGHT, 52, 32, "accent", weight=600, anchor="r")
    s.text(label, RIGHT, 72, 12, "graphite", font="mono", anchor="r")
    s.box(LEFT, fy, fw, fh)
    s.leader(LEFT, fy + bar, RIGHT, fy + bar)
    s.text("rajathkiran.me", LEFT + 12, fy + 18, 12, "graphite", font="mono")
    shot = base64.b64encode((ROOT / "assets" / "source" / f"portfolio-{mode}.webp").read_bytes()).decode()
    s.image(LEFT + 1, fy + bar + 0.5, fw - 2, ih, "data:image/webp;base64," + shot)
    s.title_block(LEFT, py, fw, spec["rows"], label_w=88, tag=(3, "SHEET 04 / 04"))
    return s


CARDS = {"copd": COPD, "shramik": SHRAMIK, "ayudost": AYUDOST}

if __name__ == "__main__":
    for name, spec in CARDS.items():
        for mode in MODES:
            out = OUT / f"card-{name}-{mode}.svg"
            out.write_text(pipeline_sheet(mode, spec).svg(), encoding="utf-8")
            print(f"{out.relative_to(ROOT)}  {out.stat().st_size / 1024:.1f} KB")
    for mode in MODES:
        out = OUT / f"card-portfolio-{mode}.svg"
        out.write_text(portfolio_sheet(mode, PORTFOLIO).svg(), encoding="utf-8")
        print(f"{out.relative_to(ROOT)}  {out.stat().st_size / 1024:.1f} KB")
