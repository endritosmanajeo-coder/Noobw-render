"""lipsync2 (2026-12-20): mouth shapes from the actual SOUNDS of each word (CMU pronouncing dictionary, ARPAbet phonemes) instead
of guessing from letters. Same 9 shapes as Rhubarb Lip Sync / Hanna-Barbera mouth charts:
  X rest   A closed (M B P)   B slightly open, teeth (most consonants, EE)   C open (EH AE AH)   D wide open (AA)
  E rounded (AO ER R)   F pucker (OO OW W)   G lower lip under teeth (F V)   H tongue up (L)
Usage:  shapes = track(words, fps, n_frames, energy=None)  with words = [[word, t0, t1, who], ...]  ->  {who: {frame: shape}}
        or  word_frames(word, t0, t1, fps) -> [(frame, shape), ...]"""
import re
import cmudict
from lipsync import letters_to_shapes

_D = cmudict.dict()
P2S = {'AA': 'D', 'AE': 'C', 'AH': 'C', 'AO': 'E', 'EH': 'C', 'ER': 'E', 'IH': 'B', 'IY': 'B', 'UH': 'F', 'UW': 'F',
       'B': 'A', 'M': 'A', 'P': 'A', 'F': 'G', 'V': 'G', 'L': 'H', 'W': 'F', 'R': 'E', 'Y': 'B', 'HH': 'C',
       'CH': 'F', 'JH': 'F', 'SH': 'F', 'ZH': 'F', 'D': 'B', 'DH': 'B', 'G': 'B', 'K': 'B', 'N': 'B', 'NG': 'B', 'S': 'B', 'T': 'B', 'TH': 'B', 'Z': 'B'}
DIPH = {'AW': ('D', 'F'), 'AY': ('D', 'B'), 'EY': ('C', 'B'), 'OW': ('E', 'F'), 'OY': ('E', 'B')}
VOW = set('AA AE AH AO EH ER IH IY UH UW AW AY EY OW OY'.split())
EXTRA = {'noob': ['N', 'UW1', 'B'], 'noobs': ['N', 'UW1', 'B', 'Z'], 'pip': ['P', 'IH1', 'P'], 'kenzie': ['K', 'EH1', 'N', 'Z', 'IY0'], 'okay': ['OW2', 'K', 'EY1']}

def phonemes(word):
    w = re.sub(r"[^a-z']", '', word.lower()).strip("'")
    if not w: return None
    if w in EXTRA: return EXTRA[w]
    if w in _D: return _D[w][0]
    if w.isdigit(): return None
    if w.endswith("'s") and w[:-2] in _D: return _D[w[:-2]][0] + ['Z']
    return None

def word_frames(word, t0, t1, fps=24):
    ph = phonemes(word); f0 = int(round(t0 * fps)); f1 = max(f0 + 1, int(round(t1 * fps)))
    if ph is None:
        seq = [(s, 1.6 if s in 'CDEF' else 1.0) for s in letters_to_shapes(word)]
    else:
        seq = []
        for p in ph:
            b = re.sub(r'\d', '', p); stress = p[-1] if p[-1].isdigit() else None
            if b in DIPH: a, c = DIPH[b]; seq += [(a, 1.3 if stress == '1' else 1.1), (c, 0.9)]
            elif b in VOW: seq.append((P2S[b], 2.3 if stress == '1' else (1.6 if stress == '2' else 1.2)))
            else: seq.append((P2S.get(b, 'B'), 1.1 if P2S.get(b) == 'A' else 0.85))
    n = f1 - f0
    if len(seq) > n:                       # not enough frames: keep closures (A) and the strongest vowels
        keep = sorted(range(len(seq)), key=lambda i: (seq[i][0] != 'A', -seq[i][1]))[:n]; seq = [seq[i] for i in sorted(keep)]
    tot = sum(w for _, w in seq); out = []; acc = 0.0
    for s, w in seq:
        a = f0 + int(round(acc / tot * n)); acc += w; b = f0 + int(round(acc / tot * n))
        for f in range(a, max(a + 1, b)): out.append((min(f, f1 - 1), s))
    return out

def track(words, fps, n_frames, energy=None, rest_gap=3):
    """words: [[word, t0, t1, who], ...] -> {who: {frame: shape}}; quiet vowels close to B; short gaps hold, long gaps rest (X)"""
    res = {}
    for w, t0, t1, who in words:
        tr = res.setdefault(who, {})
        for f, s in word_frames(w, t0, t1, fps):
            if energy is not None and 0 <= f < len(energy) and s in 'CDE' and energy[f] < 0.22: s = 'B'
            tr[f] = s
    for who, tr in res.items():                     # fill short gaps between words with the last consonant shape (no flicker to X)
        fs = sorted(tr)
        for a, b in zip(fs, fs[1:]):
            if 1 < b - a <= rest_gap:
                for f in range(a + 1, b): tr[f] = 'B' if tr[a] not in 'A' else 'A'
        for f in fs:                                 # no single-frame flickers
            if tr.get(f - 1) and tr.get(f - 1) == tr.get(f + 1) != tr[f] and tr[f] != 'A': tr[f] = tr[f - 1]
    return res
