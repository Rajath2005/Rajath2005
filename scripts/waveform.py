"""Turn a breath recording into one smooth SVG path.

    python scripts/waveform.py assets/source/breath.wav --start 0 --end 10.4

What the line is: the band-limited (100-1000 Hz) RMS energy of the recording,
smoothed, resampled to a few hundred points and fitted with cubic Beziers. It
is a simplified trace of one real recording, not the raw sample values.
"""
from __future__ import annotations

import argparse

import numpy as np
from scipy.io import wavfile
from scipy.ndimage import gaussian_filter1d
from scipy.signal import butter, sosfiltfilt


def envelope(wav_path: str, start: float, end: float | None, points: int,
             band=(100.0, 1000.0), window_s=0.05, smooth_s=0.2, gamma=0.85):
    """Return (values in 0..1 at `points` evenly spaced times, duration_s)."""
    sr, x = wavfile.read(wav_path)
    x = x.astype(np.float64)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x /= max(1e-12, np.abs(x).max())
    hi = min(band[1], 0.45 * sr)
    xf = sosfiltfilt(butter(4, [band[0], hi], "bandpass", fs=sr, output="sos"), x)
    hop = max(1, int(sr * window_s))
    rms = np.array([np.sqrt(np.mean(xf[i:i + hop] ** 2)) for i in range(0, len(xf) - hop, hop)])
    rms = gaussian_filter1d(rms, smooth_s / window_s)
    t = np.arange(len(rms)) * window_s
    end = end if end is not None else t[-1]
    mask = (t >= start) & (t <= end)
    t, rms = t[mask], rms[mask]
    grid = np.linspace(t[0], t[-1], points)
    v = np.interp(grid, t, rms)
    v -= np.percentile(v, 5)
    v = np.clip(v, 0, None)
    v /= max(1e-12, v.max())
    return v ** gamma, float(t[-1] - t[0])


def bezier_path(xs, ys) -> str:
    """Catmull-Rom spline through the points, as cubic Beziers (one open path)."""
    p = list(zip(xs, ys))
    d = [f"M{p[0][0]:.1f} {p[0][1]:.1f}"]
    for i in range(len(p) - 1):
        p0 = p[max(i - 1, 0)]
        p1, p2 = p[i], p[i + 1]
        p3 = p[min(i + 2, len(p) - 1)]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        d.append(f"C{c1[0]:.1f} {c1[1]:.1f} {c2[0]:.1f} {c2[1]:.1f} {p2[0]:.1f} {p2[1]:.1f}")
    return "".join(d)


def wheeze_detail(wav_path: str, start: float, end: float | None, bins: int,
             band_lo=150.0, gate_floor=3.0):
    """Signed high-frequency detail per output bin, in -1..1: the wheeze riding on each breath.

    We high-pass the recording, take the largest-magnitude sample in each bin
    (keeps the sign, so spikes go both ways), and gate it by local energy so
    quiet stretches stay flat.
    """
    sr, x = wavfile.read(wav_path)
    x = x.astype(np.float64)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x /= max(1e-12, np.abs(x).max())
    hi = 0.45 * sr
    xf = sosfiltfilt(butter(4, [band_lo, hi], "bandpass", fs=sr, output="sos"), x)
    a = int(start * sr)
    b = len(xf) if end is None else int(end * sr)
    xf = xf[a:b]
    # transient energy over 25 ms, relative to the recording's median
    w = max(1, int(0.025 * sr))
    energy = np.sqrt(np.convolve(xf ** 2, np.ones(w) / w, mode="same"))
    gate_full = np.clip((energy / max(1e-12, np.median(energy)) - gate_floor) / gate_floor, 0, 1)
    edges = np.linspace(0, len(xf), bins + 1).astype(int)
    out = np.zeros(bins)
    gate = np.zeros(bins)
    for i in range(bins):
        seg = xf[edges[i]:edges[i + 1]]
        if len(seg):
            out[i] = seg[np.argmax(np.abs(seg))]
            gate[i] = gate_full[edges[i]:edges[i + 1]].max()
    out /= max(1e-12, np.percentile(np.abs(out), 99.5))
    return np.clip(out, -1, 1) * gate


def build(wav_path: str, width: float, height: float, baseline: float,
          start: float = 0.0, end: float | None = None, points: int = 170,
          wheeze_px: float = 0.0, spike_points: int = 415):
    """Return (path d, duration seconds, xs, ys). Peaks rise `height` px above `baseline`.

    With wheeze_px > 0 the line is sampled every ~2 px and the real wheeze
    detail rides on the smooth envelope as small spikes (max wheeze_px tall).
    Still one path. Returns (path d, duration s, xs, ys)."""
    v, dur = envelope(wav_path, start, end, points)
    if wheeze_px <= 0:
        xs = np.linspace(0, width, points)
        ys = baseline - v * height
        return bezier_path(xs, ys), dur, xs, ys
    xs = np.linspace(0, width, spike_points)
    smooth = np.interp(xs, np.linspace(0, width, points), v)
    spikes = wheeze_detail(wav_path, start, end, spike_points)
    ys = baseline - smooth * height - spikes * wheeze_px
    return bezier_path(xs, ys), dur, xs, ys


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("wav")
    ap.add_argument("--width", type=float, default=830)
    ap.add_argument("--height", type=float, default=56)
    ap.add_argument("--baseline", type=float, default=64)
    ap.add_argument("--start", type=float, default=0.0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--points", type=int, default=170)
    a = ap.parse_args()
    d, dur, _, _ = build(a.wav, a.width, a.height, a.baseline, a.start, a.end, a.points)
    print(f"<!-- {dur:.2f} s, {len(d)} bytes -->")
    print(d)
