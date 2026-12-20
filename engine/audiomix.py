"""Shared audio building blocks for every episode's mix.py.

    from engine.audiomix import voice_chain, duck, balance, stereo_bed
- voice_chain(x, sr): highpass 90 Hz, gentle 3:1 compression, +2.5 dB presence at 3 kHz
  (no voice processing existed before; each line was only loudnorm'd).
- duck(voice, sr): sidechain gain curve with attack/release instead of the old
  symmetric 120 ms box (music pumped and Face Shop's bed sat only 2.6 dB under the voice).
- stereo_bed(x, sr): Haas-decorrelated stereo for wind/ambience (The Whistle measured
  L/R correlation 0.98 = effectively mono).
- balance(mix, sr, timing): voice-vs-gap level in dB; aim for >= 6 dB. The QA tool uses it.
"""
import numpy as np, scipy.signal as ss

def _biquad_peak(f0, gain_db, q, sr):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f0 / sr; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return np.array(b) / a[0], np.array(a) / a[0]

def envelope(x, sr, attack=0.005, release=0.12):
    """One-pole peak follower (C-speed via lfilter on the rectified signal per branch)."""
    r = np.abs(x).astype(np.float64); aa = np.exp(-1 / (attack * sr)); ar = np.exp(-1 / (release * sr))
    up = ss.lfilter([1 - aa], [1, -aa], r); dn = ss.lfilter([1 - ar], [1, -ar], r)
    return np.maximum(up, dn)                                          # fast rise, slow fall

def voice_chain(x, sr, hp=90, ratio=3.0, thresh_db=-20, presence_db=2.5):
    b, a = ss.butter(2, hp / (sr / 2), 'high'); y = ss.lfilter(b, a, x)
    env = envelope(y, sr, 0.004, 0.09); lvl = 20 * np.log10(env + 1e-9)
    gr = np.where(lvl > thresh_db, (thresh_db - lvl) * (1 - 1 / ratio), 0.0)
    y = y * 10 ** (gr / 20)
    b, a = _biquad_peak(3000, presence_db, 0.9, sr); y = ss.lfilter(b, a, y)
    pk = np.abs(y).max() + 1e-9; return y * (np.abs(x).max() / pk)

def duck(voice, sr, depth_db=-8.0, attack=0.06, release=0.35, thresh=0.02):
    """Gain (0..1) for music/beds: dips by depth_db while the voice talks, smooth in and out."""
    env = envelope(voice if voice.ndim == 1 else voice.mean(1), sr, 0.01, 0.05)
    target = np.where(env > thresh, 10 ** (depth_db / 20), 1.0)
    a_att = np.exp(-1 / (attack * sr)); a_rel = np.exp(-1 / (release * sr))
    down = ss.lfilter([1 - a_att], [1, -a_att], target - 1) + 1       # fast follow downwards
    up = ss.lfilter([1 - a_rel], [1, -a_rel], target - 1) + 1         # slow recovery
    return np.minimum(down, up)

def stereo_bed(x, sr, haas_ms=11.0, width=0.6):
    d = int(sr * haas_ms / 1000); r = np.concatenate([np.zeros(d), x[:-d]]) if d else x
    m = (x + r) / 2; s = (x - r) / 2 * width; return np.stack([m + s, m - s], 1)

def balance(mix, sr, timing):
    """dB difference between speech windows and the gaps between lines (bed only)."""
    m = mix if mix.ndim == 1 else mix.mean(1); spans = sorted(v[:2] for v in timing['lines'].values())
    sp = np.zeros(len(m), bool)
    for a, b in spans: sp[int(a * sr):int(b * sr)] = True
    ok = np.arange(len(m)) < int(timing['end'] * sr) - int(0.5 * sr)
    rms = lambda v: 20 * np.log10(np.sqrt(np.mean(v ** 2)) + 1e-9) if v.size else None
    s, g = rms(m[sp & ok]), rms(m[~sp & ok])
    return dict(speech_db=s, gap_db=g, diff_db=None if g is None or s is None else s - g)
