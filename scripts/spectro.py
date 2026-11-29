"""A tiny real log-Mel spectrogram of the breath recording, as a grid of 0..1 values.

Used as the Log-Mel icon on the COPD card, so the icon is the actual input the
model sees (greatly simplified), not a stand-in.
"""
from __future__ import annotations

import numpy as np
from scipy.io import wavfile
from scipy.signal import spectrogram


def mel(f):  return 2595 * np.log10(1 + np.asarray(f) / 700)
def imel(m): return 700 * (10 ** (np.asarray(m) / 2595) - 1)


def log_mel_grid(wav_path: str, cols: int, rows: int, start=0.0, end=None, fmin=40.0, fmax=1900.0):
    """Return array shape (rows, cols), row 0 = lowest band, values 0..1."""
    sr, x = wavfile.read(wav_path)
    x = x.astype(np.float64)
    if x.ndim > 1:
        x = x.mean(axis=1)
    x /= max(1e-12, np.abs(x).max())
    a = int(start * sr)
    b = len(x) if end is None else int(end * sr)
    f, t, S = spectrogram(x[a:b], fs=sr, nperseg=256, noverlap=192, mode="psd")
    edges = imel(np.linspace(mel(fmin), mel(fmax), rows + 1))
    bands = np.zeros((rows, S.shape[1]))
    for r in range(rows):
        sel = (f >= edges[r]) & (f < edges[r + 1])
        if sel.any():
            bands[r] = S[sel].mean(axis=0)
    tb = np.linspace(0, S.shape[1], cols + 1).astype(int)
    grid = np.stack([bands[:, tb[c]:max(tb[c + 1], tb[c] + 1)].mean(axis=1) for c in range(cols)], axis=1)
    g = np.log10(grid + 1e-12)
    lo, hi = np.percentile(g, 5), np.percentile(g, 99.5)
    return np.clip((g - lo) / max(1e-9, hi - lo), 0, 1)
