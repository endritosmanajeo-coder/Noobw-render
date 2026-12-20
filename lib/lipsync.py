"""Our own lip-sync (2026-12-13): word timings (faster-whisper) + loudness -> one Roblox-style mouth shape per frame.
Shapes: 'X' rest/closed, 'A' closed M/B/P, 'B' small (most consonants), 'C' open (E/I), 'D' wide (A), 'E' round (O), 'F' pucker (U/W/OO).
Usage: mouths = mouth_track(wav_path, words, fps)  where words = [[word, start_s, end_s], ...]"""
import numpy as np, soundfile as sf, re

VOWEL = [('oo', 'F'), ('ou', 'F'), ('ow', 'E'), ('ee', 'C'), ('ea', 'C'), ('ai', 'D'), ('ay', 'C'), ('oy', 'E'),
         ('a', 'D'), ('e', 'C'), ('i', 'C'), ('y', 'C'), ('o', 'E'), ('u', 'F'), ('w', 'F')]
CLOSED = set('mbp')

def letters_to_shapes(word):
    """split a word into a rough sequence of mouth shapes, one per letter group"""
    w = re.sub(r'[^a-z]', '', word.lower()); out = []; i = 0
    while i < len(w):
        hit = None
        for g, s in VOWEL:
            if w.startswith(g, i): hit = (g, s); break
        if hit: out.append(hit[1]); i += len(hit[0]); continue
        out.append('A' if w[i] in CLOSED else 'B'); i += 1
    return out or ['B']

def mouth_track(wav_path, words, fps=24, total_frames=None):
    a, sr = sf.read(wav_path); a = a if a.ndim == 1 else a.mean(1)
    n = total_frames or int(len(a) / sr * fps) + 1; hop = sr / fps
    rms = np.array([np.sqrt(np.mean(a[int(i * hop):int((i + 1) * hop)] ** 2)) if int(i * hop) < len(a) else 0 for i in range(n)])
    ref = np.percentile(rms[rms > 0], 90) if (rms > 0).any() else 1; e = np.clip(rms / (ref + 1e-9), 0, 1.5)
    shapes = ['X'] * n
    for word, t0, t1 in words:
        seq = letters_to_shapes(word); f0, f1 = int(t0 * fps), max(int(t0 * fps) + 1, int(t1 * fps))
        for f in range(f0, min(f1, n)):
            k = (f - f0) / max(1, f1 - f0); s = seq[min(len(seq) - 1, int(k * len(seq)))]
            if s in 'DCE' and e[f] < 0.25: s = 'B'          # quiet vowel -> only slightly open
            if s == 'D' and e[f] > 1.0: s = 'D'
            shapes[f] = s
    for f in range(1, n - 1):                                # no single-frame flickers
        if shapes[f - 1] == shapes[f + 1] != shapes[f]: shapes[f] = shapes[f - 1]
    return shapes
